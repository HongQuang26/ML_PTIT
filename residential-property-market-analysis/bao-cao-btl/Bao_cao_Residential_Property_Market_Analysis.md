# BÁO CÁO BÀI TẬP LỚN MÔN MACHINE LEARNING

## PHÂN TÍCH THỊ TRƯỜNG NHÀ Ở VÀ DỰ ĐOÁN GIÁ GIAO DỊCH

**Residential Property Market Analysis**

- Trường / khoa: .............................................................
- Học phần / lớp: .............................................................
- Giảng viên hướng dẫn: ...................................................
- Sinh viên thực hiện / mã sinh viên:
  - Nguyễn Hồng Quang - B23DCVT361
  - Nguyễn Trọng Nam Khánh - B23DCCE052
  - Vũ Dũng - B23DCVT110
- Thời gian hoàn thành: ....................................................

---

## Tóm tắt

Bài tập xây dựng một hệ thống phân tích và dự đoán giá giao dịch nhà ở từ dữ liệu lịch sử. Hệ thống giải quyết bài toán hồi quy có giám sát: nhận đặc trưng về diện tích, số phòng, năm xây dựng, năm bán và vị trí; trả về giá dự đoán bằng USD cùng một khoảng dự đoán. Hai thị trường được nghiên cứu độc lập là Ames, Iowa với 2.930 dòng giai đoạn 2006–2010 và King County, Washington với 21.613 dòng giai đoạn 2014–2015.

Sau khi tách dữ liệu huấn luyện, hiệu chỉnh và kiểm thử, bài làm so sánh median baseline, Ridge Regression, Random Forest và hai cấu hình XGBoost bằng GroupKFold 5 phần trên tập huấn luyện. XGBoost được chọn theo RMSE trung bình của cross-validation ở cả hai thị trường. Trên tập kiểm thử, MAE lần lượt là 21.115 USD đối với Ames và 103.218 USD đối với King County; R² lần lượt là 0,864 và 0,725. Split conformal sử dụng tập hiệu chỉnh riêng để tạo khoảng dự đoán với mức mục tiêu 90%; độ bao phủ quan sát lần lượt đạt 93,7% và 89,6%.

Phân tích theo giá thực cho thấy một giới hạn quan trọng: trong nhóm giá cao nhất, độ bao phủ chỉ khoảng 78,2% ở Ames và 65,4% ở King County. Hai mô hình có xu hướng dự đoán thấp ở nhóm này. Dữ liệu là dữ liệu lịch sử, giá không được điều chỉnh lạm phát; ứng dụng chỉ phục vụ học tập, không phải công cụ định giá hiện tại hay thẩm định chuyên nghiệp.

**Từ khóa:** hồi quy, giá nhà, XGBoost, GroupKFold, split conformal, phân tích sai số, FastAPI, React, Airflow.

## Mục lục

1. Mở đầu và phát biểu bài toán
2. Cơ sở lý thuyết
3. Dữ liệu và phân tích khám phá
4. Phương pháp và thiết kế thí nghiệm
5. Kiến trúc hệ thống và triển khai
6. Kết quả thực nghiệm
7. Phân tích lỗi và đánh giá mô hình
8. Kiểm thử, vận hành và tái lập
9. Hạn chế, hướng phát triển và kết luận
10. Tài liệu tham khảo
11. Danh mục mã nguồn và phụ lục

<!-- report-figure-list-start -->

## Danh mục hình

- Hình 2.1. Pipeline tiền xử lý và dự đoán
- Hình 2.2. Minh họa khoảng dự đoán conformal 90%
- Hình 3.1. Phân bố giá bán và biến đổi log của mục tiêu
- Hình 3.2. Tương quan giữa các đặc trưng số và giá bán
- Hình 3.3. Thị trường nhà ở theo năm giao dịch
- Hình 4.1. Quy trình nghiên cứu và đánh giá mô hình
- Hình 4.2. Chia dữ liệu và kiểm định chéo theo nhóm
- Hình 5.1. Kiến trúc hệ thống phân tích và dự đoán
- Hình 5.2. DAG Airflow và các tầng dữ liệu
- Hình 6.1. So sánh mô hình bằng cross-validation
- Hình 6.2. Kết quả của XGBoost trên tập kiểm thử
- Hình 6.3. Giá dự đoán so với giá giao dịch thực tế
- Hình 6.4. Thiết kế đánh giá thăm dò theo thời gian
- Hình 7.1. Chẩn đoán phân bố và xu hướng sai số
- Hình 7.2. Sai số và độ bao phủ theo phân khúc giá
- Hình 7.3. Tầm quan trọng đặc trưng theo phép hoán vị

<!-- report-figure-list-end -->

---

# 1. Mở đầu và phát biểu bài toán

## 1.1. Bối cảnh

Giá bất động sản chịu tác động đồng thời của nhiều yếu tố: diện tích, kết cấu, tuổi nhà, khu vực, thời điểm giao dịch và điều kiện thị trường. Việc so sánh trực tiếp một vài ngôi nhà thường bỏ sót tương tác giữa các yếu tố. Học máy cho phép xây dựng một hàm dự đoán từ dữ liệu giao dịch đã quan sát, sau đó đánh giá mức độ sai lệch trên những bản ghi không dùng để huấn luyện.

Bài toán không chỉ là thu được một con số dự đoán. Người sử dụng cần biết dữ liệu được thu thập ở đâu, giai đoạn nào, mô hình có sai bao nhiêu, phạm vi nào chưa đáng tin cậy và con số đó có ý nghĩa gì. Vì vậy, bài làm kết hợp phân tích dữ liệu, xây dựng mô hình, ước lượng độ bất định và giao diện tương tác.

## 1.2. Mục tiêu

1. Khảo sát hai tập dữ liệu nhà ở khác nhau và mô tả đặc trưng, phân bố giá, thời gian giao dịch.
2. Xây dựng quy trình tiền xử lý và huấn luyện có thể tái lập cho từng thị trường.
3. So sánh các mô hình từ đơn giản đến phi tuyến; lựa chọn theo cùng một chỉ số.
4. Đo sai số trên tập kiểm thử, phân tích sai lệch theo phân khúc giá và theo thời gian.
5. Tạo khoảng dự đoán và giải thích rõ giả định, giới hạn của khoảng đó.
6. Triển khai giao diện web, API và quy trình xử lý dữ liệu phục vụ minh họa.

## 1.3. Bài toán đầu vào và đầu ra

Cho tập dữ liệu $D=\{(x_i,y_i)\}_{i=1}^{N}$, trong đó $x_i$ là đặc trưng của giao dịch thứ $i$, $y_i>0$ là giá giao dịch USD. Tìm mô hình $f$ sao cho dự đoán $\hat y=f(x)$ có sai số thấp trên các giao dịch chưa được dùng để huấn luyện và chọn mô hình.

**Đầu vào:** thị trường, diện tích sử dụng, diện tích đất, số phòng ngủ, số phòng tắm, năm xây dựng, năm giao dịch và khu vực. **Đầu ra:** giá dự đoán $\hat y$, cận dưới $L$, cận trên $U$ và các cảnh báo khi đầu vào nằm ngoài khoảng tham chiếu của tập huấn luyện.

Đây là **hồi quy có giám sát**, vì nhãn giá trong dữ liệu đã biết và biến cần dự đoán có giá trị liên tục. Mô hình được huấn luyện riêng cho Ames và King County; không dùng một mô hình chung cho toàn nước Mỹ. Bài làm không dự đoán xu hướng tương lai, không tư vấn đầu tư và không ước lượng giá thực tế hiện tại.

