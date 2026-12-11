import json
import unittest
from unittest.mock import patch
import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from train import ROOT, load_data, make_model, scores, split_groups, temporal_split, conformal_radius
from features import engineer
from cqr import bounds

class ProjectTest(unittest.TestCase):
    def test_split_and_temporal_isolation(self):
        for name in ('ames', 'king_county'):
            x, y, groups = load_data(name)
            fit, cal, test = split_groups(x, y, groups)
            self.assertEqual(len(fit) + len(cal) + len(test), len(x))
            self.assertFalse(set(groups[fit]) & set(groups[cal]))
            self.assertFalse(set(groups[fit]) & set(groups[test]))
            self.assertFalse(set(groups[cal]) & set(groups[test]))
            past, future = temporal_split(x, groups)
            self.assertLess(x.iloc[past].sale_year.max(), x.iloc[future].sale_year.min())
            self.assertFalse(set(groups[past]) & set(groups[future]))

    def test_engineering_and_unknown_location(self):
        x, y, _ = load_data('ames')
        self.assertTrue((engineer(x).house_age >= 0).all())
        model = make_model(Ridge()).fit(x.iloc[:250], y.iloc[:250])
        sample = x.iloc[:2].copy()
        sample.loc[sample.index[0], 'location'] = 'unseen-location'
        sample.loc[sample.index[1], 'location'] = np.nan
        self.assertTrue(np.isfinite(model.predict(sample)).all())

    def test_conformal_quantile(self):
        self.assertEqual(conformal_radius(np.arange(1, 10)), 9)
        self.assertTrue(np.isinf(conformal_radius(np.array([1, 2]))))
        with self.assertRaises(ValueError):
            conformal_radius(np.array([]))

    def test_invalid_training_and_calibration_values_are_rejected(self):
        for value in (float('nan'), float('inf')):
            with self.subTest(value=value), self.assertRaises(ValueError):
                conformal_radius([1., value])
            with self.assertRaises(ValueError):
                scores([1.], [value])
            with self.assertRaises(ValueError):
                bounds([1.], [value], 0.)
        with self.assertRaises(ValueError):
            bounds([1.], [2.], -1.)
        raw = pd.read_csv(ROOT / 'data/ames.csv').iloc[:3].copy().astype({'Sale_Price':float, 'Gr_Liv_Area':float})
        raw.loc[raw.index[0], 'Sale_Price'] = np.inf
        with patch('train.pd.read_csv', return_value=raw), self.assertRaises(ValueError):
            load_data('ames')
        raw.loc[raw.index[0], 'Sale_Price'] = 100.
        raw.loc[raw.index[0], 'Gr_Liv_Area'] = np.inf
        with patch('train.pd.read_csv', return_value=raw), self.assertRaises(ValueError):
            load_data('ames')

    def test_cqr_bounds_and_saved_coverage(self):
        lower, upper = bounds(np.array([20., 2.]), np.array([10., 5.]), 3.)
        np.testing.assert_array_equal(lower, [7., 0.])
        np.testing.assert_array_equal(upper, [23., 8.])
        for name in ('ames', 'king_county'):
            x, y, groups = load_data(name)
            _, _, test = split_groups(x, y, groups)
            lower_model = joblib.load(ROOT / 'artifacts' / f'{name}_cqr_lower.joblib')
            upper_model = joblib.load(ROOT / 'artifacts' / f'{name}_cqr_upper.joblib')
            metrics = json.loads((ROOT / 'artifacts' / f'{name}_cqr.json').read_text())
            lo, hi = bounds(lower_model.predict(x.iloc[test]), upper_model.predict(x.iloc[test]), metrics['correction'])
            self.assertTrue(np.all(lo <= hi))
            self.assertAlmostEqual(np.mean((y.iloc[test] >= lo) & (y.iloc[test] <= hi)), metrics['coverage'])

    def test_saved_models_match_test_results(self):
        for name in ('ames', 'king_county'):
            x, y, groups = load_data(name)
            _, _, test = split_groups(x, y, groups)
            model = joblib.load(ROOT / 'artifacts' / f'{name}_model.joblib')
            metrics = json.loads((ROOT / 'artifacts' / f'{name}_metrics.json').read_text())
            saved = pd.read_csv(ROOT / 'artifacts' / f'{name}_test_predictions.csv')
            predicted = model.predict(x.iloc[test])
            np.testing.assert_allclose(predicted, saved.predicted, rtol=1e-6)
            self.assertAlmostEqual(scores(y.iloc[test], predicted)['mae'], metrics['mae'], places=4)
            self.assertAlmostEqual(np.mean(np.abs(predicted-y.iloc[test].to_numpy()) <= metrics['interval_radius']), metrics['coverage'])

if __name__ == '__main__':
    unittest.main()
