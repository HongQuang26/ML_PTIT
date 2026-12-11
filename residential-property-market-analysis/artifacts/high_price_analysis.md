# Phân tích sai số dự đoán theo phân khúc

Phân tích mô tả từ các dự đoán kiểm thử đã lưu của mô hình hiện tại, không huấn luyện hay chọn lại mô hình. Sai lệch = dự đoán − giá thực; âm nghĩa là trung bình dự đoán thấp. Bao phủ là tỉ lệ giá thực nằm trong khoảng split conformal hiện tại.

Các nhóm dùng ngưỡng tứ phân vị nội bộ của chính tập kiểm thử; giá trị bằng ngưỡng được xếp vào nhóm thấp hơn nên số căn có thể không bằng nhau. Nhóm theo giá thực chỉ biết sau giao dịch. Nhóm theo giá dự đoán có thể nhận biết khi dự đoán, nhưng ngưỡng dưới đây chỉ mang tính mô tả tập kiểm thử và không phải ngưỡng triển khai.

Khoảng Wilson cho độ bao phủ là phép xấp xỉ mô tả, giả định các quan sát độc lập; giao dịch liên quan hoặc thay đổi theo thời gian có thể vi phạm giả định. Đây không phải bảo đảm độ bao phủ cho từng phân khúc. Không dùng kết quả này vừa để điều chỉnh mô hình vừa báo cáo là kiểm thử độc lập.

## Ames

### Phân nhóm theo giá thực

Ngưỡng tứ phân vị (USD): 130,000, 165,000, 228,375.

| Nhóm | Số căn | Giá thực trung vị ($) | MAE ($) | Sai lệch ($) | Dự đoán thấp | Bao phủ | KTC Wilson 95% |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q1 | 148 | 111,000 | 16,590 | 6,948 | 41.9% | 98.0% | 94.2%–99.3% |
| Q2 | 147 | 145,400 | 12,487 | -3,688 | 59.2% | 99.3% | 96.2%–99.9% |
| Q3 | 144 | 191,875 | 17,993 | 3,954 | 46.5% | 99.3% | 96.2%–99.9% |
| Q4 | 147 | 285,000 | 37,356 | -16,700 | 66.7% | 78.2% | 70.9%–84.1% |

### Phân nhóm theo giá dự đoán

Ngưỡng tứ phân vị (USD): 129,469, 162,507, 225,309.

| Nhóm | Số căn | Giá thực trung vị ($) | MAE ($) | Sai lệch ($) | Dự đoán thấp | Bao phủ | KTC Wilson 95% |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q1 | 147 | 116,000 | 15,375 | -2,245 | 62.6% | 99.3% | 96.2%–99.9% |
| Q2 | 146 | 144,000 | 13,170 | 489 | 49.3% | 99.3% | 96.2%–99.9% |
| Q3 | 146 | 191,875 | 18,674 | -3,231 | 50.0% | 95.2% | 90.4%–97.7% |
| Q4 | 147 | 281,000 | 37,170 | -4,551 | 52.4% | 81.0% | 73.8%–86.5% |

## King County

### Phân nhóm theo giá thực

Ngưỡng tứ phân vị (USD): 324,988, 450,000, 650,000.

| Nhóm | Số căn | Giá thực trung vị ($) | MAE ($) | Sai lệch ($) | Dự đoán thấp | Bao phủ | KTC Wilson 95% |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q1 | 1,081 | 259,000 | 59,932 | 53,731 | 15.2% | 98.3% | 97.4%–98.9% |
| Q2 | 1,086 | 387,932 | 55,086 | 19,362 | 42.4% | 97.7% | 96.6%–98.4% |
| Q3 | 1,092 | 538,000 | 80,906 | -23,897 | 65.5% | 96.5% | 95.3%–97.5% |
| Q4 | 1,065 | 845,800 | 219,114 | -166,990 | 78.3% | 65.4% | 62.5%–68.2% |

### Phân nhóm theo giá dự đoán

Ngưỡng tứ phân vị (USD): 344,027, 441,601, 605,357.

| Nhóm | Số căn | Giá thực trung vị ($) | MAE ($) | Sai lệch ($) | Dự đoán thấp | Bao phủ | KTC Wilson 95% |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q1 | 1,081 | 270,000 | 49,623 | 10,955 | 37.1% | 99.0% | 98.2%–99.4% |
| Q2 | 1,081 | 395,000 | 67,992 | -8,131 | 48.8% | 97.3% | 96.2%–98.1% |
| Q3 | 1,081 | 526,000 | 93,801 | -22,404 | 55.3% | 91.3% | 89.5%–92.8% |
| Q4 | 1,081 | 825,000 | 201,457 | -95,898 | 59.8% | 70.9% | 68.1%–73.5% |

## Hướng kiểm chứng tiếp theo

- Thử khoảng dự đoán thích ứng và so sánh độ bao phủ, độ rộng và sai lệch theo nhóm trên bộ kiểm thử mới.
- Đánh giá đặc trưng chất lượng, vị trí và các mô hình khác bằng dữ liệu huấn luyện; chỉ chọn đặc trưng có thể thu thập khi dự đoán.
- Dữ liệu giao dịch là lịch sử; không suy diễn kết quả thành định giá hiện tại hay quan hệ nhân quả.
