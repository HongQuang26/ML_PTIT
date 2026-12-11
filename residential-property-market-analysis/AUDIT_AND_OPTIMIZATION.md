# Rà soát và tối ưu dự án — 6/12/2026

Phạm vi: mã huấn luyện và CQR, hai gói backend, frontend và bước đóng gói mô hình. Các sửa đổi đã triển khai lên backend Vercel và frontend Sites ngày 6/12/2026 sau yêu cầu triển khai tiếp theo. Chưa đẩy repository GitHub trong đợt này.

## 1. Mô hình

Đã đọc `train.py`, `features.py`, `cqr.py`, các artifact và kiểm thử liên quan. Các phép biến đổi nằm trong pipeline và được fit trong từng fold. King County chia nhóm bằng ID căn nhà; tập hiệu chỉnh được tách khỏi lựa chọn mô hình. XGBoost được chọn theo RMSE CV. Dự đoán của mô hình lưu trên đĩa khớp với các kết quả đã báo cáo.

Các điểm đã sửa:

- `load_data` từ chối target vô hạn, input vô hạn và cột hoàn toàn thiếu. Trước đó một số trường hợp có thể lọt qua kiểm tra `isna` và gây lỗi sâu trong huấn luyện.
- Phân vị conformal từ chối mảng rỗng, sai số không hữu hạn và sai số không phải vector. Điểm CQR có thể âm nên không ép toàn bộ điểm hiệu chỉnh thành số dương.
- Hàm tạo cận CQR kiểm tra shape, giá trị hữu hạn và hiệu chỉnh không âm, tránh ghi hoặc dùng khoảng hỏng.
- Lệnh `prepare_deploy.py` tính lại dự đoán và các chỉ số từ model, xác nhận bán kính conformal từ calibration, xác nhận hiệu chỉnh, coverage và độ rộng CQR trước khi đóng gói. Không thay model vì chỉ nhìn vào kết quả test.

Kết quả dự đoán điểm được xác nhận lại, không huấn luyện lại hay công bố cải thiện độ chính xác mới:

| Thị trường | MAE USD | RMSE USD | R² |
|---|---:|---:|---:|
| Ames | 21.115 | 33.039 | 0,864 |
| King County | 103.218 | 195.833 | 0,725 |

Giới hạn khoa học còn lại: dữ liệu lịch sử; Ames thiếu ID căn nhà đáng tin cậy; test đã được dùng để chẩn đoán; chưa có kiểm thử địa lý hoặc dữ liệu mới độc lập. CQR vẫn có độ bao phủ thấp hơn mục tiêu ở một số nhóm. Các điểm này cần dữ liệu và thiết kế thực nghiệm mới, không thể khắc phục bằng sửa mã giao diện hoặc tăng số cây.

## 2. Backend

Đã kiểm tra cả `backend/api.py` và `backend-vercel/api.py`, đường nạp model, metadata, cận dự đoán, SHAP và các kiểm tra đầu vào.

| Vấn đề | Sửa đổi |
|---|---|
| Hai bản API viết riêng, dễ sai khác | Chọn `backend/api.py` làm nguồn; lệnh đóng gói sao chép sang gói Vercel và xác nhận manifest |
| Sao chép model và số liệu thủ công, dễ lẫn phiên bản | Kiểm tra cả hai thị trường trước khi sửa gói; tạo SHA-256 manifest cho các tệp phục vụ |
| Backend đọc nhiều CSV để tạo lại thống kê | Đóng gói JSON tổng hợp; API ưu tiên JSON này khi có |
| SHAP gắn tên cột bằng vị trí cố định | Lấy tên từ preprocessing đã fit và gộp one-hot location; kiểm tra số cột và giá trị hữu hạn |
| Thiếu kiểm tra radius/correction và bộ CQR không đầy đủ | Trả lỗi 503 rõ khi metadata và model không đồng bộ; từ chối hiệu chỉnh hỏng |
| Đầu vào có trường dư hoặc số phòng tắm sai bước | Từ chối trường không thuộc schema; King County nhận bước 0,25, Ames nhận số phòng tắm đầy đủ |
| Độ rộng split conformal chưa có để so sánh | Tính trung bình trên test có chặn cận dưới ở 0; đưa vào metadata |

