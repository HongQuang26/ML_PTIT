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
