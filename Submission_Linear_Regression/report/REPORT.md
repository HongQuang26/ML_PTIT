# BÁO CÁO BÀI TẬP: LINEAR REGRESSION

**Học phần:** Học máy  
**Họ và tên:** Nguyễn Hồng Quang  
**MSSV:** B23DCVT361  
**Seed:** `20260825`

## Tóm tắt

Bài làm gồm hai bài toán hồi quy tuyến tính. Problem 1 sử dụng bộ dữ liệu SGEMM GPU Kernel Performance để cài đặt gradient descent bằng NumPy và so sánh với nghiệm least squares. Sau khi chuẩn hóa dữ liệu, condition number của Hessian giảm từ 579,875.29 xuống 2.884. Kết quả của gradient descent gần như trùng với kết quả của `numpy.linalg.lstsq`.

Problem 2 sử dụng bộ dữ liệu Bike Sharing. Các hàm sin và cos được dùng để biểu diễn chu kỳ theo giờ, thứ trong tuần và thời gian trong năm. OLS, Ridge và LASSO được so sánh trên tập validation theo thứ tự thời gian. Mô hình được chọn là Fourier $K=6$ kết hợp với OLS. Trên tập test, mô hình đạt RMSE 103.318, MAE 75.645 và $R^2=0.7804$.

## Dữ liệu và môi trường thực hiện

Hai bộ dữ liệu được tải từ UCI Machine Learning Repository:

