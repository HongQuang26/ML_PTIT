# Data pipeline cho Ames và King County

Pipeline xử lý hai bộ dữ liệu lịch sử ban đầu của dự án, **Ames** và **King County**. Dữ liệu đầu vào là hai snapshot cục bộ `data/ames.csv` và `data/king_county.csv`, được kiểm tra bằng `SHA256SUMS`. Đây là dữ liệu lịch sử và pipeline không tự thu thập giá nhà mới.

Luồng chạy: kiểm tra checksum → sao chép bronze → chuẩn hóa silver → kiểm tra chất lượng và chia nhóm → huấn luyện bằng `train.py` hiện có → ghi thống kê theo năm và chỉ số mô hình vào DuckDB. Mỗi lần chạy tạo mô hình và báo cáo riêng trong `data_lake/us/`; không tự thay mô hình API hoặc triển khai website. Các dữ liệu và kết quả đã được tạo trước đó không tự động bị xóa.

Sau khi cài các thư viện tại `pipeline/requirements.txt`, từ thư mục gốc dự án:

```bash
python -m unittest discover -s pipeline -p 'test*.py' -v
```

Xem [hướng dẫn Airflow](airflow/README.md) để chạy tự động theo lịch. Trên macOS, XGBoost có thể cần OpenMP. Không công bố data lake hoặc nạp mô hình joblib không đáng tin cậy.
