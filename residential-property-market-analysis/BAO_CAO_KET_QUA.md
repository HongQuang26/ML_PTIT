# Báo cáo thực nghiệm: Residential Property Market Analysis

## Mục tiêu và phương pháp

Dự đoán giá giao dịch của từng căn nhà theo đặc điểm và vị trí, phân tích thị trường, sai số và độ bất định. Ames, Iowa (2006–2010) và King County, Washington (2014–2015) được huấn luyện riêng. Đơn vị là USD lịch sử; không điều chỉnh lạm phát và không sử dụng để định giá nhà hiện tại. Nguồn, điều kiện sử dụng và lệnh chạy có trong [README](README.md).

Phân chia theo nhóm căn nhà (King County dùng ID, Ames không có ID nên dùng mỗi dòng một nhóm). Tập kiểm thử và hiệu chỉnh được giữ ngoài việc chọn mô hình. Bên trong tập huấn luyện, sử dụng GroupKFold 5 fold để so sánh dự đoán trung vị, Ridge, Random Forest và hai cấu hình XGBoost; lựa chọn theo RMSE trung bình. Tiền xử lý được fit trong từng fold. Giá được biến đổi log1p khi fit và trở về USD bằng expm1. Các đặc trưng gồm diện tích sử dụng và đất, phòng ngủ, phòng tắm, năm xây, năm bán, khu vực và tuổi nhà. Số phòng tắm Ames chỉ tính phòng tắm đầy đủ, trong khi King County tính cả phòng tắm một phần.

Sai số và tầm quan trọng dưới đây chỉ dùng để phân tích sau lựa chọn, không dùng để chọn lại mô hình. Thí nghiệm theo năm là thăm dò trên cùng bộ dữ liệu, không phải đánh giá trên bộ dữ liệu ngoài độc lập.

## Ames: dữ liệu và kết quả

Có 2,930 dòng; giá trung vị 160,000 USD; các tập huấn luyện/hiệu chỉnh/kiểm thử có 1,875/469/586 dòng. Dữ liệu có 0 giá trị thiếu trong các đặc trưng đầu vào, 1 dòng năm xây sau năm bán, 8 dòng có 0 phòng ngủ và không có ID căn nhà để xác định giao dịch lặp. Các bản ghi lạ được giữ nguyên; năm xây sau năm bán cho tuổi nhà bằng 0. Không tự suy diễn các giá trị này là lỗi chắc chắn.

### Thị trường theo năm

| Năm | Số giao dịch | Giá trung vị ($) | Giá trung bình ($) |
|---|---|---|---|
| 2006 | 625 | 159,500 | 181,762 |
| 2007 | 694 | 165,125 | 185,138 |
| 2008 | 622 | 161,000 | 178,842 |
| 2009 | 648 | 160,850 | 181,405 |
| 2010 | 341 | 155,000 | 172,598 |

Giá trung vị theo năm mô tả tập căn được bán trong năm đó; thay đổi có thể do cơ cấu căn nhà, không suy ra chỉ số tăng giá hay quan hệ nhân quả. King County chỉ bao phủ một phần của năm 2014 và 2015, nên số giao dịch từng năm không đại diện tổng giao dịch cả năm.

### Cross-validation và kiểm thử

| Mô hình | RMSE CV ($) | Độ lệch RMSE ($) | MAE CV ($) | R² CV |
|---|---|---|---|---|
| XGBoost | 29,557 | 1,092 | 20,098 | 0.846 |
| XGBoost (depth 3) | 30,170 | 1,083 | 20,478 | 0.839 |
| Random Forest | 32,401 | 2,410 | 21,332 | 0.816 |
| Ridge | 32,823 | 2,045 | 22,769 | 0.811 |
| Median baseline | 77,605 | 5,584 | 52,268 | -0.054 |

Chọn **XGBoost** theo RMSE CV; RMSE CV thấp hơn đối chứng trung vị 61.9%. Trên tập kiểm thử: RMSE **33,039 USD**, MAE **21,115 USD**, R² **0.864**. Khoảng dự đoán hiệu chỉnh có bán kính 58,938 USD, độ bao phủ thực nghiệm 93.7%, so với mức mục tiêu 90%.

