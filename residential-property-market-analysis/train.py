from pathlib import Path
import json
import numpy as np
import pandas as pd
import joblib
from sklearn.compose import ColumnTransformer, TransformedTargetRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.dummy import DummyRegressor
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import GroupKFold, GroupShuffleSplit, cross_validate
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler, FunctionTransformer
from xgboost import XGBRegressor
from features import engineer

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'artifacts'
SEED = 42
FEATURES = ['living_area', 'lot_area', 'bedrooms', 'bathrooms', 'year_built', 'sale_year', 'location']

def load_data(name):
    if name == 'ames':
        d = pd.read_csv(ROOT / 'data/ames.csv')
        x = d[['Gr_Liv_Area','Lot_Area','Bedroom_AbvGr','Full_Bath','Year_Built','Year_Sold','Neighborhood']].copy()
        y = d['Sale_Price']
        groups = np.arange(len(d))
    elif name == 'king_county':
        d = pd.read_csv(ROOT / 'data/king_county.csv')
        d['sale_year'] = pd.to_numeric(d['date'].astype(str).str[:4])
        x = d[['sqft_living','sqft_lot','bedrooms','bathrooms','yr_built','sale_year','zipcode']].copy()
        y = d['price']
        groups = d['id'].to_numpy()
    else:
        raise ValueError(f'Unknown dataset: {name}')
    if not np.isfinite(y).all() or (y <= 0).any() or pd.isna(groups).any():
        raise ValueError(f'{name}: missing group/price or non-positive price')
    x.columns = FEATURES
    numeric = x[FEATURES[:-1]].to_numpy(dtype=float)
    if np.isinf(numeric).any() or x.isna().all().any():
        raise ValueError(f'{name}: infinite inputs or entirely missing feature')
    x['location'] = x['location'].map(lambda value: str(value) if pd.notna(value) else np.nan)
    return x, y, groups

def make_model(model):
    pre = ColumnTransformer([
        ('num', Pipeline([('impute', SimpleImputer(strategy='median')), ('scale', StandardScaler())]), FEATURES[:-1] + ['house_age']),
        ('cat', Pipeline([('impute', SimpleImputer(strategy='most_frequent')), ('encode', OneHotEncoder(handle_unknown='ignore'))]), ['location'])
    ])
    return TransformedTargetRegressor(regressor=Pipeline([
        ('features', FunctionTransformer(engineer, validate=False)), ('preprocess', pre), ('model', model)
    ]), func=np.log1p, inverse_func=np.expm1)

def scores(y, pred):
    if not np.isfinite(y).all() or not np.isfinite(pred).all():
        raise ValueError('Non-finite targets or predictions')
    return {'rmse': float(np.sqrt(mean_squared_error(y, pred))), 'mae': float(mean_absolute_error(y, pred)), 'r2': float(r2_score(y, pred))}

def split_groups(x, y, groups):
    development, test = next(GroupShuffleSplit(n_splits=1, test_size=.2, random_state=SEED).split(x, y, groups))
    fit_local, cal_local = next(GroupShuffleSplit(n_splits=1, test_size=.2, random_state=SEED+1).split(x.iloc[development], y.iloc[development], groups[development]))
    return development[fit_local], development[cal_local], test

def conformal_radius(residuals, alpha=.1):
    residuals = np.asarray(residuals, dtype=float)
    if residuals.ndim != 1 or residuals.size == 0 or not np.isfinite(residuals).all() or not 0 < alpha < 1:
        raise ValueError('Calibration residuals and alpha must be valid')
    rank = int(np.ceil((len(residuals)+1)*(1-alpha)))
    # For tiny calibration samples the finite-sample conformal interval is infinite.
    if rank > len(residuals):
        return float('inf')
    return float(np.partition(residuals, rank-1)[rank-1])

def temporal_split(x, groups):
    last_year = int(x.sale_year.max())
    test = np.flatnonzero(x.sale_year.to_numpy() == last_year)
    fit = np.flatnonzero((x.sale_year.to_numpy() < last_year) & ~np.isin(groups, groups[test]))
    return fit, test

