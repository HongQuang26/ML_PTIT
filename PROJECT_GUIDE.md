# Residential Property Market Analysis — submission guide

Dự án Machine Learning dùng Ames và King County. Đây là điểm bắt đầu để chọn đúng phiên bản tài liệu trong repository có cả các bản lịch sử.

## Tài liệu chính thức

- [Slide LaTeX tự chứa](slides/ml-focused/Machine_Learning_Presentation.tex) và [PDF](slides/ml-focused/Machine_Learning_Presentation.pdf): 24 slide chính + 4 phụ lục, tập trung ML. Bìa môn Học máy, giảng viên Thầy N.X Đức, ba thành viên để tự điền.
- [Lời thuyết trình hai người](speaking-script/Presentation_Script_Two_Speakers.md), kèm bản riêng người 1 (slide 1–12) và người 2 (slide 13–24). Mục tiêu 20 phút; lần tập đầu có thể 20–22 phút.
- [Báo cáo hiện tại](bao-cao-btl/Bao_cao_Residential_Property_Market_Analysis.md) và PDF cùng tên.
- [Phụ lục mã nguồn](bao-cao-btl/PHU_LUC_MA_NGUON_DAY_DU.md) và `MA_NGUON_DU_AN.zip`: mã hiện tại, không chứa thư viện đã cài, dữ liệu thô hoặc model nhị phân. Dữ liệu/model của repository được lưu riêng trong dự án.
- [Mã nguồn, dữ liệu, model và cách chạy](residential-property-market-analysis/README.md).
- [Rà soát cuối](FINAL_REVIEW_2026-12-11.md).

Các tệp ở `slides/main.*`, `slides/refined/`, `slides/defense_2026/` và các ZIP slide cũ là phiên bản lịch sử. Chúng được giữ để đối chiếu; dùng `slides/ml-focused/` khi thuyết trình. `Phu_luc_ma_nguon.pdf` cũng được tạo lại từ phụ lục Markdown hiện tại; xem hướng dẫn trong thư mục báo cáo khi sao chép mã từ bản PDF.

## Tái lập slide

Tệp LaTeX chính không cần thư mục ảnh khi biên dịch. Dùng XeLaTeX hai lần hoặc `tectonic Machine_Learning_Presentation.tex`. Để cập nhật số liệu từ artifact, chạy `python slides/ml-focused/assets/make_ml_figures.py`, tiếp theo `python slides/ml-focused/insert_inline_charts.py`, rồi biên dịch lại. Script hình cần ReportLab và Poppler. Các khối biểu đồ có marker và được thay lại có kiểm soát; chạy lặp với cùng dữ liệu không đổi tệp.

## Phạm vi và kết quả

Hai thị trường được huấn luyện riêng, giá theo USD lịch sử. XGBoost có MAE test khoảng 21.115 USD ở Ames và 103.218 USD ở King County. CQR và TreeSHAP đã triển khai; so sánh CQR trên test đã dùng để phân tích chỉ mang tính thăm dò. Không kết luận dự đoán giá nhà hiện tại, quan hệ nhân quả từ SHAP hoặc bảo đảm 90% cho mỗi căn/nhóm.

Pipeline Airflow dùng snapshot cục bộ, không tự cào dữ liệu mới hay tự triển khai model. Các kiểm thử pipeline không tương đương chạy toàn bộ DAG trên Airflow.

## Demo

- Frontend: https://residential-market-lab-hq.rockyhyssop2.chatgpt.site
- API: https://residential-market-api.vercel.app/docs

Dữ liệu nguồn được giữ nguyên checksum. Kiểm tra điều kiện sử dụng của từng nguồn trước khi tái phân phối. Chỉ nạp model joblib đáng tin cậy.