## 1.4. Lý do lựa chọn hướng giải quyết

Hồi quy là cách phù hợp để dự đoán trực tiếp giá liên tục. Baseline trung vị cung cấp mức tham chiếu đơn giản; Ridge giúp kiểm tra phương án tuyến tính có chính quy; Random Forest và XGBoost học các quan hệ phi tuyến cũng như tương tác giữa đặc trưng. Cross-validation theo nhóm giảm rủi ro thông tin của cùng căn nhà xuất hiện ở hai phía. Tập hiệu chỉnh riêng cho phép nghiên cứu khoảng dự đoán bên cạnh dự đoán điểm. Thiết kế này cân bằng giữa tính dễ giải thích, chất lượng dự đoán và khả năng kiểm chứng.

# 2. Cơ sở lý thuyết

## 2.1. Học có giám sát và tổng quát hóa

Trong học có giám sát, thuật toán học từ các cặp đầu vào–đầu ra đã biết. Mục tiêu không phải chỉ ghi nhớ tập huấn luyện mà là **tổng quát hóa** sang dữ liệu chưa gặp. Nếu đánh giá trên chính dữ liệu dùng để fit, kết quả có thể lạc quan vì mô hình đã nhìn thấy các mẫu đó. Vì vậy dữ liệu được chia thành các phần có vai trò khác nhau và mọi bước học từ dữ liệu, kể cả chuẩn hóa hay điền thiếu, phải được fit trong phạm vi tập cho phép.

**Overfitting** xảy ra khi mô hình bám quá sát đặc thù hoặc nhiễu của tập huấn luyện và suy giảm trên dữ liệu mới. **Underfitting** xảy ra khi mô hình quá đơn giản để mô tả cấu trúc cần thiết. So sánh nhiều mô hình, dùng cross-validation và kiểm thử tách biệt giúp đánh giá hai rủi ro này, nhưng không bảo đảm kết quả sẽ giữ nguyên ở một thị trường hoặc thời gian khác.

## 2.2. Tiền xử lý dữ liệu

### 2.2.1. Xử lý giá trị thiếu

Với đặc trưng số, pipeline sử dụng trung vị của tập fit để điền giá trị thiếu; với biến phân loại, dùng giá trị xuất hiện nhiều nhất. Trung vị ít nhạy hơn trung bình trước một số giá trị cực trị. Thống kê được học bên trong pipeline, do đó trong cross-validation mỗi fold tự tính từ phần huấn luyện của fold đó. Hai tập dữ liệu hiện tại không có giá trị thiếu ở các đầu vào được chọn, nhưng pipeline vẫn xử lý trường hợp thiếu.

### 2.2.2. Chuẩn hóa và mã hóa

Đối với biến số, StandardScaler chuẩn hóa theo trung bình $\mu$ và độ lệch chuẩn $\sigma$ của tập fit:

$$z=\frac{x-\mu}{\sigma}.$$

Điều này đặc biệt có ích cho Ridge khi các biến có thang đo khác nhau. Vị trí là biến phân loại: Ames dùng tên neighborhood, King County dùng ZIP; One-Hot Encoding tạo các cột chỉ báo. Với giá trị phân loại chưa thấy ở lúc fit, bộ mã hóa sử dụng `handle_unknown='ignore'`; API công khai đồng thời yêu cầu vị trí thuộc danh sách đã biết của thị trường.

### 2.2.3. Biến đổi nhãn và đặc trưng

Giá nhà thường lệch phải: số ít căn rất đắt kéo dài đuôi phân bố. Mô hình được fit trên $z=\log(1+y)$; dự đoán quay về USD bằng $\hat y=\exp(\hat z)-1$. Biến đổi này giảm độ chênh thang của nhãn khi học, nhưng không tự giải quyết sai số ở nhóm nhà đắt. Các chỉ số trong báo cáo được tính trên thang USD sau khi chuyển ngược.

Đặc trưng tuổi nhà được xây dựng như sau:

$$\text{house\_age}=\max(\text{sale\_year}-\text{year\_built},0).$$

Một số dòng có năm xây sau năm bán; code giữ dòng đó và cắt tuổi về 0 thay vì suy đoán nguyên nhân. Tại API, đầu vào mới bị từ chối nếu năm xây lớn hơn năm giao dịch.

<!-- report-figure-start:03 -->

![Hình 2.1. Pipeline tiền xử lý và dự đoán](hinh-minh-hoa/png/03_pipeline_tien_xu_ly.png)

**Hình 2.1. Pipeline tạo tuổi nhà, xử lý biến số và khu vực, biến đổi mục tiêu và dự đoán.**

*Lưu ý diễn giải: API vẫn kiểm tra khu vực thuộc danh sách đã biết, dù bộ mã hóa hỗ trợ giá trị chưa gặp.*

<!-- report-figure-end:03 -->

## 2.3. Các thuật toán hồi quy được so sánh

### 2.3.1. Median baseline

Baseline luôn dự đoán trung vị của nhãn trong tập fit. Đây là đối chứng dễ hiểu, không sử dụng đặc trưng nhà. Một mô hình phức tạp có ý nghĩa hơn khi cải thiện được baseline theo thước đo đã chọn. Trong dự án, baseline cũng nằm trong pipeline biến đổi mục tiêu; phép so sánh sử dụng kết quả dự đoán sau biến đổi ngược.

### 2.3.2. Ridge Regression

Ridge là hồi quy tuyến tính với chính quy hóa L2. Một dạng hàm mục tiêu là:

$$\min_{\beta_0,\beta}\;\sum_{i=1}^{n}(z_i-\beta_0-x_i^T\beta)^2+\lambda\sum_{j=1}^{p}\beta_j^2.$$

Phần phạt hạn chế hệ số có độ lớn quá cao, hữu ích khi các đặc trưng tương quan hoặc có nhiều cột one-hot. $\lambda$ càng lớn, hệ số càng bị co về 0. Dự án dùng `Ridge(alpha=10.0)`. Ridge là đường cơ sở có khả năng giải thích tương đối dễ, nhưng quan hệ tuyến tính của nó có thể không biểu diễn tốt tương tác và ngưỡng phi tuyến.

### 2.3.3. Random Forest

Cây quyết định hồi quy chia dữ liệu theo các ngưỡng đặc trưng và dự đoán bằng giá trị tổng hợp tại lá. Một cây đơn lẻ dễ nhạy với dữ liệu. Random Forest tạo nhiều cây trên các mẫu bootstrap và tập đặc trưng ngẫu nhiên, rồi lấy trung bình dự đoán của chúng. Việc kết hợp nhiều cây thường làm giảm phương sai so với một cây riêng lẻ [3].

Cấu hình sử dụng 80 cây, `min_samples_leaf=3`, `max_features=0.8`, `random_state=42`. Random Forest phù hợp khi quan hệ phi tuyến và không cần giả định tuyến tính, đổi lại mô hình không cho một hệ số đơn giản như Ridge.

### 2.3.4. Gradient Boosting và XGBoost

Boosting cộng dần các mô hình yếu, thường là cây nhỏ:

$$\hat z_i^{(t)}=\hat z_i^{(t-1)}+\eta f_t(x_i).$$

Mỗi cây mới được học để cải thiện hàm mất mát theo hướng sai số còn lại; $\eta$ là learning rate. XGBoost bổ sung cơ chế tối ưu hóa và chính quy hóa độ phức tạp của cây. Một cách biểu diễn tổng quát là:

