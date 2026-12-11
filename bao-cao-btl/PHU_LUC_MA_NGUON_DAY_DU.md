# PHỤ LỤC MÃ NGUỒN — cập nhật 11/12/2026

Bản chụp mã nguồn và cấu hình hiện tại. Không gồm dữ liệu, model nhị phân, môi trường cài đặt, Git metadata hoặc bí mật. Các tệp dữ liệu và mô hình của dự án được lưu riêng trong repository.

## .gitignore

SHA-256: `d31258ddf35bd54feaa8af631014673c6d0362bb94e3dcbc280b075347383edb`

````text
data_lake/
__pycache__/
*.py[cod]
.venv/
pipeline/airflow/.env

node_modules/
dist/
.env
.env.*
.openai/
.vercel/
.DS_Store

````

## README.md

SHA-256: `c5644b6d396568b9dac1842ced7436d1534996b6efc4d85b5d88a9d11b744471`

````text
# Residential Market Lab · frontend / backend riêng

Dự án phân tích hai bộ dữ liệu Ames và King County, được triển khai theo kiến trúc frontend React/Vite độc lập với API FastAPI. Backend nạp pipeline đã huấn luyện và trả dự đoán cùng khoảng dự đoán conformal; frontend trình bày thị trường, mô hình và sai số. Đây là dữ liệu lịch sử, không đại diện định giá hiện tại.

## Chạy cục bộ

Yêu cầu Python 3.11, Node.js. Trên macOS, XGBoost có thể cần `brew install libomp`.

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn api:app --host 127.0.0.1 --port 8000
```

Ở terminal khác:

```bash
cd frontend
npm ci
npm run dev
```

Mở địa chỉ Vite hiển thị; khi chạy trên localhost, frontend mặc định gọi backend tại `http://127.0.0.1:8000`. Có thể dùng `VITE_API_URL` để ghi đè URL cho môi trường phát triển hoặc preview; biến này được ưu tiên trước cấu hình trong `config.js`. API có tài liệu tương tác tại `http://127.0.0.1:8000/docs`. Để trỏ đến backend khác, sửa `frontend/public/config.js` thành `window.MARKET_API_URL = 'https://<backend-host>';` và build lại. Không đặt bí mật trong frontend. API chỉ cung cấp dữ liệu học thuật và dự đoán công khai, không có thông tin cá nhân hoặc xác thực; CORS cho phép mọi origin, không cho credentials.

## Triển khai hiện tại

Frontend được triển khai bằng Sites; API FastAPI chạy độc lập tại `https://residential-market-api.vercel.app`. Mã nguồn được triển khai trên Vercel nằm trong `backend-vercel/`; `xgboost-cpu` có cùng phiên bản mô hình và tránh cài các thư viện GPU không cần thiết. Thư mục `backend/` vẫn có Dockerfile để chạy cục bộ hoặc triển khai qua Render/Hugging Face Docker. Hugging Face ZeroGPU đã không chạy vì nền tảng yêu cầu hàm GPU, trong khi ứng dụng chỉ dùng CPU.

## Hugging Face Spaces

