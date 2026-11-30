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

Mở địa chỉ Vite hiển thị; frontend hiện gọi API Vercel đã triển khai. Để gọi backend cục bộ, đặt `window.MARKET_API_URL = '';` trong `frontend/public/config.js`; khi chạy trên localhost, ứng dụng sẽ dùng `http://127.0.0.1:8000`. API có tài liệu tương tác tại `http://127.0.0.1:8000/docs`. Để trỏ đến backend khác, sửa `frontend/public/config.js` thành `window.MARKET_API_URL = 'https://<backend-host>';` và build lại. Không đặt bí mật trong frontend. API chỉ cung cấp dữ liệu học thuật và dự đoán công khai, không có thông tin cá nhân hoặc xác thực; CORS cho phép mọi origin, không cho credentials.

## Triển khai hiện tại

Frontend được triển khai bằng Sites; API FastAPI chạy độc lập tại `https://residential-market-api.vercel.app`. Mã nguồn được triển khai trên Vercel nằm trong `backend-vercel/`; `xgboost-cpu` có cùng phiên bản mô hình và tránh cài các thư viện GPU không cần thiết. Thư mục `backend/` vẫn có Dockerfile để chạy cục bộ hoặc triển khai qua Render/Hugging Face Docker. Hugging Face ZeroGPU đã không chạy vì nền tảng yêu cầu hàm GPU, trong khi ứng dụng chỉ dùng CPU.

## Hugging Face Spaces

Tạo Space **Docker**, chọn CPU Basic và thiết lập công khai nếu cần giảng viên truy cập. Tải nội dung của thư mục `backend/` lên repository của Space, gồm `api.py`, `features.py`, `requirements.txt`, `Dockerfile`, `README.md` và thư mục `artifacts/`. Chờ build, kiểm tra `https://<space-host>/api/health`, `/docs` và thử cả hai thị trường. Dùng URL của Space (không có dấu `/` cuối) cho `MARKET_API_URL` trước khi build/deploy frontend. Hướng dẫn: [Docker Spaces](https://huggingface.co/docs/hub/en/spaces-sdks-docker).

## Kiểm thử và tái lập

Trong `backend/`, cài thêm `httpx==0.27.2` rồi chạy `python -m unittest -v`. Ở thư mục gốc: `python train.py`, `python -m unittest -v`, sau đó `python bao_cao.py` để tái tạo báo cáo. Môi trường huấn luyện cần `numpy==1.26.4`, `pandas==2.2.3`, `scikit-learn==1.5.2`, `xgboost==2.1.3`, `joblib==1.4.2`. Sau khi huấn luyện phải sao chép `features.py` và `artifacts/` mới vào `backend/`; kiểm thử lại và triển khai lại backend, frontend sẽ dùng dữ liệu mới. Chỉ nạp file joblib đáng tin cậy.

Xem [báo cáo phân tích](BAO_CAO_KET_QUA.md) để biết cách chia nhóm, đánh giá theo thời gian, nguồn dữ liệu và giới hạn của khoảng dự đoán. Tập kiểm thử đã dùng để chẩn đoán; nếu tiếp tục tinh chỉnh theo kết quả này cần một bộ kiểm thử mới hoặc đánh giá lồng nhau.

## Data pipeline

Xem [pipeline/README.md](pipeline/README.md) để kiểm tra và xử lý hai bộ dữ liệu cục bộ Ames và King County, lưu vào data lake và huấn luyện lại mô hình. Pipeline không tự tìm dữ liệu mới hoặc thay mô hình đang phục vụ trên website.

### Điều phối tự động

Xem [hướng dẫn Apache Airflow và DuckDB](pipeline/airflow/README.md) để chạy DAG kiểm tra dữ liệu, kiểm tra chất lượng và huấn luyện vào 00:00 thứ Hai giờ Việt Nam.
