"""Validate trained artifacts, then synchronize the two standalone API packages."""
import hashlib
import json
import shutil
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from backend.api import load_market
from cqr import bounds
from train import ROOT, conformal_radius, load_data, scores, split_groups

MARKETS = ('ames', 'king_county')


def validate_market(art, name):
    data = load_market(art, name)
    x, y, groups = load_data(name)
    fit, cal, test = split_groups(x, y, groups)
    for field, expected in {'rows':len(x), 'fit_rows':len(fit), 'calibration_rows':len(cal), 'test_rows':len(test)}.items():
        if data['metrics'][field] != expected:
            raise ValueError(f'{name}: inconsistent {field}')
    model = joblib.load(art / f'{name}_model.joblib')
    predicted = model.predict(x.iloc[test])
    saved = pd.read_csv(art / f'{name}_test_predictions.csv')
    np.testing.assert_allclose(saved.actual, y.iloc[test], rtol=1e-10)
    np.testing.assert_allclose(saved.predicted, predicted, rtol=1e-6)
    for field, value in scores(y.iloc[test], predicted).items():
        np.testing.assert_allclose(data['metrics'][field], value, rtol=1e-6)
    radius = conformal_radius(np.abs(y.iloc[cal].to_numpy() - model.predict(x.iloc[cal])))
    np.testing.assert_allclose(data['metrics']['interval_radius'], radius, rtol=1e-6)
    np.testing.assert_allclose(data['metrics']['coverage'], np.mean(np.abs(y.iloc[test]-predicted) <= radius))
    quantiles = [joblib.load(art / f'{name}_cqr_{side}.joblib') for side in ('lower', 'upper')]
    lo, hi = bounds(*(m.predict(x.iloc[cal]) for m in quantiles), 0)
    correction = max(0., conformal_radius(np.maximum(lo-y.iloc[cal], y.iloc[cal]-hi)))
    np.testing.assert_allclose(data['cqr']['correction'], correction, rtol=1e-6)
    lo, hi = bounds(*(m.predict(x.iloc[test]) for m in quantiles), correction)
    np.testing.assert_allclose(data['cqr']['coverage'], np.mean((y.iloc[test]>=lo)&(y.iloc[test]<=hi)))
    np.testing.assert_allclose(data['cqr']['mean_width'], np.mean(hi-lo), rtol=1e-6)
    segments = pd.qcut(y.iloc[test].to_numpy(), 4, labels=['low','medium_low','medium_high','high'])
    for label, saved_segment in zip(segments.categories, data['cqr']['segments']):
        mask = segments == label
        if saved_segment['segment'] != label or saved_segment['count'] != int(mask.sum()):
            raise ValueError(f'{name}: inconsistent CQR segment')
        np.testing.assert_allclose(saved_segment['coverage'], np.mean(((y.iloc[test].to_numpy()>=lo)&(y.iloc[test].to_numpy()<=hi))[mask]))
        np.testing.assert_allclose(saved_segment['mean_width'], np.mean((hi-lo)[mask]), rtol=1e-6)
    if len(data['cqr']['segments']) != 4:
        raise ValueError(f'{name}: incomplete CQR segments')
    return data


def prepare(art=ROOT / 'artifacts', destinations=None):
    art = Path(art)
    destinations = destinations or [ROOT/'backend', ROOT/'backend-vercel']
    # Check every market before modifying either deployment package.
    markets = {name: validate_market(art, name) for name in MARKETS}
    for destination in map(Path, destinations):
        output = destination / 'artifacts'
        output.mkdir(parents=True, exist_ok=True)
        for name, data in markets.items():
            (output/f'{name}_market.json').write_text(json.dumps(data, ensure_ascii=False, allow_nan=False), encoding='utf-8')
            for suffix in ('model.joblib', 'cqr.json', 'cqr_lower.joblib', 'cqr_upper.joblib'):
                shutil.copy2(art/f'{name}_{suffix}', output/f'{name}_{suffix}')
        for source in (ROOT/'backend'/'api.py', ROOT/'features.py'):
            target = destination/source.name
            if source.resolve() != target.resolve():
                shutil.copy2(source, target)
        files = [destination/'api.py', destination/'features.py', *sorted(output.glob('*_market.json')),
                 *sorted(output.glob('*_model.joblib')), *sorted(output.glob('*_cqr*'))]
        manifest = {p.relative_to(destination).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
        (output/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
        print(f'{destination.name}: validated and synchronized {len(manifest)} files')


if __name__ == '__main__':
    prepare()