def run(name):
    OUT.mkdir(parents=True, exist_ok=True)
    x, y, groups = load_data(name)
    fit, cal, test = split_groups(x, y, groups)
    candidates = {
        'Median baseline': DummyRegressor(strategy='median'),
        'Ridge': Ridge(alpha=10.0),
        'Random Forest': RandomForestRegressor(n_estimators=80, min_samples_leaf=3, max_features=.8, n_jobs=2, random_state=SEED),
        'XGBoost': XGBRegressor(n_estimators=250, max_depth=4, learning_rate=.05, subsample=.85, colsample_bytree=.85, n_jobs=2, random_state=SEED),
        'XGBoost (depth 3)': XGBRegressor(n_estimators=250, max_depth=3, learning_rate=.05, subsample=.85, colsample_bytree=.85, n_jobs=2, random_state=SEED),
    }
    cv = GroupKFold(n_splits=5)
    rows = []
    for label, estimator in candidates.items():
        print(f'{name}: {label}', flush=True)
        cvresult = cross_validate(make_model(estimator), x.iloc[fit], y.iloc[fit], groups=groups[fit], cv=cv,
                                  scoring={'rmse':'neg_root_mean_squared_error','mae':'neg_mean_absolute_error','r2':'r2'}, n_jobs=1)
        rows.append({'model':label, 'cv_rmse':float(-cvresult['test_rmse'].mean()), 'cv_rmse_std':float(cvresult['test_rmse'].std()), 'cv_mae':float(-cvresult['test_mae'].mean()), 'cv_r2':float(cvresult['test_r2'].mean())})
    results = pd.DataFrame(rows).sort_values('cv_rmse')
    winner = results.iloc[0]['model']
    model = make_model(candidates[winner]).fit(x.iloc[fit], y.iloc[fit])
    residuals = np.abs(y.iloc[cal].to_numpy() - model.predict(x.iloc[cal]))
    radius = conformal_radius(residuals)
    pred = model.predict(x.iloc[test])
    metrics = scores(y.iloc[test], pred)
    metrics.update({'model':winner, 'rows':len(x), 'fit_rows':len(fit), 'calibration_rows':len(cal), 'test_rows':len(test), 'interval_radius':radius, 'coverage':float(np.mean(np.abs(y.iloc[test].to_numpy()-pred)<=radius)), 'median_price':float(y.median()), 'year_min':int(x.sale_year.min()), 'year_max':int(x.sale_year.max()), 'locations':sorted(x.iloc[fit].location.dropna().unique().tolist()), 'ranges': {col: [float(x.iloc[fit][col].quantile(.01)), float(x.iloc[fit][col].quantile(.99))] for col in FEATURES[:-1]}})
    errors = x.iloc[test].copy()
    errors['actual'] = y.iloc[test].to_numpy(); errors['predicted'] = pred
    errors['error'] = errors['predicted'] - errors['actual']
    errors['covered'] = errors['error'].abs() <= radius
    errors.to_csv(OUT / f'{name}_test_predictions.csv', index=False)
    # Permutation uses a sample of the untouched test set only after selection.
    sample = np.random.RandomState(SEED).choice(len(test), min(500,len(test)), replace=False)
    importance = permutation_importance(model, x.iloc[test].iloc[sample], y.iloc[test].iloc[sample], scoring='neg_mean_absolute_error', n_repeats=5, random_state=SEED, n_jobs=1)
    pd.DataFrame({'feature':FEATURES,'importance':importance.importances_mean,'std':importance.importances_std}).sort_values('importance',ascending=False).to_csv(OUT / f'{name}_importance.csv',index=False)
    results.to_csv(OUT / f'{name}_cv.csv', index=False)
    profile = {'rows':len(x), 'missing_features':x.isna().sum().to_dict(),
               'missing_targets':int(y.isna().sum()), 'nonpositive_prices':int((y <= 0).sum()),
               'built_after_sale':int((x.year_built > x.sale_year).sum()),
               'repeated_group_rows':int(len(groups)-len(np.unique(groups))),
               'zero_bedrooms':int((x.bedrooms == 0).sum()),
               'price_quantiles':{str(k):float(v) for k,v in y.quantile([0,.25,.5,.75,1]).items()}}
    (OUT / f'{name}_data_profile.json').write_text(json.dumps(profile, indent=2))
    pd.DataFrame({'year':x.sale_year, 'price':y}).groupby('year').price.agg(['size','median','mean']).reset_index().to_csv(OUT / f'{name}_yearly.csv', index=False)
    # This fixed-configuration diagnostic reuses previously examined data.
    last_year = int(x.sale_year.max())
    temporal_fit, temporal_test = temporal_split(x, groups)
    temporal_model = make_model(XGBRegressor(n_estimators=250, max_depth=4, learning_rate=.05, subsample=.85, colsample_bytree=.85, n_jobs=2, random_state=SEED))
    temporal_model.fit(x.iloc[temporal_fit], y.iloc[temporal_fit])
    temporal_scores = scores(y.iloc[temporal_test], temporal_model.predict(x.iloc[temporal_test]))
    temporal_scores.update({'test_year':last_year, 'train_rows':len(temporal_fit), 'test_rows':len(temporal_test), 'excluded_repeat_rows':int((x.sale_year < last_year).sum() - len(temporal_fit))})
    (OUT / f'{name}_temporal.json').write_text(json.dumps(temporal_scores, indent=2))
    (OUT / f'{name}_metrics.json').write_text(json.dumps(metrics, indent=2))
    joblib.dump(model, OUT / f'{name}_model.joblib', compress=3)
    print(name, json.dumps({k:v for k,v in metrics.items() if k!='locations'}), flush=True)

if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    for dataset in ['ames','king_county']:
        run(dataset)
    from cqr import run_cqr
    for dataset in ['ames','king_county']:
        run_cqr(dataset)