### Sai số và độ bao phủ theo giá

| Phân khúc giá thực tế | Số căn | Giá trung vị ($) | MAE ($) | Sai lệch trung bình ($) | Bao phủ thực nghiệm |
|---|---|---|---|---|---|
| Thấp | 148 | 111,000 | 16,590 | 6,948 | 98.0% |
| Trung bình thấp | 147 | 145,400 | 12,487 | -3,688 | 99.3% |
| Trung bình cao | 144 | 191,875 | 17,993 | 3,954 | 99.3% |
| Cao | 147 | 285,000 | 37,356 | -16,700 | 78.2% |

Ở nhóm giá cao, độ bao phủ thực nghiệm là **78.2%** và sai lệch trung bình là **-16,700 USD**. Kết quả này cho thấy độ bao phủ chung không phản ánh đồng đều mọi phân khúc. Sai lệch = dự đoán trừ giá thực. Phân khúc được xác định theo giá thực tế sau kiểm thử để chẩn đoán, không thể xác định từ giá thực chưa biết khi dự đoán. Bao phủ trong từng nhóm chỉ là thống kê quan sát; phương pháp không bảo đảm 90% cho từng nhóm. Theo permutation importance (tối đa 500 căn kiểm thử), ba đặc trưng đứng đầu là diện tích sử dụng, năm xây, diện tích đất. Các biến tương quan có thể chia sẻ tầm quan trọng; đây không phải kết luận nhân quả.

### Kiểm tra theo thời gian

Huấn luyện cấu hình XGBoost cố định trên các năm trước 2010 (2,589 dòng), kiểm tra trên năm 2010 (341 dòng): RMSE **27,730 USD**, MAE **20,139 USD**, R² **0.862**. Đã bỏ 0 dòng trước đó có cùng nhóm với tập kiểm tra theo thời gian. Đây là phép thử bổ sung với cấu hình cố định đã từng được xét trên bộ dữ liệu này; kết quả mang tính thăm dò, không phải kiểm thử ngoài hay so sánh nhân quả với kết quả chia ngẫu nhiên vì tập và kích thước khác nhau.

## King County: dữ liệu và kết quả

Có 21,613 dòng; giá trung vị 450,000 USD; các tập huấn luyện/hiệu chỉnh/kiểm thử có 13,821/3,468/4,324 dòng. Dữ liệu có 0 giá trị thiếu trong các đặc trưng đầu vào, 12 dòng năm xây sau năm bán, 13 dòng có 0 phòng ngủ và 177 dòng vượt quá số nhóm ID. Các bản ghi lạ được giữ nguyên; năm xây sau năm bán cho tuổi nhà bằng 0. Không tự suy diễn các giá trị này là lỗi chắc chắn.

### Thị trường theo năm

| Năm | Số giao dịch | Giá trung vị ($) | Giá trung bình ($) |
|---|---|---|---|
| 2014 | 14633 | 450,000 | 539,181 |
| 2015 | 6980 | 450,500 | 541,989 |

Giá trung vị theo năm mô tả tập căn được bán trong năm đó; thay đổi có thể do cơ cấu căn nhà, không suy ra chỉ số tăng giá hay quan hệ nhân quả. King County chỉ bao phủ một phần của năm 2014 và 2015, nên số giao dịch từng năm không đại diện tổng giao dịch cả năm.

### Cross-validation và kiểm thử

| Mô hình | RMSE CV ($) | Độ lệch RMSE ($) | MAE CV ($) | R² CV |
|---|---|---|---|---|
| XGBoost | 188,947 | 11,808 | 101,663 | 0.724 |
| Random Forest | 195,932 | 11,017 | 102,890 | 0.703 |
| XGBoost (depth 3) | 197,794 | 10,481 | 109,019 | 0.697 |
| Ridge | 291,910 | 188,444 | 94,901 | 0.035 |
| Median baseline | 370,430 | 16,104 | 220,580 | -0.061 |

Chọn **XGBoost** theo RMSE CV; RMSE CV thấp hơn đối chứng trung vị 49.0%. Trên tập kiểm thử: RMSE **195,833 USD**, MAE **103,218 USD**, R² **0.725**. Khoảng dự đoán hiệu chỉnh có bán kính 209,471 USD, độ bao phủ thực nghiệm 89.6%, so với mức mục tiêu 90%.