Tạo Space **Docker**, chọn CPU Basic và thiết lập công khai nếu cần giảng viên truy cập. Tải nội dung của thư mục `backend/` lên repository của Space, gồm `api.py`, `features.py`, `requirements.txt`, `Dockerfile`, `README.md` và thư mục `artifacts/`. Chờ build, kiểm tra `https://<space-host>/api/health`, `/docs` và thử cả hai thị trường. Dùng URL của Space (không có dấu `/` cuối) cho `MARKET_API_URL` trước khi build/deploy frontend. Hướng dẫn: [Docker Spaces](https://huggingface.co/docs/hub/en/spaces-sdks-docker).

## Kiểm thử và tái lập

Trong `backend/`, cài thêm `httpx==0.27.2` rồi chạy `python -m unittest -v`. Ở thư mục gốc: `python train.py`, `python -m unittest -v`, sau đó `python bao_cao.py` để tái tạo báo cáo. Môi trường huấn luyện cần `numpy==1.26.4`, `pandas==2.2.3`, `scikit-learn==1.5.2`, `xgboost==2.1.3`, `joblib==1.4.2`. Sau khi huấn luyện, chạy `python prepare_deploy.py` từ thư mục gốc. Lệnh kiểm tra lại dự đoán, số liệu và hiệu chỉnh trên cả hai thị trường trước khi đồng bộ mã API, mô hình và JSON sang `backend/` và `backend-vercel/`. Chạy kiểm thử rồi triển khai lại backend; frontend sẽ dùng dữ liệu mới. Chỉ nạp file joblib đáng tin cậy.

Xem [báo cáo phân tích](BAO_CAO_KET_QUA.md) để biết cách chia nhóm, đánh giá theo thời gian, nguồn dữ liệu và giới hạn của khoảng dự đoán. Tập kiểm thử đã dùng để chẩn đoán; nếu tiếp tục tinh chỉnh theo kết quả này cần một bộ kiểm thử mới hoặc đánh giá lồng nhau.

## Data pipeline

Xem [pipeline/README.md](pipeline/README.md) để kiểm tra và xử lý hai bộ dữ liệu cục bộ Ames và King County, lưu vào data lake và huấn luyện lại mô hình. Pipeline không tự tìm dữ liệu mới hoặc thay mô hình đang phục vụ trên website.

### Điều phối tự động

Xem [hướng dẫn Apache Airflow và DuckDB](pipeline/airflow/README.md) để chạy DAG kiểm tra dữ liệu, kiểm tra chất lượng và huấn luyện vào 00:00 thứ Hai giờ Việt Nam.

## Thử nghiệm bổ sung: CQR và giải thích từng dự đoán

Chạy `python cqr.py` để huấn luyện hai mô hình phân vị 5%/95% và hiệu chỉnh split conformal trên tập hiệu chỉnh tách biệt. Lệnh `python train.py` cũng huấn luyện CQR sau mô hình cơ sở. Chạy `python prepare_deploy.py` để kiểm tra và đóng gói đồng bộ các tệp CQR cùng mô hình điểm cho hai backend. Giá dự đoán điểm vẫn từ mô hình cơ sở, không phải trung điểm của khoảng CQR.

Trên tập kiểm thử cũ đã được dùng để chẩn đoán, độ bao phủ CQR tổng thể là 90,96% ở Ames và 89,43% ở King County; trong nhóm 25% giá thực cao nhất lần lượt là 80,95% và 82,44%. Split conformal cơ sở đạt tương ứng 78,2% và 65,4% ở nhóm giá cao. Phân nhóm theo giá thực chỉ thực hiện sau khi biết giá. Đây là so sánh thăm dò, không phải kiểm thử độc lập; bao phủ biên cần giả định tính trao đổi và không bảo đảm bao phủ cho từng nhóm hoặc căn nhà. Khoảng CQR rộng trung bình khoảng 100.178 USD và 483.483 USD, tương ứng. Cần đánh giá lại trên dữ liệu độc lập, đặc biệt dữ liệu gần đây, trước khi đưa ra kết luận về hiệu quả.

API bổ sung TreeSHAP bằng cơ chế `pred_contribs` của XGBoost. Đóng góp cộng trên thang `log1p(giá)` và có giá trị tham chiếu; không phải mức thay đổi giá bằng USD hay bằng chứng nhân quả. Biến tuổi nhà tương quan với năm xây và năm bán, vì vậy cần thận trọng khi diễn giải từng đóng góp. Xem [phân tích nhà giá cao](artifacts/high_price_analysis.md), tái tạo bằng `python analyze_high_price.py`.

## Kiểm thử sau thay đổi

Cài môi trường đầy đủ bằng `pip install -r requirements-dev.txt`. Chạy từ thư mục gốc: `python -m unittest -v test_project test_high_price_analysis test_release`. Chạy API tại `backend/`: `python -m unittest -v test_api`. Để dùng cùng bộ kiểm thử cho gói Vercel, từ `backend-vercel/` chạy `PYTHONPATH=.:../backend python -m unittest -v test_api`. Pipeline: từ `pipeline/` chạy `python -m unittest -v test_us`. Frontend: `npm test` và `npm run build`.

`prepare_deploy.py` sinh `artifacts/manifest.json` cho mỗi gói, lưu SHA-256 của mã API và tệp phục vụ. Không chỉnh tay các JSON đã đóng gói; dữ liệu huấn luyện và số liệu gốc ở `artifacts/` cấp dự án là nguồn đầu vào. JSON tổng hợp giúp backend tránh đọc lại CSV để tạo thống kê khi khởi động.

````

## SHA256SUMS

SHA-256: `d90529df1195870b9457502babf6c8808d2214578b5e492d496a295c08ecd00a`

````text
500eea48e9175223a10ac7ccbc4d57b79693d4a1132628b6269c7c781e974141  data/ames.csv
d0875baa0251b21d4bdc9d2ae940a4fe0bb6009824f23dd0e2a5b2bf04557b7e  data/king_county.csv

````

## analyze_high_price.py

SHA-256: `38f7a56d868a71279112b2b945208fecb7704b02b108bf0c25906fe673c2cae8`

````python
"""Summarize saved held-out predictions; this script never fits or selects a model."""
import bisect
import csv
import math
from pathlib import Path
from statistics import mean, median

ROOT = Path(__file__).resolve().parent


def quantile(values, q):
    ordered = sorted(values)
    position = (len(ordered) - 1) * q
    low = math.floor(position)
    high = math.ceil(position)
    return ordered[low] + (ordered[high] - ordered[low]) * (position - low)


def summarize(rows, field):
    cuts = [quantile([r[field] for r in rows], q) for q in (.25, .5, .75)]
    groups = [[] for _ in range(4)]
    for row in rows:
        groups[bisect.bisect_left(cuts, row[field])].append(row)
    result = []
    for group in groups:
        if not group:
            result.append(None)
            continue
        errors = [r['predicted'] - r['actual'] for r in group]
        coverage = sum(r['covered'] for r in group) / len(group)
        # Wilson interval describes uncertainty in a proportion under independent sampling.
        z, n = 1.96, len(group)
        denominator = 1 + z*z/n
        center = (coverage + z*z/(2*n)) / denominator
        margin = z * math.sqrt(coverage*(1-coverage)/n + z*z/(4*n*n)) / denominator
        result.append({'n': n, 'median': median(r['actual'] for r in group),
                       'mae': mean(abs(e) for e in errors), 'bias': mean(errors),
                       'under': sum(e < 0 for e in errors)/n, 'coverage': coverage,
                       'ci_low': max(0, center-margin), 'ci_high': min(1, center+margin)})
    return cuts, result


def load(name):
    with (ROOT / 'artifacts' / f'{name}_test_predictions.csv').open(newline='', encoding='utf-8') as file:
        rows = []
        for row in csv.DictReader(file):
            covered = row['covered'].strip().lower()
            if covered not in ('true', 'false'):
                raise ValueError('Invalid coverage value')
            rows.append({'actual': float(row['actual']), 'predicted': float(row['predicted']),
                         'covered': covered == 'true'})
    if not rows or any(not math.isfinite(r[k]) for r in rows for k in ('actual', 'predicted')):
        raise ValueError('Empty or non-finite predictions')
    return rows


def table(rows, field):
    cuts, groups = summarize(rows, field)
    lines = [f"Ngưỡng tứ phân vị (USD): {', '.join(f'{v:,.0f}' for v in cuts)}.", '',
             '| Nhóm | Số căn | Giá thực trung vị ($) | MAE ($) | Sai lệch ($) | Dự đoán thấp | Bao phủ | KTC Wilson 95% |',
             '|---|---:|---:|---:|---:|---:|---:|---:|']
    for i, group in enumerate(groups, 1):
        if group is None:
            lines.append(f'| Q{i} | 0 | — | — | — | — | — | — |')
            continue
        lines.append(f"| Q{i} | {group['n']:,} | {group['median']:,.0f} | {group['mae']:,.0f} | {group['bias']:,.0f} | {group['under']:.1%} | {group['coverage']:.1%} | {group['ci_low']:.1%}–{group['ci_high']:.1%} |")
    return '\n'.join(lines)


def main():
    report = ['# Phân tích sai số dự đoán theo phân khúc', '',
              'Phân tích mô tả từ các dự đoán kiểm thử đã lưu của mô hình hiện tại, không huấn luyện hay chọn lại mô hình. Sai lệch = dự đoán − giá thực; âm nghĩa là trung bình dự đoán thấp. Bao phủ là tỉ lệ giá thực nằm trong khoảng split conformal hiện tại.', '',
              'Các nhóm dùng ngưỡng tứ phân vị nội bộ của chính tập kiểm thử; giá trị bằng ngưỡng được xếp vào nhóm thấp hơn nên số căn có thể không bằng nhau. Nhóm theo giá thực chỉ biết sau giao dịch. Nhóm theo giá dự đoán có thể nhận biết khi dự đoán, nhưng ngưỡng dưới đây chỉ mang tính mô tả tập kiểm thử và không phải ngưỡng triển khai.', '',
              'Khoảng Wilson cho độ bao phủ là phép xấp xỉ mô tả, giả định các quan sát độc lập; giao dịch liên quan hoặc thay đổi theo thời gian có thể vi phạm giả định. Đây không phải bảo đảm độ bao phủ cho từng phân khúc. Không dùng kết quả này vừa để điều chỉnh mô hình vừa báo cáo là kiểm thử độc lập.', '']
    for name, label in [('ames', 'Ames'), ('king_county', 'King County')]:
        rows = load(name)
        report += [f'## {label}', '', '### Phân nhóm theo giá thực', '', table(rows, 'actual'), '',
                   '### Phân nhóm theo giá dự đoán', '', table(rows, 'predicted'), '']
    report += ['## Hướng kiểm chứng tiếp theo', '',
               '- Thử khoảng dự đoán thích ứng và so sánh độ bao phủ, độ rộng và sai lệch theo nhóm trên bộ kiểm thử mới.',
               '- Đánh giá đặc trưng chất lượng, vị trí và các mô hình khác bằng dữ liệu huấn luyện; chỉ chọn đặc trưng có thể thu thập khi dự đoán.',
               '- Dữ liệu giao dịch là lịch sử; không suy diễn kết quả thành định giá hiện tại hay quan hệ nhân quả.', '']
    output = ROOT / 'artifacts' / 'high_price_analysis.md'
    output.write_text('\n'.join(report), encoding='utf-8')
    print(output)


if __name__ == '__main__':
    main()

````

## backend/.dockerignore

SHA-256: `1aaaaaf78e611a8dfc194d4bd30c2092e18849c6e33bf175a6bef3979668bfb5`

````text
__pycache__/
*.pyc
.venv/
.git/

````

## backend/Dockerfile

SHA-256: `3a68719ee105ecc8294cc5c7fdb75c7325dbfb578165f9da2a42ed019b5512a9`

````text
FROM python:3.11-slim
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 && rm -rf /var/lib/apt/lists/* && useradd -m -u 1000 user
USER user
ENV HOME=/home/user PATH=/home/user/.local/bin:$PATH
WORKDIR /home/user/app
COPY --chown=user requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY --chown=user . .
EXPOSE 7860
CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "7860"]

````

## backend/README.md

SHA-256: `f92572e361a4c2a7f5597003d565d6d722c84e2bf526d35f2f9d21f28b7b5374`

````text
---
title: Residential Market Lab API
emoji: 🏠
colorFrom: green
colorTo: blue
sdk: docker
app_port: 7860
---
# Residential Market Lab API
FastAPI phục vụ phân tích dữ liệu và dự đoán giá nhà lịch sử. Dùng Dockerfile để chạy trên Hugging Face Docker Spaces hoặc Render. Xem `/docs` để kiểm thử API. Space Docker yêu cầu nền tảng và tài khoản cho phép sử dụng CPU/Docker; bản Vercel đang được sử dụng cho triển khai công khai.

````

## backend/api.py

SHA-256: `d359b3c68d1be3583928d1fade4037ae8e574c204801dd6d28c4cec8b6c036be`

````python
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


````

## backend/app.py

SHA-256: `4ede5c82b71bdaba0f7e7eb7a9d41829042b670eb9a0e57a2ac9996d1dd33760`

````python
import uvicorn

if __name__ == '__main__':
    uvicorn.run('api:app', host='0.0.0.0', port=7860)

````

## backend/features.py

SHA-256: `9c5173e97897c7db2beadc0fd62d0c915d1b92c099b3e984fa6e599639396492`

````python
def engineer(frame):
    frame = frame.copy()
    frame['house_age'] = (frame['sale_year'] - frame['year_built']).clip(lower=0)
    return frame

````

## backend/packages.txt

SHA-256: `be37c19d7b9818aa5f65e2603202fd89b535a787e5c2b2e51bf3a44b37a993c8`

````text
libgomp1

````

## backend/requirements.txt

SHA-256: `27aa6f779e18ebd59ce77a04289c1d9407b5f55df9cdd5ada0ab3c837bc11c86`

````text
numpy==1.26.4
pandas==2.2.3
scikit-learn==1.5.2
xgboost==2.1.3
joblib==1.4.2
fastapi==0.115.5
uvicorn==0.32.1

````

## backend/test_api.py

SHA-256: `980273674cc584da4eee489f423d3a86b7bbcc594d05c023d687842e39ebdc2c`

````python
import unittest
import math
from copy import deepcopy
import api
from unittest.mock import patch
from fastapi.testclient import TestClient
from api import app

class ApiTest(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
    def test_markets_and_predictions(self):
        self.assertEqual(self.client.get('/api/health').json()['status'], 'ok')
        for market in ('ames', 'king_county'):
            r = self.client.get(f'/api/markets/{market}')
            self.assertEqual(r.status_code, 200)
            m = r.json()['metrics']
            request = {'market':market,'living_area':1800,'lot_area':8000,'bedrooms':3,'bathrooms':2,'year_built':1970,'sale_year':m['year_max'],'location':m['locations'][0]}
            result = self.client.post('/api/predict', json=request)
            self.assertEqual(result.status_code, 200, result.text)
            body = result.json()
            self.assertLessEqual(body['lower'], body['prediction'])
            self.assertGreaterEqual(body['upper'], body['prediction'])
            self.assertIsNotNone(market_data := r.json()['cqr'])
            self.assertTrue(market_data['test_is_exploratory'])
            self.assertGreaterEqual(body['cqr']['lower'], 0)
            self.assertGreaterEqual(body['cqr']['upper'], body['cqr']['lower'])
            explanation = body['explanation']
            self.assertEqual(len(explanation['features']), 8)
            self.assertAlmostEqual(explanation['base_log_price'] + sum(f['contribution'] for f in explanation['features']), explanation['predicted_log_price'], places=4)
            self.assertAlmostEqual(math.log1p(body['prediction']), explanation['predicted_log_price'], places=4)
            request['location'] = 'not-a-location'
            self.assertEqual(self.client.post('/api/predict', json=request).status_code, 422)
            request['location'] = m['locations'][0]; request['year_built'] = 2015; request['sale_year'] = 2006
            self.assertEqual(self.client.post('/api/predict', json=request).status_code, 422)
    def test_nonfinite_predictions_return_error(self):
        m = self.client.get('/api/markets/ames').json()['metrics']
        request = {'market':'ames','living_area':1800,'lot_area':8000,'bedrooms':3,'bathrooms':2,'year_built':1970,'sale_year':m['year_max'],'location':m['locations'][0]}
        for invalid in (float('nan'), float('inf'), float('-inf')):
            with self.subTest(invalid=invalid), patch('api.read_model') as model:
                model.return_value.predict.return_value = [invalid]
                self.assertEqual(self.client.post('/api/predict', json=request).status_code, 500)

    def test_removed_international_market(self):
        self.assertEqual(self.client.get('/api/vietnam').status_code, 404)
        self.assertEqual(self.client.post('/api/vietnam/predict', json={}).status_code, 404)
        self.assertEqual(self.client.get('/api/markets/vietnam').status_code, 422)

    def test_invalid_configuration_and_partial_bundles_fail_explicitly(self):
        market = api.read_market('ames')
        request = {'market':'ames','living_area':1800,'lot_area':8000,'bedrooms':3,'bathrooms':2,'year_built':1970,'sale_year':2010,'location':market['metrics']['locations'][0]}
        invalid = deepcopy(market)
        invalid['metrics']['interval_radius'] = float('nan')
        with patch('api.read_market', return_value=invalid):
            self.assertEqual(self.client.post('/api/predict', json=request).status_code, 503)
        invalid = deepcopy(market)
        invalid['cqr']['correction'] = -1.
        with patch('api.read_market', return_value=invalid):
            self.assertEqual(self.client.post('/api/predict', json=request).status_code, 503)
        with patch('api.read_cqr_models', return_value=None):
            self.assertEqual(self.client.post('/api/predict', json=request).status_code, 503)
        self.assertEqual(self.client.post('/api/predict', json={**request,'unrecognized':1}).status_code, 422)
        request.update(market='king_county',sale_year=2015,location='98001',bathrooms=2.1)
        self.assertEqual(self.client.post('/api/predict', json=request).status_code, 422)

    def test_input_bounds(self):
        r = self.client.post('/api/predict', json={'market':'ames','living_area':-1,'lot_area':8000,'bedrooms':3,'bathrooms':2,'year_built':1970,'sale_year':2010,'location':'anything'})
        self.assertEqual(r.status_code, 422)

if __name__ == '__main__':
    unittest.main()

````

## backend-vercel/api.py

SHA-256: `d359b3c68d1be3583928d1fade4037ae8e574c204801dd6d28c4cec8b6c036be`

````python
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


````

## backend-vercel/features.py

SHA-256: `9c5173e97897c7db2beadc0fd62d0c915d1b92c099b3e984fa6e599639396492`

````python
def engineer(frame):
    frame = frame.copy()
    frame['house_age'] = (frame['sale_year'] - frame['year_built']).clip(lower=0)
    return frame

````

## backend-vercel/main.py

SHA-256: `9a8b74761a6f0c50f5115c523b295beef66341fc0abb128db44fa7c9a8b9e99e`

````python
from api import app

````

## backend-vercel/requirements.txt

SHA-256: `deeb1f489fdd817c35aea54c451f929e479be00f8b6e3153fcfe3d599f7985c0`

````text
numpy==1.26.4
pandas==2.2.3
scikit-learn==1.5.2
xgboost-cpu==2.1.3
joblib==1.4.2
fastapi==0.115.5

````

## bao_cao.py

SHA-256: `7bfbe84cfbaca03c1ea4f0a6a030e3cd5e419ff43cc2b835408de20f3d4857a9`

````python
"""Tạo báo cáo từ kết quả đã lưu; không huấn luyện hoặc lựa chọn lại mô hình."""
import json
from pathlib import Path
import pandas as pd

root = Path(__file__).resolve().parent
art = root / 'artifacts'

def money(value):
    return f'{value:,.0f} USD'

def table(frame):
    names = list(frame.columns)
    return '| ' + ' | '.join(names) + ' |\n|' + '|'.join(['---'] * len(names)) + '|\n' + '\n'.join('| ' + ' | '.join(str(v) for v in row) + ' |' for row in frame.itertuples(index=False, name=None))

parts = ['''# Báo cáo thực nghiệm: Residential Property Market Analysis

## Mục tiêu và phương pháp

Dự đoán giá giao dịch của từng căn nhà theo đặc điểm và vị trí, phân tích thị trường, sai số và độ bất định. Ames, Iowa (2006–2010) và King County, Washington (2014–2015) được huấn luyện riêng. Đơn vị là USD lịch sử; không điều chỉnh lạm phát và không sử dụng để định giá nhà hiện tại. Nguồn, điều kiện sử dụng và lệnh chạy có trong [README](README.md).

Phân chia theo nhóm căn nhà (King County dùng ID, Ames không có ID nên dùng mỗi dòng một nhóm). Tập kiểm thử và hiệu chỉnh được giữ ngoài việc chọn mô hình. Bên trong tập huấn luyện, sử dụng GroupKFold 5 fold để so sánh dự đoán trung vị, Ridge, Random Forest và hai cấu hình XGBoost; lựa chọn theo RMSE trung bình. Tiền xử lý được fit trong từng fold. Giá được biến đổi log1p khi fit và trở về USD bằng expm1. Các đặc trưng gồm diện tích sử dụng và đất, phòng ngủ, phòng tắm, năm xây, năm bán, khu vực và tuổi nhà. Số phòng tắm Ames chỉ tính phòng tắm đầy đủ, trong khi King County tính cả phòng tắm một phần.

Sai số và tầm quan trọng dưới đây chỉ dùng để phân tích sau lựa chọn, không dùng để chọn lại mô hình. Thí nghiệm theo năm là thăm dò trên cùng bộ dữ liệu, không phải đánh giá trên bộ dữ liệu ngoài độc lập.
''']
for name,title in [('ames','Ames'),('king_county','King County')]:
    m=json.loads((art / f'{name}_metrics.json').read_text())
    d=json.loads((art / f'{name}_data_profile.json').read_text())
    t=json.loads((art / f'{name}_temporal.json').read_text())
    cv=pd.read_csv(art / f'{name}_cv.csv')
    errors=pd.read_csv(art / f'{name}_test_predictions.csv')
    importance=pd.read_csv(art / f'{name}_importance.csv')
    yearly=pd.read_csv(art / f'{name}_yearly.csv')
    cv_display=cv.copy()
    for col in ['cv_rmse','cv_rmse_std','cv_mae']: cv_display[col]=cv_display[col].map(lambda v:f'{v:,.0f}')
    cv_display['cv_r2']=cv_display.cv_r2.map(lambda v:f'{v:.3f}')
    cv_display.columns=['Mô hình','RMSE CV ($)','Độ lệch RMSE ($)','MAE CV ($)','R² CV']
    errors['segment']=pd.qcut(errors.actual,4,labels=['Thấp','Trung bình thấp','Trung bình cao','Cao'])
    errors['abs_error']=errors.error.abs()
    seg=errors.groupby('segment',observed=True).agg(n=('actual','size'), median=('actual','median'), mae=('abs_error','mean'), bias=('error','mean'), coverage=('covered','mean')).reset_index()
    for col in ['median','mae','bias']: seg[col]=seg[col].map(lambda v:f'{v:,.0f}')
    seg['coverage']=seg.coverage.map(lambda v:f'{v:.1%}')
    high_coverage = float(errors.loc[errors.segment == 'Cao', 'covered'].mean())
    high_bias = float(errors.loc[errors.segment == 'Cao', 'error'].mean())
    baseline_rmse = float(cv.loc[cv.model == 'Median baseline', 'cv_rmse'].iloc[0])
    winner_rmse = float(cv.loc[cv.model == m['model'], 'cv_rmse'].iloc[0])
    seg.columns=['Phân khúc giá thực tế','Số căn','Giá trung vị ($)','MAE ($)','Sai lệch trung bình ($)','Bao phủ thực nghiệm']
    labels={'living_area':'diện tích sử dụng','lot_area':'diện tích đất','bedrooms':'phòng ngủ','bathrooms':'phòng tắm','year_built':'năm xây','sale_year':'năm giao dịch','location':'khu vực'}
    strongest=', '.join(labels[v] for v in importance.feature.head(3))
    yearly_display=yearly.copy()
    yearly_display['median']=yearly_display['median'].map(lambda v:f'{v:,.0f}')
    yearly_display['mean']=yearly_display['mean'].map(lambda v:f'{v:,.0f}')
    yearly_display.columns=['Năm','Số giao dịch','Giá trung vị ($)','Giá trung bình ($)']
    group_note = f"{d['repeated_group_rows']} dòng vượt quá số nhóm ID" if name == 'king_county' else 'không có ID căn nhà để xác định giao dịch lặp'
    parts.append(f'''## {title}: dữ liệu và kết quả

Có {m['rows']:,} dòng; giá trung vị {money(m['median_price'])}; các tập huấn luyện/hiệu chỉnh/kiểm thử có {m['fit_rows']:,}/{m['calibration_rows']:,}/{m['test_rows']:,} dòng. Dữ liệu có {sum(d['missing_features'].values())} giá trị thiếu trong các đặc trưng đầu vào, {d['built_after_sale']} dòng năm xây sau năm bán, {d['zero_bedrooms']} dòng có 0 phòng ngủ và {group_note}. Các bản ghi lạ được giữ nguyên; năm xây sau năm bán cho tuổi nhà bằng 0. Không tự suy diễn các giá trị này là lỗi chắc chắn.

### Thị trường theo năm

{table(yearly_display)}

Giá trung vị theo năm mô tả tập căn được bán trong năm đó; thay đổi có thể do cơ cấu căn nhà, không suy ra chỉ số tăng giá hay quan hệ nhân quả. King County chỉ bao phủ một phần của năm 2014 và 2015, nên số giao dịch từng năm không đại diện tổng giao dịch cả năm.

### Cross-validation và kiểm thử

{table(cv_display)}

Chọn **{m['model']}** theo RMSE CV; RMSE CV thấp hơn đối chứng trung vị {(1-winner_rmse/baseline_rmse):.1%}. Trên tập kiểm thử: RMSE **{money(m['rmse'])}**, MAE **{money(m['mae'])}**, R² **{m['r2']:.3f}**. Khoảng dự đoán hiệu chỉnh có bán kính {money(m['interval_radius'])}, độ bao phủ thực nghiệm {m['coverage']:.1%}, so với mức mục tiêu 90%.

### Sai số và độ bao phủ theo giá

{table(seg)}

Ở nhóm giá cao, độ bao phủ thực nghiệm là **{high_coverage:.1%}** và sai lệch trung bình là **{money(high_bias)}**. Kết quả này cho thấy độ bao phủ chung không phản ánh đồng đều mọi phân khúc. Sai lệch = dự đoán trừ giá thực. Phân khúc được xác định theo giá thực tế sau kiểm thử để chẩn đoán, không thể xác định từ giá thực chưa biết khi dự đoán. Bao phủ trong từng nhóm chỉ là thống kê quan sát; phương pháp không bảo đảm 90% cho từng nhóm. Theo permutation importance (tối đa 500 căn kiểm thử), ba đặc trưng đứng đầu là {strongest}. Các biến tương quan có thể chia sẻ tầm quan trọng; đây không phải kết luận nhân quả.

### Kiểm tra theo thời gian

Huấn luyện cấu hình XGBoost cố định trên các năm trước {t['test_year']} ({t['train_rows']:,} dòng), kiểm tra trên năm {t['test_year']} ({t['test_rows']:,} dòng): RMSE **{money(t['rmse'])}**, MAE **{money(t['mae'])}**, R² **{t['r2']:.3f}**. Đã bỏ {t['excluded_repeat_rows']:,} dòng trước đó có cùng nhóm với tập kiểm tra theo thời gian. Đây là phép thử bổ sung với cấu hình cố định đã từng được xét trên bộ dữ liệu này; kết quả mang tính thăm dò, không phải kiểm thử ngoài hay so sánh nhân quả với kết quả chia ngẫu nhiên vì tập và kích thước khác nhau.
''')
parts.append('''## Độ bất định, giới hạn và hướng mở rộng

Split conformal tính phân vị của sai số tuyệt đối trên tập hiệu chỉnh tách biệt; khoảng cố định theo USD có thể rộng với căn giá thấp và hẹp với căn giá cao. Bảo đảm độ bao phủ biên cần giả định tính trao đổi của điểm hiệu chỉnh và điểm mới; các căn cùng nhóm và thay đổi thời gian/không gian có thể vi phạm điều kiện này. Phân chia theo ID không tự nó bảo đảm giả định conformal cho các giao dịch phụ thuộc. Tham khảo [JMLR 2024](https://jmlr.org/papers/v25/23-1553.html) và [Conformal Prediction: A Data Perspective](https://doi.org/10.1145/3736575).

Rủi ro còn lại: dữ liệu cũ; Ames thiếu ID trong bản hiện dùng (có các dòng trùng tọa độ); chưa đánh giá trên thị trường ngoài mẫu hoặc theo vùng địa lý giữ riêng; chỉ dùng một số đặc trưng để hỗ trợ biểu mẫu. Dữ liệu ngoại lệ được giữ lại, vì vậy có thể ảnh hưởng RMSE. Không nên xem R² là tỷ lệ thay đổi giá do mô hình gây ra. Các kết quả kiểm thử đã được dùng để phân tích; muốn tiếp tục điều chỉnh mô hình cần một bộ kiểm thử mới hoặc đánh giá lồng nhau.

Hướng nghiên cứu thêm: [Skew-adaptive conformal prediction, bản thảo 2026](https://arxiv.org/abs/2605.16145) điều chỉnh khoảng theo độ lệch và thang sai số cục bộ; dự án này chưa triển khai hay đánh giá phương pháp đó. Có thể nghiên cứu thêm đánh giá theo không gian, dữ liệu mới và đặc trưng chất lượng nhà, với quy trình lựa chọn mô hình trên tập huấn luyện riêng.
''')
(root / 'BAO_CAO_KET_QUA.md').write_text('\n'.join(parts), encoding='utf-8')

````

## cqr.py

SHA-256: `1a1d09a56b9ede9873fa506c925e330f8a263006660b3f4eb4b2d84f3adec673`

````python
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

````

## features.py

SHA-256: `9c5173e97897c7db2beadc0fd62d0c915d1b92c099b3e984fa6e599639396492`

````python
def engineer(frame):
    frame = frame.copy()
    frame['house_age'] = (frame['sale_year'] - frame['year_built']).clip(lower=0)
    return frame

````

## frontend/.gitignore

SHA-256: `3a3bcf768c25d0483b1e4b81f5a2879def4f8160c994929ae3a997511dbd84ae`

````text
node_modules/
dist/
.DS_Store

````

## frontend/index.html

SHA-256: `b041820bf52aeb0d9be1456a6fd7d9db8e37f44208ccd877b849713dab2a8c80`

````html
<!doctype html><html lang="vi"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><meta name="theme-color" content="#0d3933"><meta name="description" content="Phân tích thị trường và dự đoán giá nhà từ dữ liệu lịch sử."><title>Residential Market Lab</title><script src="/config.js"></script></head><body><div id="root"></div><script type="module" src="/src/main.jsx"></script></body></html>

````

## frontend/package-lock.json

SHA-256: `71d355216fa46b8e5274c849a4019d232fc9463f1e5b7fba99055155a8fdaa82`

````json
{
  "name": "residential-market-lab",
  "version": "1.0.0",
  "lockfileVersion": 3,
  "requires": true,
  "packages": {
    "": {
      "name": "residential-market-lab",
      "version": "1.0.0",
      "dependencies": {
        "lucide-react": "0.468.0",
        "react": "18.3.1",
        "react-dom": "18.3.1",
        "recharts": "2.15.1"
      },
      "devDependencies": {
        "vite": "6.4.6"
      }
    },
    "node_modules/@babel/runtime": {
      "version": "7.29.14",
      "resolved": "https://registry.npmjs.org/@babel/runtime/-/runtime-7.29.14.tgz",
      "integrity": "sha512-Y5tqevQaUAZhhj82BpYMNC1ssvLQTVAfwKdm8iy8qwmhvC2/CpcAu8OC+QEtjM7pMk7knx83u1Qj8gzkicyelw==",
      "license": "MIT",
      "engines": {
        "node": ">=6.9.0"
      }
    },
    "node_modules/@esbuild/aix-ppc64": {
      "version": "0.25.12",
      "resolved": "https://registry.npmjs.org/@esbuild/aix-ppc64/-/aix-ppc64-0.25.12.tgz",
      "integrity": "sha512-Hhmwd6CInZ3dwpuGTF8fJG6yoWmsToE+vYgD4nytZVxcu1ulHpUQRAB1UJ8+N1Am3Mz4+xOByoQoSZf4D+CpkA==",
      "cpu": [
        "ppc64"
      ],
      "dev": true,
      "license": "MIT",
      "optional": true,
      "os": [
        "aix"
      ],
      "engines": {
        "node": ">=18"
      }
    },
    "node_modules/@esbuild/android-arm": {
      "version": "0.25.12",
      "resolved": "https://registry.npmjs.org/@esbuild/android-arm/-/android-arm-0.25.12.tgz",
      "integrity": "sha512-VJ+sKvNA/GE7Ccacc9Cha7bpS8nyzVv0jdVgwNDaR4gDMC/2TTRc33Ip8qrNYUcpkOHUT5OZ0bUcNNVZQ9RLlg==",
      "cpu": [
        "arm"
      ],
      "dev": true,
      "license": "MIT",
      "optional": true,
      "os": [
        "android"
      ],
      "engines": {
        "node": ">=18"
      }
    },
    "node_modules/@esbuild/android-arm64": {
      "version": "0.25.12",
      "resolved": "https://registry.npmjs.org/@esbuild/android-arm64/-/android-arm64-0.25.12.tgz",
      "integrity": "sha512-6AAmLG7zwD1Z159jCKPvAxZd4y/VTO0VkprYy+3N2FtJ8+BQWFXU+OxARIwA46c5tdD9SsKGZ/1ocqBS/gAKHg==",
      "cpu": [
        "arm64"
      ],
      "dev": true,
      "license": "MIT",
      "optional": true,
      "os": [
        "android"
      ],
      "engines": {
        "node": ">=18"
      }
    },
    "node_modules/@esbuild/android-x64": {
      "version": "0.25.12",
      "resolved": "https://registry.npmjs.org/@esbuild/android-x64/-/android-x64-0.25.12.tgz",
      "integrity": "sha512-5jbb+2hhDHx5phYR2By8GTWEzn6I9UqR11Kwf22iKbNpYrsmRB18aX/9ivc5cabcUiAT/wM+YIZ6SG9QO6a8kg==",
      "cpu": [
        "x64"
      ],
      "dev": true,
      "license": "MIT",
      "optional": true,
      "os": [
        "android"
      ],
      "engines": {
        "node": ">=18"
      }
    },
    "node_modules/@esbuild/darwin-arm64": {
      "version": "0.25.12",
      "resolved": "https://registry.npmjs.org/@esbuild/darwin-arm64/-/darwin-arm64-0.25.12.tgz",
      "integrity": "sha512-N3zl+lxHCifgIlcMUP5016ESkeQjLj/959RxxNYIthIg+CQHInujFuXeWbWMgnTo4cp5XVHqFPmpyu9J65C1Yg==",
      "cpu": [
        "arm64"
      ],
      "dev": true,
      "license": "MIT",
      "optional": true,
      "os": [
        "darwin"
      ],
      "engines": {
        "node": ">=18"
      }
    },
    "node_modules/@esbuild/darwin-x64": {
      "version": "0.25.12",
      "resolved": "https://registry.npmjs.org/@esbuild/darwin-x64/-/darwin-x64-0.25.12.tgz",
      "integrity": "sha512-HQ9ka4Kx21qHXwtlTUVbKJOAnmG1ipXhdWTmNXiPzPfWKpXqASVcWdnf2bnL73wgjNrFXAa3yYvBSd9pzfEIpA==",
      "cpu": [
        "x64"
      ],
      "dev": true,
      "license": "MIT",
      "optional": true,
      "os": [
        "darwin"
      ],
      "engines": {
        "node": ">=18"
      }
    },
    "node_modules/@esbuild/freebsd-arm64": {
      "version": "0.25.12",
      "resolved": "https://registry.npmjs.org/@esbuild/freebsd-arm64/-/freebsd-arm64-0.25.12.tgz",
      "integrity": "sha512-gA0Bx759+7Jve03K1S0vkOu5Lg/85dou3EseOGUes8flVOGxbhDDh/iZaoek11Y8mtyKPGF3vP8XhnkDEAmzeg==",
      "cpu": [
        "arm64"
      ],
      "dev": true,
      "license": "MIT",
      "optional": true,
      "os": [
        "freebsd"
      ],
      "engines": {
        "node": ">=18"
      }
    },
    "node_modules/@esbuild/freebsd-x64": {
      "version": "0.25.12",
      "resolved": "https://registry.npmjs.org/@esbuild/freebsd-x64/-/freebsd-x64-0.25.12.tgz",
      "integrity": "sha512-TGbO26Yw2xsHzxtbVFGEXBFH0FRAP7gtcPE7P5yP7wGy7cXK2oO7RyOhL5NLiqTlBh47XhmIUXuGciXEqYFfBQ==",
      "cpu": [
        "x64"
      ],
      "dev": true,
      "license": "MIT",
      "optional": true,
      "os": [
        "freebsd"
      ],
      "engines": {
        "node": ">=18"
      }
    },
    "node_modules/@esbuild/linux-arm": {
      "version": "0.25.12",
      "resolved": "https://registry.npmjs.org/@esbuild/linux-arm/-/linux-arm-0.25.12.tgz",
      "integrity": "sha512-lPDGyC1JPDou8kGcywY0YILzWlhhnRjdof3UlcoqYmS9El818LLfJJc3PXXgZHrHCAKs/Z2SeZtDJr5MrkxtOw==",
      "cpu": [
        "arm"
      ],
      "dev": true,
      "license": "MIT",
      "optional": true,
      "os": [
        "linux"
      ],
      "engines": {
        "node": ">=18"
      }
    },
    "node_modules/@esbuild/linux-arm64": {
      "version": "0.25.12",
      "resolved": "https://registry.npmjs.org/@esbuild/linux-arm64/-/linux-arm64-0.25.12.tgz",
      "integrity": "sha512-8bwX7a8FghIgrupcxb4aUmYDLp8pX06rGh5HqDT7bB+8Rdells6mHvrFHHW2JAOPZUbnjUpKTLg6ECyzvas2AQ==",
      "cpu": [
        "arm64"
      ],
      "dev": true,
      "license": "MIT",
      "optional": true,
      "os": [
        "linux"
      ],
      "engines": {
        "node": ">=18"
      }
    },
    "node_modules/@esbuild/linux-ia32": {
      "version": "0.25.12",
      "resolved": "https://registry.npmjs.org/@esbuild/linux-ia32/-/linux-ia32-0.25.12.tgz",
      "integrity": "sha512-0y9KrdVnbMM2/vG8KfU0byhUN+EFCny9+8g202gYqSSVMonbsCfLjUO+rCci7pM0WBEtz+oK/PIwHkzxkyharA==",
      "cpu": [
        "ia32"
      ],
      "dev": true,
      "license": "MIT",
      "optional": true,
      "os": [
        "linux"
      ],
      "engines": {
        "node": ">=18"
      }
    },
    "node_modules/@esbuild/linux-loong64": {
      "version": "0.25.12",
      "resolved": "https://registry.npmjs.org/@esbuild/linux-loong64/-/linux-loong64-0.25.12.tgz",
      "integrity": "sha512-h///Lr5a9rib/v1GGqXVGzjL4TMvVTv+s1DPoxQdz7l/AYv6LDSxdIwzxkrPW438oUXiDtwM10o9PmwS/6Z0Ng==",
      "cpu": [
        "loong64"
      ],
      "dev": true,
      "license": "MIT",
      "optional": true,
      "os": [
        "linux"
      ],
      "engines": {
        "node": ">=18"
      }
    },
    "node_modules/@esbuild/linux-mips64el": {
      "version": "0.25.12",
      "resolved": "https://registry.npmjs.org/@esbuild/linux-mips64el/-/linux-mips64el-0.25.12.tgz",
      "integrity": "sha512-iyRrM1Pzy9GFMDLsXn1iHUm18nhKnNMWscjmp4+hpafcZjrr2WbT//d20xaGljXDBYHqRcl8HnxbX6uaA/eGVw==",
      "cpu": [
        "mips64el"
      ],
      "dev": true,
      "license": "MIT",
      "optional": true,
      "os": [
        "linux"
      ],
      "engines": {
        "node": ">=18"
      }
    },
    "node_modules/@esbuild/linux-ppc64": {
      "version": "0.25.12",
      "resolved": "https://registry.npmjs.org/@esbuild/linux-ppc64/-/linux-ppc64-0.25.12.tgz",
      "integrity": "sha512-9meM/lRXxMi5PSUqEXRCtVjEZBGwB7P/D4yT8UG/mwIdze2aV4Vo6U5gD3+RsoHXKkHCfSxZKzmDssVlRj1QQA==",
      "cpu": [
        "ppc64"
      ],
      "dev": true,
      "license": "MIT",
      "optional": true,
      "os": [
        "linux"
      ],
      "engines": {
        "node": ">=18"
      }
    },
    "node_modules/@esbuild/linux-riscv64": {
      "version": "0.25.12",
      "resolved": "https://registry.npmjs.org/@esbuild/linux-riscv64/-/linux-riscv64-0.25.12.tgz",
      "integrity": "sha512-Zr7KR4hgKUpWAwb1f3o5ygT04MzqVrGEGXGLnj15YQDJErYu/BGg+wmFlIDOdJp0PmB0lLvxFIOXZgFRrdjR0w==",
      "cpu": [
        "riscv64"
      ],
      "dev": true,
      "license": "MIT",
      "optional": true,
      "os": [
        "linux"
      ],
      "engines": {
        "node": ">=18"
      }
    },
    "node_modules/@esbuild/linux-s390x": {
      "version": "0.25.12",
      "resolved": "https://registry.npmjs.org/@esbuild/linux-s390x/-/linux-s390x-0.25.12.tgz",
      "integrity": "sha512-MsKncOcgTNvdtiISc/jZs/Zf8d0cl/t3gYWX8J9ubBnVOwlk65UIEEvgBORTiljloIWnBzLs4qhzPkJcitIzIg==",
      "cpu": [
        "s390x"
      ],
      "dev": true,
      "license": "MIT",
      "optional": true,
      "os": [
        "linux"
      ],
      "engines": {
        "node": ">=18"
      }
    },
    "node_modules/@esbuild/linux-x64": {
      "version": "0.25.12",
      "resolved": "https://registry.npmjs.org/@esbuild/linux-x64/-/linux-x64-0.25.12.tgz",
      "integrity": "sha512-uqZMTLr/zR/ed4jIGnwSLkaHmPjOjJvnm6TVVitAa08SLS9Z0VM8wIRx7gWbJB5/J54YuIMInDquWyYvQLZkgw==",
      "cpu": [
        "x64"
      ],
      "dev": true,
      "license": "MIT",
      "optional": true,
      "os": [
        "linux"
      ],
      "engines": {
        "node": ">=18"
      }
    },
    "node_modules/@esbuild/netbsd-arm64": {
      "version": "0.25.12",
      "resolved": "https://registry.npmjs.org/@esbuild/netbsd-arm64/-/netbsd-arm64-0.25.12.tgz",
      "integrity": "sha512-xXwcTq4GhRM7J9A8Gv5boanHhRa/Q9KLVmcyXHCTaM4wKfIpWkdXiMog/KsnxzJ0A1+nD+zoecuzqPmCRyBGjg==",
      "cpu": [
        "arm64"
      ],
      "dev": true,
      "license": "MIT",
      "optional": true,
      "os": [
        "netbsd"
      ],
      "engines": {
        "node": ">=18"
      }
    },
    "node_modules/@esbuild/netbsd-x64": {
      "version": "0.25.12",
      "resolved": "https://registry.npmjs.org/@esbuild/netbsd-x64/-/netbsd-x64-0.25.12.tgz",
      "integrity": "sha512-Ld5pTlzPy3YwGec4OuHh1aCVCRvOXdH8DgRjfDy/oumVovmuSzWfnSJg+VtakB9Cm0gxNO9BzWkj6mtO1FMXkQ==",
      "cpu": [
        "x64"
      ],
      "dev": true,
      "license": "MIT",
      "optional": true,
      "os": [
        "netbsd"
      ],
      "engines": {
        "node": ">=18"
      }
    },
    "node_modules/@esbuild/openbsd-arm64": {
      "version": "0.25.12",
      "resolved": "https://registry.npmjs.org/@esbuild/openbsd-arm64/-/openbsd-arm64-0.25.12.tgz",
      "integrity": "sha512-fF96T6KsBo/pkQI950FARU9apGNTSlZGsv1jZBAlcLL1MLjLNIWPBkj5NlSz8aAzYKg+eNqknrUJ24QBybeR5A==",
      "cpu": [
        "arm64"
      ],
      "dev": true,
      "license": "MIT",
      "optional": true,
      "os": [
        "openbsd"
      ],
      "engines": {
        "node": ">=18"
      }
    },
    "node_modules/@esbuild/openbsd-x64": {
      "version": "0.25.12",
      "resolved": "https://registry.npmjs.org/@esbuild/openbsd-x64/-/openbsd-x64-0.25.12.tgz",
      "integrity": "sha512-MZyXUkZHjQxUvzK7rN8DJ3SRmrVrke8ZyRusHlP+kuwqTcfWLyqMOE3sScPPyeIXN/mDJIfGXvcMqCgYKekoQw==",
      "cpu": [
        "x64"
      ],
      "dev": true,
      "license": "MIT",
      "optional": true,
      "os": [
        "openbsd"
      ],
      "engines": {
        "node": ">=18"
      }
    },
    "node_modules/@esbuild/openharmony-arm64": {
      "version": "0.25.12",
      "resolved": "https://registry.npmjs.org/@esbuild/openharmony-arm64/-/openharmony-arm64-0.25.12.tgz",
      "integrity": "sha512-rm0YWsqUSRrjncSXGA7Zv78Nbnw4XL6/dzr20cyrQf7ZmRcsovpcRBdhD43Nuk3y7XIoW2OxMVvwuRvk9XdASg==",
      "cpu": [
        "arm64"
      ],
      "dev": true,
      "license": "MIT",
      "optional": true,
      "os": [
        "openharmony"
      ],
      "engines": {
        "node": ">=18"
      }
    },
    "node_modules/@esbuild/sunos-x64": {
      "version": "0.25.12",
      "resolved": "https://registry.npmjs.org/@esbuild/sunos-x64/-/sunos-x64-0.25.12.tgz",
      "integrity": "sha512-3wGSCDyuTHQUzt0nV7bocDy72r2lI33QL3gkDNGkod22EsYl04sMf0qLb8luNKTOmgF/eDEDP5BFNwoBKH441w==",
      "cpu": [
        "x64"
      ],
      "dev": true,
      "license": "MIT",
      "optional": true,
      "os": [
        "sunos"
      ],
      "engines": {
        "node": ">=18"
      }
    },
    "node_modules/@esbuild/win32-arm64": {
      "version": "0.25.12",
      "resolved": "https://registry.npmjs.org/@esbuild/win32-arm64/-/win32-arm64-0.25.12.tgz",
      "integrity": "sha512-rMmLrur64A7+DKlnSuwqUdRKyd3UE7oPJZmnljqEptesKM8wx9J8gx5u0+9Pq0fQQW8vqeKebwNXdfOyP+8Bsg==",
      "cpu": [
        "arm64"
      ],
      "dev": true,
      "license": "MIT",
      "optional": true,
      "os": [
        "win32"
      ],
      "engines": {
        "node": ">=18"
      }
    },
    "node_modules/@esbuild/win32-ia32": {
      "version": "0.25.12",
      "resolved": "https://registry.npmjs.org/@esbuild/win32-ia32/-/win32-ia32-0.25.12.tgz",
      "integrity": "sha512-HkqnmmBoCbCwxUKKNPBixiWDGCpQGVsrQfJoVGYLPT41XWF8lHuE5N6WhVia2n4o5QK5M4tYr21827fNhi4byQ==",
      "cpu": [
        "ia32"
      ],
      "dev": true,
      "license": "MIT",
      "optional": true,
      "os": [
        "win32"
      ],
      "engines": {
        "node": ">=18"
      }
    },
    "node_modules/@esbuild/win32-x64": {
      "version": "0.25.12",
      "resolved": "https://registry.npmjs.org/@esbuild/win32-x64/-/win32-x64-0.25.12.tgz",
      "integrity": "sha512-alJC0uCZpTFrSL0CCDjcgleBXPnCrEAhTBILpeAp7M/OFgoqtAetfBzX0xM00MUsVVPpVjlPuMbREqnZCXaTnA==",
      "cpu": [
        "x64"
      ],
      "dev": true,
      "license": "MIT",
      "optional": true,
      "os": [
        "win32"
      ],
      "engines": {
        "node": ">=18"
      }
    },
    "node_modules/@rollup/rollup-android-arm-eabi": {
      "version": "4.68.4",
      "resolved": "https://registry.npmjs.org/@rollup/rollup-android-arm-eabi/-/rollup-android-arm-eabi-4.68.4.tgz",
      "integrity": "sha512-8AfICPTDNFpsRltDrWzlX3iVEwHubamhXc10bjOJRCl4eZXj+BE25uCVMYzFpbcqfuxSfrt4VkSVL5QqiHoVDQ==",
      "cpu": [
        "arm"
      ],
      "dev": true,
      "license": "MIT",
      "optional": true,
      "os": [
        "android"
      ]
    },
    "node_modules/@rollup/rollup-android-arm64": {
      "version": "4.68.4",
      "resolved": "https://registry.npmjs.org/@rollup/rollup-android-arm64/-/rollup-android-arm64-4.68.4.tgz",
      "integrity": "sha512-Vs4CxDXeCrCVNZ9jPnicohYT7aX7cxLzjMepkno/7f1zFhC80OUsKHM03BJsusLfYnjKrUe7D8vPvQNdD+rjCg==",
      "cpu": [
        "arm64"
      ],
      "dev": true,
      "license": "MIT",
      "optional": true,
      "os": [
        "android"
      ]
    },
    "node_modules/@rollup/rollup-android-x64": {
      "version": "4.68.4",
      "resolved": "https://registry.npmjs.org/@rollup/rollup-android-x64/-/rollup-android-x64-4.68.4.tgz",
      "integrity": "sha512-EEytXPqw9k5OIyx1Cou+Xg8XhTwtWW31WIGq1cWTpX05ek6STIprxJ5wY6cOEZAk5sjXM/mE2/JohNhtUiPukg==",
      "cpu": [
        "x64"
      ],
      "dev": true,
      "license": "MIT",
      "optional": true,
      "os": [
        "android"
      ]
    },
    "node_modules/@rollup/rollup-darwin-arm64": {
      "version": "4.68.4",
      "resolved": "https://registry.npmjs.org/@rollup/rollup-darwin-arm64/-/rollup-darwin-arm64-4.68.4.tgz",
      "integrity": "sha512-eRYMGvFdL3TKnaXlacxifKMltpLxehT0XghbV5pPfzJUNCc+psia9rg/scZZPfeDK+VKpSZx9VoMz236yeYEaQ==",
      "cpu": [
        "arm64"
      ],
      "dev": true,
      "license": "MIT",
      "optional": true,
      "os": [
        "darwin"
      ]
    },
    "node_modules/@rollup/rollup-darwin-x64": {
      "version": "4.68.4",
      "resolved": "https://registry.npmjs.org/@rollup/rollup-darwin-x64/-/rollup-darwin-x64-4.68.4.tgz",
      "integrity": "sha512-w+E1P+Ul1PgoAiH22tcONSEyx+3VjUcSIZeqr1QSOSC5vvawduMVtgD1ZtfQsPHkpTN/VJekrgN3JL2+YKhaDQ==",
      "cpu": [
        "x64"
      ],
      "dev": true,
      "license": "MIT",
      "optional": true,
      "os": [
        "darwin"
      ]
    },
    "node_modules/@rollup/rollup-freebsd-arm64": {
      "version": "4.68.4",
      "resolved": "https://registry.npmjs.org/@rollup/rollup-freebsd-arm64/-/rollup-freebsd-arm64-4.68.4.tgz",
      "integrity": "sha512-nukgdVNAx7X07qu8nZjJwuCRW/yDjLIio83yXhKUkuUUXTlmEGjVRN+XxrzxnkhiTRfHnqC/OYAga3t7vMQkAw==",
      "cpu": [
        "arm64"
      ],
      "dev": true,
      "license": "MIT",
      "optional": true,
      "os": [
        "freebsd"
      ]
    },
    "node_modules/@rollup/rollup-freebsd-x64": {
      "version": "4.68.4",
      "resolved": "https://registry.npmjs.org/@rollup/rollup-freebsd-x64/-/rollup-freebsd-x64-4.68.4.tgz",
      "integrity": "sha512-o5vn+twqv2XwxEpseC76YCNXpCXoRlPmr+ZYpSnmlxbFh5kdHysap9V93cS1hzAXtK6xuXa5kdtS+/8rkUfs4Q==",
      "cpu": [
        "x64"
      ],
      "dev": true,
      "license": "MIT",
      "optional": true,
      "os": [
        "freebsd"
      ]
    },
    "node_modules/@rollup/rollup-linux-arm-gnueabihf": {
      "version": "4.68.4",
      "resolved": "https://registry.npmjs.org/@rollup/rollup-linux-arm-gnueabihf/-/rollup-linux-arm-gnueabihf-4.68.4.tgz",
      "integrity": "sha512-b2w9laiL8oWofYqGF+ABzin9wNMPxzHRD21EIPJ5A0iniq19d3flE4UP7uZKl1gj+d3Kv/bt1htVUSzI0bE1TQ==",
      "cpu": [
        "arm"
      ],
      "dev": true,
      "libc": [
        "glibc"
      ],
      "license": "MIT",
      "optional": true,
      "os": [
        "linux"
      ]
    },
    "node_modules/@rollup/rollup-linux-arm-musleabihf": {
      "version": "4.68.4",
      "resolved": "https://registry.npmjs.org/@rollup/rollup-linux-arm-musleabihf/-/rollup-linux-arm-musleabihf-4.68.4.tgz",
      "integrity": "sha512-Ao858LxFnvGrn4qbin3rr+LmEhOrF9pQKgzEnT14f9KjOpytd5smOuj7OOtkejJ7YVb5cBdPpYdT1zjwNcNq9g==",
      "cpu": [
        "arm"
      ],
      "dev": true,
      "libc": [
        "musl"
      ],
      "license": "MIT",
      "optional": true,
      "os": [
        "linux"
      ]
    },
    "node_modules/@rollup/rollup-linux-arm64-gnu": {
      "version": "4.68.4",
      "resolved": "https://registry.npmjs.org/@rollup/rollup-linux-arm64-gnu/-/rollup-linux-arm64-gnu-4.68.4.tgz",
      "integrity": "sha512-B78SoWLJeAleSOIDFZ+twb+7DoBla0g73LrdkxlkNwicAsrLfHeYX+NcPlOmxZ3Z8vKVvj0J/kmIMzEaqbQNGg==",
      "cpu": [
        "arm64"
      ],
      "dev": true,
      "libc": [
        "glibc"
      ],
      "license": "MIT",
      "optional": true,
      "os": [
        "linux"
      ]
    },
    "node_modules/@rollup/rollup-linux-arm64-musl": {
      "version": "4.68.4",
      "resolved": "https://registry.npmjs.org/@rollup/rollup-linux-arm64-musl/-/rollup-linux-arm64-musl-4.68.4.tgz",
      "integrity": "sha512-IK0JVhVLGer5AlmgU0eMbfuldxO1wNACZBwyq+ot9UW899hhkWPcO3k0eIrNlqmuWrySvMtzr7GK9xkbNekOTQ==",
      "cpu": [
        "arm64"
      ],
      "dev": true,
      "libc": [
        "musl"
      ],
      "license": "MIT",
      "optional": true,
      "os": [
        "linux"
      ]
    },
    "node_modules/@rollup/rollup-linux-loong64-gnu": {
      "version": "4.68.4",
      "resolved": "https://registry.npmjs.org/@rollup/rollup-linux-loong64-gnu/-/rollup-linux-loong64-gnu-4.68.4.tgz",
      "integrity": "sha512-6MoYXMYy+6eqtVesSNehfsS3LY4A0P8MpHfhcnMkVsWVhaLv0vvuCj2EGkanchIoyHxAmxY+aR3ankaTkokC2A==",
      "cpu": [
        "loong64"
      ],
      "dev": true,
      "libc": [
        "glibc"
      ],
      "license": "MIT",
      "optional": true,
      "os": [
        "linux"
      ]
    },
    "node_modules/@rollup/rollup-linux-loong64-musl": {
      "version": "4.68.4",
      "resolved": "https://registry.npmjs.org/@rollup/rollup-linux-loong64-musl/-/rollup-linux-loong64-musl-4.68.4.tgz",
      "integrity": "sha512-mo+MC3fHiG4EOdtp7uGSvBv/4hKpqxhV16QGpXn2D0mTBBiOW6hGIOXUK7nck8THlURRWjYdtUPvvJfxHKZ/2w==",
      "cpu": [
        "loong64"
      ],
      "dev": true,
      "libc": [
        "musl"
      ],
      "license": "MIT",
      "optional": true,
      "os": [
        "linux"
      ]
    },
    "node_modules/@rollup/rollup-linux-ppc64-gnu": {
      "version": "4.68.4",
      "resolved": "https://registry.npmjs.org/@rollup/rollup-linux-ppc64-gnu/-/rollup-linux-ppc64-gnu-4.68.4.tgz",
      "integrity": "sha512-uBRu6ztHsmoW/10bPsOVbhW8ie4Puw6+CQD/XLRGqr3ugv6pRNm3b4vebiwouhCgkjJ/ItJdqHKJ3mVhpr/wQA==",
      "cpu": [
        "ppc64"
      ],
      "dev": true,
      "libc": [
        "glibc"
      ],
      "license": "MIT",
      "optional": true,
      "os": [
        "linux"
      ]
    },
    "node_modules/@rollup/rollup-linux-ppc64-musl": {
      "version": "4.68.4",
      "resolved": "https://registry.npmjs.org/@rollup/rollup-linux-ppc64-musl/-/rollup-linux-ppc64-musl-4.68.4.tgz",
      "integrity": "sha512-XNY+QlYWmhqzeiMdOKjziVnx6aP5cXSxbk4rDqbb+MH2IcNiIZWX1wPRfAVV6ntiM17XHJJ2WUNcxnglDNH69A==",
      "cpu": [
        "ppc64"
      ],
      "dev": true,
      "libc": [
        "musl"
      ],
      "license": "MIT",
      "optional": true,
      "os": [
        "linux"
      ]
    },
    "node_modules/@rollup/rollup-linux-riscv64-gnu": {
      "version": "4.68.4",
      "resolved": "https://registry.npmjs.org/@rollup/rollup-linux-riscv64-gnu/-/rollup-linux-riscv64-gnu-4.68.4.tgz",
      "integrity": "sha512-agahuMApMIOQgJMNEaJNtQRD+iUllqAvkF/V7WutWaBLTSeMgFd0urEo6m1scFmG0Cd+2zIPvnu2SWcKeuSB1Q==",
      "cpu": [
        "riscv64"
      ],
      "dev": true,
      "libc": [
        "glibc"
      ],
      "license": "MIT",
      "optional": true,
      "os": [
        "linux"
      ]
    },
    "node_modules/@rollup/rollup-linux-riscv64-musl": {
      "version": "4.68.4",
      "resolved": "https://registry.npmjs.org/@rollup/rollup-linux-riscv64-musl/-/rollup-linux-riscv64-musl-4.68.4.tgz",
      "integrity": "sha512-1N+ysuGmcw/PAC4E5/vpotbjC7zHBMqOMJ+kdjkuvVGbj4Mkzu1/cNI4IMaU27VP6MWded1fQAU9ME2m/JmiUA==",
      "cpu": [
        "riscv64"
      ],
      "dev": true,
      "libc": [
        "musl"
      ],
      "license": "MIT",
      "optional": true,
      "os": [
        "linux"
      ]
    },
    "node_modules/@rollup/rollup-linux-s390x-gnu": {
      "version": "4.68.4",
      "resolved": "https://registry.npmjs.org/@rollup/rollup-linux-s390x-gnu/-/rollup-linux-s390x-gnu-4.68.4.tgz",
      "integrity": "sha512-ZO0fVys5Rtut3W0FcpKl/T/CTuTgaujErjanLJHVSmqhWaXnPr1u1VAinHPb8ash+cHA8yMX4QnRbmXhrrXfAg==",
      "cpu": [
        "s390x"
      ],
      "dev": true,
      "libc": [
        "glibc"
      ],
      "license": "MIT",
      "optional": true,
      "os": [
        "linux"
      ]
    },
    "node_modules/@rollup/rollup-linux-x64-gnu": {
      "version": "4.68.4",
      "resolved": "https://registry.npmjs.org/@rollup/rollup-linux-x64-gnu/-/rollup-linux-x64-gnu-4.68.4.tgz",
      "integrity": "sha512-a4T4Ji3Is/TCh4rUuV6ehDdSMp3hxLH/v7mP4VT0kVB90Hfr9GUHVAiJhiJ3iy+tJ4qpvIG4haP+HpivOyWYpw==",
      "cpu": [
        "x64"
      ],
      "dev": true,
      "libc": [
        "glibc"
      ],
      "license": "MIT",
      "optional": true,
      "os": [
        "linux"
      ]
    },
    "node_modules/@rollup/rollup-linux-x64-musl": {
      "version": "4.68.4",
      "resolved": "https://registry.npmjs.org/@rollup/rollup-linux-x64-musl/-/rollup-linux-x64-musl-4.68.4.tgz",
      "integrity": "sha512-I4FcDk1+t2w7/JwKakDbhOKvtP07Q8Y/jqaTTdgVklmfqTqmTwtIk254iSP4iCgXgQWThKm8CN67mDzPGDnpqw==",
      "cpu": [
        "x64"
      ],
      "dev": true,
      "libc": [
        "musl"
      ],
      "license": "MIT",
      "optional": true,
      "os": [
        "linux"
      ]
    },
    "node_modules/@rollup/rollup-openbsd-x64": {
      "version": "4.68.4",
      "resolved": "https://registry.npmjs.org/@rollup/rollup-openbsd-x64/-/rollup-openbsd-x64-4.68.4.tgz",
      "integrity": "sha512-kpekXvZs3E/21ps5tUiPbQggi4C8bCx4jBl2eAIaVTerC7eDLWJunZ6nRw3/K4r20E5Z5f1bmbrfSS6H8GRv+A==",
      "cpu": [
        "x64"
      ],
      "dev": true,
      "license": "MIT",
      "optional": true,
      "os": [
        "openbsd"
      ]
    },
    "node_modules/@rollup/rollup-openharmony-arm64": {
      "version": "4.68.4",
      "resolved": "https://registry.npmjs.org/@rollup/rollup-openharmony-arm64/-/rollup-openharmony-arm64-4.68.4.tgz",
      "integrity": "sha512-mrnM4nr22FidljIL4vGK1htFcxPNCjLK/g2LQvgpBbq8pKL/zHY1czntTDbtYjoaYWVFu+XX0P2r2h/7zwWlIw==",
      "cpu": [
        "arm64"
      ],
      "dev": true,
      "license": "MIT",
      "optional": true,
      "os": [
        "openharmony"
      ]
    },
    "node_modules/@rollup/rollup-win32-arm64-msvc": {
      "version": "4.68.4",
      "resolved": "https://registry.npmjs.org/@rollup/rollup-win32-arm64-msvc/-/rollup-win32-arm64-msvc-4.68.4.tgz",
      "integrity": "sha512-xKF6HKrBdrb3jpGFlGAGtNF6nMu/TGdnVO38durZTMQUaduIqH/aDIjyi7SXmXNDUXTfTMUEIGVwPQ5FuMhCLQ==",
      "cpu": [
        "arm64"
      ],
      "dev": true,
      "license": "MIT",
      "optional": true,
      "os": [
        "win32"
      ]
    },
    "node_modules/@rollup/rollup-win32-ia32-msvc": {
      "version": "4.68.4",
      "resolved": "https://registry.npmjs.org/@rollup/rollup-win32-ia32-msvc/-/rollup-win32-ia32-msvc-4.68.4.tgz",
      "integrity": "sha512-uu45X0jgiXEab6vcoWuPQLqhBPKUCZkXc+gv0oTI78mhn5DnQC2WGvNJ/s6Cnc68PvB/8vAtlE2dIHrpx/wySw==",
      "cpu": [
        "ia32"
      ],
      "dev": true,
      "license": "MIT",
      "optional": true,
      "os": [
        "win32"
      ]
    },
    "node_modules/@rollup/rollup-win32-x64-gnu": {
      "version": "4.68.4",
      "resolved": "https://registry.npmjs.org/@rollup/rollup-win32-x64-gnu/-/rollup-win32-x64-gnu-4.68.4.tgz",
      "integrity": "sha512-+sVn72CSCbAemlPieSHWpBsJR5vkWH/xQM0Px0loHUhscMNl3CuH0UwTHuzCIaamlv+ZTi1V44jEKQ45FUaNwg==",
      "cpu": [
        "x64"
      ],
      "dev": true,
      "license": "MIT",
      "optional": true,
      "os": [
        "win32"
      ]
    },
    "node_modules/@rollup/rollup-win32-x64-msvc": {
      "version": "4.68.4",
      "resolved": "https://registry.npmjs.org/@rollup/rollup-win32-x64-msvc/-/rollup-win32-x64-msvc-4.68.4.tgz",
      "integrity": "sha512-/eMzhxPPUGd5vjHdaNtvxHbblmoe+DyvPnJkZ4uQrDlVq9PQSd8br4pWwamycwRcLoNEzXwFy2mzcGoZTYqU5A==",
      "cpu": [
        "x64"
      ],
      "dev": true,
      "license": "MIT",
      "optional": true,
      "os": [
        "win32"
      ]
    },
    "node_modules/@types/d3-array": {
      "version": "3.2.2",
      "resolved": "https://registry.npmjs.org/@types/d3-array/-/d3-array-3.2.2.tgz",
      "integrity": "sha512-hOLWVbm7uRza0BYXpIIW5pxfrKe0W+D5lrFiAEYR+pb6w3N2SwSMaJbXdUfSEv+dT4MfHBLtn5js0LAWaO6otw==",
      "license": "MIT"
    },
    "node_modules/@types/d3-color": {
      "version": "3.1.3",
      "resolved": "https://registry.npmjs.org/@types/d3-color/-/d3-color-3.1.3.tgz",
      "integrity": "sha512-iO90scth9WAbmgv7ogoq57O9YpKmFBbmoEoCHDB2xMBY0+/KVrqAaCDyCE16dUspeOvIxFFRI+0sEtqDqy2b4A==",
      "license": "MIT"
    },
    "node_modules/@types/d3-ease": {
      "version": "3.0.2",
      "resolved": "https://registry.npmjs.org/@types/d3-ease/-/d3-ease-3.0.2.tgz",
      "integrity": "sha512-NcV1JjO5oDzoK26oMzbILE6HW7uVXOHLQvHshBUW4UMdZGfiY6v5BeQwh9a9tCzv+CeefZQHJt5SRgK154RtiA==",
      "license": "MIT"
    },
    "node_modules/@types/d3-interpolate": {
      "version": "3.0.4",
      "resolved": "https://registry.npmjs.org/@types/d3-interpolate/-/d3-interpolate-3.0.4.tgz",
      "integrity": "sha512-mgLPETlrpVV1YRJIglr4Ez47g7Yxjl1lj7YKsiMCb27VJH9W8NVM6Bb9d8kkpG/uAQS5AmbA48q2IAolKKo1MA==",
      "license": "MIT",
      "dependencies": {
        "@types/d3-color": "*"
      }
    },
    "node_modules/@types/d3-path": {
      "version": "3.1.1",
      "resolved": "https://registry.npmjs.org/@types/d3-path/-/d3-path-3.1.1.tgz",
      "integrity": "sha512-VMZBYyQvbGmWyWVea0EHs/BwLgxc+MKi1zLDCONksozI4YJMcTt8ZEuIR4Sb1MMTE8MMW49v0IwI5+b7RmfWlg==",
      "license": "MIT"
    },
    "node_modules/@types/d3-scale": {
      "version": "4.0.9",
      "resolved": "https://registry.npmjs.org/@types/d3-scale/-/d3-scale-4.0.9.tgz",
      "integrity": "sha512-dLmtwB8zkAeO/juAMfnV+sItKjlsw2lKdZVVy6LRr0cBmegxSABiLEpGVmSJJ8O08i4+sGR6qQtb6WtuwJdvVw==",
      "license": "MIT",
      "dependencies": {
        "@types/d3-time": "*"
      }
    },
    "node_modules/@types/d3-shape": {
      "version": "3.2.0",
      "resolved": "https://registry.npmjs.org/@types/d3-shape/-/d3-shape-3.2.0.tgz",
      "integrity": "sha512-kVd74ta9eof3eJOvbNd1vGKS/XERRyQbT26Og63hIsvDO84cjD5gEOhsXf26w3FSoNlPVz84DOFcKv/oou+fMw==",
      "license": "MIT",
      "dependencies": {
        "@types/d3-path": "*"
      }
    },
    "node_modules/@types/d3-time": {
      "version": "3.0.4",
      "resolved": "https://registry.npmjs.org/@types/d3-time/-/d3-time-3.0.4.tgz",
      "integrity": "sha512-yuzZug1nkAAaBlBBikKZTgzCeA+k1uy4ZFwWANOfKw5z5LRhV0gNA7gNkKm7HoK+HRN0wX3EkxGk0fpbWhmB7g==",
      "license": "MIT"
    },
    "node_modules/@types/d3-timer": {
      "version": "3.0.2",
      "resolved": "https://registry.npmjs.org/@types/d3-timer/-/d3-timer-3.0.2.tgz",
      "integrity": "sha512-Ps3T8E8dZDam6fUyNiMkekK3XUsaUEik+idO9/YjPtfj2qruF8tFBXS7XhtE4iIXBLxhmLjP3SXpLhVf21I9Lw==",
      "license": "MIT"
    },
    "node_modules/@types/estree": {
      "version": "1.0.10",
      "resolved": "https://registry.npmjs.org/@types/estree/-/estree-1.0.10.tgz",
      "integrity": "sha512-lTyOMnOcmRBzdCv6/4zUZCrEhV0xrqQiUZBZtVcbmLHBXKLnN8q89v/wKRF/Q0HbwVsqbIG3o5HDoFl9sduM+g==",
      "dev": true,
      "license": "MIT"
    },
    "node_modules/clsx": {
      "version": "2.1.1",
      "resolved": "https://registry.npmjs.org/clsx/-/clsx-2.1.1.tgz",
      "integrity": "sha512-eYm0QWBtUrBWZWG0d386OGAw16Z995PiOVo2B7bjWSbHedGl5e0ZWaq65kOGgUSNesEIDkB9ISbTg/JK9dhCZA==",
      "license": "MIT",
      "engines": {
        "node": ">=6"
      }
    },
    "node_modules/csstype": {
      "version": "3.2.3",
      "resolved": "https://registry.npmjs.org/csstype/-/csstype-3.2.3.tgz",
      "integrity": "sha512-z1HGKcYy2xA8AGQfwrn0PAy+PB7X/GSj3UVJW9qKyn43xWa+gl5nXmU4qqLMRzWVLFC8KusUX8T/0kCiOYpAIQ==",
      "license": "MIT"
    },
    "node_modules/d3-array": {
      "version": "3.2.5",
      "resolved": "https://registry.npmjs.org/d3-array/-/d3-array-3.2.5.tgz",
      "integrity": "sha512-Th8qGXoBalmWsstpkuhmBuTsBQIFqYOJtjlBvNVvBfJ8E3uYusBUwUR8HU20U0qKKQkgCvKyR1YjiozWadk5QA==",
      "license": "ISC",
      "dependencies": {
        "internmap": "1 - 2"
      },
      "engines": {
        "node": ">=12"
      }
    },
    "node_modules/d3-color": {
      "version": "3.1.1",
      "resolved": "https://registry.npmjs.org/d3-color/-/d3-color-3.1.1.tgz",
      "integrity": "sha512-lfab8x0Bj0UO7SNsY8dZSbNIA6ipbkE3X0NG9nqjCu6CfCHZseuDnOSJY7hidKrjpP++i1M2qT+FlAdPKYRilA==",
      "license": "ISC",
      "engines": {
        "node": ">=12"
      }
    },
    "node_modules/d3-ease": {
      "version": "3.0.2",
      "resolved": "https://registry.npmjs.org/d3-ease/-/d3-ease-3.0.2.tgz",
      "integrity": "sha512-B5znKqRmKROAN4oHWQ50W/qisVjA9GXh2WMsVKdFVp4DxWmcrOsweqgUOUVsv5th96kwaZlokU6SlV4J3gak1w==",
      "license": "BSD-3-Clause",
      "engines": {
        "node": ">=12"
      }
    },
    "node_modules/d3-format": {
      "version": "3.1.3",
      "resolved": "https://registry.npmjs.org/d3-format/-/d3-format-3.1.3.tgz",
      "integrity": "sha512-+F+/49swqmGuQJmSKnVMIDH/QkEFV5li9QRj0xm/KhyAUBv099O5PrvpQFxBp24PYph17Mnvt9mjKQV0ii0nMA==",
      "license": "ISC",
      "engines": {
        "node": ">=12"
      }
    },
    "node_modules/d3-interpolate": {
      "version": "3.0.2",
      "resolved": "https://registry.npmjs.org/d3-interpolate/-/d3-interpolate-3.0.2.tgz",
      "integrity": "sha512-IRzGU62DtxhvsnSTWMQIdnoZ6gA+BCWwBon1EJI6SjoN595799b6z/QRBzXfFhE8iupUPp3042yBNo0STPqnzQ==",
      "license": "ISC",
      "dependencies": {
        "d3-color": "1 - 3"
      },
      "engines": {
        "node": ">=12"
      }
    },
    "node_modules/d3-path": {
      "version": "3.1.1",
      "resolved": "https://registry.npmjs.org/d3-path/-/d3-path-3.1.1.tgz",
      "integrity": "sha512-jsbgV8zIT38ReB9O7X7gcLndTQRONSqNNd+oGIaTBdUug4r5jFmp0N6RY9R5GWbdUDucn0qoTGyfjapT4tDhcg==",
      "license": "ISC",
      "engines": {
        "node": ">=12"
      }
    },
    "node_modules/d3-scale": {
      "version": "4.0.3",
      "resolved": "https://registry.npmjs.org/d3-scale/-/d3-scale-4.0.3.tgz",
      "integrity": "sha512-66cWobCNzcMvlfoaDHCxuIv9TBUWG1BLOWdv9kHHFuCr1JdqAWPvTmsaEYDD5NRMyWZ5+7u0GqiCDfMXMqh3hg==",
      "license": "ISC",
      "dependencies": {
        "d3-array": "2.10.0 - 3",
        "d3-format": "1 - 3",
        "d3-interpolate": "1.2.0 - 3",
        "d3-time": "2.1.1 - 3",
        "d3-time-format": "2 - 4"
      },
      "engines": {
        "node": ">=12"
      }
    },
    "node_modules/d3-shape": {
      "version": "3.2.1",
      "resolved": "https://registry.npmjs.org/d3-shape/-/d3-shape-3.2.1.tgz",
      "integrity": "sha512-dm2o+lbKdzg9tY7GEag/dB9hcbodLfwkE/DkvqbELJXaMz0yKzWWhZqhbI7CKubukA7HnRyz0avdtvi7EPxPvw==",
      "license": "ISC",
      "dependencies": {
        "d3-path": "^3.1.1"
      },
      "engines": {
        "node": ">=12"
      }
    },
    "node_modules/d3-time": {
      "version": "3.1.1",
      "resolved": "https://registry.npmjs.org/d3-time/-/d3-time-3.1.1.tgz",
      "integrity": "sha512-Ze7rjrhMzdeulh0/hjcfFj7XLAHOfowtEMfsoG6DU866HPynQNW7Wfen6hzXcqKTv8XzxvF6Hzr5XD6bMHr2ug==",
      "license": "ISC",
      "dependencies": {
        "d3-array": "2 - 3"
      },
      "engines": {
        "node": ">=12"
      }
    },
    "node_modules/d3-time-format": {
      "version": "4.1.1",
      "resolved": "https://registry.npmjs.org/d3-time-format/-/d3-time-format-4.1.1.tgz",
      "integrity": "sha512-22XaqjyCjpqgda20erhsOjGmC3vvYwTNYniKAd45W5UWLDF43moeOuV9qYpRqobIlsnK0UhnKZjUUJm3VgORUA==",
      "license": "ISC",
      "dependencies": {
        "d3-time": "1 - 3"
      },
      "engines": {
        "node": ">=12"
      }
    },
    "node_modules/d3-timer": {
      "version": "3.0.2",
      "resolved": "https://registry.npmjs.org/d3-timer/-/d3-timer-3.0.2.tgz",
      "integrity": "sha512-1Il1aliroVSErrv5aulRBxAY+7+DnaoLIWGd1C6SsBTWDeobWiP/V69vwb8vT6abR1kKwaNe1196pmaQ1fK90A==",
      "license": "ISC",
      "engines": {
        "node": ">=12"
      }
    },
    "node_modules/decimal.js-light": {
      "version": "2.5.1",
      "resolved": "https://registry.npmjs.org/decimal.js-light/-/decimal.js-light-2.5.1.tgz",
      "integrity": "sha512-qIMFpTMZmny+MMIitAB6D7iVPEorVw6YQRWkvarTkT4tBeSLLiHzcwj6q0MmYSFCiVpiqPJTJEYIrpcPzVEIvg==",
      "license": "MIT"
    },
    "node_modules/dom-helpers": {
      "version": "5.2.1",
      "resolved": "https://registry.npmjs.org/dom-helpers/-/dom-helpers-5.2.1.tgz",
      "integrity": "sha512-nRCa7CK3VTrM2NmGkIy4cbK7IZlgBE/PYMn55rrXefr5xXDP0LdtfPnblFDoVdcAfslJ7or6iqAUnx0CCGIWQA==",
      "license": "MIT",
      "dependencies": {
        "@babel/runtime": "^7.8.7",
        "csstype": "^3.0.2"
      }
    },
    "node_modules/esbuild": {
      "version": "0.25.12",
      "resolved": "https://registry.npmjs.org/esbuild/-/esbuild-0.25.12.tgz",
      "integrity": "sha512-bbPBYYrtZbkt6Os6FiTLCTFxvq4tt3JKall1vRwshA3fdVztsLAatFaZobhkBC8/BrPetoa0oksYoKXoG4ryJg==",
      "dev": true,
      "hasInstallScript": true,
      "license": "MIT",
      "bin": {
        "esbuild": "bin/esbuild"
      },
      "engines": {
        "node": ">=18"
      },
      "optionalDependencies": {
        "@esbuild/aix-ppc64": "0.25.12",
        "@esbuild/android-arm": "0.25.12",
        "@esbuild/android-arm64": "0.25.12",
        "@esbuild/android-x64": "0.25.12",
        "@esbuild/darwin-arm64": "0.25.12",
        "@esbuild/darwin-x64": "0.25.12",
        "@esbuild/freebsd-arm64": "0.25.12",
        "@esbuild/freebsd-x64": "0.25.12",
        "@esbuild/linux-arm": "0.25.12",
        "@esbuild/linux-arm64": "0.25.12",
        "@esbuild/linux-ia32": "0.25.12",
        "@esbuild/linux-loong64": "0.25.12",
        "@esbuild/linux-mips64el": "0.25.12",
        "@esbuild/linux-ppc64": "0.25.12",
        "@esbuild/linux-riscv64": "0.25.12",
        "@esbuild/linux-s390x": "0.25.12",
        "@esbuild/linux-x64": "0.25.12",
        "@esbuild/netbsd-arm64": "0.25.12",
        "@esbuild/netbsd-x64": "0.25.12",
        "@esbuild/openbsd-arm64": "0.25.12",
        "@esbuild/openbsd-x64": "0.25.12",
        "@esbuild/openharmony-arm64": "0.25.12",
        "@esbuild/sunos-x64": "0.25.12",
        "@esbuild/win32-arm64": "0.25.12",
        "@esbuild/win32-ia32": "0.25.12",
        "@esbuild/win32-x64": "0.25.12"
      }
    },
    "node_modules/eventemitter3": {
      "version": "4.0.7",
      "resolved": "https://registry.npmjs.org/eventemitter3/-/eventemitter3-4.0.7.tgz",
      "integrity": "sha512-8guHBZCwKnFhYdHr2ysuRWErTwhoN2X8XELRlrRwpmfeY2jjuUN4taQMsULKUVo1K4DvZl+0pgfyoysHxvmvEw==",
      "license": "MIT"
    },
    "node_modules/fast-equals": {
      "version": "5.4.5",
      "resolved": "https://registry.npmjs.org/fast-equals/-/fast-equals-5.4.5.tgz",
      "integrity": "sha512-yKEpcFuRPu/pTQL2VB8YKE2yFldrLlIsoWtJeBnAdqEhvu21OgkFT0C8njf/xYc2LSZGEr3K9JGjthHJxnVLvQ==",
      "license": "MIT",
      "engines": {
        "node": ">=6.0.0"
      }
    },
    "node_modules/fdir": {
      "version": "6.5.0",
      "resolved": "https://registry.npmjs.org/fdir/-/fdir-6.5.0.tgz",
      "integrity": "sha512-tIbYtZbucOs0BRGqPJkshJUYdL+SDH7dVM8gjy+ERp3WAUjLEFJE+02kanyHtwjWOnwrKYBiwAmM0p4kLJAnXg==",
      "dev": true,
      "license": "MIT",
      "engines": {
        "node": ">=12.0.0"
      },
      "peerDependencies": {
        "picomatch": "^3 || ^4"
      },
      "peerDependenciesMeta": {
        "picomatch": {
          "optional": true
        }
      }
    },
    "node_modules/fsevents": {
      "version": "2.3.3",
      "resolved": "https://registry.npmjs.org/fsevents/-/fsevents-2.3.3.tgz",
      "integrity": "sha512-5xoDfX+fL7faATnagmWPpbFtwh/R77WmMMqqHGS65C3vvB0YHrgF+B1YmZ3441tMj5n63k0212XNoJwzlhffQw==",
      "dev": true,
      "hasInstallScript": true,
      "license": "MIT",
      "optional": true,
      "os": [
        "darwin"
      ],
      "engines": {
        "node": "^8.16.0 || ^10.6.0 || >=11.0.0"
      }
    },
    "node_modules/internmap": {
      "version": "2.0.3",
      "resolved": "https://registry.npmjs.org/internmap/-/internmap-2.0.3.tgz",
      "integrity": "sha512-5Hh7Y1wQbvY5ooGgPbDaL5iYLAPzMTUrjMulskHLH6wnv/A+1q5rgEaiuqEjB+oxGXIVZs1FF+R/KPN3ZSQYYg==",
      "license": "ISC",
      "engines": {
        "node": ">=12"
      }
    },
    "node_modules/js-tokens": {
      "version": "4.0.0",
      "resolved": "https://registry.npmjs.org/js-tokens/-/js-tokens-4.0.0.tgz",
      "integrity": "sha512-RdJUflcE3cUzKiMqQgsCu06FPu9UdIJO0beYbPhHN4k6apgJtifcoCtT9bcxOpYBtpD2kCM6Sbzg4CausW/PKQ==",
      "license": "MIT"
    },
    "node_modules/lodash": {
      "version": "4.18.1",
      "resolved": "https://registry.npmjs.org/lodash/-/lodash-4.18.1.tgz",
      "integrity": "sha512-dMInicTPVE8d1e5otfwmmjlxkZoUpiVLwyeTdUsi/Caj/gfzzblBcCE5sRHV/AsjuCmxWrte2TNGSYuCeCq+0Q==",
      "license": "MIT"
    },
    "node_modules/loose-envify": {
      "version": "1.4.0",
      "resolved": "https://registry.npmjs.org/loose-envify/-/loose-envify-1.4.0.tgz",
      "integrity": "sha512-lyuxPGr/Wfhrlem2CL/UcnUc1zcqKAImBDzukY7Y5F/yQiNdko6+fRLevlw1HgMySw7f611UIY408EtxRSoK3Q==",
      "license": "MIT",
      "dependencies": {
        "js-tokens": "^3.0.0 || ^4.0.0"
      },
      "bin": {
        "loose-envify": "cli.js"
      }
    },
    "node_modules/lucide-react": {
      "version": "0.468.0",
      "resolved": "https://registry.npmjs.org/lucide-react/-/lucide-react-0.468.0.tgz",
      "integrity": "sha512-6koYRhnM2N0GGZIdXzSeiNwguv1gt/FAjZOiPl76roBi3xKEXa4WmfpxgQwTTL4KipXjefrnf3oV4IsYhi4JFA==",
      "license": "ISC",
      "peerDependencies": {
        "react": "^16.5.1 || ^17.0.0 || ^18.0.0 || ^19.0.0-rc"
      }
    },
    "node_modules/nanoid": {
      "version": "3.3.20",
      "resolved": "https://registry.npmjs.org/nanoid/-/nanoid-3.3.20.tgz",
      "integrity": "sha512-uKdg2G3GNCKQn9byYOpxbGqrT2fGO5KRt5J/8b3pok8rT6qxGWF6hxMyJiEYtAf+FVyYuD9hRaDqX5uPFYJ4ZQ==",
      "dev": true,
      "funding": [
        {
          "type": "github",
          "url": "https://github.com/sponsors/ai"
        }
      ],
      "license": "MIT",
      "bin": {
        "nanoid": "bin/nanoid.cjs"
      },
      "engines": {
        "node": "^10 || ^12 || ^13.7 || ^14 || >=15.0.1"
      }
    },
    "node_modules/object-assign": {
      "version": "4.1.1",
      "resolved": "https://registry.npmjs.org/object-assign/-/object-assign-4.1.1.tgz",
      "integrity": "sha512-rJgTQnkUnH1sFw8yT6VSU3zD3sWmu6sZhIseY8VX+GRu3P6F7Fu+JNDoXfklElbLJSnc3FUQHVe4cU5hj+BcUg==",
      "license": "MIT",
      "engines": {
        "node": ">=0.10.0"
      }
    },
    "node_modules/picocolors": {
      "version": "1.1.1",
      "resolved": "https://registry.npmjs.org/picocolors/-/picocolors-1.1.1.tgz",
      "integrity": "sha512-xceH2snhtb5M9liqDsmEw56le376mTZkEX/jEb/RxNFyegNul7eNslCXP9FDj/Lcu0X8KEyMceP2ntpaHrDEVA==",
      "dev": true,
      "license": "ISC"
    },
    "node_modules/picomatch": {
      "version": "4.0.7",
      "resolved": "https://registry.npmjs.org/picomatch/-/picomatch-4.0.7.tgz",
      "integrity": "sha512-qcJu88Q2IWqJsDD529JKMdwGm/dvInW4HvQnRwiH9JtihJvzGOscDtHE3x1pBKeUOTysQ8kVmLnJ2kJu7yhcGA==",
      "dev": true,
      "license": "MIT",
      "engines": {
        "node": ">=12"
      },
      "funding": {
        "url": "https://github.com/sponsors/jonschlinkert"
      }
    },
    "node_modules/postcss": {
      "version": "8.5.33",
      "resolved": "https://registry.npmjs.org/postcss/-/postcss-8.5.33.tgz",
      "integrity": "sha512-RVHEU9/Pp1Fnjr/MpAJsZoADukCKhfIi15OunEYiGktIkYLkPVvC1sioWolGDS7XByMTx9m/IGbro0Js13zhnQ==",
      "dev": true,
      "funding": [
        {
          "type": "opencollective",
          "url": "https://opencollective.com/postcss/"
        },
        {
          "type": "tidelift",
          "url": "https://tidelift.com/funding/github/npm/postcss"
        },
        {
          "type": "github",
          "url": "https://github.com/sponsors/ai"
        }
      ],
      "license": "MIT",
      "dependencies": {
        "nanoid": "^3.3.20",
        "picocolors": "^1.1.1",
        "source-map-js": "^1.2.2"
      },
      "engines": {
        "node": "^10 || ^12 || >=14"
      }
    },
    "node_modules/prop-types": {
      "version": "15.8.1",
      "resolved": "https://registry.npmjs.org/prop-types/-/prop-types-15.8.1.tgz",
      "integrity": "sha512-oj87CgZICdulUohogVAR7AjlC0327U4el4L6eAvOqCeudMDVU0NThNaV+b9Df4dXgSP1gXMTnPdhfe/2qDH5cg==",
      "license": "MIT",
      "dependencies": {
        "loose-envify": "^1.4.0",
        "object-assign": "^4.1.1",
        "react-is": "^16.13.1"
      }
    },
    "node_modules/prop-types/node_modules/react-is": {
      "version": "16.13.1",
      "resolved": "https://registry.npmjs.org/react-is/-/react-is-16.13.1.tgz",
      "integrity": "sha512-24e6ynE2H+OKt4kqsOvNd8kBpV65zoxbA4BVsEOB3ARVWQki/DHzaUoC5KuON/BiccDaCCTZBuOcfZs70kR8bQ==",
      "license": "MIT"
    },
    "node_modules/react": {
      "version": "18.3.1",
      "resolved": "https://registry.npmjs.org/react/-/react-18.3.1.tgz",
      "integrity": "sha512-wS+hAgJShR0KhEvPJArfuPVN1+Hz1t0Y6n5jLrGQbkb4urgPE/0Rve+1kMB1v/oWgHgm4WIcV+i7F2pTVj+2iQ==",
      "license": "MIT",
      "dependencies": {
        "loose-envify": "^1.1.0"
      },
      "engines": {
        "node": ">=0.10.0"
      }
    },
    "node_modules/react-dom": {
      "version": "18.3.1",
      "resolved": "https://registry.npmjs.org/react-dom/-/react-dom-18.3.1.tgz",
      "integrity": "sha512-5m4nQKp+rZRb09LNH59GM4BxTh9251/ylbKIbpe7TpGxfJ+9kv6BLkLBXIjjspbgbnIBNqlI23tRnTWT0snUIw==",
      "license": "MIT",
      "dependencies": {
        "loose-envify": "^1.1.0",
        "scheduler": "^0.23.2"
      },
      "peerDependencies": {
        "react": "^18.3.1"
      }
    },
    "node_modules/react-is": {
      "version": "18.3.1",
      "resolved": "https://registry.npmjs.org/react-is/-/react-is-18.3.1.tgz",
      "integrity": "sha512-/LLMVyas0ljjAtoYiPqYiL8VWXzUUdThrmU5+n20DZv+a+ClRoevUzw5JxU+Ieh5/c87ytoTBV9G1FiKfNJdmg==",
      "license": "MIT"
    },
    "node_modules/react-smooth": {
      "version": "4.0.4",
      "resolved": "https://registry.npmjs.org/react-smooth/-/react-smooth-4.0.4.tgz",
      "integrity": "sha512-gnGKTpYwqL0Iii09gHobNolvX4Kiq4PKx6eWBCYYix+8cdw+cGo3do906l1NBPKkSWx1DghC1dlWG9L2uGd61Q==",
      "license": "MIT",
      "dependencies": {
        "fast-equals": "^5.0.1",
        "prop-types": "^15.8.1",
        "react-transition-group": "^4.4.5"
      },
      "peerDependencies": {
        "react": "^16.8.0 || ^17.0.0 || ^18.0.0 || ^19.0.0",
        "react-dom": "^16.8.0 || ^17.0.0 || ^18.0.0 || ^19.0.0"
      }
    },
    "node_modules/react-transition-group": {
      "version": "4.4.5",
      "resolved": "https://registry.npmjs.org/react-transition-group/-/react-transition-group-4.4.5.tgz",
      "integrity": "sha512-pZcd1MCJoiKiBR2NRxeCRg13uCXbydPnmB4EOeRrY7480qNWO8IIgQG6zlDkm6uRMsURXPuKq0GWtiM59a5Q6g==",
      "license": "BSD-3-Clause",
      "dependencies": {
        "@babel/runtime": "^7.5.5",
        "dom-helpers": "^5.0.1",
        "loose-envify": "^1.4.0",
        "prop-types": "^15.6.2"
      },
      "peerDependencies": {
        "react": ">=16.6.0",
        "react-dom": ">=16.6.0"
      }
    },
    "node_modules/recharts": {
      "version": "2.15.1",
      "resolved": "https://registry.npmjs.org/recharts/-/recharts-2.15.1.tgz",
      "integrity": "sha512-v8PUTUlyiDe56qUj82w/EDVuzEFXwEHp9/xOowGAZwfLjB9uAy3GllQVIYMWF6nU+qibx85WF75zD7AjqoT54Q==",
      "deprecated": "1.x and 2.x branches are no longer active. Bump to Recharts v3 to receive latest features and bugfixes. See https://github.com/recharts/recharts/wiki/3.0-migration-guide",
      "license": "MIT",
      "dependencies": {
        "clsx": "^2.0.0",
        "eventemitter3": "^4.0.1",
        "lodash": "^4.17.21",
        "react-is": "^18.3.1",
        "react-smooth": "^4.0.4",
        "recharts-scale": "^0.4.4",
        "tiny-invariant": "^1.3.1",
        "victory-vendor": "^36.6.8"
      },
      "engines": {
        "node": ">=14"
      },
      "peerDependencies": {
        "react": "^16.0.0 || ^17.0.0 || ^18.0.0 || ^19.0.0",
        "react-dom": "^16.0.0 || ^17.0.0 || ^18.0.0 || ^19.0.0"
      }
    },
    "node_modules/recharts-scale": {
      "version": "0.4.5",
      "resolved": "https://registry.npmjs.org/recharts-scale/-/recharts-scale-0.4.5.tgz",
      "integrity": "sha512-kivNFO+0OcUNu7jQquLXAxz1FIwZj8nrj+YkOKc5694NbjCvcT6aSZiIzNzd2Kul4o4rTto8QVR9lMNtxD4G1w==",
      "license": "MIT",
      "dependencies": {
        "decimal.js-light": "^2.4.1"
      }
    },
    "node_modules/rollup": {
      "version": "4.68.4",
      "resolved": "https://registry.npmjs.org/rollup/-/rollup-4.68.4.tgz",
      "integrity": "sha512-5acdO1/M9urvHQuZVkoOt8JWQH6XxCnFnox1qodE39qkXaML67S2E7MhHDgx3pQYycM1A5dRJwahYMDLO9a3Yg==",
      "dev": true,
      "license": "MIT",
      "dependencies": {
        "@types/estree": "^1.0.10"
      },
      "bin": {
        "rollup": "dist/bin/rollup"
      },
      "engines": {
        "node": ">=18.0.0",
        "npm": ">=8.0.0"
      },
      "optionalDependencies": {
        "@rollup/rollup-android-arm-eabi": "4.68.4",
        "@rollup/rollup-android-arm64": "4.68.4",
        "@rollup/rollup-android-x64": "4.68.4",
        "@rollup/rollup-darwin-arm64": "4.68.4",
        "@rollup/rollup-darwin-x64": "4.68.4",
        "@rollup/rollup-freebsd-arm64": "4.68.4",
        "@rollup/rollup-freebsd-x64": "4.68.4",
        "@rollup/rollup-linux-arm-gnueabihf": "4.68.4",
        "@rollup/rollup-linux-arm-musleabihf": "4.68.4",
        "@rollup/rollup-linux-arm64-gnu": "4.68.4",
        "@rollup/rollup-linux-arm64-musl": "4.68.4",
        "@rollup/rollup-linux-loong64-gnu": "4.68.4",
        "@rollup/rollup-linux-loong64-musl": "4.68.4",
        "@rollup/rollup-linux-ppc64-gnu": "4.68.4",
        "@rollup/rollup-linux-ppc64-musl": "4.68.4",
        "@rollup/rollup-linux-riscv64-gnu": "4.68.4",
        "@rollup/rollup-linux-riscv64-musl": "4.68.4",
        "@rollup/rollup-linux-s390x-gnu": "4.68.4",
        "@rollup/rollup-linux-x64-gnu": "4.68.4",
        "@rollup/rollup-linux-x64-musl": "4.68.4",
        "@rollup/rollup-openbsd-x64": "4.68.4",
        "@rollup/rollup-openharmony-arm64": "4.68.4",
        "@rollup/rollup-win32-arm64-msvc": "4.68.4",
        "@rollup/rollup-win32-ia32-msvc": "4.68.4",
        "@rollup/rollup-win32-x64-gnu": "4.68.4",
        "@rollup/rollup-win32-x64-msvc": "4.68.4",
        "fsevents": "~2.3.2"
      }
    },
    "node_modules/scheduler": {
      "version": "0.23.2",
      "resolved": "https://registry.npmjs.org/scheduler/-/scheduler-0.23.2.tgz",
      "integrity": "sha512-UOShsPwz7NrMUqhR6t0hWjFduvOzbtv7toDH1/hIrfRNIDBnnBWd0CwJTGvTpngVlmwGCdP9/Zl/tVrDqcuYzQ==",
      "license": "MIT",
      "dependencies": {
        "loose-envify": "^1.1.0"
      }
    },
    "node_modules/source-map-js": {
      "version": "1.2.2",
      "resolved": "https://registry.npmjs.org/source-map-js/-/source-map-js-1.2.2.tgz",
      "integrity": "sha512-KGj/8Y43x35aZVDtt+J4mK1hoLGHULMYfSkODJNQjNDC3oW1PqPoxMwo0pLUsWM/UEGzON/NxeHywEfNXNP3Vw==",
      "dev": true,
      "license": "BSD-3-Clause",
      "engines": {
        "node": ">=0.10.0"
      }
    },
    "node_modules/tiny-invariant": {
      "version": "1.3.3",
      "resolved": "https://registry.npmjs.org/tiny-invariant/-/tiny-invariant-1.3.3.tgz",
      "integrity": "sha512-+FbBPE1o9QAYvviau/qC5SE3caw21q3xkvWKBtja5vgqOWIHHJ3ioaq1VPfn/Szqctz2bU/oYeKd9/z5BL+PVg==",
      "license": "MIT"
    },
    "node_modules/tinyglobby": {
      "version": "0.2.17",
      "resolved": "https://registry.npmjs.org/tinyglobby/-/tinyglobby-0.2.17.tgz",
      "integrity": "sha512-wXR/dYpcqKmfWpEdZjiKJOwCNFndD0DMnrW/cYjVGttEkBfVgcLFHoNrlj47mjOVic9yyNu65alsgF4NQyTa2g==",
      "dev": true,
      "license": "MIT",
      "dependencies": {
        "fdir": "^6.5.0",
        "picomatch": "^4.0.4"
      },
      "engines": {
        "node": ">=12.0.0"
      },
      "funding": {
        "url": "https://github.com/sponsors/SuperchupuDev"
      }
    },
    "node_modules/victory-vendor": {
      "version": "36.9.2",
      "resolved": "https://registry.npmjs.org/victory-vendor/-/victory-vendor-36.9.2.tgz",
      "integrity": "sha512-PnpQQMuxlwYdocC8fIJqVXvkeViHYzotI+NJrCuav0ZYFoq912ZHBk3mCeuj+5/VpodOjPe1z0Fk2ihgzlXqjQ==",
      "license": "MIT AND ISC",
      "dependencies": {
        "@types/d3-array": "^3.0.3",
        "@types/d3-ease": "^3.0.0",
        "@types/d3-interpolate": "^3.0.1",
        "@types/d3-scale": "^4.0.2",
        "@types/d3-shape": "^3.1.0",
        "@types/d3-time": "^3.0.0",
        "@types/d3-timer": "^3.0.0",
        "d3-array": "^3.1.6",
        "d3-ease": "^3.0.1",
        "d3-interpolate": "^3.0.1",
        "d3-scale": "^4.0.2",
        "d3-shape": "^3.1.0",
        "d3-time": "^3.0.0",
        "d3-timer": "^3.0.1"
      }
    },
    "node_modules/vite": {
      "version": "6.4.6",
      "resolved": "https://registry.npmjs.org/vite/-/vite-6.4.6.tgz",
      "integrity": "sha512-RtsraAwEG68idOA6iUOoIpOlcSKROnf815aIq9qHTSrDNpLoBrBa12suyfcEd8qn0xwOVQI1Yhm1GbmTjF600A==",
      "dev": true,
      "license": "MIT",
      "dependencies": {
        "esbuild": "^0.25.0",
        "fdir": "^6.4.4",
        "picomatch": "^4.0.2",
        "postcss": "^8.5.3",
        "rollup": "^4.34.9",
        "tinyglobby": "^0.2.13"
      },
      "bin": {
        "vite": "bin/vite.js"
      },
      "engines": {
        "node": "^18.0.0 || ^20.0.0 || >=22.0.0"
      },
      "funding": {
        "url": "https://github.com/vitejs/vite?sponsor=1"
      },
      "optionalDependencies": {
        "fsevents": "~2.3.3"
      },
      "peerDependencies": {
        "@types/node": "^18.0.0 || ^20.0.0 || >=22.0.0",
        "jiti": ">=1.21.0",
        "less": "*",
        "lightningcss": "^1.21.0",
        "sass": "*",
        "sass-embedded": "*",
        "stylus": "*",
        "sugarss": "*",
        "terser": "^5.16.0",
        "tsx": "^4.8.1",
        "yaml": "^2.4.2"
      },
      "peerDependenciesMeta": {
        "@types/node": {
          "optional": true
        },
        "jiti": {
          "optional": true
        },
        "less": {
          "optional": true
        },
        "lightningcss": {
          "optional": true
        },
        "sass": {
          "optional": true
        },
        "sass-embedded": {
          "optional": true
        },
        "stylus": {
          "optional": true
        },
        "sugarss": {
          "optional": true
        },
        "terser": {
          "optional": true
        },
        "tsx": {
          "optional": true
        },
        "yaml": {
          "optional": true
        }
      }
    }
  }
}

````

## frontend/package.json

SHA-256: `d489fe8700ded3a1c5a05c9afe1c45d6f04dc1dae19931b482bac68767403432`

````json
{
  "name": "residential-market-lab",
  "version": "1.0.0",
  "private": true,
  "type": "module",
  "scripts": {
    "dev": "vite --host 127.0.0.1",
    "build": "vite build",
    "preview": "vite preview --host 127.0.0.1",
    "test": "node --test src/*.test.js"
  },
  "dependencies": {
    "lucide-react": "0.468.0",
    "react": "18.3.1",
    "react-dom": "18.3.1",
    "recharts": "2.15.1"
  },
  "devDependencies": {
    "vite": "6.4.6"
  }
}

````

## frontend/public/config.js

SHA-256: `2ccf3fea030c22826f47142d1972778ccbe0626847d0e40636b093521c4637fd`

````javascript
window.MARKET_API_URL = ['localhost', '127.0.0.1', '[::1]'].includes(window.location.hostname)
  ? '' : 'https://residential-market-api.vercel.app';

````

## frontend/src/ChartPanel.jsx

SHA-256: `151c3523c88a4c946e94f865044ea27ded7b5d1f9ebf3eeed573946da4245047`

````jsx
import React, {Component, Suspense, lazy} from 'react';
const Charts = lazy(() => import('./Charts.jsx'));

class ChartBoundary extends Component {
  state = {failed:false};
  static getDerivedStateFromError() { return {failed:true}; }
  render() {
    return this.state.failed ? <p role="status">Chưa tải được biểu đồ. Bạn vẫn có thể xem bảng số liệu bên dưới; tải lại trang để thử lại.</p> : this.props.children;
  }
}

export default function ChartPanel(props) {
  return <ChartBoundary><Suspense fallback={<p role="status">Đang tải biểu đồ…</p>}><Charts {...props}/></Suspense></ChartBoundary>;
}

````

## frontend/src/Charts.jsx

SHA-256: `0b56450e2cda553161640b5494b4d2a2d10d01af536b5ae2aae23400a749c8b9`

````jsx
import React from 'react';
import {ResponsiveContainer, LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, BarChart, Bar} from 'recharts';
const usd = n => new Intl.NumberFormat('en-US',{style:'currency',currency:'USD',maximumFractionDigits:0}).format(n);
export default function Charts({kind,data}){
  return <ResponsiveContainer width="100%" height="100%">{kind==='yearly'?<LineChart data={data} margin={{top:15,right:15,bottom:5,left:25}}><CartesianGrid vertical={false} stroke="#e8efec"/><XAxis dataKey="year" tickLine={false} axisLine={false}/><YAxis tickFormatter={v=>`$${Math.round(v/1000)}k`} tickLine={false} axisLine={false}/><Tooltip formatter={v=>usd(v)}/><Line type="monotone" dataKey="median" name="Giá trung vị" stroke="#137b6b" strokeWidth={3} dot={{r:4}}/></LineChart>:<BarChart data={data} layout="vertical" margin={{left:30,right:20}}><CartesianGrid horizontal={false} stroke="#edf1ef"/><XAxis type="number" tickFormatter={v=>`${Math.round(v/1000)}k`}/><YAxis type="category" dataKey="feature" width={120} tick={{fontSize:11}}/><Tooltip formatter={v=>usd(v)}/><Bar dataKey="importance" name="Tăng MAE" fill="#167d6c" radius={[0,4,4,0]}/></BarChart>}</ResponsiveContainer>;
}

````

## frontend/src/api.js

SHA-256: `43578c175a55e311b86251fd140e3347b2644e18094a5804318be8747c0c26ec`

````javascript
const numeric = value => typeof value === 'number' && Number.isFinite(value);
const interval = value => value && numeric(value.lower) && numeric(value.upper) && value.lower >= 0 && value.upper >= value.lower;

export function resolveApi({hostname, configured, environment}) {
  const local = ['localhost', '127.0.0.1', '[::1]', '::1'].includes(hostname);
  return (environment || configured || (local ? 'http://127.0.0.1:8000' : '')).replace(/\/$/, '');
}

export function validPrediction(value) {
  return value && numeric(value.prediction) && value.prediction >= 0 && interval(value) &&
    Array.isArray(value.warnings) && value.warnings.every(item => typeof item === 'string') &&
    (value.cqr == null || interval(value.cqr)) &&
    (value.explanation == null || (Array.isArray(value.explanation.features) &&
      value.explanation.features.every(item => typeof item.feature === 'string' && numeric(item.contribution))));
}

export async function requestJSON(url, {signal, ...options} = {}, timeout = 30000) {
  const controller = new AbortController();
  const abort = () => controller.abort();
  if (signal?.aborted) controller.abort();
  signal?.addEventListener('abort', abort, {once:true});
  const timer = setTimeout(abort, timeout);
  try {
    const response = await fetch(url, {...options, signal:controller.signal});
    const body = await response.json().catch(() => null);
    if (!response.ok) {
      throw new Error(typeof body?.detail === 'string' ? body.detail :
        response.status === 422 ? 'Vui lòng kiểm tra lại các trường đã nhập.' : 'Máy chủ chưa xử lý được yêu cầu. Vui lòng thử lại.');
    }
    if (!body) throw new Error('Máy chủ trả dữ liệu chưa hợp lệ. Vui lòng thử lại.');
    return body;
  } catch (error) {
    if (signal?.aborted) throw new DOMException('Request cancelled', 'AbortError');
    if (controller.signal.aborted) throw new Error('Máy chủ phản hồi quá lâu. Vui lòng thử lại.');
    if (error instanceof TypeError) throw new Error('Không thể kết nối tới máy chủ. Vui lòng thử lại.');
    throw error;
  } finally {
    clearTimeout(timer);
    signal?.removeEventListener('abort', abort);
  }
}

````

## frontend/src/api.test.js

SHA-256: `f20d4f5f852fe76e604f23952c4429f776fe4f92883d2020100cf9fba9e0ea6b`

````javascript
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {requestJSON, resolveApi, validPrediction} from './api.js';

test('API selection supports local development and explicit environment override', () => {
  assert.equal(resolveApi({hostname:'localhost', configured:''}), 'http://127.0.0.1:8000');
  assert.equal(resolveApi({hostname:'site', configured:'https://prod/', environment:'https://preview/'}), 'https://preview');
});
test('malformed or nonfinite predictions do not reach rendering', () => {
  const response={prediction:10, lower:0, upper:20, cqr:null, explanation:null, warnings:[]};
  assert.ok(validPrediction(response));
  assert.ok(!validPrediction({...response, prediction:NaN}));
  assert.ok(!validPrediction({...response, cqr:{lower:3,upper:2}}));
});
test('HTTP failures, cancellation and timeout produce useful errors', async t => {
  const original=globalThis.fetch;
  t.after(()=>{globalThis.fetch=original});
  globalThis.fetch=async()=>({ok:false,status:502,json:async()=>{throw new SyntaxError('HTML gateway page')}});
  await assert.rejects(requestJSON('/'),/Máy chủ chưa xử lý/);
  globalThis.fetch=async()=>({ok:false,status:422,json:async()=>({detail:'Năm xây dựng không hợp lệ.'})});
  await assert.rejects(requestJSON('/'),/Năm xây dựng/);
  globalThis.fetch=async(_url,{signal})=>new Promise((_resolve,reject)=>{
    const abort=()=>reject(new DOMException('aborted','AbortError'));
    if(signal.aborted)abort();else signal.addEventListener('abort',abort,{once:true});
  });
  await assert.rejects(requestJSON('/',{},5),/phản hồi quá lâu/);
  const controller=new AbortController();
  const request=requestJSON('/',{signal:controller.signal}); controller.abort();
  await assert.rejects(request,{name:'AbortError'});
});

````

## frontend/src/main.jsx

SHA-256: `739305684d57b2235398d607bf186093abc752cc23fa442e77efb4c41f5e6089`

````jsx
import React, {useEffect, useState, useRef, useCallback} from 'react';
import {createRoot} from 'react-dom/client';
import {ArrowRight, BarChart3, Building2, CircleHelp, Compass, MapPin, ShieldCheck, Sparkles, TrendingUp} from 'lucide-react';
import ChartPanel from './ChartPanel.jsx';
import {requestJSON, resolveApi, validPrediction} from './api.js';
import './style.css';
import {presets, applyPreset, comparePredictions} from './scenarios.js';

const API = resolveApi({hostname:window.location.hostname, configured:window.MARKET_API_URL, environment:import.meta.env.VITE_API_URL});
const usd = n => new Intl.NumberFormat('en-US', {style:'currency',currency:'USD',maximumFractionDigits:0}).format(n);
const number = n => new Intl.NumberFormat('en-US', {maximumFractionDigits:0}).format(n);
const pct = n => `${(n*100).toFixed(1)}%`;
const labels = {living_area:'Diện tích sử dụng',lot_area:'Diện tích đất',bedrooms:'Phòng ngủ',bathrooms:'Phòng tắm',year_built:'Năm xây dựng',sale_year:'Năm giao dịch',location:'Khu vực',house_age:'Tuổi nhà'};
const init = {living_area:1800,lot_area:8000,bedrooms:3,bathrooms:2,year_built:1970,sale_year:2010,location:''};

function App(){
  const [market,setMarket]=useState('ames'), [data,setData]=useState(null), [loadError,setLoadError]=useState(''), [tab,setTab]=useState('predict');
  const [form,setForm]=useState(init), [result,setResult]=useState(null), [error,setError]=useState(''), [busy,setBusy]=useState(false);
  const [reference,setReference]=useState(null), [preset,setPreset]=useState('balanced'), [showInsight,setShowInsight]=useState(false), [reload,setReload]=useState(0);
  const requestId = useRef(0), resultRef = useRef(null), predictionController = useRef(null);
  const cancelPrediction = useCallback(() => {requestId.current++; predictionController.current?.abort(); setBusy(false)},[]);
  useEffect(()=>()=>{requestId.current++; predictionController.current?.abort()},[]);
  useEffect(()=>{if(result && tab==='predict') resultRef.current?.focus()},[result,tab]);
  useEffect(()=>{
    const controller=new AbortController(); cancelPrediction(); setReference(null); setPreset('balanced'); setShowInsight(false); setData(null); setResult(null); setError(''); setLoadError('');
    if(!API){setLoadError('Chưa cấu hình địa chỉ API. Hãy đặt MARKET_API_URL trong config.js.');return ()=>controller.abort()}
    requestJSON(`${API}/api/markets/${market}`,{signal:controller.signal}).then(v=>{if(controller.signal.aborted)return;setData(v);setForm({...init,sale_year:v.metrics.year_max,location:v.metrics.locations[0]})}).catch(e=>{if(e.name!=='AbortError')setLoadError('Không kết nối được backend. Vui lòng thử lại sau; máy chủ có thể đang khởi động.')});
    return ()=>controller.abort();
  },[market,reload,cancelPrediction]);
  const m=data?.metrics;
  const navigate = target => {setTab(target); (document.getElementById('workspace') || document.getElementById('selection'))?.scrollIntoView({behavior:window.matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth'})};
  const update = e => {cancelPrediction(); setPreset(null); const {name,value}=e.target;setForm(v=>({...v,[name]:value}));setResult(null);setError('')};
  const choosePreset = id => {cancelPrediction(); setForm(v=>applyPreset(v,id)); setPreset(id); setResult(null); setError('')};
  const comparison = comparePredictions(reference?.result, result);
  async function predict(e){
    e.preventDefault(); setError('');setResult(null);
    if(Number(form.year_built)>Number(form.sale_year)){setError('Năm xây dựng phải trước hoặc bằng năm giao dịch.');return}
    cancelPrediction();
    const controller=new AbortController(); predictionController.current=controller;
    const id=requestId.current; setBusy(true);
    try {const body={...form,market}; for(const key of ['living_area','lot_area','bedrooms','bathrooms','year_built','sale_year'])body[key]=Number(body[key]);
      const prediction=await requestJSON(`${API}/api/predict`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body),signal:controller.signal});
      if(!validPrediction(prediction))throw new Error('Kết quả dự đoán chưa hợp lệ. Vui lòng thử lại.');
      if(id===requestId.current)setResult(prediction);
    } catch(err){if(id===requestId.current && err.name!=='AbortError')setError(err.message || 'Không thể kết nối tới máy chủ.')} finally{if(id===requestId.current)setBusy(false)}
  }
  return <div className="shell">
    <aside className="sidebar"><div className="brand"><div className="brand-icon"><Building2 size={20}/></div><div><strong>Market Lab</strong><small>RESIDENTIAL RESEARCH</small></div></div><div className="side-label">KHÔNG GIAN NGHIÊN CỨU</div><button aria-label="Tổng quan và dự đoán" title="Tổng quan" className={`side-link ${tab==='predict'?'active':''}`} onClick={()=>navigate('predict')}><Compass size={18}/> Tổng quan <span>01</span></button><button aria-label="Thị trường" title="Thị trường" className={`side-link ${tab==='market'?'active':''}`} onClick={()=>navigate('market')}><TrendingUp size={18}/> Thị trường <span>02</span></button><button aria-label="Mô hình và sai số" title="Mô hình và sai số" className={`side-link ${tab==='models'?'active':''}`} onClick={()=>navigate('models')}><BarChart3 size={18}/> Mô hình <span>03</span></button><div className="side-bottom"><div className="side-icon"><ShieldCheck size={19}/></div><strong>Dữ liệu có bối cảnh</strong><p>Một góc nhìn học thuật về thị trường nhà ở Hoa Kỳ.</p><span>ML FINAL PROJECT · 2026</span></div></aside>
    <main><header className="topbar"><div className="crumb">DỰ ÁN MÁY HỌC <span>/</span> <b>PHÂN TÍCH BẤT ĐỘNG SẢN</b></div><span className="top-note"><span className="dot"/> HISTORICAL DATA</span></header>
      <div className="content"><section className="hero"><div><div className="eyebrow light"><span/> REAL ESTATE INTELLIGENCE</div><h1>Hiểu thị trường.<br/><em>Dự đoán giá trị.</em></h1><p>Khám phá dữ liệu giao dịch nhà ở, tìm hiểu mô hình và ước lượng giá trong bối cảnh lịch sử.</p><button className="hero-btn" onClick={()=>navigate('predict')}>Bắt đầu khám phá <ArrowRight size={17}/></button></div><div className="hero-art" aria-hidden="true"><div className="art-caption">DATA TELLS<br/><i>A STORY.</i></div><div className="art-orbit orbit-one"/><div className="art-orbit orbit-two"/><div className="art-house"><span className="roof"/><span className="house-body"><span/><span/><span/></span></div><div className="art-tag"><span>◼</span> RESIDENTIAL / USA<br/><b>MARKET<br/>ANALYSIS</b></div><div className="art-index">01 — 03</div></div></section>
      <section id="selection" className="selection"><div><div className="eyebrow dark"><span/> BỘ DỮ LIỆU</div><h2>Chọn thị trường</h2><p>Mỗi thị trường được huấn luyện và đánh giá riêng biệt.</p></div><div className="market-switch" role="group" aria-label="Chọn thị trường"><button className={market==='ames'?'selected':''} aria-pressed={market==='ames'} onClick={()=>setMarket('ames')}><MapPin size={16}/><span><strong>Ames</strong><small>Iowa</small></span></button><button className={market==='king_county'?'selected':''} aria-pressed={market==='king_county'} onClick={()=>setMarket('king_county')}><MapPin size={16}/><span><strong>King County</strong><small>Washington</small></span></button></div></section>
      {loadError?<div className="notice error" role="alert">{loadError} <button className="retry" type="button" onClick={()=>setReload(n=>n+1)}>Thử lại</button></div>:!data?<div className="notice" role="status">Đang tải dữ liệu và mô hình…</div>:<><section className="metrics" aria-label="Chỉ số kiểm thử"><Metric label="GIAO DỊCH" value={number(m.rows)} note={`${m.year_min} — ${m.year_max}`}/><Metric label="MAE KIỂM THỬ" value={usd(m.mae)} note="Sai số tuyệt đối trung bình"/><Metric label="RMSE KIỂM THỬ" value={usd(m.rmse)} note="Nhạy với sai số lớn"/><Metric label="R² KIỂM THỬ" value={m.r2.toFixed(3)} note="Mức độ phù hợp của mô hình"/></section>
      <section id="workspace" className="workspace"><div className="section-head"><div><div className="eyebrow dark"><span/> PHÂN TÍCH & DỰ ĐOÁN</div><h2>Khám phá dữ liệu</h2></div><span className="dataset"><MapPin size={14}/> {data.name} · {m.year_min}–{m.year_max}</span></div><div className="tabs" role="group" aria-label="Nội dung phân tích">{[['predict','Ước lượng giá'],['market','Thị trường'],['models','Mô hình & sai số'],['method','Phương pháp']].map(([k,v])=><button key={k} aria-pressed={tab===k} className={tab===k?'current':''} onClick={()=>setTab(k)}>{v}</button>)}</div>
      {tab==='predict' && <><div className="lab-intro"><div><span className="lab-index">THE INTERACTIVE LAB <span> / 01</span></span><h3>Nếu ngôi nhà thay đổi,<br/><em>giá dự đoán sẽ ra sao?</em></h3><p>Chọn một mẫu nhà, điều chỉnh theo ý bạn và so sánh hai phương án với cùng một mô hình.</p><div className="lab-steps"><span><b>1</b> Chọn mẫu</span><i/><span><b>2</b> Điều chỉnh</span><i/><span><b>3</b> So sánh</span></div></div><div className="blueprint" aria-hidden="true"><div className="blueprint-label">PROPERTY STUDY <span>01 / 03</span></div><div className="blueprint-house"><div className="blueprint-roof"/><div className="blueprint-body"><span/><span/><span/></div><div className="blueprint-ground"/></div><div className="blueprint-stats"><span>DIỆN TÍCH SỬ DỤNG<strong>{number(Number(form.living_area)||0)} <small>ft²</small></strong></span><span>PHÒNG NGỦ<strong>{form.bedrooms}</strong></span></div></div></div>
      <div className="prediction-layout"><div className="panel form-panel"><div className="panel-heading"><div><span className="kicker">01 / PROPERTY DETAILS</span><h3>Thông tin bất động sản</h3><p>Nhập các đặc điểm trong phạm vi dữ liệu lịch sử.</p></div><div className="small-icon"><Building2 size={20}/></div></div><form onSubmit={predict}><div className="preset-heading"><div><span className="kicker">BẮT ĐẦU TỪ MỘT Ý TƯỞNG</span><p>Chọn mẫu để điền nhanh, sau đó tự điều chỉnh.</p></div><span className="preset-note">KHÔNG CÓ ĐÁP ÁN ĐÚNG</span></div><div className="preset-grid" role="group" aria-label="Chọn mẫu nhà">{presets.map((item,index)=><button type="button" key={item.id} aria-pressed={preset===item.id} className={`preset-card ${preset===item.id?'chosen':''}`} onClick={()=>choosePreset(item.id)}><span className="preset-number">0{index+1}</span><strong>{item.name}</strong><small>{item.description}</small><span className="preset-size">{number(item.living_area)} ft² <ArrowRight size={14}/></span></button>)}</div><div className="form-grid"><Field label="Diện tích sử dụng" unit="ft²"><input name="living_area" type="number" min="300" max="15000" step="any" value={form.living_area} onChange={update} required/></Field><div className="range-field"><div><label htmlFor="living-range">Thử thay đổi diện tích sử dụng</label><strong>{number(Number(form.living_area)||0)} ft²</strong></div><input id="living-range" aria-label="Điều chỉnh diện tích sử dụng" name="living_area" type="range" min="300" max="15000" step="any" value={form.living_area} onChange={update}/><div className="range-ends"><span>300 ft²</span><span>15.000 ft²</span></div></div><Field label="Diện tích đất" unit="ft²"><input name="lot_area" type="number" min="300" max="2000000" step="any" value={form.lot_area} onChange={update} required/></Field><Field label="Số phòng ngủ"><input name="bedrooms" type="number" min="0" max="15" step="1" value={form.bedrooms} onChange={update} required/></Field><Field label={market==='ames'?'Phòng tắm đầy đủ':'Số phòng tắm'}><input name="bathrooms" type="number" min="0" max="10" step={market==='ames'?'1':'0.25'} value={form.bathrooms} onChange={update} required/></Field><Field label="Năm xây dựng"><input name="year_built" type="number" min="1800" max={form.sale_year} value={form.year_built} onChange={update} required/></Field><Field label="Năm giao dịch"><select name="sale_year" value={form.sale_year} onChange={update}>{Array.from({length:m.year_max-m.year_min+1},(_,i)=>m.year_min+i).map(y=><option key={y}>{y}</option>)}</select></Field><Field label="Khu vực / mã ZIP" wide><select name="location" value={form.location} onChange={update}>{m.locations.map(x=><option key={x} value={x}>{x.replaceAll('_',' ')}</option>)}</select></Field></div><div className="form-hint"><CircleHelp size={15}/> 1 ft² ≈ 0,093 m². Giá được thể hiện bằng USD lịch sử.</div>{error&&<div className="notice error" role="alert">{error}</div>}<button className="submit" disabled={busy}>{busy?'Đang tính toán…':'Ước lượng giá'} {!busy&&<ArrowRight size={17}/>}</button></form></div>
        <div className="result-column"><div className="panel result-panel" aria-live="polite" tabIndex="-1" ref={resultRef}><div className="kicker">02 / MODEL ESTIMATE</div><div className="result-icon"><Sparkles size={23}/></div><h3>{result?'Kết quả ước lượng':'Bắt đầu với dữ liệu'}</h3><p>{result?'Giá dự đoán cho thông tin bạn đã nhập.':'Chọn thông số của căn nhà để xem ước lượng từ mô hình.'}</p>{result?<><div className="estimate">{usd(result.prediction)}</div><div className="interval"><span>KHOẢNG DỰ ĐOÁN 90%</span><strong>{usd(result.lower)} — {usd(result.upper)}</strong></div>{result.cqr&&<div className="interval"><span>KHOẢNG CQR 90% · THỬ NGHIỆM</span><strong>{usd(result.cqr.lower)} — {usd(result.cqr.upper)}</strong><p>Khoảng thích ứng theo căn nhà, có thể không chứa dự đoán điểm từ mô hình riêng; mức bao phủ không được bảo đảm cho từng căn hoặc từng phân khúc.</p></div>}{result.explanation&&<Explanation explanation={result.explanation}/>}{result.warnings.length>0&&<div className="notice warning" role="alert">Ngoài khoảng 1–99% dữ liệu huấn luyện: {result.warnings.map(k=>labels[k]).join(', ')}. Dự đoán có thể kém tin cậy.</div>}{comparison&&<div className="comparison"><span>SO VỚI PHƯƠNG ÁN ĐÃ GHIM</span><strong>{comparison.difference>=0?'+':'−'}{usd(Math.abs(comparison.difference))} {comparison.percent!==null&&<small>({comparison.percent>=0?'+':'−'}{Math.abs(comparison.percent*100).toFixed(1)}%)</small>}</strong><p>Chênh lệch giữa hai dự đoán, không chứng minh nguyên nhân.</p></div>}<button type="button" className="pin-button" onClick={()=>{setReference({result,form:{...form}});setResult(null)}}>{reference?'Ghim kết quả này thay thế':'Ghim để so sánh'} <ArrowRight size={15}/></button></>:<div className="placeholder"><span/><span/><span/></div>}{reference&&<div className="reference-card"><div><span>PHƯƠNG ÁN ĐÃ GHIM</span><strong>{usd(reference.result.prediction)}</strong><small>{number(Number(reference.form.living_area))} ft² · {reference.form.bedrooms} phòng ngủ</small></div><button type="button" aria-label="Bỏ phương án đã ghim" onClick={()=>setReference(null)}>Bỏ ghim</button></div>}<div className="result-foot"><ShieldCheck size={17}/><span>Khoảng dự đoán được hiệu chỉnh trên tập dữ liệu riêng, không bảo đảm đúng cho từng căn nhà.</span></div></div><div className="note-card"><div className="note-icon"><CircleHelp size={18}/></div><div><strong>Đọc kết quả trong bối cảnh</strong><p>Giao dịch {m.year_min}–{m.year_max} không phản ánh trực tiếp giá hiện tại. Trên 25% nhà có giá thực cao nhất trong tập kiểm thử, mô hình có xu hướng dự đoán thấp; độ bao phủ khoảng là {pct(data.segments[data.segments.length-1].coverage)}.</p><button type="button" className="text-link" onClick={()=>navigate('models')}>Xem phân tích sai số <ArrowRight size={14}/></button></div></div></div></div></>}
      {tab==='market' && <div className="two-col"><div className="panel chart-panel"><span className="kicker">MARKET OVERVIEW</span><h3>Giá giao dịch trung vị</h3><p>Mô tả các căn được bán theo năm, đơn vị USD.</p><div className="chart"><ChartPanel kind="yearly" data={data.yearly}/></div><details className="chart-data"><summary>Xem số liệu theo năm</summary><div className="table-wrap"><table><thead><tr><th>Năm</th><th>Số giao dịch</th><th>Giá trung vị</th></tr></thead><tbody>{data.yearly.map(r=><tr key={r.year}><td>{r.year}</td><td>{number(r.size)}</td><td>{usd(r.median)}</td></tr>)}</tbody></table></div></details><p className="footnote">Giá trung vị chưa điều chỉnh cơ cấu nhà và lạm phát. {market==='king_county' && 'King County chỉ bao phủ một phần của cả 2014 và 2015.'}</p></div><div className="panel insights"><span className="kicker">DATA PROFILE</span><h3>Bức tranh dữ liệu</h3><Info label="Giá trung vị toàn bộ" value={usd(m.median_price)}/><Info label="Dòng có năm xây sau năm bán" value={number(data.profile.built_after_sale)}/><Info label="Giá trị thiếu trong đầu vào" value={number(Object.values(data.profile.missing_features).reduce((a,b)=>a+b,0))}/><Info label="Giao dịch lặp mã căn nhà" value={market==='ames'?'Không có mã':number(data.profile.repeated_group_rows)}/><p className="footnote">Các giá trị bất thường được giữ lại để tránh tự suy đoán nguyên nhân.</p></div></div>}
      {tab==='models' && <><div className="panel"><span className="kicker">MODEL BENCHMARK · 5 FOLDS</span><h3>So sánh các mô hình</h3><p>Chọn mô hình theo RMSE trung bình trên tập huấn luyện.</p><div className="table-wrap"><table><thead><tr><th>Mô hình</th><th>RMSE CV</th><th>MAE CV</th><th>R² CV</th></tr></thead><tbody>{data.cv.map(r=><tr key={r.model}><td>{r.model}{r.model===m.model&&<span className="badge">ĐƯỢC CHỌN</span>}</td><td>{usd(r.cv_rmse)}</td><td>{usd(r.cv_mae)}</td><td>{r.cv_r2.toFixed(3)}</td></tr>)}</tbody></table></div></div><div className="two-col spaced"><div className="panel chart-panel"><span className="kicker">EXPLAINABILITY</span><h3>Đặc trưng ảnh hưởng</h3><p>Mức tăng MAE khi hoán vị đặc trưng, không phải quan hệ nhân quả.</p><div className="chart"><ChartPanel kind="importance" data={data.importance.map(x=>({...x,feature:labels[x.feature]}))}/></div><details className="chart-data"><summary>Xem số liệu đặc trưng</summary><div className="table-wrap"><table><thead><tr><th>Đặc trưng</th><th>Mức tăng MAE</th></tr></thead><tbody>{data.importance.map(x=><tr key={x.feature}><td>{labels[x.feature]}</td><td>{usd(x.importance)}</td></tr>)}</tbody></table></div></details></div><div className="panel insights"><span className="kicker">MODEL DIAGNOSTICS</span><h3>Đánh giá theo thời gian</h3><p>Thử nghiệm thăm dò: học từ các năm trước và kiểm tra năm {data.temporal.test_year}.</p><Info label="RMSE" value={usd(data.temporal.rmse)}/><Info label="MAE" value={usd(data.temporal.mae)}/><Info label="R²" value={data.temporal.r2.toFixed(3)}/><p className="footnote">Dữ liệu được dùng lại; đây không phải tập kiểm thử ngoài độc lập.</p></div></div>{data.cqr?.segments?.some(s=>s.segment==='high')&&<div className="panel spaced"><span className="kicker">UNCERTAINTY LAB · THỬ NGHIỆM</span><h3>So sánh khoảng dự đoán 90%</h3><p>So sánh trên tập kiểm thử cũ; nhóm giá cao được xác định bằng giá thực sau giao dịch.</p><div className="table-wrap"><table><thead><tr><th>Phương pháp</th><th>Bao phủ chung</th><th>Bao phủ nhóm giá cao</th><th>Độ rộng trung bình</th></tr></thead><tbody><tr><td>Split conformal</td><td>{pct(m.coverage)}</td><td>{pct(data.segments[data.segments.length-1].coverage)}</td><td>{Number.isFinite(m.interval_mean_width)?usd(m.interval_mean_width):'—'}</td></tr><tr><td>CQR</td><td>{pct(data.cqr.coverage)}</td><td>{pct(data.cqr.segments.find(s=>s.segment==='high').coverage)}</td><td>{usd(data.cqr.mean_width)}</td></tr></tbody></table></div><details className="chart-data"><summary>Xem đánh đổi ở từng phân khúc giá</summary><div className="table-wrap"><table><thead><tr><th>Phân khúc giá thực</th><th>Split conformal</th><th>CQR</th><th>Độ rộng CQR</th></tr></thead><tbody>{data.cqr.segments.map((segment,index)=><tr key={segment.segment}><td>{data.segments[index]?.segment || segment.segment}</td><td>{data.segments[index]?pct(data.segments[index].coverage):'—'}</td><td>{pct(segment.coverage)}</td><td>{usd(segment.mean_width)}</td></tr>)}</tbody></table></div></details><p className="footnote">Kết quả mang tính thăm dò, không bảo đảm độ bao phủ cho từng phân khúc. Khoảng CQR có thể không chứa dự đoán điểm từ mô hình riêng.</p></div>}<div className="discovery spaced"><div><span className="kicker">MỘT CÂU HỎI ĐỂ KHÁM PHÁ</span><h3>Khoảng dự đoán 90% có chính xác như nhau với nhà đắt tiền?</h3><p>Thử xem nhóm 25% căn có giá thực tế cao nhất trong tập kiểm thử.</p></div><div className="discovery-action">{showInsight?<div className="discovery-answer" role="status"><span>ĐỘ BAO PHỦ THỰC NGHIỆM</span><strong>{pct(data.segments[data.segments.length-1].coverage)}</strong><small>ở nhóm giá cao; độ bao phủ chung là {pct(m.coverage)}. Đây là kết quả trên dữ liệu kiểm thử, không bảo đảm cho từng nhóm.</small></div>:<button type="button" onClick={()=>setShowInsight(true)}>Khám phá câu trả lời <ArrowRight size={16}/></button>}</div></div><div className="panel spaced"><span className="kicker">ERROR ANALYSIS</span><h3>Sai số theo phân khúc giá</h3><p>Sai lệch = dự đoán − giá thực; phân khúc được xác định sau kiểm thử.</p><div className="table-wrap"><table><thead><tr><th>Phân khúc</th><th>Số căn</th><th>MAE</th><th>Sai lệch</th><th>Bao phủ</th></tr></thead><tbody>{data.segments.map(r=><tr key={r.segment}><td>{r.segment}</td><td>{number(r.count)}</td><td>{usd(r.mae)}</td><td>{usd(r.bias)}</td><td>{pct(r.coverage)}</td></tr>)}</tbody></table></div><p className="footnote">Bao phủ theo nhóm là kết quả thực nghiệm; mô hình không bảo đảm 90% cho từng phân khúc.</p></div></>}
      {tab==='method' && <div className="panel methodology"><span className="kicker">THE SCIENCE BEHIND THE NUMBERS</span><h3>Phương pháp & giới hạn</h3><div className="method-grid"><article><b>01</b><h4>Tách dữ liệu</h4><p>Tách huấn luyện, hiệu chỉnh và kiểm thử; King County được chia theo mã căn nhà để giảm rò rỉ.</p></article><article><b>02</b><h4>Huấn luyện</h4><p>So sánh median baseline, Ridge, Random Forest và XGBoost; biến mục tiêu được biến đổi log1p.</p></article><article><b>03</b><h4>Độ bất định</h4><p>Split conformal dùng sai số hiệu chỉnh để tạo khoảng dự đoán 90%. CQR thử nghiệm dùng hai mô hình phân vị và tập hiệu chỉnh riêng. Độ bao phủ split conformal quan sát: {pct(m.coverage)}.</p></article><article><b>04</b><h4>Giới hạn</h4><p>Dữ liệu cũ, một số đặc trưng chưa đầy đủ; sai lệch theo thời gian hoặc địa lý ảnh hưởng độ tin cậy.</p></article></div><div className="notice">Tính trao đổi giữa dữ liệu hiệu chỉnh và dữ liệu mới là giả định quan trọng. Độ bao phủ không bảo đảm cho từng căn hoặc từng phân khúc.</div></div>}
      </section></>}
      <footer><div><Building2 size={18}/> <strong>Market Lab</strong><span> · </span>Dự án môn Machine Learning</div><span>Dữ liệu lịch sử · Chỉ phục vụ học tập</span></footer></div></main></div>
}
function Explanation({explanation}){
  const features=[...explanation.features].sort((a,b)=>Math.abs(b.contribution)-Math.abs(a.contribution));
  return <details className="explanation"><summary>Vì sao mô hình đưa ra giá này?</summary><p>TreeSHAP phân bổ chênh lệch giữa dự đoán và giá trị tham chiếu trên thang log(1 + giá), không phải USD.</p><ul>{features.map(item=><li key={item.feature}><span>{labels[item.feature] || item.feature}</span><strong>{item.contribution>=0?'+':'−'}{Math.abs(item.contribution).toFixed(3)}</strong></li>)}</ul><p>Dấu +/− thể hiện hướng đóng góp vào dự đoán của mô hình, không chứng minh nguyên nhân. Tuổi nhà được tính từ năm xây và năm giao dịch.</p></details>
}
function Field({label,unit,wide,children}){return <label className={wide?'field wide':'field'}><span>{label} {unit&&<small>({unit})</small>}</span>{children}</label>}
function Metric({label,value,note}){return <div className="metric"><span>{label}</span><strong>{value}</strong><small>{note}</small></div>}
function Info({label,value}){return <div className="info-row"><span>{label}</span><strong>{value}</strong></div>}

createRoot(document.getElementById('root')).render(<App/>);

````

## frontend/src/scenarios.js

SHA-256: `7c4e3cfe8cd3136aeea8f9544b9a28c8b631d03e1ba282405b9d5f4690678edf`

````javascript
export const presets = [
  {id:'compact', name:'Gọn gàng', description:'Không gian vừa đủ', living_area:1000, lot_area:5000, bedrooms:2, bathrooms:1, year_built:1965},
  {id:'balanced', name:'Cân bằng', description:'Cho gia đình nhỏ', living_area:1800, lot_area:8000, bedrooms:3, bathrooms:2, year_built:1970},
  {id:'spacious', name:'Rộng rãi', description:'Thêm không gian sống', living_area:2600, lot_area:11000, bedrooms:4, bathrooms:3, year_built:1990}
];

export function applyPreset(form, id) {
  const preset = presets.find(item => item.id === id);
  if (!preset) return form;
  const {id: _id, name, description, ...values} = preset;
  return {...form, ...values};
}

export function comparePredictions(reference, current) {
  if (!reference || !current) return null;
  const difference = current.prediction - reference.prediction;
  return {difference, percent: reference.prediction > 0 ? difference / reference.prediction : null};
}

````

## frontend/src/scenarios.test.js

SHA-256: `ea312d0a95cf7bb5f3a85a4c5aba832d0d311812db1cb0d7df3954ed6205ae92`

````javascript
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {applyPreset, comparePredictions} from './scenarios.js';

test('preset keeps market-specific location and year', () => {
  const form = {location:'98001', sale_year:2015, living_area:1800};
  const next = applyPreset(form,'compact');
  assert.equal(next.location,'98001');
  assert.equal(next.sale_year,2015);
  assert.equal(next.living_area,1000);
  assert.equal(form.living_area,1800);
  assert.strictEqual(applyPreset(form,'missing'),form);
});
test('comparison reports direction and handles zero references', () => {
  assert.deepEqual(comparePredictions({prediction:100},{prediction:125}),{difference:25,percent:.25});
  assert.deepEqual(comparePredictions({prediction:0},{prediction:20}),{difference:20,percent:null});
  assert.equal(comparePredictions(null,{prediction:20}),null);
});

````

## frontend/src/style.css

SHA-256: `9635d3a621cf461c986428dcb2574a5855f0cb8630eae129e8450a476068b7f0`

````css
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');
:root{font-family:'DM Sans',sans-serif;color:#192f2b;background:#f6f8f6;font-synthesis:none;font-size:15px}*{box-sizing:border-box}body{margin:0}button,input,select{font:inherit}button{cursor:pointer}button:focus-visible,input:focus-visible,select:focus-visible{outline:3px solid #36a893;outline-offset:2px}.shell{display:flex;min-height:100vh}.sidebar{width:236px;background:#fff;border-right:1px solid #e7eeea;display:flex;flex-direction:column;flex-shrink:0;padding:29px 18px;position:sticky;top:0;height:100vh}.brand{display:flex;align-items:center;gap:11px;margin:0 5px 52px}.brand-icon,.small-icon{display:grid;place-items:center;border-radius:10px;background:#dff2ec;color:#137c69;width:38px;height:38px}.brand strong{font-family:Manrope,sans-serif;font-size:15px;display:block}.brand small{font-size:8px;letter-spacing:.15em;color:#7f9990;font-weight:700;display:block;margin-top:3px}.side-label,.kicker{font-size:9px;letter-spacing:.14em;color:#8a9f97;font-weight:700}.side-label{padding:0 12px;margin-bottom:14px}.side-link{height:47px;border:0;border-radius:9px;background:transparent;display:flex;align-items:center;text-align:left;gap:12px;color:#657c74;padding:0 12px;font-weight:600;font-size:13px}.side-link span{margin-left:auto;color:#9cacaa;font-size:10px}.side-link:hover,.side-link.active{background:#e7f4ef;color:#0d6d5e}.side-bottom{margin-top:auto;border:1px solid #dfece7;background:#f5faf7;border-radius:12px;padding:15px}.side-icon{color:#14806f;margin-bottom:12px}.side-bottom strong{font-size:12px}.side-bottom p{font-size:11px;color:#6e827b;line-height:1.6;margin:6px 0 15px}.side-bottom span{font-size:9px;color:#7a958a;font-weight:700;letter-spacing:.07em}main{min-width:0;flex:1}.topbar{height:78px;border-bottom:1px solid #e8efeb;display:flex;align-items:center;justify-content:space-between;padding:0 5.2%;background:#fafcf9}.crumb{color:#91a29b;font-size:10px;font-weight:700;letter-spacing:.1em}.crumb span{margin:0 9px;color:#c0cbc6}.crumb b{color:#526a60}.top-note{font-size:9px;font-weight:700;color:#69877a;letter-spacing:.09em}.dot{display:inline-block;width:7px;height:7px;background:#2ea986;border-radius:50%;margin-right:5px}.content{max-width:1470px;margin:auto;padding:32px 5.2% 0}.hero{min-height:290px;border-radius:16px;background:#103e37;color:#fff;display:flex;justify-content:space-between;overflow:hidden;position:relative}.hero>div:first-child{padding:39px 46px;position:relative;z-index:2}.eyebrow{display:flex;align-items:center;gap:8px;font-size:10px;letter-spacing:.15em;font-weight:700}.eyebrow span{width:19px;height:2px;background:#64d1ad}.eyebrow.light{color:#9bdfc8}.eyebrow.dark{color:#1a806d}.hero h1{font:800 38px/1.14 Manrope,sans-serif;letter-spacing:-.05em;margin:15px 0}.hero h1 em{font-style:normal;color:#a7e5cc}.hero p{color:#c2dbd0;line-height:1.65;font-size:13px;max-width:400px;margin:0}.hero-btn{background:#d9f3e5;border:0;color:#174c40;border-radius:8px;font-weight:700;font-size:12px;padding:12px 16px;display:flex;gap:30px;align-items:center;margin-top:22px;min-height:44px}.hero-btn:hover{background:#fff}.hero-art{position:relative;width:43%;min-width:320px;overflow:hidden}.art-caption{position:absolute;right:25px;top:24px;font:700 10px/1.45 Manrope,sans-serif;letter-spacing:.13em;color:#8fbbad;text-align:right}.art-caption i{font-style:normal;color:#e3f3eb}.art-orbit{position:absolute;border:1px solid #558574;border-radius:50%;left:8%;bottom:-150px;width:470px;height:470px}.orbit-two{left:17%;bottom:-110px;width:390px;height:390px;border-color:#447566}.art-house{position:absolute;left:33%;bottom:31px;width:195px;height:157px}.roof{position:absolute;left:6px;top:3px;width:160px;height:160px;background:#d8eee0;transform:rotate(45deg);border-radius:3px}.house-body{position:absolute;left:9px;top:82px;width:190px;height:130px;background:#bce0cb;border:1px solid #8dbfa4;display:flex;gap:12px;padding:24px}.house-body span{background:#356f60;height:35px;flex:1;border:4px solid #e6f4e8}.art-tag{position:absolute;left:8%;top:35px;background:#dff2df;color:#214c3e;transform:rotate(-5deg);padding:12px;font-size:8px;line-height:1.7;letter-spacing:.1em;border-radius:3px}.art-tag span{color:#2c8d73}.art-tag b{display:block;font:800 13px/1.15 Manrope,sans-serif;margin-top:8px}.art-index{position:absolute;right:25px;bottom:18px;font-size:10px;letter-spacing:.1em;color:#a0c5b4}.selection{display:flex;justify-content:space-between;align-items:end;gap:20px;margin:35px 0 22px}h2,h3,h4{font-family:Manrope,sans-serif;letter-spacing:-.035em}.selection h2,.section-head h2{font-size:22px;margin:8px 0 5px}.selection p,.panel p{color:#6e827a;font-size:12px;line-height:1.6;margin:0}.market-switch{display:flex;background:#eaf0ec;border-radius:10px;padding:4px;gap:4px}.market-switch button{min-height:56px;min-width:145px;border:0;background:transparent;border-radius:8px;display:flex;align-items:center;gap:10px;color:#6a8077;padding:8px 14px;text-align:left}.market-switch button.selected{background:white;color:#197564;box-shadow:0 1px 5px #203e2b15}.market-switch strong,.market-switch small{display:block}.market-switch strong{font-size:12px}.market-switch small{font-size:10px;color:#82958d;margin-top:3px}.metrics{display:grid;grid-template-columns:repeat(4,1fr);gap:13px}.metric{background:#fff;border:1px solid #e7eeea;border-radius:11px;padding:19px 20px;min-width:0}.metric>span{display:block;font-size:9px;color:#7f938b;letter-spacing:.1em;font-weight:700}.metric strong{display:block;font:800 23px/1.2 Manrope,sans-serif;letter-spacing:-.05em;margin:10px 0 6px;color:#183b33}.metric small{font-size:10px;color:#859991}.workspace{margin-top:42px;scroll-margin-top:20px}.section-head{display:flex;justify-content:space-between;align-items:end;gap:16px}.dataset{border:1px solid #dce8e1;background:#fff;border-radius:99px;padding:8px 12px;color:#5d786a;font-size:11px;display:flex;align-items:center;gap:5px}.tabs{display:flex;gap:26px;border-bottom:1px solid #dce6e0;margin:22px 0 20px;overflow:auto}.tabs button{white-space:nowrap;border:0;border-bottom:2px solid transparent;background:none;padding:0 2px 14px;color:#788e84;font-size:12px;font-weight:700;min-height:44px}.tabs button.current{color:#0f765f;border-color:#138570}.prediction-layout{display:grid;grid-template-columns:1.45fr 1fr;gap:16px}.panel{background:#fff;border:1px solid #e4ece6;border-radius:12px;padding:25px}.panel-heading{display:flex;align-items:start;justify-content:space-between}.panel h3{font-size:18px;margin:7px 0 5px}.form-grid{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:24px}.field{display:flex;flex-direction:column;gap:8px;font-weight:700;font-size:11px;color:#4f685d}.field small{font-weight:400;color:#81958c}.field.wide{grid-column:1/-1}.field input,.field select{width:100%;height:44px;border:1px solid #dce8e1;border-radius:7px;background:#fbfdfb;color:#233f35;padding:0 12px;font-size:13px}.form-hint{display:flex;gap:7px;align-items:center;color:#71867c;font-size:11px;line-height:1.5;margin:18px 0}.submit{width:100%;height:47px;background:#137c69;color:white;border:0;border-radius:8px;font-weight:700;display:flex;justify-content:center;align-items:center;gap:12px}.submit:hover{background:#0c6658}.submit:disabled{opacity:.65;cursor:wait}.result-column{display:flex;flex-direction:column;gap:14px}.result-panel{background:#f1f8f3;border-color:#deeee2;min-height:365px;display:flex;flex-direction:column}.result-icon{width:44px;height:44px;display:grid;place-items:center;background:#dceee2;color:#16826e;border-radius:12px;margin:24px 0 12px}.result-panel h3{font-size:18px}.result-panel>p{max-width:280px}.estimate{font:800 32px Manrope,sans-serif;letter-spacing:-.05em;color:#145342;margin:20px 0}.interval{border-top:1px solid #d7e9da;padding:16px 0}.interval span,.interval strong{display:block}.interval span{font-size:9px;letter-spacing:.1em;color:#67897a;font-weight:700}.interval strong{font-size:14px;margin-top:8px;color:#204a3f}.placeholder{display:flex;gap:6px;align-items:end;height:75px;margin-top:10px}.placeholder span{width:23%;height:38px;background:#dfede3;border-radius:5px}.placeholder span:nth-child(2){height:57px;background:#d4e9d9}.placeholder span:nth-child(3){height:48px}.result-foot{border-top:1px solid #d9eadd;margin-top:auto;padding-top:15px;display:flex;gap:9px;align-items:start;color:#608273;font-size:11px;line-height:1.5}.result-foot svg{flex-shrink:0}.note-card{border:1px solid #e8ede6;background:#f9faf4;border-radius:11px;padding:16px;display:flex;gap:12px}.note-icon{color:#b48a3e}.note-card strong{font-size:12px}.note-card p{font-size:11px;color:#77877a;line-height:1.6;margin:5px 0 0}.notice{background:#edf7f1;border:1px solid #d8eade;color:#32604d;border-radius:8px;padding:13px;font-size:12px;line-height:1.5;margin:15px 0}.notice.error{color:#942a29;background:#fff3f1;border-color:#f4d1cd}.notice.warning{color:#775307;background:#fff7df;border-color:#efdfad}.two-col{display:grid;grid-template-columns:1.45fr 1fr;gap:16px}.spaced{margin-top:16px}.chart{height:245px;margin-top:20px}.panel .footnote{font-size:11px;color:#71857b;margin-top:14px}.info-row{display:flex;justify-content:space-between;gap:15px;padding:18px 0;border-bottom:1px solid #edf2ee;font-size:12px;color:#6e827a}.info-row strong{color:#1c4c3e;text-align:right}.table-wrap{overflow-x:auto;margin-top:18px}table{border-collapse:collapse;width:100%;font-size:12px}th,td{text-align:left;padding:13px 12px;border-bottom:1px solid #edf2ee;white-space:nowrap}th{font-size:10px;color:#82968b;letter-spacing:.04em}td{color:#365347}.badge{font-size:8px;color:#147b65;background:#e1f2e8;border-radius:5px;padding:5px;margin-left:8px}.method-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:24px;margin:25px 0}.method-grid article b{color:#24a587;font:800 20px Manrope}.method-grid h4{margin:10px 0 6px}.method-grid article p{font-size:12px}.methodology .notice{margin-bottom:0}footer{display:flex;justify-content:space-between;align-items:center;padding:40px 0;color:#8a9e93;font-size:10px}footer div{display:flex;align-items:center;gap:5px}footer strong{color:#49685b}
@media(max-width:1000px){.sidebar{width:68px;padding:25px 10px}.brand{justify-content:center;margin:0 0 45px}.brand>div:last-child,.side-label,.side-link span,.side-bottom,.side-link{font-size:0}.side-link{justify-content:center;padding:0}.side-link svg{flex-shrink:0}.art-house{left:24%}.metric strong{font-size:19px}}@media(max-width:680px){.sidebar{display:none}.topbar{height:56px;padding:0 20px}.crumb{font-size:8px}.top-note{font-size:8px}.content{padding:20px 18px 0}.hero{min-height:260px}.hero>div:first-child{padding:30px 25px}.hero h1{font-size:30px}.hero p{max-width:280px}.hero-art{display:none}.selection{align-items:start;flex-direction:column;margin-top:28px}.market-switch{width:100%}.market-switch button{min-width:0;flex:1}.metrics{grid-template-columns:1fr 1fr;gap:9px}.metric{padding:16px 14px}.metric strong{font-size:19px}.prediction-layout,.two-col{grid-template-columns:1fr}.section-head{align-items:start;flex-direction:column}.workspace{margin-top:32px}.tabs{gap:20px}.panel{padding:20px}.method-grid{grid-template-columns:1fr 1fr;gap:20px}footer{align-items:start;gap:12px;flex-direction:column}.chart{height:220px}}@media(max-width:360px){.form-grid{grid-template-columns:1fr}.field.wide{grid-column:auto}.crumb b{display:none}.method-grid{grid-template-columns:1fr}}@media(prefers-reduced-motion:reduce){*,*::before,*::after{scroll-behavior:auto!important;animation-duration:.01ms!important;transition-duration:.01ms!important}}
/* Interactive scenario studio */
.lab-intro{display:grid;grid-template-columns:1.2fr .8fr;min-height:245px;margin:0 0 17px;border-radius:14px;overflow:hidden;background:#e7f2e7;border:1px solid #d9eadc}.lab-intro>div:first-child{padding:27px 30px}.lab-index{font-size:9px;font-weight:800;letter-spacing:.14em;color:#246f5c}.lab-index span{color:#70988a}.lab-intro h3{font:800 25px/1.22 Manrope,sans-serif;letter-spacing:-.045em;color:#153e32;margin:12px 0}.lab-intro h3 em{font-style:normal;color:#197e65}.lab-intro p{max-width:420px;color:#526f61;line-height:1.65;font-size:12px;margin:0}.lab-steps{display:flex;align-items:center;gap:9px;margin-top:19px;flex-wrap:wrap}.lab-steps span{color:#3f6b58;font-size:10px;font-weight:700;display:flex;align-items:center;gap:5px}.lab-steps b{display:grid;place-items:center;width:21px;height:21px;border-radius:50%;background:#fff;color:#267a61;font-size:10px}.lab-steps i{height:1px;width:14px;background:#a8c9b4}.blueprint{position:relative;background:#20584a;color:#c7ecd9;overflow:hidden;min-height:245px;padding:20px 24px;background-image:linear-gradient(#9adabc10 1px,transparent 1px),linear-gradient(90deg,#9adabc10 1px,transparent 1px);background-size:19px 19px}.blueprint:after{content:'';position:absolute;width:225px;height:225px;border:1px solid #95cdb266;border-radius:50%;top:8px;left:50%;transform:translateX(-50%)}.blueprint-label{font-size:9px;letter-spacing:.12em;font-weight:700;position:relative;z-index:1}.blueprint-label span{float:right;color:#9ac6b2}.blueprint-house{width:170px;height:125px;position:absolute;left:50%;top:42%;transform:translate(-50%,-50%);z-index:1}.blueprint-roof{position:absolute;width:110px;height:110px;transform:rotate(45deg);top:10px;left:31px;border:2px solid #b7e9cb;background:#277260}.blueprint-body{position:absolute;top:65px;left:27px;width:120px;height:70px;border:2px solid #b7e9cb;background:#277260;display:flex;gap:8px;padding:17px}.blueprint-body span{flex:1;height:22px;border:2px solid #b7e9cb}.blueprint-ground{position:absolute;top:134px;left:5px;width:165px;border-top:1px solid #b7e9cb}.blueprint-stats{position:absolute;bottom:18px;left:24px;right:24px;display:flex;justify-content:space-between;z-index:2}.blueprint-stats span{font-size:8px;letter-spacing:.1em;color:#b4ddc7;font-weight:700}.blueprint-stats strong{display:block;color:#fff;font:700 19px Manrope,sans-serif;margin-top:4px}.blueprint-stats strong small{font-size:10px;color:#b4ddc7}.preset-heading{display:flex;justify-content:space-between;gap:10px;align-items:start;margin-top:26px}.preset-heading p{margin-top:6px}.preset-note{font-size:8px;color:#809489;letter-spacing:.08em;font-weight:700;white-space:nowrap}.preset-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:9px;margin-top:12px}.preset-card{border:1px solid #dce9e0;background:#fbfdfb;text-align:left;border-radius:10px;padding:12px;color:#3c5a4a;min-height:111px;transition:border-color .2s,background .2s,transform .2s}.preset-card:hover{border-color:#77bca3;transform:translateY(-2px)}.preset-card.chosen{border-color:#219578;background:#e9f6ee;box-shadow:inset 0 0 0 1px #219578}.preset-card strong,.preset-card small,.preset-number{display:block}.preset-number{font-size:9px;color:#388c71;letter-spacing:.1em;font-weight:800;margin-bottom:7px}.preset-card strong{font:700 12px Manrope,sans-serif}.preset-card small{font-size:10px;color:#667f72;margin-top:3px}.preset-size{display:flex;align-items:center;justify-content:space-between;color:#28735c;margin-top:10px;font-size:10px;font-weight:700}.range-field{grid-column:1/-1;background:#f3f9f4;border:1px solid #e0eee3;border-radius:9px;padding:13px 14px 10px}.range-field>div:first-child{display:flex;justify-content:space-between;gap:10px;align-items:center}.range-field label{font-size:11px;color:#486b58;font-weight:700}.range-field strong{font:700 12px Manrope,sans-serif;color:#147b60;white-space:nowrap}.range-field input{width:100%;accent-color:#168268;height:32px;margin:4px 0 0;cursor:pointer}.range-ends{display:flex;justify-content:space-between;font-size:9px;color:#70877b}.pin-button{display:flex;justify-content:center;align-items:center;gap:9px;border:1px solid #aad5ba;background:white;color:#136b53;border-radius:8px;font-weight:700;font-size:12px;min-height:44px;margin:6px 0 17px}.pin-button:hover{background:#e2f3e7}.reference-card{display:flex;justify-content:space-between;align-items:center;gap:10px;background:#fff;border:1px solid #d4e8d8;border-radius:9px;padding:12px;margin:16px 0}.reference-card span,.reference-card strong,.reference-card small{display:block}.reference-card span,.comparison span{font-size:9px;letter-spacing:.1em;color:#5b8270;font-weight:800}.reference-card strong{font:800 17px Manrope,sans-serif;color:#154d3c;margin:4px 0}.reference-card small{font-size:10px;color:#627b6d}.reference-card button{border:0;background:transparent;color:#326f59;text-decoration:underline;min-height:44px;font-size:11px}.comparison{border-left:3px solid #258c6b;padding:3px 0 3px 11px;margin-bottom:12px}.comparison strong{display:block;color:#0f684d;font:800 20px Manrope,sans-serif;margin:6px 0}.comparison strong small{font-size:12px}.comparison p{font-size:10px;color:#5b7768;line-height:1.5;margin:0}.discovery{display:grid;grid-template-columns:1.2fr .8fr;gap:22px;background:#173f36;color:#e8f6ed;border-radius:12px;padding:27px}.discovery .kicker{color:#91c9ac}.discovery h3{font-size:19px;line-height:1.4;margin:9px 0}.discovery p{font-size:12px;color:#bad4c4;line-height:1.6;margin:0}.discovery-action{display:flex;align-items:center;justify-content:flex-end}.discovery-action button{min-height:46px;border:0;border-radius:8px;padding:12px 16px;background:#d9f1dc;color:#1a5944;font-weight:800;display:flex;gap:14px;align-items:center}.discovery-action button:hover{background:#fff}.discovery-answer span,.discovery-answer strong,.discovery-answer small{display:block}.discovery-answer span{font-size:9px;color:#b9ddc3;font-weight:800;letter-spacing:.1em}.discovery-answer strong{font:800 32px Manrope,sans-serif;color:#d5f3cb;margin:4px 0}.discovery-answer small{color:#c2d9c8;font-size:11px;line-height:1.5;max-width:300px}
@media(max-width:900px){.lab-intro{grid-template-columns:1fr .75fr}.blueprint{min-height:250px}.preset-grid{gap:6px}.preset-card{padding:10px}}
@media(max-width:680px){.lab-intro{grid-template-columns:1fr}.lab-intro>div:first-child{padding:24px}.lab-intro h3{font-size:22px}.blueprint{min-height:215px}.blueprint:after{width:190px;height:190px}.blueprint-house{transform:translate(-50%,-50%) scale(.8)}.preset-note{display:none}.discovery{grid-template-columns:1fr;gap:16px;padding:22px}.discovery-action{justify-content:flex-start}.reference-card{margin-top:14px}}
@media(max-width:390px){.preset-grid{grid-template-columns:1fr}.preset-card{min-height:80px}.preset-size{margin-top:6px}.range-field{grid-column:auto}}
@media(prefers-reduced-motion:reduce){.preset-card{transition:none}.preset-card:hover{transform:none}}
@media(max-width:680px){.tabs{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 12px;overflow:visible}.tabs button{white-space:normal;text-align:left;padding:10px 2px;min-height:46px}}

/* Editorial refresh */
:root{--ink:#15382f;--muted:#526b5f;--line:#dce6db;--paper:#f7f8f1;--leaf:#126f58;--lime:#d6f07d;--orange:#f0ab73;font-size:16px;background:var(--paper);color:var(--ink)}
body{background:var(--paper)}
.sidebar{background:#fbfcf7;border-color:#e1e8de;padding-top:32px}
.brand-icon{background:#174e3c;color:#d8f187;border-radius:12px}
.brand strong{font-size:16px;letter-spacing:-.04em}.brand small{font-size:10px;color:#60786a}
.side-label,.kicker{color:#5c7567;font-size:10px}.side-link{min-height:48px;font-size:14px;color:#4e675a}.side-link.active{background:#dceecb;color:#174a35}
.side-bottom{background:#edf4e4;border-color:#d9e6d1}.side-bottom p{color:#526f5d;font-size:13px}.side-bottom strong{font-size:13px}
.topbar{height:68px;background:#f7f8f1;border-color:#e1e8de}.crumb,.top-note{font-size:10px;color:#536e60}
.content{padding-top:28px}.hero{min-height:340px;background:#123f32;border-radius:24px;box-shadow:0 18px 50px #143d2c14}
.hero:before{content:'';position:absolute;width:420px;height:420px;right:8%;top:-260px;border-radius:50%;background:#2c79553b;filter:blur(20px)}
.hero>div:first-child{padding:48px 52px}.hero h1{font-size:clamp(38px,3.7vw,56px);line-height:1.08;letter-spacing:-.055em;margin:20px 0}.hero h1 em{color:#d4ef84}.hero p{font-size:15px;color:#e0eee2;max-width:460px}.eyebrow{font-size:10px}.eyebrow.light{color:#cbe9ac}.eyebrow.light span{background:#d4ef84}.hero-btn{background:#d6ef83;color:#163d2c;border-radius:99px;padding:13px 20px;font-size:14px;gap:28px;box-shadow:0 5px 20px #09241d55;transition:transform .2s,background .2s}.hero-btn:hover{background:#e9f9af;transform:translateY(-2px)}
.hero-art{background:radial-gradient(circle at 50% 75%,#4b8a61 0%,transparent 58%)}.art-orbit{border-color:#89b68988}.orbit-two{border-color:#a8cc8b88}.art-tag{background:#f5c397;color:#3e3b27;padding:15px;box-shadow:0 10px 25px #0a271c33}.art-tag b{font-size:15px}.roof{background:#dfedba}.house-body{background:#b9d99b}.house-body span{background:#285940;border-color:#f0f3d3}
.selection{margin:42px 0 22px}.selection h2,.section-head h2{font-size:26px}.selection p,.panel p{font-size:14px;color:#536d5f;line-height:1.65}.market-switch{background:#e6ecdf;padding:5px;border:1px solid #dce6d5;border-radius:14px}.market-switch button{min-height:60px;border-radius:10px}.market-switch button.selected{color:#154d38;box-shadow:0 3px 12px #173a2520}.market-switch strong{font-size:14px}.market-switch small{font-size:12px;color:#607767}
.metrics{gap:12px}.metric{border-color:#e0e9dd;border-radius:16px;padding:21px;background:#fff;box-shadow:0 4px 20px #23402b08}.metric>span{font-size:10px;color:#536e5e}.metric strong{font-size:25px;color:#173d2f}.metric small{font-size:12px;color:#627a6b}
.workspace{margin-top:50px}.dataset{background:#e8f1de;border:0;color:#355c45;font-size:12px}.tabs{gap:8px;border:0;margin:25px 0 20px;flex-wrap:wrap;overflow:visible}.tabs button{min-height:44px;padding:10px 16px;border:1px solid #dce6d8;border-radius:99px;color:#516a5c;background:#fff;font-size:13px;transition:background .2s,color .2s}.tabs button.current{background:#174d3a;color:white;border-color:#174d3a}.tabs button:hover:not(.current){background:#e9f3e2}
.lab-intro{border-radius:18px;background:#eaf2dd;border-color:#dbe7cd;min-height:255px}.lab-intro>div:first-child{padding:32px}.lab-index{font-size:10px}.lab-intro h3{font-size:29px;color:#173b2b}.lab-intro h3 em{color:#347351}.lab-intro p{font-size:14px;color:#506d5a}.lab-steps span{font-size:12px}.lab-steps b{width:26px;height:26px;font-size:11px}.blueprint{background-color:#235b43;background-image:linear-gradient(#c0e7b519 1px,transparent 1px),linear-gradient(90deg,#c0e7b519 1px,transparent 1px)}
.prediction-layout,.two-col{gap:18px}.panel{border-color:#e0e9dc;border-radius:18px;padding:28px;box-shadow:0 5px 22px #193f2509}.panel h3{font-size:21px}.form-grid{gap:18px}.field{font-size:13px;color:#304f3f}.field small{color:#607969}.field input,.field select{height:50px;font-size:15px;border-color:#ccdccc;background:#fcfdf9;border-radius:9px}.field input:hover,.field select:hover{border-color:#87ab8c}.form-hint{font-size:13px;color:#587265}.preset-heading p{font-size:13px}.preset-note{font-size:10px;color:#607967}.preset-card{border-radius:12px;min-height:120px;background:#fbfcf7}.preset-card.chosen{background:#e4f3d3;border-color:#548c4e;box-shadow:inset 0 0 0 1px #548c4e}.preset-card strong{font-size:14px}.preset-card small,.preset-size{font-size:12px}.preset-number{font-size:10px}.range-field{background:#f0f6e9;border-color:#dce9d4}.range-field label,.range-field strong{font-size:13px}.range-ends{font-size:11px;color:#536e5e}.submit{height:52px;background:#165f45;border-radius:10px;font-size:14px}.submit:hover{background:#0f4936}
.result-panel{background:#eaf3df;border-color:#d5e5cc}.result-panel h3{font-size:21px}.estimate{font-size:clamp(30px,3vw,42px);color:#174e34;overflow-wrap:anywhere}.interval span{font-size:10px;color:#4d715b}.interval strong{font-size:15px}.result-foot{font-size:12px;color:#4e705c}.note-card{border-radius:14px;background:#f9f0df;border-color:#f0dfc4}.note-card strong{font-size:14px}.note-card p{font-size:13px;color:#685e49}.text-link{display:inline-flex;align-items:center;gap:6px;min-height:44px;border:0;background:transparent;padding:0;color:#80511f;font-size:13px;font-weight:700;text-decoration:underline}.retry{min-height:44px;padding:4px 12px;background:white;border:1px solid currentColor;border-radius:8px;color:inherit;font-weight:700}
.notice{font-size:14px}.info-row{font-size:14px;color:#536d5f}.panel .footnote{font-size:12px;color:#5c7464}table{font-size:13px}th{font-size:11px;color:#597060}.chart-data{margin-top:12px;color:#285c40;font-size:13px}.chart-data summary{cursor:pointer;min-height:44px;display:flex;align-items:center;text-decoration:underline;text-underline-offset:3px}.chart-data summary:before{content:'+';font-size:20px;margin-right:8px}.chart-data[open] summary:before{content:'−'}.method-grid article p{font-size:14px}.note-card,.result-foot{line-height:1.6}.comparison p{font-size:12px}.reference-card small{font-size:12px}.discovery p{font-size:14px}.discovery-answer small{font-size:13px}footer{font-size:12px;color:#657d6b}
@media(max-width:1000px){.side-link{font-size:0}.metric strong{font-size:21px}}
@media(max-width:680px){.content{padding:16px 16px 0}.topbar{height:56px;padding:0 16px}.crumb,.top-note{font-size:9px}.hero{min-height:0;border-radius:18px}.hero>div:first-child{padding:34px 26px}.hero h1{font-size:36px}.hero p{font-size:14px}.selection{margin-top:30px}.metrics{gap:9px}.metric{padding:16px 13px}.metric strong{font-size:19px}.metric small{font-size:11px}.tabs{display:flex;gap:8px}.tabs button{flex:1 1 42%;text-align:center;padding:10px}.panel{padding:20px}.lab-intro h3{font-size:24px}.lab-intro>div:first-child{padding:24px}.field input,.field select{font-size:16px}}
@media(max-width:360px){.hero h1{font-size:31px}.metric strong{font-size:17px}.tabs button{font-size:12px}}
@media(prefers-reduced-motion:reduce){.hero-btn{transition:none}.hero-btn:hover{transform:none}}
.explanation{border-top:1px solid #d1e4cf;margin:0 0 14px;color:#294f3d}.explanation summary{cursor:pointer;min-height:44px;display:flex;align-items:center;font-weight:700;text-decoration:underline;text-underline-offset:3px}.explanation summary:before{content:'+';font-size:20px;margin-right:8px}.explanation[open] summary:before{content:'−'}.explanation p{font-size:12px;line-height:1.5;color:#4d6857}.explanation ul{list-style:none;padding:0;margin:12px 0}.explanation li{display:flex;justify-content:space-between;gap:12px;padding:6px 0;border-bottom:1px solid #d5e5d2;font-size:13px}.explanation strong{font-variant-numeric:tabular-nums}

````

## pipeline/README.md

SHA-256: `7eb0c4d3ccdc89deac7ca0792fe668a3938e4ac94d359af33c1e502b08575fa0`

````text
# Data pipeline cho Ames và King County

Pipeline xử lý hai bộ dữ liệu lịch sử ban đầu của dự án, **Ames** và **King County**. Dữ liệu đầu vào là hai snapshot cục bộ `data/ames.csv` và `data/king_county.csv`, được kiểm tra bằng `SHA256SUMS`. Đây là dữ liệu lịch sử và pipeline không tự thu thập giá nhà mới.

Luồng chạy: kiểm tra checksum → sao chép bronze → chuẩn hóa silver → kiểm tra chất lượng và chia nhóm → huấn luyện bằng `train.py` hiện có → ghi thống kê theo năm và chỉ số mô hình vào DuckDB. Mỗi lần chạy tạo mô hình và báo cáo riêng trong `data_lake/us/`; không tự thay mô hình API hoặc triển khai website. Các dữ liệu và kết quả đã được tạo trước đó không tự động bị xóa.

Sau khi cài các thư viện tại `pipeline/requirements.txt`, từ thư mục gốc dự án:

```bash
python -m unittest discover -s pipeline -p 'test*.py' -v
```

Xem [hướng dẫn Airflow](airflow/README.md) để chạy tự động theo lịch. Trên macOS, XGBoost có thể cần OpenMP. Không công bố data lake hoặc nạp mô hình joblib không đáng tin cậy.

````

## pipeline/airflow/Dockerfile

SHA-256: `a88c8149cf7e30b424aa344a4f5db7cfe0d3324fae151eeacb6a18c9fbed1518`

````text
FROM apache/airflow:2.10.5-python3.11
USER root
RUN python -m venv /opt/mlenv && chown -R airflow:root /opt/mlenv
USER airflow
COPY --chown=airflow:root requirements-ml.txt /tmp/requirements-ml.txt
RUN /opt/mlenv/bin/pip install --no-cache-dir -r /tmp/requirements-ml.txt

````

## pipeline/airflow/README.md

SHA-256: `404050cfbd7f8db8f5bab639ae12677092d3c22917952f08da4ff2f7573c1a83`

````text
# Airflow + DuckDB: Ames và King County

DAG `residential_market_pipeline` chỉ xử lý **Ames và King County**, là hai thị trường lịch sử ban đầu. Apache Airflow điều phối; PostgreSQL lưu metadata Airflow; Parquet lưu các lớp bronze/silver; DuckDB lưu tổng hợp theo năm; `train.py` hiện có huấn luyện và đánh giá ML cho từng thị trường. Tất cả chạy cục bộ qua Docker Compose.

Hai tệp đầu vào là snapshot cục bộ `data/ames.csv` và `data/king_county.csv`, được xác minh theo `SHA256SUMS`. Pipeline không tự tìm dữ liệu mới. Nếu dữ liệu và mã không đổi, các bước xử lý và huấn luyện được bỏ qua. Nếu muốn cập nhật snapshot, cần kiểm tra nguồn, schema và checksum trước khi sửa `SHA256SUMS`.

Mỗi thị trường có sáu bước: `check` → `ingest` → `process` → `quality` → `train` → `warehouse`. Khi thành công, kết quả và mô hình lưu dưới `data_lake/us/runs/`; DuckDB tại `data_lake/us/warehouse/markets.duckdb`. Snapshot bronze lưu dưới `data_lake/us/bronze/`. Huấn luyện dùng lại logic tách nhóm, so sánh mô hình, hiệu chỉnh và đánh giá trong `train.py`; không tự đưa model lên backend công khai.

DAG chạy **00:00 thứ Hai theo giờ Việt Nam** (24:00 Chủ nhật). Máy phải bật và Docker Desktop đang chạy; `catchup=False`, không tự chạy bù các lịch đã lỡ.

Từ thư mục này:

```bash
python3 init_env.py
docker compose up -d --build
docker compose ps
```

Mở http://127.0.0.1:8080, tên đăng nhập `admin`. Xem mật khẩu được tạo tại máy bằng lệnh:

```bash
sed -n 's/^AIRFLOW_ADMIN_PASSWORD=//p' .env
```

Trong Airflow, mở DAG `residential_market_pipeline` để xem trạng thái, log, retry hoặc chạy thủ công. Không chia sẻ `.env`. Dừng và giữ dữ liệu bằng `docker compose stop`; khởi động lại bằng `docker compose start`. Tránh `docker compose down -v` nếu cần giữ metadata và log. Data lake chứa các bản ghi giao dịch: cần giữ riêng tư; không đưa lên Git.

````

## pipeline/airflow/compose.yaml

SHA-256: `4c128721f48624ce430f71a480cff92f7e3ba75117a567421b6686615902f6df`

````yaml
x-airflow-common: &airflow-common
  build: .
  image: residential-airflow:2.10.5
  user: "${AIRFLOW_UID:-50000}:0"
  environment: &airflow-env
    AIRFLOW__CORE__EXECUTOR: LocalExecutor
    AIRFLOW__DATABASE__SQL_ALCHEMY_CONN: postgresql+psycopg2://airflow:${POSTGRES_PASSWORD}@postgres/airflow
    AIRFLOW__CORE__FERNET_KEY: ${AIRFLOW_FERNET_KEY}
    AIRFLOW__WEBSERVER__SECRET_KEY: ${AIRFLOW_WEBSERVER_SECRET}
    AIRFLOW__CORE__LOAD_EXAMPLES: 'false'
    AIRFLOW__CORE__DAGS_ARE_PAUSED_AT_CREATION: 'false'
    AIRFLOW__CORE__MAX_ACTIVE_TASKS_PER_DAG: '1'
    AIRFLOW__CORE__DEFAULT_TIMEZONE: Asia/Ho_Chi_Minh
    AIRFLOW__WEBSERVER__DEFAULT_UI_TIMEZONE: Asia/Ho_Chi_Minh
  volumes:
    - ../..:/opt/project:ro
    - ../../data_lake:/opt/project/data_lake
    - ./dags:/opt/airflow/dags:ro
    - airflow_logs:/opt/airflow/logs
  depends_on:
    postgres:
      condition: service_healthy

services:
  postgres:
    image: postgres:16-alpine
    environment:
      POSTGRES_USER: airflow
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
      POSTGRES_DB: airflow
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U airflow -d airflow"]
      interval: 5s
      timeout: 5s
      retries: 20
    restart: unless-stopped
  airflow-init:
    <<: *airflow-common
    entrypoint: /bin/bash
    command:
      - -c
      - 'airflow db migrate && (airflow users list | grep -q "| admin " || airflow users create --username admin --password "$${AIRFLOW_ADMIN_PASSWORD}" --firstname Local --lastname Admin --role Admin --email admin@localhost)'
    environment:
      <<: *airflow-env
      AIRFLOW_ADMIN_PASSWORD: ${AIRFLOW_ADMIN_PASSWORD}
  webserver:
    <<: *airflow-common
    environment:
      <<: *airflow-env
      AIRFLOW__WEBSERVER__WORKERS: "2"
    command: webserver
    ports:
      - "127.0.0.1:8080:8080"
    depends_on:
      postgres:
        condition: service_healthy
      airflow-init:
        condition: service_completed_successfully
    restart: unless-stopped
  scheduler:
    <<: *airflow-common
    command: scheduler
    depends_on:
      postgres:
        condition: service_healthy
      airflow-init:
        condition: service_completed_successfully
    restart: unless-stopped
volumes:
  postgres_data:
  airflow_logs:

````

## pipeline/airflow/dags/property_pipeline.py

SHA-256: `b0ef658217d7704ad3c2e55448d48e81c5047d8050c682b0ec8e4ad4e42f8dcc`

````python
"""Weekly pipeline for the original Ames and King County datasets."""
from datetime import timedelta
import pendulum
from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.utils.task_group import TaskGroup

with DAG(
    dag_id='residential_market_pipeline',
    start_date=pendulum.datetime(2026,1,1,tz='Asia/Ho_Chi_Minh'),
    schedule='0 0 * * 1', catchup=False, max_active_runs=1,
    default_args={'retries':2,'retry_delay':timedelta(minutes=5)},
    tags=['data-engineering','real-estate','machine-learning'],
    description='Kiểm tra, xử lý và huấn luyện Ames và King County',
) as dag:
    previous=None
    for market in ['ames','king_county']:
        with TaskGroup(group_id=market) as group:
            prior=None
            for stage in ['check','ingest','process','quality','train','warehouse']:
                task=BashOperator(
                    task_id=stage,
                    bash_command=f'/opt/mlenv/bin/python /opt/project/pipeline/us.py {stage} {market}',
                    env={'MARKET_RUN_KEY':'{{ run_id }}','MARKET_LAKE':'/opt/project/data_lake','OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'2'},
                    append_env=True, execution_timeout=timedelta(hours=2),
                )
                if prior:prior >> task
                prior=task
        if previous:previous >> group
        previous=group

````

## pipeline/airflow/init_env.py

SHA-256: `5b8e4c58f478b2e76eb0116f427b0020dc7778117499fe4c443c2979d1bacb0c`

````python
"""Create local Airflow credentials without printing or replacing them."""
import base64
import os
from pathlib import Path
import secrets

p = Path(__file__).with_name('.env')
values = {'AIRFLOW_UID':'50000','POSTGRES_PASSWORD':secrets.token_hex(18),
          'AIRFLOW_FERNET_KEY':base64.urlsafe_b64encode(os.urandom(32)).decode(),
          'AIRFLOW_WEBSERVER_SECRET':secrets.token_hex(32),'AIRFLOW_ADMIN_PASSWORD':secrets.token_urlsafe(24)}
try:
    fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
except FileExistsError:
    print('Existing .env kept unchanged.')
else:
    with os.fdopen(fd,'w') as f:
        f.write(''.join(f'{k}={v}\n' for k,v in values.items()))
    print('Created private .env.')

````

## pipeline/airflow/requirements-ml.txt

SHA-256: `c2ba466b517f28ddb2f19c5f0ccde99314dbfbe05722f2ca4da2a95b17dff930`

````text
numpy==1.26.4
pandas==2.2.3
pyarrow==17.0.0
scikit-learn==1.5.2
xgboost-cpu==2.1.3
joblib==1.4.2
duckdb==1.1.3

````

## pipeline/requirements.txt

SHA-256: `d7fd42f4edcb2bd1adb28f9474a67a58047166971b99f2d4bf3c3b282b140f73`

````text
numpy==1.26.4
pandas==2.2.3
pyarrow==17.0.0
scikit-learn==1.5.2
xgboost==2.1.3
joblib==1.4.2
duckdb==1.1.3

````

## pipeline/test_us.py

SHA-256: `577586939da3feb22143bbabbcd4bf0160bdb039bcd6c770d52e3a4f51a82b9b`

````python
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import duckdb
import us


class PipelineTests(unittest.TestCase):
    def test_original_data_flows_through_silver_and_warehouse(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(us,'LAKE',Path(tmp)):
            key='test-run'; market='ames'
            for stage in ('check','ingest','process','quality'):
                us.execute(stage,market,key)
            folder,latest=us.paths(market,key)
            state=json.loads((folder/'state.json').read_text())
            self.assertGreater(state['quality']['test_rows'],0)
            self.assertFalse(latest.exists())
            def fake_training(name):
                x,y,groups=us.original.load_data(name)
                self.assertEqual(len(x),len(y)); self.assertEqual(len(y),len(groups))
                metrics={'mae':1.,'rmse':2.,'r2':.9,'model':'test','rows':len(x),'fit_rows':100,'calibration_rows':20,'test_rows':20}
                (us.original.OUT/f'{name}_metrics.json').write_text(json.dumps(metrics))
                (us.original.OUT/f'{name}_model.joblib').write_bytes(b'test')
            with patch.object(us.original,'run',side_effect=fake_training), patch('cqr.run_cqr') as train_cqr:
                us.execute('train',market,key)
                train_cqr.assert_called_once()
            us.execute('warehouse',market,key)
            self.assertTrue(latest.exists())
            db=duckdb.connect(str(Path(tmp)/'us'/'warehouse'/'markets.duckdb'),read_only=True)
            self.assertEqual(db.execute('select market from runs').fetchall(),[('ames',)])
            self.assertGreater(db.execute('select count(*) from yearly_summary').fetchone()[0],0);db.close()
            us.execute('check',market,'unchanged-run')
            path,_=us.paths(market,'unchanged-run')
            self.assertTrue(json.loads((path/'state.json').read_text())['unchanged'])
            us.execute('ingest',market,'unchanged-run')
            self.assertFalse((path/'ingest.done').exists())

    def test_training_rejects_silver_modified_after_quality(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(us,'LAKE',Path(tmp)):
            for stage in ('check','ingest','process','quality'):
                us.execute(stage,'ames','tampered')
            folder,_=us.paths('ames','tampered')
            with (folder/'silver.parquet').open('ab') as file:
                file.write(b'changed')
            with patch.object(us.original,'run') as train, self.assertRaisesRegex(ValueError,'Silver'):
                us.execute('train','ames','tampered')
            train.assert_not_called()

    def test_rejects_changed_snapshot(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(us,'LAKE',Path(tmp)), patch.object(us,'expected_hash',return_value='0'*64):
            with self.assertRaisesRegex(ValueError,'SHA256SUMS'):
                us.execute('check','king_county','changed')
            _,latest=us.paths('king_county','changed');self.assertFalse(latest.exists())

if __name__=='__main__':unittest.main()

````

## pipeline/us.py

SHA-256: `3b57c7d9828cc8546cac8b0c72c2f8690bd099666173fb81a1605f11953b86ce`

````python
"""Airflow stages for the two original historical US datasets."""
import argparse
import fcntl
import hashlib
import json
import os
import shutil
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import train as original

LAKE = Path(os.environ.get('MARKET_LAKE',ROOT/'data_lake'))
MARKETS = ('ames','king_county')


def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()


def save(path,data):
    path.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
    temp=path.with_suffix('.tmp')
    temp.write_text(json.dumps(data,ensure_ascii=False,indent=2))
    os.replace(temp,path)


def expected_hash(market):
    entries={line.split()[1]:line.split()[0] for line in (ROOT/'SHA256SUMS').read_text().splitlines() if line.strip()}
    return entries[f'data/{market}.csv']


def paths(market,run_key):
    runid=hashlib.sha256(run_key.encode()).hexdigest()[:20]
    return LAKE/'us'/'runs'/market/runid, LAKE/'us'/'latest'/f'{market}.json'


def execute(stage,market,run_key):
    folder,latest=paths(market,run_key);folder.mkdir(parents=True,exist_ok=True,mode=0o700)
    statefile=folder/'state.json'
    if stage=='check':
        if statefile.exists():return
        source=ROOT/'data'/f'{market}.csv';sha=digest(source)
        if sha!=expected_hash(market):raise ValueError('Nguồn dữ liệu không khớp SHA256SUMS.')
        code={str(p.relative_to(ROOT)):digest(p) for p in [Path(__file__).resolve(),ROOT/'train.py',ROOT/'cqr.py',ROOT/'features.py']}
        prev=json.loads(latest.read_text()) if latest.exists() else {}
        state={'market':market,'run_key':run_key,'sha256':sha,'code_sha256':code,'unchanged':sha==prev.get('sha256') and code==prev.get('code_sha256'),'status':'checked'}
        save(statefile,state);return
    state=json.loads(statefile.read_text())
    if state['unchanged']:
        print(market,'dữ liệu và mã không đổi:',stage,flush=True);return
    marker=folder/f'{stage}.done'
    if marker.exists():return
    if stage=='ingest':
        source=ROOT/'data'/f'{market}.csv'
        if digest(source)!=state['sha256']:raise ValueError('Nguồn thay đổi sau bước kiểm tra.')
        dest=LAKE/'us'/'bronze'/market/f"{state['sha256']}.csv";dest.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
        if not dest.exists():
            fd,name=tempfile.mkstemp(dir=dest.parent,prefix='.copy-');os.close(fd);tmp=Path(name)
            try:
                shutil.copyfile(source,tmp)
                if digest(tmp)!=state['sha256']:raise ValueError('Bản sao không khớp checksum.')
                os.chmod(tmp,0o600);os.replace(tmp,dest)
            finally:tmp.unlink(missing_ok=True)
        elif digest(dest)!=state['sha256']:raise ValueError('Bronze không khớp checksum.')
        state['bronze']=str(dest)
    elif stage=='process':
        # Reuse the project’s original loader against the verified bronze snapshot.
        if digest(Path(state['bronze']))!=state['sha256']:raise ValueError('Bronze không khớp checksum.')
        tmp_root=Path(tempfile.mkdtemp(dir=folder));(tmp_root/'data').mkdir()
        try:
            os.symlink(Path(state['bronze']).resolve(),tmp_root/'data'/f'{market}.csv')
            prev=original.ROOT;original.ROOT=tmp_root
            try:x,y,groups=original.load_data(market)
            finally:original.ROOT=prev
        finally:shutil.rmtree(tmp_root)
        frame=x.copy();frame['target']=y.to_numpy();frame['group_id']=groups
        path=folder/'silver.parquet';tmp=folder/'silver.tmp.parquet';frame.to_parquet(tmp,index=False);os.chmod(tmp,0o600);os.replace(tmp,path)
        state.update(rows=len(frame),silver_sha256=digest(path))
    elif stage=='quality':
        silver=folder/'silver.parquet'
        if digest(silver)!=state['silver_sha256']:raise ValueError('Silver không khớp checksum.')
        frame=pd.read_parquet(silver)
        if len(frame)<100 or not np.isfinite(frame.target).all() or np.isinf(frame[original.FEATURES[:-1]].to_numpy(dtype=float)).any() or (frame.target<=0).any() or frame.group_id.isna().any():raise ValueError('Không đạt kiểm tra chất lượng.')
        fit,cal,test=original.split_groups(frame[original.FEATURES],frame.target,frame.group_id.to_numpy())
        if min(len(fit),len(cal),len(test))==0:raise ValueError('Không đủ dữ liệu để chia tập.')
        state['quality']={'rows':len(frame),'fit_rows':len(fit),'calibration_rows':len(cal),'test_rows':len(test)}
    elif stage=='train':
        if digest(folder/'silver.parquet')!=state['silver_sha256']:
            raise ValueError('Silver thay đổi sau bước kiểm tra chất lượng.')
        frame=pd.read_parquet(folder/'silver.parquet')
        out=folder/'gold';out.mkdir(mode=0o700,exist_ok=True)
        prev_out,prev_loader=original.OUT,original.load_data
        original.OUT=out
        original.load_data=lambda name: (frame[original.FEATURES].copy(),frame.target.copy(),frame.group_id.to_numpy()) if name==market else (_ for _ in ()).throw(ValueError('Unknown market'))
        try:
            original.run(market)
            from cqr import run_cqr
            run_cqr(market, loader=original.load_data, output=out)
        finally:original.OUT,original.load_data=prev_out,prev_loader
        metrics=json.loads((out/f'{market}_metrics.json').read_text())
        if not all(np.isfinite(metrics[k]) for k in ['mae','rmse','r2']):raise ValueError('Chỉ số mô hình không hợp lệ.')
        state['metrics']={k:metrics[k] for k in ['mae','rmse','r2','model','rows','fit_rows','calibration_rows','test_rows']}
        state['outputs']={p.name:digest(p) for p in out.iterdir()}
    elif stage=='warehouse':
        warehouse=LAKE/'us'/'warehouse';warehouse.mkdir(parents=True,exist_ok=True,mode=0o700)
        with (warehouse/'.lock').open('a') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            db=duckdb.connect(str(warehouse/'markets.duckdb'))
            try:
                db.execute('BEGIN')
                db.execute('CREATE TABLE IF NOT EXISTS runs (market VARCHAR, run_key VARCHAR, rows BIGINT, mae DOUBLE, rmse DOUBLE, r2 DOUBLE, model VARCHAR, sha256 VARCHAR, PRIMARY KEY(market,run_key))')
                db.execute('CREATE TABLE IF NOT EXISTS yearly_summary (market VARCHAR, run_key VARCHAR, year INTEGER, samples BIGINT, median_price DOUBLE, PRIMARY KEY(market,run_key,year))')
                m=state['metrics'];db.execute('INSERT OR REPLACE INTO runs VALUES (?,?,?,?,?,?,?,?)',[market,run_key,state['rows'],m['mae'],m['rmse'],m['r2'],m['model'],state['sha256']])
                db.execute('INSERT OR REPLACE INTO yearly_summary SELECT ?,?,cast(sale_year as integer), count(*), median(target) FROM read_parquet(?) GROUP BY 3',[market,run_key,str(folder/'silver.parquet')])
                db.execute('COMMIT')
            except Exception:
                db.execute('ROLLBACK');raise
            finally:db.close()
        state.update(status='succeeded',finished_at=datetime.now(timezone.utc).isoformat())
        save(statefile,state)
        save(latest,{'run_key':run_key,'sha256':state['sha256'],'code_sha256':state['code_sha256'],'run_dir':str(folder)})
    else:raise ValueError('Unknown stage')
    state['stage']=stage;save(statefile,state);marker.touch(mode=0o600)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage',choices=['check','ingest','process','quality','train','warehouse']);parser.add_argument('market',choices=MARKETS);parser.add_argument('--run-key',default=os.environ.get('MARKET_RUN_KEY'))
    args=parser.parse_args();os.umask(0o077)
    if not args.run_key:parser.error('MARKET_RUN_KEY or --run-key is required')
    execute(args.stage,args.market,args.run_key)
    print(args.market,args.stage,'OK',flush=True)

if __name__=='__main__':main()

````

## prepare_deploy.py

SHA-256: `e9e03e805efa05dee0f524eaa69c2316cd2a679226915991e515ab8b4fb92073`

````python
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

````

## requirements-dev.txt

SHA-256: `4b9f52905c686448684042367049fdd63cb1459033b3d54d9e490927708e97c1`

````text
-r backend/requirements.txt
-r pipeline/requirements.txt
httpx==0.27.2

````

## test_high_price_analysis.py

SHA-256: `908e6e7ba147ce38fc167ef0f1eea1c697b0cf5f95bc9a21e058c1e7c64bf7ae`

````python
import unittest

from analyze_high_price import quantile, summarize


class HighPriceAnalysisTest(unittest.TestCase):
    def test_group_boundaries_and_error_sign(self):
        rows = [{'actual': value, 'predicted': value - 1, 'covered': value < 4}
                for value in (1, 2, 3, 4)]
        self.assertEqual(quantile([1, 2, 3, 4], .25), 1.75)
        _, groups = summarize(rows, 'actual')
        self.assertEqual([group['n'] for group in groups], [1, 1, 1, 1])
        self.assertTrue(all(group['bias'] == -1 for group in groups))
        self.assertEqual(groups[-1]['coverage'], 0)

    def test_tied_values_are_not_split(self):
        rows = [{'actual': 5, 'predicted': 5, 'covered': True} for _ in range(4)]
        _, groups = summarize(rows, 'actual')
        self.assertEqual(groups[0]['n'], 4)
        self.assertEqual(groups[1:], [None, None, None])


if __name__ == '__main__':
    unittest.main()

````

## test_project.py

SHA-256: `fedfe21ad5079c3b0effc31de44b835d7986f3e89effd8b2f4bcbf60f70d1d45`

````python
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

````

## test_release.py

SHA-256: `5fdc3c0fce7c1d7af1cb8dde529f883228a1753493969d6b0258da6ff481f655`

````python
import hashlib
import json
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

import prepare_deploy as release


class ReleaseTest(unittest.TestCase):
    def test_verified_bundle_has_matching_manifest(self):
        with tempfile.TemporaryDirectory() as folder:
            destination = Path(folder)/'package'
            release.prepare(destinations=[destination])
            manifest = json.loads((destination/'artifacts/manifest.json').read_text())
            for name, expected in manifest.items():
                self.assertEqual(hashlib.sha256((destination/name).read_bytes()).hexdigest(), expected)
            self.assertIn('interval_mean_width', json.loads((destination/'artifacts/ames_market.json').read_text())['metrics'])

    def test_inconsistent_metadata_blocks_packaging(self):
        data = deepcopy(release.load_market(release.ROOT/'artifacts','ames'))
        data['cqr']['correction'] += 100.
        with tempfile.TemporaryDirectory() as folder, patch.object(release,'load_market',return_value=data):
            destination = Path(folder)/'package'
            with self.assertRaises(AssertionError):
                release.prepare(destinations=[destination])
            self.assertFalse(destination.exists())

    def test_corrupt_segment_metrics_are_rejected(self):
        data = deepcopy(release.load_market(release.ROOT/'artifacts','ames'))
        data['cqr']['segments'][0]['coverage'] = 0.
        with patch.object(release, 'load_market', return_value=data), self.assertRaises(AssertionError):
            release.validate_market(release.ROOT/'artifacts', 'ames')

````

## train.py

SHA-256: `9647c4461e9f2aae3e37d88532d93ef99bf3c7fe4ef075fa217de50c2979f417`

````python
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

````
