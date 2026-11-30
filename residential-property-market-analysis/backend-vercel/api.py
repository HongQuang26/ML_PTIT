from functools import lru_cache
import json
from pathlib import Path
from typing import Literal

import joblib
import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, model_validator

ROOT = Path(__file__).resolve().parent
ART = ROOT / 'artifacts' if (ROOT / 'artifacts').is_dir() else ROOT
app = FastAPI(title='Residential Market Lab API', version='1.0.0')
app.add_middleware(CORSMiddleware, allow_origins=['*'], allow_methods=['GET', 'POST'], allow_headers=['Content-Type'])

@lru_cache(maxsize=2)
def read_market(key: str):
    return json.loads((ART / f'{key}_market.json').read_text())

@lru_cache(maxsize=2)
def read_model(key: str):
    return joblib.load(ART / f'{key}_model.joblib')

Market = Literal['ames', 'king_county']

class PredictionInput(BaseModel):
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
    row = item.model_dump(exclude={'market'})
    frame = pd.DataFrame([row])
    prediction = float(read_model(item.market).predict(frame)[0])
    if not np.isfinite(prediction):
        raise HTTPException(500, 'Không tính được dự đoán hợp lệ.')
    prediction = max(0, prediction)
    radius = m['interval_radius']
    warnings = [col for col in ['living_area','lot_area','bedrooms','bathrooms','year_built'] if not m['ranges'][col][0] <= row[col] <= m['ranges'][col][1]]
    return {'prediction':prediction, 'lower':max(0,prediction-radius), 'upper':prediction+radius, 'warnings':warnings}