$$\mathcal L^{(t)}=\sum_i l\left(z_i,\hat z_i^{(t-1)}+f_t(x_i)\right)+\Omega(f_t),$$

trong đó $l$ là hàm mất mát và $\Omega$ phạt độ phức tạp mô hình [4]. Dự án dùng `n_estimators=250`, `learning_rate=0.05`, `subsample=0.85`, `colsample_bytree=0.85`, so sánh hai độ sâu tối đa 4 và 3. Cấu hình độ sâu 4 được chọn cho cả hai bộ theo RMSE CV. Chỉ hai cấu hình XGBoost được so sánh; đây không phải tìm kiếm mọi siêu tham số có thể.

## 2.4. Chia dữ liệu, rò rỉ và cross-validation

**Rò rỉ dữ liệu** là việc thông tin không có sẵn hợp lệ tại thời điểm huấn luyện đi vào mô hình hoặc quá trình lựa chọn, khiến đánh giá lạc quan. Một ví dụ là cùng một căn nhà có hai giao dịch: nếu một dòng vào train và một dòng vào test, đặc điểm của cùng căn có thể xuất hiện ở cả hai bên.

Dự án dùng `GroupShuffleSplit` để tách test khoảng 20% theo nhóm; phần development tiếp tục tách khoảng 20% cho calibration. Do tách theo nhóm, tỷ lệ dòng thực tế có thể khác chính xác 64/16/20. King County dùng ID căn nhà làm nhóm. Ames trong tệp hiện dùng không có ID căn nhà, nên mỗi dòng được xem là một nhóm: cách này không loại trừ hoàn toàn giao dịch lặp ở Ames.

Trên tập fit, `GroupKFold(n_splits=5)` chia nhóm thành năm fold không chồng nhóm giữa phần train và validation trong từng lượt [6]. Với mỗi cấu hình, mô hình được huấn luyện trên bốn fold và đánh giá trên fold còn lại; chỉ số CV là trung bình qua năm lượt. Chọn cấu hình có RMSE CV nhỏ nhất. Test và calibration không dùng để chọn cấu hình.

## 2.5. Các chỉ số đánh giá

Với $e_i=\hat y_i-y_i$ và $n$ quan sát:

$$\text{MAE}=\frac1n\sum_{i=1}^{n}|e_i|.$$

MAE là sai số tuyệt đối trung bình, cùng đơn vị USD với giá; dễ diễn giải nhưng không cho biết hướng dự đoán cao hay thấp.

$$\text{RMSE}=\sqrt{\frac1n\sum_{i=1}^{n}e_i^2}.$$

RMSE phạt sai số lớn mạnh hơn MAE do bình phương sai số; phù hợp khi muốn hạn chế các dự đoán sai rất lớn, nhưng nhạy với ngoại lệ.

$$R^2=1-\frac{\sum_i(y_i-\hat y_i)^2}{\sum_i(y_i-\bar y)^2}.$$

R² đánh giá mức cải thiện so với dự đoán trung bình trên cùng tập đánh giá. Nó có thể âm và không thể hiểu là quan hệ nhân quả hoặc phần trăm tác động của mô hình lên giá.

**Sai lệch trung bình** $\operatorname{Bias}=n^{-1}\sum_i(\hat y_i-y_i)$: âm cho thấy dự đoán thấp trung bình trong nhóm đang xét; dương cho thấy dự đoán cao. **Độ bao phủ** là tỷ lệ giá thực nằm trong khoảng dự đoán. Cần xem các chỉ số cùng nhau thay vì chỉ chọn một con số đẹp.

## 2.6. Split conformal prediction

Mô hình điểm không tự cho biết mức độ bất định. Split conformal sử dụng phần calibration không tham gia fit mô hình để đo sai số. Với từng mẫu hiệu chỉnh, tính:

$$r_i=|y_i-\hat f(x_i)|.$$

Sắp xếp $n_{cal}$ residual và chọn phần tử có thứ hạng $k=\lceil(n_{cal}+1)(1-\alpha)\rceil$, với $\alpha=0,1$ cho mức mục tiêu 90%. Gọi giá trị chọn là $q$; khoảng cho đầu vào mới là $[\hat y-q,\hat y+q]$, trong API cắt cận dưới thành $\max(0,\hat y-q)$. Mô hình cuối cùng chỉ fit trên tập fit, không fit lại bằng tập calibration sau khi tính $q$.

Dưới giả định các điểm hiệu chỉnh và điểm mới trao đổi được, split conformal có kết quả lý thuyết về độ bao phủ biên; điều đó không tự bảo đảm 90% cho từng cá thể, từng phân khúc hay thị trường có phân bố thay đổi [5]. Giao dịch cùng căn có thể phụ thuộc, dữ liệu lại thay đổi theo thời gian và địa lý; tách nhóm không tự chứng minh giả định trao đổi ở mức từng dòng. Dự án vì vậy công bố độ bao phủ **quan sát** thay vì tuyên bố bảo đảm cho ứng dụng thực tế.

<!-- report-figure-start:15 -->

![Hình 2.2. Minh họa khoảng dự đoán conformal 90%](hinh-minh-hoa/png/15_khoang_du_doan_conformal.png)

**Hình 2.2. Khoảng dự đoán cố định theo USD trên các mẫu minh họa trải đều theo giá thực tế.**

*Lưu ý diễn giải: Mẫu minh họa được chọn theo thứ hạng giá, không đại diện ngẫu nhiên; không tính độ bao phủ từ 64 mẫu này.*

<!-- report-figure-end:15 -->

## 2.7. Permutation importance

Permutation importance đo sự phụ thuộc của mô hình vào một đặc trưng: hoán vị giá trị của đặc trưng đó trên tập đánh giá, sau đó tính mức suy giảm chất lượng. Ở đây thước đo là mức tăng MAE, tối đa 500 mẫu test, hoán vị 5 lần với seed 42. Đặc trưng tương quan có thể chia sẻ thông tin; giá trị importance phụ thuộc mô hình và dữ liệu đánh giá. Nó không chứng minh một thay đổi đặc trưng sẽ gây ra thay đổi giá [7].

# 3. Dữ liệu và phân tích khám phá

## 3.1. Nguồn và phạm vi

| Bộ dữ liệu | Quy mô | Giai đoạn | Phạm vi | Biến mục tiêu |
|---|---:|---|---|---|
| Ames Housing | 2.930 dòng | 2006–2010 | Ames, Iowa | Giá bán, USD lịch sử |
| King County House Sales | 21.613 dòng | 2014–2015 | King County, Washington | Giá bán, USD lịch sử |

