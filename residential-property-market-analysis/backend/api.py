from functools import lru_cache
import json
from pathlib import Path
from typing import Literal

import joblib
import numpy as np
import pandas as pd
import xgboost as xgb
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field, model_validator

ROOT = Path(__file__).resolve().parent
ART = ROOT / 'artifacts' if (ROOT / 'artifacts').is_dir() else ROOT
app = FastAPI(title='Residential Market Lab API', version='1.0.0')
app.add_middleware(CORSMiddleware, allow_origins=['*'], allow_methods=['GET', 'POST'], allow_headers=['Content-Type'])

def load_market(art, key):
    packed = art / f'{key}_market.json'
    if packed.exists():
        result = json.loads(packed.read_text())
        cqr = art / f'{key}_cqr.json'
        result['cqr'] = json.loads(cqr.read_text()) if cqr.exists() else None
        return result
    metrics = json.loads((art / f'{key}_metrics.json').read_text())
    temporal = json.loads((art / f'{key}_temporal.json').read_text())
    profile = json.loads((art / f'{key}_data_profile.json').read_text())
    cv = pd.read_csv(art / f'{key}_cv.csv').round(4).to_dict('records')
    yearly = pd.read_csv(art / f'{key}_yearly.csv').round(2).to_dict('records')
    importance = pd.read_csv(art / f'{key}_importance.csv').round(2).to_dict('records')
    errors = pd.read_csv(art / f'{key}_test_predictions.csv')
    errors['segment'] = pd.qcut(errors.actual, 4, labels=['Thấp', 'Trung bình thấp', 'Trung bình cao', 'Cao'])
    errors['absolute_error'] = errors.error.abs()
    grouped = errors.groupby('segment', observed=True).agg(count=('actual','size'), median=('actual','median'), mae=('absolute_error','mean'), bias=('error','mean'), coverage=('covered','mean')).reset_index()
    segments = grouped.to_dict('records')
    metrics['interval_mean_width'] = float((errors.predicted + metrics['interval_radius'] - (errors.predicted - metrics['interval_radius']).clip(lower=0)).mean())
    points = errors.sample(min(400, len(errors)), random_state=42)[['actual','predicted']].round(2).to_dict('records')
    cqr_file = art / f'{key}_cqr.json'
    return {'id': key, 'name': 'Ames, Iowa' if key == 'ames' else 'King County, Washington', 'metrics':metrics, 'temporal':temporal, 'profile':profile, 'cv':cv, 'yearly':yearly, 'importance':importance, 'segments':segments, 'points':points, 'cqr': json.loads(cqr_file.read_text()) if cqr_file.exists() else None}

@lru_cache(maxsize=2)
def read_market(key: str):
    return load_market(ART, key)

@lru_cache(maxsize=2)
def read_model(key: str):
    return joblib.load(ART / f'{key}_model.joblib')

@lru_cache(maxsize=2)
def read_cqr_models(key: str):
    paths = [ART / f'{key}_cqr_{bound}.joblib' for bound in ('lower', 'upper')]
    present = [path.exists() for path in paths]
    if any(present) and not all(present):
        raise HTTPException(503, 'Bộ mô hình CQR chưa đầy đủ.')
    return [joblib.load(path) for path in paths] if all(present) else None

def explain_prediction(model, frame):
    pipeline = model.regressor_
    if not hasattr(pipeline.named_steps['model'], 'get_booster'):
        return None
    engineered = pipeline.named_steps['features'].transform(frame)
    processed = pipeline.named_steps['preprocess'].transform(engineered)
    booster = pipeline.named_steps['model'].get_booster()
    values = booster.predict(xgb.DMatrix(processed), pred_contribs=True)[0]
    names = pipeline.named_steps['preprocess'].get_feature_names_out()
    if len(names) != len(values)-1 or not np.isfinite(values).all():
        raise HTTPException(500, 'Không tính được giải thích hợp lệ.')
    grouped = {}
    for name, value in zip(names, values[:-1]):
        feature = 'location' if name.startswith('cat__') else name.removeprefix('num__')
        grouped[feature] = grouped.get(feature, 0.) + float(value)
    features = [{'feature': name, 'contribution': value} for name, value in grouped.items()]
    return {'base_log_price': float(values[-1]), 'predicted_log_price': float(values.sum()), 'features': features}