Lệnh đóng gói không tự triển khai lên dịch vụ công khai. Manifest dùng để đối chiếu các tệp của gói; chỉ nạp joblib từ nguồn tin cậy. Không thêm cơ chế xác thực hoặc thu thập dữ liệu người dùng vào API học thuật hiện tại.

## 3. Frontend

Đã đọc `main.jsx`, `Charts.jsx`, `scenarios.js`, cấu hình API và style liên quan. Các sửa đổi:

- Khi chạy localhost, cấu hình mặc định trỏ API localhost; biến `VITE_API_URL` có thể ghi đè để dùng preview hoặc production. Trước đó file cấu hình công khai luôn thắng biến môi trường và khiến kiểm thử cục bộ dễ gọi nhầm backend.
- Request có timeout 30 giây, xử lý trang lỗi HTML/non-JSON bằng thông báo dễ hiểu và hủy request khi đổi đầu vào, đổi thị trường hoặc rời component. Kết quả cũ không được cập nhật vào form mới.
- Kiểm tra phản hồi dự đoán trước khi render, loại giá/cận không hữu hạn hoặc đảo cận.
- Tách lazy chart và Error Boundary để lỗi tải biểu đồ không làm mất toàn bộ ứng dụng; bảng số liệu vẫn có thể đọc.
- Bổ sung độ rộng split conformal, bảng coverage CQR của từng phân khúc và lời giải thích rằng CQR có thể không bao gồm dự đoán điểm từ model riêng.
- Giới hạn năm xây theo năm giao dịch đang chọn; tôn trọng tùy chọn giảm chuyển động khi cuộn trang.
- Bỏ import không dùng; thêm `npm test`; bổ sung ignore thư viện, build và cấu hình cục bộ vào Git.

Không thay lại toàn bộ CSS hay thư viện biểu đồ trong đợt sửa này vì chưa có bằng chứng cho thấy việc đó giải quyết lỗi chức năng đã xác định.

## 4. Kiểm tra đã hoàn tất

- 10 kiểm thử ML, phân tích và đóng gói.
- 5 kiểm thử backend thường và cùng 5 kiểm thử cho backend Vercel.
- 2 kiểm thử pipeline: snapshot → silver → warehouse và từ chối checksum sai; bước huấn luyện nặng trong test được giả lập.
- 5 kiểm thử frontend: API config, phản hồi hỏng, lỗi HTTP, timeout/cancel và so sánh kịch bản.
- Build frontend production thành công.
- Đóng gói thực tế cả hai backend; đối chiếu manifest SHA-256 của 12 tệp trong mỗi gói.
- Thử trực tiếp UI localhost với Ames và King County, mở giải thích TreeSHAP và bảng đánh đổi CQR; không có lỗi JavaScript được ghi nhận trong luồng đã thử.

Chưa chạy lại toàn bộ quy trình huấn luyện 5-fold hoặc DAG Airflow thật; chưa thực hiện kiểm thử tải và audit CVE bằng cơ sở dữ liệu chuyên dụng. Các sửa đổi về kiểm tra dữ liệu không làm thay đổi thuật toán hoặc model đã lưu.

## 5. Cách tái lập

Cài Python 3.11 và `pip install -r requirements-dev.txt`. Trên macOS cần OpenMP cho XGBoost. Chạy các lệnh trong README, sau đó `python prepare_deploy.py` từ gốc dự án. Các gói đã được chuẩn bị nhưng cần triển khai lại để cập nhật dịch vụ công khai.

## 6. Xác minh production sau triển khai

Backend `dpl_DzKoWxAnNKzdaHLitNwp3csK1k8B` ở trạng thái READY; Sites phiên bản 8 xuất bản thành công, giữ quyền truy cập công khai. Đã gọi dự đoán cho cả Ames và King County, kiểm tra CQR, tổng SHAP và từ chối trường đầu vào dư/bước phòng tắm không hợp lệ. Website công khai đã hiển thị dự đoán và bảng CQR theo phân khúc; không ghi nhận lỗi JavaScript trong luồng đã thử. Bản ghi triển khai ở `../deploy/release_2026-12-06.json`.
