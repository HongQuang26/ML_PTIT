"""Exploratory split conformalized quantile regression for historical markets."""
import json
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from xgboost import XGBRegressor
from train import OUT, SEED, load_data, make_model, split_groups, conformal_radius


def bounds(lower, upper, correction):
    lower, upper = np.asarray(lower), np.asarray(upper)
    if lower.shape != upper.shape or not np.isfinite(lower).all() or not np.isfinite(upper).all():
        raise ValueError('Invalid quantile predictions')
    if not np.isfinite(correction) or correction < 0:
        raise ValueError('Invalid conformal correction')
    lo, hi = np.minimum(lower, upper), np.maximum(lower, upper)
    return np.maximum(0, lo - correction), np.maximum(0, hi + correction)


def run_cqr(name, loader=load_data, output=OUT):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    x, y, groups = loader(name)
    fit, cal, test = split_groups(x, y, groups)
    models = []
    for q in (.05, .95):
        estimator = XGBRegressor(objective='reg:quantileerror', quantile_alpha=q,
                                 n_estimators=250, max_depth=4, learning_rate=.05,
                                 subsample=.85, colsample_bytree=.85, n_jobs=2, random_state=SEED)
        model = make_model(estimator).fit(x.iloc[fit], y.iloc[fit])
        models.append(model)
        joblib.dump(model, output / f'{name}_cqr_{"lower" if q == .05 else "upper"}.joblib', compress=3)
    cal_lo, cal_hi = bounds(models[0].predict(x.iloc[cal]), models[1].predict(x.iloc[cal]), 0)
    actual_cal = y.iloc[cal].to_numpy()
    correction = max(0., conformal_radius(np.maximum(cal_lo - actual_cal, actual_cal - cal_hi)))
    lo, hi = bounds(models[0].predict(x.iloc[test]), models[1].predict(x.iloc[test]), correction)
    actual = y.iloc[test].to_numpy()
    covered = (actual >= lo) & (actual <= hi)
    segment = pd.qcut(actual, 4, labels=['low', 'medium_low', 'medium_high', 'high'])
    details = pd.DataFrame({'segment': segment, 'covered': covered, 'width': hi-lo})
    grouped = details.groupby('segment', observed=True).agg(count=('covered','size'), coverage=('covered','mean'), mean_width=('width','mean'))
    metrics = {'correction': correction, 'coverage': float(covered.mean()), 'mean_width': float((hi-lo).mean()),
               'segments': grouped.reset_index().to_dict('records'), 'test_is_exploratory': True}
    (output / f'{name}_cqr.json').write_text(json.dumps(metrics, indent=2))
    print(name, 'CQR', json.dumps(metrics), flush=True)


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    for market in ('ames', 'king_county'):
        run_cqr(market)