1. Paredes, E. và Ballester-Ripoll, R. (2017), [SGEMM GPU Kernel Performance](https://archive.ics.uci.edu/dataset/440/sgemm+gpu+kernel+performance), DOI: [10.24432/C5MK70](https://doi.org/10.24432/C5MK70).
2. Fanaee-T, H. (2013), [Bike Sharing](https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset), DOI: [10.24432/C5W894](https://doi.org/10.24432/C5W894).

Các lệnh dùng để chạy lại bài làm:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python scripts/run_all.py
.venv/bin/pytest -q
```

Các phép chia dữ liệu và phép lấy mẫu sử dụng seed `20260825`.

---

# Problem 1 - Linear Regression from First Principles

## 1. Bài toán dự đoán

Bộ dữ liệu SGEMM gồm 241,600 cấu hình GPU kernel. Mỗi dòng có 14 tham số đầu vào và bốn lần đo thời gian chạy, đơn vị mili giây. Biến đích được xác định bằng thời gian chạy trung bình của bốn lần đo:

\[
t_i=\frac{\text{Run1}_i+\text{Run2}_i+\text{Run3}_i+\text{Run4}_i}{4}.
\]

Phân phối thời gian chạy lệch phải và có một số giá trị lớn. Vì vậy, mô hình được huấn luyện với biến đổi:

\[
y_i=\log(1+t_i).
\]

Các chỉ số trên thang log được dùng để đánh giá mô hình. Sai số theo mili giây cũng được tính sau khi dùng hàm `expm1`.

## 2. Chia dữ liệu

UCI không cung cấp cách chia train và test cho bộ dữ liệu này. Các dòng được xáo trộn bằng seed cố định rồi chia theo tỉ lệ 70/15/15.

| Tập dữ liệu | Số dòng | Mục đích |
|---|---:|---|
| Train | 169,120 | Huấn luyện mô hình |
| Validation | 36,240 | Chọn learning rate |
| Test | 36,240 | Đánh giá sau cùng |

Tập test không được sử dụng trong quá trình lựa chọn learning rate.

## 3. Hồi quy tuyến tính và gradient descent

Mô hình hồi quy tuyến tính có dạng:

\[
\hat y=Xw+b.
\]

Residual được xác định bởi $r=\hat y-y$. Hàm mất mát mean squared error là:

\[
L(w,b)=\frac{1}{n}\sum_{i=1}^{n}r_i^2.
\]

Gradient theo $w$ và $b$:

\[
\nabla_wL=\frac{2}{n}X^Tr,
\qquad
\frac{\partial L}{\partial b}=\frac{2}{n}\sum_{i=1}^{n}r_i.
\]

Sau mỗi bước lặp, tham số được cập nhật như sau:

\[
w\leftarrow w-\eta\nabla_wL,
\qquad
b\leftarrow b-\eta\frac{\partial L}{\partial b}.
\]

Phần cài đặt sử dụng phép nhân ma trận của NumPy. Batch gradient descent dùng toàn bộ tập train trong mỗi lần cập nhật. Mini-batch gradient descent chia dữ liệu thành các nhóm 8,192 dòng và xáo trộn thứ tự ở mỗi epoch.

## 4. Kiểm tra gradient

Gradient tính bằng công thức được so sánh với sai phân hữu hạn trung tâm:

\[
\frac{\partial L}{\partial\theta_j}
\approx
\frac{L(\theta+\epsilon e_j)-L(\theta-\epsilon e_j)}{2\epsilon},
\qquad \epsilon=10^{-6}.
\]

Sai khác lớn nhất giữa hai cách tính là $2.817\times10^{-10}$. Giá trị này nhỏ hơn ngưỡng kiểm tra nên công thức gradient được cài đặt đúng.

## 5. Ảnh hưởng của việc chuẩn hóa dữ liệu

Mean và standard deviation chỉ được tính trên tập train. Mỗi đặc trưng được chuẩn hóa theo công thức:

\[
x'_{ij}=\frac{x_{ij}-\mu_j}{\sigma_j}.
\]

Condition number của Hessian được dùng để xem xét mức chênh lệch độ cong của hàm mất mát.

| Dữ liệu | Condition number | Learning rate |
|---|---:|---:|
| Chưa chuẩn hóa | 579,875.292 | $4.6104\times10^{-5}$ |
| Đã chuẩn hóa | 2.884 | 0.349866 |

Learning rate cho dữ liệu đã chuẩn hóa được chọn trên tập validation sau 10 epoch.

| Learning rate | Validation RMSE (log) |
|---:|---:|
| 0.087467 | 1.033727 |
| 0.174933 | 0.750167 |
| **0.349866** | **0.743511** |
| 0.524799 | 0.743513 |

![Đường học của gradient descent](../artifacts/figures/problem1_learning_curves.png)

Kết quả sau cùng một số epoch cố định:

| Thí nghiệm | Epoch | Train MSE (log) | Validation RMSE (log) |
|---|---:|---:|---:|
| Dữ liệu gốc, batch GD | 100 | 1.299886 | 1.140747 |
| Dữ liệu chuẩn hóa, batch GD | 100 | 0.545223 | 0.743519 |
| Dữ liệu chuẩn hóa, mini-batch GD | 20 | 0.545234 | 0.743525 |

Dữ liệu chưa chuẩn hóa cần learning rate rất nhỏ nên tốc độ giảm loss chậm. Sau khi chuẩn hóa, các đặc trưng có thang đo tương đương hơn và gradient descent hội tụ nhanh hơn.

## 6. So sánh với least squares

Nghiệm tham chiếu được tính bằng `numpy.linalg.lstsq`. Hai phương pháp sử dụng cùng tập train, cùng dữ liệu đã chuẩn hóa, cùng biến đích và cùng intercept.

| Phương pháp | RMSE (log) | MAE (log) | $R^2$ | RMSE (ms) | MAE (ms) |
|---|---:|---:|---:|---:|---:|
| Gradient descent | 0.741129 | 0.594133 | 0.55709 | 283.145 | 114.549 |
| Least squares | 0.741129 | 0.594133 | 0.55709 | 283.145 | 114.549 |

Sai khác tương đối giữa hai vector tham số là $1.17\times10^{-11}$. RMSE giữa hai vector dự đoán trên tập test là $3.95\times10^{-11}$. Kết quả cho thấy gradient descent đã hội tụ tới nghiệm của bài toán least squares.

![Giá trị thực tế và giá trị dự đoán](../artifacts/figures/problem1_test_predictions.png)

Mô hình giải thích được khoảng 55.7% phương sai của log runtime. Sai số còn lại cho thấy quan hệ giữa các tham số GPU kernel và thời gian chạy không hoàn toàn tuyến tính. Kết quả cũng chỉ áp dụng cho cấu hình phần cứng có trong bộ dữ liệu.

---

# Problem 2 - Basis Expansion, Regularization and Diagnostics

## 1. Bài toán và các cột bị loại bỏ

Bộ dữ liệu `hour.csv` có 17,379 quan sát theo giờ trong hai năm 2011 và 2012. Biến đích `cnt` là tổng số lượt thuê xe trong một giờ.

Bốn cột không được đưa vào mô hình:

- `cnt` là biến đích.
- `casual` và `registered` có tổng bằng `cnt`, do đó sẽ gây rò rỉ dữ liệu.
- `instant` là số thứ tự của dòng dữ liệu.

Cột `dteday` chỉ được dùng để sắp xếp dữ liệu và tính ngày trong năm.

## 2. Chia dữ liệu theo thời gian

Dữ liệu được sắp xếp theo ngày và giờ, sau đó chia liên tiếp theo tỉ lệ 60/20/20.

| Tập dữ liệu | Số dòng | Khoảng thời gian | Mục đích |
|---|---:|---|---|
| Train | 10,427 | 2011-01-01 đến 2012-03-15 | Huấn luyện các mô hình |
| Validation | 3,476 | 2012-03-15 đến 2012-08-07 | Chọn biểu diễn, mô hình và alpha |
| Test | 3,476 | 2012-08-07 đến 2012-12-31 | Đánh giá sau cùng |

Cách chia theo thời gian phù hợp hơn random split vì dữ liệu trong tương lai không xuất hiện trong tập train.

## 3. Xây dựng Fourier basis

Năm cách biểu diễn dữ liệu được khảo sát:

1. `raw`: giữ nguyên 12 cột đầu vào.
2. `onehot`: mã hóa one-hot các biến phân loại.
3. `fourier_k1`: sử dụng một harmonic.
4. `fourier_k3`: sử dụng tối đa ba harmonics.
5. `fourier_k6`: sử dụng tối đa sáu harmonics.

Với biến tuần hoàn $z$, chu kỳ $P$ và harmonic $k$, hai đặc trưng được tạo bởi:

\[
\sin\left(\frac{2\pi kz}{P}\right),
\qquad
\cos\left(\frac{2\pi kz}{P}\right).
\]

Chu kỳ của giờ, thứ trong tuần và ngày trong năm lần lượt là 24, 7 và 365.25. Cách biểu diễn này duy trì tính liên tục giữa giờ 23 và giờ 0 hoặc giữa cuối năm và đầu năm. Các tương tác giữa `workingday` và Fourier basis của giờ được thêm vào để phân biệt ngày làm việc với ngày nghỉ. Các mức $K=3$ và $K=6$ bổ sung một số biến bình phương và tương tác với nhiệt độ.

## 4. OLS, Ridge và LASSO

Ba mô hình được so sánh gồm OLS, Ridge và LASSO. Ridge thêm chuẩn $L_2$ của hệ số vào hàm mục tiêu, trong khi LASSO sử dụng chuẩn $L_1$:

\[
\text{Ridge}:\quad \|y-Xw-b\|_2^2+\alpha\|w\|_2^2,
\]

\[
\text{LASSO}:\quad \frac{1}{2n}\|y-Xw-b\|_2^2+\alpha\|w\|_1.
\]

Các giá trị alpha được khảo sát:

- Ridge: $0.1, 1, 10, 100, 1000$.
- LASSO: $0.01, 0.1, 0.5, 1, 2, 5$.

Mô hình có RMSE thấp nhất trên tập validation được chọn. Tập test chỉ được sử dụng sau khi lựa chọn hoàn tất.

## 5. Kết quả trên tập validation

| Biểu diễn | Số đặc trưng | OLS RMSE | Ridge RMSE | LASSO RMSE |
|---|---:|---:|---:|---:|
| Raw | 12 | 184.736 | 184.736 | 184.746 |
| One-hot | 53 | 138.869 | 138.870 | 138.919 |
| Fourier $K=1$ | 18 | 170.429 | 170.430 | 170.456 |
| Fourier $K=3$ | 39 | 129.031 | 129.032 | 129.056 |
| **Fourier $K=6$** | **61** | **107.160** | **107.162** | **107.196** |

![So sánh mô hình trên tập validation](../artifacts/figures/problem2_model_selection.png)

Fourier $K=1$ chưa mô tả đầy đủ hai khoảng cao điểm trong ngày. Khi số harmonic tăng lên 3 và 6, RMSE giảm rõ rệt. Mô hình Fourier $K=6$ kết hợp OLS có RMSE thấp nhất trên tập validation.

## 6. Ảnh hưởng của regularization

| Mô hình | Alpha | Validation RMSE | $\|w\|_2$ | Số hệ số khác 0 |
|---|---:|---:|---:|---:|
| OLS | 0 | **107.160** | 188.356 | 61 |
| Ridge | 0.1 | 107.162 | 187.557 | 61 |
| Ridge | 10 | 107.296 | 165.055 | 61 |
| Ridge | 1000 | 118.890 | 99.190 | 61 |
| LASSO | 0.01 | 107.196 | 186.061 | 60 |
| LASSO | 0.5 | 109.776 | 129.041 | 49 |
| LASSO | 5 | 134.803 | 90.581 | 22 |

Khi alpha tăng, độ lớn của hệ số giảm. LASSO còn đưa một số hệ số về 0. Tuy nhiên, alpha lớn làm RMSE trên tập validation tăng. Vì vậy, regularization không cải thiện độ chính xác trong thí nghiệm này.

Độ ổn định được kiểm tra bằng bootstrap trên tập train. Mỗi mô hình được huấn luyện lại trên các mẫu lấy có hoàn lại. Độ lệch chuẩn trung bình của hệ số và dự đoán được dùng để so sánh mức dao động giữa các lần lấy mẫu.

| Mô hình | Alpha | Độ lệch chuẩn hệ số | Độ lệch chuẩn dự đoán |
|---|---:|---:|---:|
| OLS | 0 | 1.648 | 4.486 |
| Ridge | 0.1 | 1.543 | 4.387 |
| LASSO | 0.01 | 1.274 | 4.063 |

Ridge và LASSO có mức dao động thấp hơn OLS trong 10 mẫu bootstrap. Mức cải thiện không lớn và RMSE validation của OLS vẫn thấp nhất, vì vậy OLS được giữ làm mô hình cuối.

## 7. Kết quả trên tập test

Mô hình Fourier $K=6$ kết hợp OLS được huấn luyện lại trên train và validation, sau đó đánh giá trên tập test.

| Chỉ số | Kết quả |
|---|---:|
| RMSE | 103.318 lượt/giờ |
| MAE | 75.645 lượt/giờ |
| Median absolute error | 56.704 |
| $R^2$ | 0.7804 |
| Residual trung bình | 8.715 |
| Tương quan residual trễ 1 | 0.673 |
| Tỉ lệ dự đoán âm | 0.403% |

![Phân tích residual](../artifacts/figures/problem2_residual_diagnostics.png)

Đồ thị residual cho thấy độ phân tán của sai số tăng khi số lượt thuê dự đoán tăng. Residual theo thời gian cũng có tính liên tục, thể hiện qua hệ số tương quan trễ 1 bằng 0.673. Mô hình thường dự đoán thấp ở các giờ cao điểm và dự đoán cao ở một số giờ ban đêm.

Các kết quả trên cho thấy Fourier basis mô tả được phần lớn chu kỳ của nhu cầu thuê xe nhưng chưa thể hiện đầy đủ các biến động ngắn hạn. Dữ liệu chỉ thuộc một hệ thống xe trong hai năm nên khả năng áp dụng cho thành phố hoặc giai đoạn khác chưa được xác định. Ngoài ra, hồi quy tuyến tính không giới hạn đầu ra ở giá trị không âm.

---

# Kết luận

Problem 1 cho thấy chuẩn hóa đặc trưng có ảnh hưởng lớn đến tốc độ hội tụ của gradient descent. Kết quả gần trùng với least squares xác nhận việc cài đặt phù hợp với hàm mất mát đã chọn.

Problem 2 cho thấy hồi quy tuyến tính có thể mô tả quan hệ phi tuyến thông qua basis expansion. Fourier $K=6$ cho kết quả tốt nhất trong các biểu diễn đã khảo sát. Ridge và LASSO làm giảm độ lớn của hệ số, nhưng không giảm RMSE validation so với OLS trong thí nghiệm này. Phân tích residual cho thấy mô hình vẫn còn sai lệch ở giờ cao điểm và chưa mô tả hết phụ thuộc theo thời gian.