Market = Literal['ames', 'king_county']

class PredictionInput(BaseModel):
    model_config = ConfigDict(extra='forbid')
    market: Market
    living_area: float = Field(ge=300, le=15000, allow_inf_nan=False)
    lot_area: float = Field(ge=300, le=2000000, allow_inf_nan=False)
    bedrooms: int = Field(ge=0, le=15)
    bathrooms: float = Field(ge=0, le=10, allow_inf_nan=False)
    year_built: int = Field(ge=1800, le=2015)
    sale_year: int = Field(ge=2006, le=2015)
    location: str = Field(min_length=1, max_length=100)

    @model_validator(mode='after')
    def validate_period(self):
        if self.year_built > self.sale_year:
            raise ValueError('Năm xây dựng phải trước hoặc bằng năm giao dịch.')
        return self

@app.get('/api/health')
def health():
    return {'status':'ok'}

@app.get('/api/markets/{market}')
def market_info(market: Market):
    return read_market(market)

@app.post('/api/predict')
def predict(item: PredictionInput):
    market = read_market(item.market)
    m = market['metrics']
    if item.location not in m['locations']:
        raise HTTPException(422, 'Khu vực không thuộc tập huấn luyện của thị trường đã chọn.')
    if not m['year_min'] <= item.sale_year <= m['year_max']:
        raise HTTPException(422, 'Năm giao dịch nằm ngoài giai đoạn của dữ liệu.')
    if item.market == 'ames' and item.bathrooms % 1 != 0:
        raise HTTPException(422, 'Ames chỉ sử dụng số phòng tắm đầy đủ.')
    if item.market == 'king_county' and item.bathrooms * 4 % 1 != 0:
        raise HTTPException(422, 'Số phòng tắm King County phải theo bước 0,25.')
    row = item.model_dump(exclude={'market'})
    frame = pd.DataFrame([row])
    model = read_model(item.market)
    prediction = float(model.predict(frame)[0])
    if not np.isfinite(prediction):
        raise HTTPException(500, 'Không tính được dự đoán hợp lệ.')
    prediction = max(0, prediction)
    radius = m['interval_radius']
    if not np.isfinite(radius) or radius < 0:
        raise HTTPException(503, 'Mô hình chưa có khoảng hiệu chỉnh hợp lệ.')
    cqr = None
    quantile_models = read_cqr_models(item.market)
    if (market.get('cqr') is None) != (quantile_models is None):
        raise HTTPException(503, 'Bộ mô hình và số liệu CQR chưa đồng bộ.')
    if market.get('cqr') is not None:
        bounds = [float(model.predict(frame)[0]) for model in quantile_models]
        if not np.isfinite(bounds).all():
            raise HTTPException(500, 'Không tính được khoảng dự đoán hợp lệ.')
        correction = market['cqr']['correction']
        if not np.isfinite(correction) or correction < 0:
            raise HTTPException(503, 'Mô hình CQR chưa có hiệu chỉnh hợp lệ.')
        cqr = {'lower': max(0, min(bounds) - correction), 'upper': max(0, max(bounds) + correction)}
    warnings = [col for col in ['living_area','lot_area','bedrooms','bathrooms','year_built'] if not m['ranges'][col][0] <= row[col] <= m['ranges'][col][1]]
    return {'prediction':prediction, 'lower':max(0,prediction-radius), 'upper':prediction+radius, 'warnings':warnings, 'explanation': explain_prediction(model, frame), 'cqr': cqr}