Ames được nghiên cứu bởi De Cock [1]; tệp CSV dự án khớp SHA-256 với bản [Rdatasets / modeldata](https://vincentarelbundock.github.io/Rdatasets/csv/modeldata/ames.csv). King County có mô tả tại [Center for Spatial Data Science, University of Chicago](https://geodacenter.github.io/data-and-lab/KingCounty-HouseSales2015/) [2]; tệp dự án khớp SHA-256 với [bản CSV được tham chiếu trong dự án](https://raw.githubusercontent.com/jmatth11/King-County-House-Data-Set/master/kc_house_data.csv). Checksum chỉ giúp xác định tệp, không tự chứng minh giấy phép hay quyền tái phân phối. Cần xác minh điều kiện sử dụng của từng bản nguồn trước khi phân phối lại dữ liệu.

Giá trong hai tập không được quy đổi lạm phát hay tỷ giá về hiện tại. Thời gian của King County chỉ bao phủ một phần hai năm 2014 và 2015; số lượng theo năm không đại diện toàn bộ giao dịch cả năm.

<!-- report-figure-start:06 -->

![Hình 3.1. Phân bố giá bán và biến đổi log của mục tiêu](hinh-minh-hoa/png/06_phan_bo_gia_ban.png)

**Hình 3.1. Phân bố giá bán trước và sau biến đổi log1p ở hai thị trường.**

*Lưu ý diễn giải: Hàng trên dùng trục tung log để nhìn thấy cả các đuôi hiếm; dữ liệu không bị cắt theo phân vị.*

<!-- report-figure-end:06 -->

## 3.2. Kiểm tra tính toàn vẹn

Tệp `SHA256SUMS` của dự án ghi:

```text
500eea48e9175223a10ac7ccbc4d57b79693d4a1132628b6269c7c781e974141  data/ames.csv
d0875baa0251b21d4bdc9d2ae940a4fe0bb6009824f23dd0e2a5b2bf04557b7e  data/king_county.csv
```

Hash giúp phát hiện tệp thay đổi so với snapshot đã ghi. Khi nguồn cập nhật hợp lệ, cần kiểm tra lại schema, quyền sử dụng và quy trình đánh giá trước khi thay checksum; không nên sửa checksum chỉ để bỏ qua lỗi.

## 3.3. Từ điển đặc trưng

| Tên chuẩn | Ames | King County | Ý nghĩa |
|---|---|---|---|
| `living_area` | `Gr_Liv_Area` | `sqft_living` | Diện tích sử dụng, ft² |
| `lot_area` | `Lot_Area` | `sqft_lot` | Diện tích đất, ft² |
| `bedrooms` | `Bedroom_AbvGr` | `bedrooms` | Số phòng ngủ |
| `bathrooms` | `Full_Bath` | `bathrooms` | Ames: phòng tắm đầy đủ; King: có phần phòng tắm |
| `year_built` | `Year_Built` | `yr_built` | Năm xây dựng |
| `sale_year` | `Year_Sold` | trích từ `date` | Năm bán |
| `location` | `Neighborhood` | `zipcode` | Neighborhood hoặc ZIP |
| `house_age` | Tính từ năm | Tính từ năm | Tuổi nhà, tối thiểu 0 |
| `target` | `Sale_Price` | `price` | Giá bán, USD |

1 ft² xấp xỉ 0,093 m². Cần giữ đúng định nghĩa của từng nguồn: số phòng tắm ở hai tập không hoàn toàn tương đương. Bài làm chỉ chọn một tập đặc trưng để giao diện có thể nhập; không sử dụng tất cả biến mà dữ liệu gốc có thể cung cấp.

<!-- report-figure-start:07 -->

![Hình 3.2. Tương quan giữa các đặc trưng số và giá bán](hinh-minh-hoa/png/07_tuong_quan_dac_trung.png)

**Hình 3.2. Ma trận tương quan hạng Spearman giữa đặc trưng số, tuổi nhà và giá bán.**

*Lưu ý diễn giải: Tương quan không thể hiện quan hệ nhân quả; tuổi nhà được tạo bằng max(năm bán - năm xây, 0).*

<!-- report-figure-end:07 -->

## 3.4. Chất lượng và các bản ghi bất thường

| Đặc điểm | Ames | King County |
|---|---:|---:|
| Giá trị thiếu trong các đầu vào được chọn | 0 | 0 |
| Năm xây lớn hơn năm bán | 1 dòng | 12 dòng |
| Số phòng ngủ bằng 0 | 8 dòng | 13 dòng |
| Dòng vượt số nhóm ID | Không có ID để kiểm tra | 177 dòng |
| Giá trung vị toàn bộ | 160.000 USD | 450.000 USD |

Các giá trị bất thường không tự động chứng minh dữ liệu sai. Dự án giữ lại thay vì suy diễn hoặc xóa dựa trên nhãn. Điều này bảo toàn dữ liệu nhưng có thể ảnh hưởng các thước đo nhạy với ngoại lệ, đặc biệt RMSE.

## 3.5. Phân tích giá theo năm

| Thị trường | Năm | Số dòng | Giá trung vị USD |
|---|---:|---:|---:|
| Ames | 2006 | 625 | 159.500 |
| Ames | 2007 | 694 | 165.125 |
| Ames | 2008 | 622 | 161.000 |
| Ames | 2009 | 648 | 160.850 |
| Ames | 2010 | 341 | 155.000 |
| King County | 2014 | 14.633 | 450.000 |
| King County | 2015 | 6.980 | 450.500 |

Trung vị theo năm mô tả các căn xuất hiện trong mẫu năm đó. Mức thay đổi có thể do thành phần nhà được bán khác nhau; không thể xem trực tiếp đây là chỉ số tăng giá đã điều chỉnh hay quan hệ nhân quả.

<!-- report-figure-start:08 -->

![Hình 3.3. Thị trường nhà ở theo năm giao dịch](hinh-minh-hoa/png/08_thi_truong_theo_nam.png)

**Hình 3.3. Số giao dịch, giá trung vị và giá trung bình theo năm của hai thị trường.**

*Lưu ý diễn giải: Không suy ra chỉ số tăng giá từ các trung vị này; số giao dịch King County không đại diện trọn năm.*

<!-- report-figure-end:08 -->

# 4. Phương pháp và thiết kế thí nghiệm

## 4.1. Quy trình tổng quát

```text
CSV Ames / King County
        ↓  kiểm tra schema, mục tiêu và checksum
Chọn đặc trưng + tạo nhóm căn nhà
        ↓
Chia nhóm: fit / calibration / test
        ↓
GroupKFold 5 fold trên fit
        ↓  so sánh baseline, Ridge, Random Forest, XGBoost
Chọn RMSE CV thấp nhất → fit model trên fit
        ↓
Calibration residual → bán kính conformal
        ↓
Đánh giá test → phân tích giá / độ bao phủ / importance
        ↓
Lưu joblib + metrics → API → web demo
```

Tất cả thống kê tiền xử lý được học trong từng fold hoặc từ tập fit cuối. Test chỉ được dùng để báo cáo, phân tích lỗi và permutation importance sau khi chọn mô hình. Dữ liệu hiệu chỉnh không được dùng để chọn mô hình hay fit lại mô hình cuối.

<!-- report-figure-start:01 -->

![Hình 4.1. Quy trình nghiên cứu và đánh giá mô hình](hinh-minh-hoa/png/01_quy_trinh_nghien_cuu.png)

**Hình 4.1. Quy trình từ dữ liệu lịch sử đến mô hình và ứng dụng dự đoán.**

*Lưu ý diễn giải: Test được dùng chẩn đoán sau lựa chọn; các vòng phát triển tiếp theo cần tập test mới.*

<!-- report-figure-end:01 -->

## 4.2. Chia mẫu thực tế

| Bộ | Fit | Calibration | Test | Tổng |
|---|---:|---:|---:|---:|
| Ames | 1.875 | 469 | 586 | 2.930 |
| King County | 13.821 | 3.468 | 4.324 | 21.613 |

Seed tách development/test là 42; seed tách fit/calibration là 43. Ở King County, tách theo ID căn nhà; các nhóm không giao giữa các tập. Ở Ames không có ID phù hợp trong tệp hiện dùng. Chi tiết và kiểm thử nằm trong `train.py` và `test_project.py`.

<!-- report-figure-start:02 -->

![Hình 4.2. Chia dữ liệu và kiểm định chéo theo nhóm](hinh-minh-hoa/png/02_chia_du_lieu_groupkfold.png)

**Hình 4.2. Số dòng ở ba tập dữ liệu và nguyên lý GroupKFold 5 fold trên tập fit.**

*Lưu ý diễn giải: Ames không có ID nhà phù hợp, nên cách chia này chưa loại trừ hoàn toàn giao dịch lặp.*

<!-- report-figure-end:02 -->

## 4.3. Thiết kế so sánh và tránh sai lệch lựa chọn

Các ứng viên dùng cùng đầu vào và cùng quy trình tiền xử lý. Kết quả mỗi fold được chuyển về USD trước khi tính MAE, RMSE và R². Mô hình được chọn theo **RMSE CV**, không phải MAE CV hay kết quả test. Ví dụ ở King County, Ridge có MAE CV thấp hơn XGBoost nhưng RMSE CV cao hơn; điều này không mâu thuẫn vì hai chỉ số ưu tiên sai số khác nhau.

Phân tích test theo nhóm giá và permutation importance nhằm mô tả điểm yếu sau lựa chọn. Sau khi đã nhìn kết quả test để điều chỉnh các quyết định tiếp theo, tập này không còn đóng vai trò kiểm thử hoàn toàn chưa được sử dụng cho quá trình nghiên cứu; các vòng phát triển tiếp theo cần một tập test mới hoặc đánh giá lồng nhau.

## 4.4. Thử nghiệm theo thời gian

Ngoài chia nhóm, một thí nghiệm thăm dò fit XGBoost độ sâu 4 trên các năm trước và kiểm tra năm cuối: 2010 với Ames, 2015 với King County. Đối với King County, các dòng lịch sử có cùng ID với tập năm cuối bị loại khỏi phần train thời gian. Đây là đánh giá bổ sung trên dữ liệu đã được dùng trong nghiên cứu, không phải bộ kiểm thử ngoài độc lập; không nên coi chênh lệch điểm số với phép chia ban đầu là tác động nhân quả của thời gian.

# 5. Kiến trúc hệ thống và triển khai

## 5.1. Kiến trúc logic

```mermaid
flowchart LR
    CSV[CSV Ames và King County] --> ETL[Kiểm tra và xử lý]
    ETL --> FIT[Huấn luyện và chọn mô hình]
    FIT --> MODEL[Model joblib và metadata]
    MODEL --> API[FastAPI trên Vercel]
    USER[Người dùng] --> WEB[React và Vite trên Sites]
    WEB -->|HTTPS GET và POST| API
    API -->|Giá khoảng và cảnh báo| WEB
    CSV --> DAG[Airflow cục bộ]
    DAG --> LAKE[Bronze và Silver Parquet]
    DAG --> RETRAIN[Huấn luyện lại trong data lake]
    DAG --> DW[DuckDB thống kê tổng hợp]
```

**Frontend** là React 18 + Vite; biểu đồ dùng Recharts, biểu tượng Lucide. Người dùng chọn thị trường, nhập đặc trưng, xem dự đoán, khoảng dự đoán, cảnh báo, thống kê và phân tích sai số. Có thể ghim một phương án và so sánh với lần dự đoán khác. Giao diện thông báo dữ liệu lịch sử và giới hạn ở nhóm giá cao.

**Bản demo:** [Residential Market Lab](https://residential-market-lab-hq.rockyhyssop2.chatgpt.site/) và [API health](https://residential-market-api.vercel.app/api/health).

**Backend** dùng FastAPI và model joblib; bản triển khai hiện tại chạy độc lập trên Vercel. Frontend Sites gọi backend qua địa chỉ cấu hình trong `frontend/public/config.js`. Backend kiểm tra đầu vào, nạp metadata/model với cache, tính dự đoán và trả kết quả JSON. Bản backend Docker/Hugging Face trong thư mục `backend/` là lựa chọn triển khai khác, không phải khẳng định backend hiện tại đang chạy trên Hugging Face.

<!-- report-figure-start:04 -->

![Hình 5.1. Kiến trúc hệ thống phân tích và dự đoán](hinh-minh-hoa/png/04_kien_truc_he_thong.png)

**Hình 5.1. Kiến trúc logic và các cổng được sử dụng khi chạy ứng dụng cục bộ.**

*Lưu ý diễn giải: Địa chỉ trong hình là cấu hình local đã chạy; hình không khẳng định trạng thái các bản triển khai trên cloud.*

<!-- report-figure-end:04 -->

**Pipeline dữ liệu cục bộ** dùng Airflow, PostgreSQL, Parquet và DuckDB. Các bước trong DAG cho Ames và King County gồm `check → ingest → process → quality → train → warehouse`. Bản hiện tại đọc hai snapshot CSV cục bộ đã ghim checksum, **không tự cào hay phát hiện dữ liệu mới**. Theo cấu hình, DAG chạy lúc 00:00 thứ Hai giờ Việt Nam khi Docker Desktop và máy đang hoạt động; `catchup=False`. Model được pipeline tạo nằm trong data lake, không tự thay model API. Hai thị trường đã được kiểm tra từng stage cục bộ; sau thay đổi phạm vi mới, chưa xác minh lại toàn bộ DAG end-to-end trong Airflow khi Docker tắt.

<!-- report-figure-start:05 -->

![Hình 5.2. DAG Airflow và các tầng dữ liệu](hinh-minh-hoa/png/05_airflow_data_lake.png)

**Hình 5.2. Sáu stage xử lý dữ liệu và huấn luyện được định nghĩa trong DAG Airflow.**

*Lưu ý diễn giải: Sơ đồ mô tả thiết kế từ mã nguồn; chưa xác minh toàn bộ DAG Airflow trong phiên này.*

<!-- report-figure-end:05 -->

## 5.2. Luồng xử lý yêu cầu dự đoán

1. Trình duyệt tải thông tin của thị trường được chọn bằng `GET /api/markets/{market}`.
2. Người dùng nhập đặc trưng; giao diện gửi JSON qua `POST /api/predict`.
3. Pydantic kiểm tra kiểu và miền giá trị; backend kiểm tra năm, khu vực và quy tắc số phòng tắm của Ames.
4. Backend chuyển JSON thành một dòng DataFrame và gọi pipeline đã huấn luyện.
5. Nếu kết quả không hữu hạn (`NaN` hoặc vô cực), API trả lỗi 500 thay vì biến thành giá hợp lệ. Nếu hợp lệ, giá được chặn dưới ở 0.
6. API tạo khoảng từ bán kính calibration và liệt kê các biến nằm ngoài phân vị 1%–99% của tập fit.
7. Giao diện hiển thị giá, khoảng và cảnh báo; người dùng có thể ghim để so sánh.

Các cảnh báo theo phân vị là chỉ báo ngoại suy đơn giản, không phải điểm tin cậy được hiệu chỉnh và không đảm bảo mọi đầu vào nằm trong khoảng đều đáng tin.

## 5.3. Hợp đồng API

| Phương thức | Đường dẫn | Mục đích |
|---|---|---|
| GET | `/api/health` | Kiểm tra dịch vụ đang phản hồi |
| GET | `/api/markets/{market}` | Lấy metadata và dữ liệu phân tích; `market` là `ames` hoặc `king_county` |
| POST | `/api/predict` | Dự đoán cho một bộ đặc trưng hợp lệ |

Ví dụ yêu cầu:

```json
{
  "market": "ames",
  "living_area": 1800,
  "lot_area": 8000,
  "bedrooms": 3,
  "bathrooms": 2,
  "year_built": 1970,
  "sale_year": 2010,
  "location": "Bloomington_Heights"
}
```

Phản hồi hợp lệ có cấu trúc:

```json
{
  "prediction": 162769.0,
  "lower": 103831.0,
  "upper": 221707.0,
  "warnings": []
}
```

Giá trị số ở ví dụ được làm tròn để minh họa cấu trúc; kết quả thực tế phụ thuộc model và đầu vào. Miền API: diện tích sử dụng 300–15.000 ft²; diện tích đất 300–2.000.000 ft²; số phòng ngủ nguyên 0–15; phòng tắm 0–10; năm xây 1800–2015; năm bán 2006–2015, sau đó tiếp tục kiểm tra giai đoạn của thị trường. Ames chỉ nhận số phòng tắm đầy đủ nguyên. Giá trị ngoài miền hoặc vị trí không được hỗ trợ nhận lỗi 422.

## 5.4. Các thành phần kỹ thuật và vai trò

| Thành phần | Công nghệ | Vai trò và giới hạn |
|---|---|---|
| Giao diện | React, Vite, Recharts | Nhập liệu, phân tích, so sánh; không tự huấn luyện |
| API | FastAPI, Pydantic | Kiểm tra request, nạp model, tính dự đoán |
| Machine Learning | pandas, scikit-learn, XGBoost, joblib | Tiền xử lý, so sánh, huấn luyện và lưu pipeline |
| Orchestration | Airflow + PostgreSQL | Điều phối lịch và metadata tác vụ cục bộ |
| Data lake / warehouse | CSV, Parquet, DuckDB | Lưu snapshot, dữ liệu đã xử lý và thống kê |
| Hosting | Sites + Vercel | Frontend và backend độc lập |

Bản triển khai có thể thay đổi theo lần cập nhật; mã nguồn và file cấu hình trong phụ lục là căn cứ tái lập. Các bộ dữ liệu và model được quản lý tách khỏi mã nguồn.

# 6. Kết quả thực nghiệm

## 6.1. So sánh cross-validation

Bảng dưới làm tròn đến USD; RMSE được trung bình qua 5 fold trên fit.

| Mô hình | Ames RMSE CV | Ames MAE CV | Ames R² CV | King RMSE CV | King MAE CV | King R² CV |
|---|---:|---:|---:|---:|---:|---:|
| Median baseline | 77.605 | 52.268 | −0,054 | 370.430 | 220.580 | −0,061 |
| Ridge | 32.823 | 22.769 | 0,811 | 291.910 | 94.901 | 0,035 |
| Random Forest | 32.401 | 21.332 | 0,816 | 195.932 | 102.890 | 0,703 |
| XGBoost depth 3 | 30.170 | 20.478 | 0,839 | 197.794 | 109.019 | 0,697 |
| **XGBoost depth 4** | **29.557** | **20.098** | **0,846** | **188.947** | **101.663** | **0,724** |

XGBoost depth 4 có RMSE CV thấp nhất trong các ứng viên đã thử, thấp hơn baseline khoảng 61,9% ở Ames và 49,0% ở King County. Đây là so sánh trong tập và cấu hình đã nêu, không khẳng định XGBoost luôn tốt nhất với mọi tập dữ liệu.

<!-- report-figure-start:09 -->

![Hình 6.1. So sánh mô hình bằng cross-validation](hinh-minh-hoa/png/09_so_sanh_mo_hinh_cv.png)

**Hình 6.1. So sánh RMSE CV của năm cấu hình; XGBoost được chọn ở cả hai thị trường.**

*Lưu ý diễn giải: Thanh sai số biểu thị độ lệch chuẩn giữa fold, không phải khoảng tin cậy; hai panel có thang riêng.*

<!-- report-figure-end:09 -->

## 6.2. Kết quả trên tập kiểm thử

| Chỉ số | Ames | King County |
|---|---:|---:|
| Số dòng test | 586 | 4.324 |
| MAE | 21.115 USD | 103.218 USD |
| RMSE | 33.039 USD | 195.833 USD |
| R² | 0,864 | 0,725 |
| Bán kính conformal $q$ | 58.938 USD | 209.471 USD |
| Độ bao phủ thực nghiệm | 93,7% | 89,6% |

MAE cho biết độ lệch tuyệt đối trung bình theo USD, không có nghĩa mọi ngôi nhà đều sai đúng bằng số đó. R² của hai thị trường được tính trên hai tập test khác nhau; mức độ khó, phân bố giá và khoảng thời gian khác nhau, nên không diễn giải sự chênh lệch như một thí nghiệm kiểm soát.

<!-- report-figure-start:10 -->

![Hình 6.2. Kết quả của XGBoost trên tập kiểm thử](hinh-minh-hoa/png/10_chi_so_tap_kiem_thu.png)

**Hình 6.2. MAE, RMSE và R² kiểm thử của mô hình XGBoost được chọn.**

*Lưu ý diễn giải: Sai số tuyệt đối giữa thị trường chịu ảnh hưởng thang giá; hình không chứng minh mô hình này tốt hơn thị trường kia.*

<!-- report-figure-end:10 -->

<!-- report-figure-start:11 -->

![Hình 6.3. Giá dự đoán so với giá giao dịch thực tế](hinh-minh-hoa/png/11_gia_du_doan_va_thuc_te.png)

**Hình 6.3. Giá thực tế và giá dự đoán trên toàn bộ tập kiểm thử; đường chéo biểu thị dự đoán chính xác.**

*Lưu ý diễn giải: Điểm dưới đường chéo là dự đoán thấp; log chỉ dùng để hiển thị, chỉ số vẫn tính trên USD.*

<!-- report-figure-end:11 -->

## 6.3. Kiểm tra thăm dò theo thời gian

| Thị trường | Train trước năm cuối | Test năm cuối | MAE | RMSE | R² |
|---|---:|---:|---:|---:|---:|
| Ames, test 2010 | 2.589 | 341 | 20.139 USD | 27.730 USD | 0,862 |
| King County, test 2015 | 14.497 | 6.980 | 109.086 USD | 194.089 USD | 0,714 |

King County loại 136 dòng lịch sử có ID xuất hiện trong test theo thời gian; Ames loại 0 dòng theo nhóm được sử dụng. Thí nghiệm này đã dùng lại dữ liệu và cấu hình từng được xem xét; kết quả mang tính thăm dò, không thay thế đánh giá trên dữ liệu mới độc lập.

<!-- report-figure-start:16 -->

![Hình 6.4. Thiết kế đánh giá thăm dò theo thời gian](hinh-minh-hoa/png/16_danh_gia_theo_thoi_gian.png)

**Hình 6.4. Thiết kế và kết quả thí nghiệm thăm dò: huấn luyện trên quá khứ, kiểm tra năm cuối.**

*Lưu ý diễn giải: Đây là dữ liệu đã dùng trong nghiên cứu, không phải tập kiểm thử ngoài độc lập; không so trực tiếp với điểm chia nhóm.*

<!-- report-figure-end:16 -->

# 7. Phân tích lỗi và đánh giá mô hình

## 7.1. Sai số theo phân khúc giá thực

Sau khi dự đoán test, giá thực được chia thành bốn nhóm bằng `pandas.qcut`; bảng cho biết kết quả chẩn đoán **sau khi đã biết giá thực**.

| Thị trường | Nhóm | Số căn | MAE USD | Bias USD | Bao phủ |
|---|---|---:|---:|---:|---:|
| Ames | Thấp | 148 | 16.590 | +6.948 | 98,0% |
| Ames | Trung bình thấp | 147 | 12.487 | −3.688 | 99,3% |
| Ames | Trung bình cao | 144 | 17.993 | +3.954 | 99,3% |
| Ames | Cao | 147 | 37.356 | −16.700 | 78,2% |
| King County | Thấp | 1.081 | 59.932 | +53.731 | 98,3% |
| King County | Trung bình thấp | 1.086 | 55.086 | +19.362 | 97,7% |
| King County | Trung bình cao | 1.092 | 80.906 | −23.897 | 96,5% |
| King County | Cao | 1.065 | 219.114 | −166.990 | 65,4% |

Ở nhóm giá cao, bias âm cho thấy mô hình dự đoán thấp trung bình: khoảng 16.700 USD cho Ames và 166.990 USD cho King County. Khoảng có bán kính cố định theo USD có thể quá rộng đối với nhà giá thấp nhưng quá hẹp đối với nhà đắt, khi sai số có thể thay đổi theo phân khúc. Đây là một khả năng giải thích hợp lý cho mô hình và cách hiệu chỉnh hiện tại, không phải kết luận duy nhất về nguyên nhân.

Nhóm được xác định bằng giá thực, vì thế không thể áp trực tiếp nhãn nhóm đó cho một căn chưa biết giá lúc sử dụng. Do có các giá trị bằng nhau tại ranh giới, số lượng mỗi nhóm không nhất thiết đúng 25% tuyệt đối. Bao phủ theo nhóm không có bảo đảm lý thuyết 90%; con số bảng là quan sát trên test.

<!-- report-figure-start:12 -->

![Hình 7.1. Chẩn đoán phân bố và xu hướng sai số](hinh-minh-hoa/png/12_chan_doan_sai_so.png)

**Hình 7.1. Phân bố sai số và quan hệ giữa sai số với giá thực tế trên tập kiểm thử.**

*Lưu ý diễn giải: Giữ toàn bộ sai số, kể cả ngoại lệ; hàng trên dùng trục tung log để hiển thị đuôi phân bố.*

<!-- report-figure-end:12 -->

<!-- report-figure-start:14 -->

![Hình 7.2. Sai số và độ bao phủ theo phân khúc giá](hinh-minh-hoa/png/14_sai_so_va_bao_phu_phan_khuc.png)

**Hình 7.2. MAE, sai lệch trung bình và độ bao phủ conformal ở bốn phân khúc giá thực tế.**

*Lưu ý diễn giải: Split conformal không bảo đảm độ bao phủ 90% cho từng phân khúc; e = dự đoán - thực tế.*

<!-- report-figure-end:14 -->

## 7.2. Tầm quan trọng đặc trưng

| Thị trường | Ba đặc trưng đứng đầu theo tăng MAE khi hoán vị |
|---|---|
| Ames | Diện tích sử dụng, năm xây dựng, diện tích đất |
| King County | Diện tích sử dụng, ZIP, diện tích đất |

Kết quả phù hợp với việc diện tích và địa điểm chứa thông tin dự đoán trong các tập này. Tuy nhiên, permutation importance không xác nhận việc tăng diện tích sẽ gây ra mức tăng giá tương ứng; các biến có thể tương quan và ảnh hưởng lẫn nhau.

<!-- report-figure-start:13 -->

![Hình 7.3. Tầm quan trọng đặc trưng theo phép hoán vị](hinh-minh-hoa/png/13_tam_quan_trong_dac_trung.png)

**Hình 7.3. Permutation importance đo bằng mức tăng MAE, kèm độ lệch chuẩn qua các lần hoán vị.**

*Lưu ý diễn giải: Đặc trưng tương quan có thể chia sẻ thông tin; không suy ra mức tăng giá khi thay đổi riêng một đặc trưng.*

<!-- report-figure-end:13 -->

## 7.3. Các giới hạn chính

- **Thời gian:** dữ liệu dừng ở 2010/2015; không cập nhật giá và không điều chỉnh lạm phát.
- **Địa lý:** chỉ hai thị trường; không kết luận hiệu quả trên khu vực khác.
- **Trùng nhóm:** King County có ID để giảm rò rỉ; Ames thiếu ID trong bản hiện dùng.
- **Đặc trưng:** thiếu thông tin quan trọng như tình trạng cải tạo, chất lượng, tiện ích vi mô hoặc các yếu tố kinh tế mới trong đầu vào triển khai.
- **Sai số không đồng đều:** nhóm giá cao có MAE và bias bất lợi hơn; độ bao phủ chung che khuất vấn đề này.
- **Khoảng dự đoán:** giả định trao đổi có thể bị vi phạm theo căn nhà, thời gian và không gian; khoảng không bảo đảm cho từng nhóm.
- **Phân tích test:** test đã được dùng để kiểm tra sai số và tầm quan trọng; muốn tinh chỉnh tiếp phải đánh giá trên tập mới.
- **Đánh giá thời gian:** thí nghiệm thăm dò dùng lại dữ liệu đã nghiên cứu, không phải kiểm thử ngoài.

# 8. Kiểm thử, vận hành và tái lập

## 8.1. Kiểm thử đã có

`test_project.py` kiểm tra cách tạo đặc trưng, xử lý vị trí chưa biết, phân vị conformal, tách nhóm/tách thời gian và so sánh model lưu với kết quả test. `backend/test_api.py` kiểm tra thị trường và dự đoán, giới hạn đầu vào, kết quả model không hữu hạn và endpoint không còn hỗ trợ. `frontend/src/scenarios.test.js` kiểm tra mẫu nhà và phép so sánh. `pipeline/test_us.py` kiểm tra checksum và luồng dữ liệu Ames/King County. Những kiểm thử này không thay thế đánh giá trên thị trường hoặc dữ liệu mới.

Khi rà soát hệ thống đã phát hiện trường hợp tính `max(0, prediction)` trước khi kiểm tra giá trị không hữu hạn có thể che lỗi dự đoán thành 0. Backend hiện kiểm tra `isfinite` trước rồi mới chặn giá âm; đây là sửa lỗi xử lý kết quả API, không phải bằng chứng cải thiện chất lượng mô hình.

## 8.2. Các bước chạy và tái lập

1. Khôi phục hai tệp `data/ames.csv`, `data/king_county.csv` từ nguồn đã nêu và so sánh với `SHA256SUMS`.
2. Tạo môi trường Python 3.11; cài numpy 1.26.4, pandas 2.2.3, scikit-learn 1.5.2, XGBoost 2.1.3, joblib 1.4.2; macOS có thể cần OpenMP.
3. Ở gốc dự án, chạy `python train.py`; sau đó chạy `python -m unittest -v` và `python bao_cao.py`.
4. Backend cục bộ: cài `backend/requirements.txt`, chạy `uvicorn api:app --host 127.0.0.1 --port 8000` từ `backend/`.
5. Frontend: trong `frontend/`, chạy `npm ci` rồi `npm run dev`; cấu hình địa chỉ API trong `frontend/public/config.js` theo hướng dẫn `README.md`.
6. Để dùng Airflow, xem `pipeline/airflow/README.md`; kết quả pipeline lưu trong data lake, không tự công bố model.

**Lưu ý:** bộ mã nguồn đính kèm không kèm dữ liệu thô, mô hình nhị phân đã huấn luyện, thư viện đã cài hoặc file bí mật. Do đó không thể chỉ giải nén mã rồi chạy dự đoán ngay; cần tải đúng dữ liệu và huấn luyện/tạo artifact hoặc bổ sung artifact tin cậy theo hướng dẫn dự án. Không nạp joblib từ nguồn không tin cậy.

## 8.3. Trạng thái kiểm thử và triển khai

Bản giao diện công khai đã được kiểm tra thao tác chọn thị trường, nhập liệu và dự đoán; backend đã được kiểm thử các trường hợp đầu vào và đầu ra không hữu hạn. Các con số trong báo cáo lấy từ artifact và báo cáo thực nghiệm đã lưu, không phải kết quả được phát minh. Pipeline Airflow hiện phụ thuộc Docker đang chạy; sau khi giới hạn lại Ames/King County, chưa xác minh lại toàn bộ DAG bằng Airflow end-to-end.

# 9. Hạn chế, hướng phát triển và kết luận

## 9.1. Hướng cải tiến mô hình

1. Thu thập một bộ dữ liệu mới hợp pháp và có cùng định nghĩa biến; để riêng dữ liệu mới làm kiểm thử cuối trước khi điều chỉnh mô hình.
2. Đánh giá theo thời gian và theo khu vực giữ riêng để đo mức giảm chất lượng khi chuyển thị trường hoặc khi phân bố thay đổi.
3. Nghiên cứu thêm đặc trưng chất lượng nhà, vị trí và thời điểm nếu có thể thu thập mà không gây rò rỉ hoặc vi phạm quyền riêng tư.
4. So sánh các cách biểu diễn mục tiêu và hàm mất mát nhằm giảm sai số ở các phân khúc; lựa chọn bằng validation trên train, không chọn bằng test cuối.
5. Nghiên cứu **Conformalized Quantile Regression** [8] hoặc khoảng dự đoán thích ứng theo thang sai số. Đây là hướng đề xuất, **chưa được triển khai hay kiểm chứng trong dự án**. Cần giữ tập calibration/test phù hợp và đánh giá độ bao phủ lẫn độ rộng khoảng ở từng nhóm.
6. Theo dõi sai số và dịch chuyển phân bố sau triển khai; định kỳ đánh giá lại khi có nhãn giao dịch thực và quyền sử dụng phù hợp.

Không thể kết luận một hướng đề xuất chắc chắn cải thiện mô hình hiện có nếu chưa có thí nghiệm so sánh công bằng trên dữ liệu độc lập.

## 9.2. Hướng cải tiến hệ thống

Có thể bổ sung lưu trữ dữ liệu và theo dõi phiên bản model phù hợp với quy mô, giám sát chất lượng dữ liệu, kiểm tra drift và quy trình phê duyệt model trước khi thay backend. Nên quản lý nguồn dữ liệu, giấy phép, quyền truy cập và vòng đời artifact; bảo đảm thông tin nhạy cảm không được đưa vào frontend hay kho mã. Nếu cần tự động thu thập dữ liệu mới, phải xây dựng riêng connector cho nguồn được phép, kiểm soát schema và chia lại thời gian: phiên bản pipeline hiện tại chưa làm việc đó.

## 9.3. Kết luận

Bài làm đã xây dựng hệ thống hồi quy và web demo cho hai bộ dữ liệu nhà ở, có so sánh baseline và nhiều mô hình, đánh giá trên tập test tách biệt, hiệu chỉnh khoảng dự đoán, phân tích phân khúc và mô tả quy trình triển khai. XGBoost có RMSE CV tốt nhất trong các cấu hình đã thử và đạt R² test 0,864 tại Ames, 0,725 tại King County.

Giá trị quan trọng của phân tích không chỉ nằm ở điểm số tổng thể: kết quả nhóm giá cao cho thấy model dự đoán thấp và khoảng dự đoán bao phủ kém hơn mức mục tiêu. Do đó, hệ thống phù hợp cho mục tiêu minh họa và nghiên cứu học phần; việc định giá thực tế cần dữ liệu cập nhật, đánh giá độc lập và chuyên môn thẩm định.

# 10. Tài liệu tham khảo

[1] D. De Cock, “Ames, Iowa: Alternative to the Boston Housing Data as an End of Semester Regression Project,” *Journal of Statistics Education*, 2011. <https://doi.org/10.1080/10691898.2011.11889627>.

[2] Center for Spatial Data Science, University of Chicago, “2014–15 Home Sales in King County.” <https://geodacenter.github.io/data-and-lab/KingCounty-HouseSales2015/>.

[3] L. Breiman, “Random Forests,” *Machine Learning*, 2001. <https://doi.org/10.1023/A:1010933404324>.

[4] T. Chen và C. Guestrin, “XGBoost: A Scalable Tree Boosting System,” 2016. <https://arxiv.org/abs/1603.02754>.

[5] J. Lei và cộng sự, “Distribution-Free Predictive Inference for Regression.” <https://arxiv.org/abs/1604.04173>.

[6] scikit-learn, “GroupKFold.” <https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.GroupKFold.html>.

[7] scikit-learn, “Permutation feature importance.” <https://scikit-learn.org/stable/modules/permutation_importance.html>.

[8] Y. Romano, E. Patterson và E. Candès, “Conformalized Quantile Regression,” NeurIPS 2019. <https://proceedings.neurips.cc/paper_files/paper/2019/hash/5103c3584b063c431bd1268e9b5e76fb-Abstract.html>.

[9] A. E. Hoerl và R. W. Kennard, “Ridge Regression: Biased Estimation for Nonorthogonal Problems,” 1970. <https://doi.org/10.1080/00401706.1970.10488634>.

[10] scikit-learn, “Metrics and scoring.” <https://scikit-learn.org/stable/api/sklearn.metrics.html>.

# 11. Danh mục mã nguồn và phụ lục

Mã nguồn đầy đủ do dự án tự viết và các file cấu hình cần thiết được đính kèm trong [Phụ lục mã nguồn đầy đủ](PHU_LUC_MA_NGUON_DAY_DU.md) và [gói mã nguồn ZIP](MA_NGUON_DU_AN.zip). Các thành phần chính:

| Đường dẫn trong dự án | Nội dung |
|---|---|
| `train.py` | Chia nhóm, tiền xử lý, chọn và huấn luyện model, đánh giá, conformal, importance |
| `features.py` | Tạo đặc trưng tuổi nhà |
| `bao_cao.py` | Sinh báo cáo thực nghiệm từ artifact |
| `test_project.py` | Kiểm thử xử lý và model |
| `backend-vercel/api.py` | API FastAPI được triển khai trên Vercel |
| `backend-vercel/main.py` | Điểm vào backend Vercel |
| `backend/` | Bản backend Docker và kiểm thử API |
| `frontend/src/main.jsx` | Giao diện, form và luồng tương tác |
| `frontend/src/Charts.jsx` | Biểu đồ |
| `frontend/src/scenarios.js` | Mẫu nhà và so sánh phương án |
| `frontend/src/style.css` | Kiểu trình bày và responsive |
| `pipeline/us.py` | Các giai đoạn dữ liệu và huấn luyện cho hai thị trường |
| `pipeline/airflow/dags/property_pipeline.py` | DAG Airflow |
| `pipeline/airflow/compose.yaml` | Các dịch vụ Airflow và PostgreSQL cục bộ |

Phụ lục và ZIP không chứa mật khẩu, `.env`, Git metadata, thư viện đã cài, data lake, dữ liệu thô hay model nhị phân. Tham khảo danh mục đi kèm để biết từng tệp được đóng gói và các giới hạn tái lập.