### Sai số và độ bao phủ theo giá

| Phân khúc giá thực tế | Số căn | Giá trung vị ($) | MAE ($) | Sai lệch trung bình ($) | Bao phủ thực nghiệm |
|---|---|---|---|---|---|
| Thấp | 1081 | 259,000 | 59,932 | 53,731 | 98.3% |
| Trung bình thấp | 1086 | 387,932 | 55,086 | 19,362 | 97.7% |
| Trung bình cao | 1092 | 538,000 | 80,906 | -23,897 | 96.5% |
| Cao | 1065 | 845,800 | 219,114 | -166,990 | 65.4% |

Ở nhóm giá cao, độ bao phủ thực nghiệm là **65.4%** và sai lệch trung bình là **-166,990 USD**. Kết quả này cho thấy độ bao phủ chung không phản ánh đồng đều mọi phân khúc. Sai lệch = dự đoán trừ giá thực. Phân khúc được xác định theo giá thực tế sau kiểm thử để chẩn đoán, không thể xác định từ giá thực chưa biết khi dự đoán. Bao phủ trong từng nhóm chỉ là thống kê quan sát; phương pháp không bảo đảm 90% cho từng nhóm. Theo permutation importance (tối đa 500 căn kiểm thử), ba đặc trưng đứng đầu là diện tích sử dụng, khu vực, diện tích đất. Các biến tương quan có thể chia sẻ tầm quan trọng; đây không phải kết luận nhân quả.

### Kiểm tra theo thời gian

Huấn luyện cấu hình XGBoost cố định trên các năm trước 2015 (14,497 dòng), kiểm tra trên năm 2015 (6,980 dòng): RMSE **194,089 USD**, MAE **109,086 USD**, R² **0.714**. Đã bỏ 136 dòng trước đó có cùng nhóm với tập kiểm tra theo thời gian. Đây là phép thử bổ sung với cấu hình cố định đã từng được xét trên bộ dữ liệu này; kết quả mang tính thăm dò, không phải kiểm thử ngoài hay so sánh nhân quả với kết quả chia ngẫu nhiên vì tập và kích thước khác nhau.

## Độ bất định, giới hạn và hướng mở rộng

Split conformal tính phân vị của sai số tuyệt đối trên tập hiệu chỉnh tách biệt; khoảng cố định theo USD có thể rộng với căn giá thấp và hẹp với căn giá cao. Bảo đảm độ bao phủ biên cần giả định tính trao đổi của điểm hiệu chỉnh và điểm mới; các căn cùng nhóm và thay đổi thời gian/không gian có thể vi phạm điều kiện này. Phân chia theo ID không tự nó bảo đảm giả định conformal cho các giao dịch phụ thuộc. Tham khảo [JMLR 2024](https://jmlr.org/papers/v25/23-1553.html) và [Conformal Prediction: A Data Perspective](https://doi.org/10.1145/3736575).

Rủi ro còn lại: dữ liệu cũ; Ames thiếu ID trong bản hiện dùng (có các dòng trùng tọa độ); chưa đánh giá trên thị trường ngoài mẫu hoặc theo vùng địa lý giữ riêng; chỉ dùng một số đặc trưng để hỗ trợ biểu mẫu. Dữ liệu ngoại lệ được giữ lại, vì vậy có thể ảnh hưởng RMSE. Không nên xem R² là tỷ lệ thay đổi giá do mô hình gây ra. Các kết quả kiểm thử đã được dùng để phân tích; muốn tiếp tục điều chỉnh mô hình cần một bộ kiểm thử mới hoặc đánh giá lồng nhau.

Hướng nghiên cứu thêm: [Skew-adaptive conformal prediction, bản thảo 2026](https://arxiv.org/abs/2605.16145) điều chỉnh khoảng theo độ lệch và thang sai số cục bộ; dự án này chưa triển khai hay đánh giá phương pháp đó. Có thể nghiên cứu thêm đánh giá theo không gian, dữ liệu mới và đặc trưng chất lượng nhà, với quy trình lựa chọn mô hình trên tập huấn luyện riêng.
