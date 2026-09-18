# Linear Regression Assignment

Bài làm gồm hai nội dung:

1. Cài đặt hồi quy tuyến tính bằng gradient descent trên bộ dữ liệu SGEMM GPU Kernel Performance.
2. Xây dựng Fourier basis và so sánh OLS, Ridge, LASSO trên bộ dữ liệu Bike Sharing.

## Cách chạy

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python scripts/run_all.py
.venv/bin/pytest -q
```

Dữ liệu được tải từ UCI vào thư mục `data/raw/`. Kết quả được lưu trong `artifacts/tables/` và `artifacts/figures/`.

## Cấu trúc thư mục

```text
src/ml_assignment/       mã nguồn
scripts/                 các tệp dùng để chạy bài
tests/                   kiểm thử
report/REPORT.md         nội dung báo cáo
output/pdf/              báo cáo PDF
output/notebook/         notebook
artifacts/               bảng kết quả và biểu đồ
```

## Nguồn dữ liệu

- Paredes, E. và Ballester-Ripoll, R. (2017), *SGEMM GPU Kernel Performance*, DOI: 10.24432/C5MK70.
- Fanaee-T, H. (2013), *Bike Sharing*, DOI: 10.24432/C5W894.
