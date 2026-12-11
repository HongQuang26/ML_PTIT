# Rehearsal copy — slides 1–12

Read only the **Say** sections; **Cue** notes are instructions. Target about 10 minutes; practice with a timer. Full defense answers are in Presentation_Script_Two_Speakers.md.

## Presenter 1 — data and methods

### Slide 1 — Course cover

**Target: 30 seconds.**

**Cue:** Nhìn giảng viên và lớp; giới thiệu tên đề tài rõ ràng. Không đọc toàn bộ nội dung trên bìa.

**Say:**

Good morning, everyone. We are pleased to present our Machine Learning final project, Residential Property Market Analysis. My name is [Presenter 1], and I am presenting with [Presenter 2]. Our project studies how to predict historical house prices, measure the uncertainty of those predictions, and explain the behavior of the model.

### Slide 2 — Meet our team

**Target: 25 seconds.**

**Cue:** Điền và đọc tên ba thành viên, nhưng chỉ hai người trình bày. Không tự thêm phân công công việc chưa thống nhất.

**Say:**

Our team consists of [Member 1], [Member 2], and [Member 3], from [Group or Class]. Today, I will introduce the problem, datasets, and learning procedure. [Presenter 2] will then discuss the experimental results, prediction intervals, model explanations, and the main limitations of our study.

### Slide 3 — Estimate a price. Understand its uncertainty.

**Target: 50 seconds.**

**Cue:** Chỉ lần lượt vào input → model → output trong sơ đồ.

**Say:**

Our main question is: given a property's characteristics, location, and sale year, how accurately can we estimate its transaction price?

This is a supervised regression problem. The inputs are property attributes, and the target is a positive sale price. However, we do not stop at a single predicted number. We also evaluate how large the errors are, provide prediction intervals, and explain which features contribute to the output.

The scope is important: we estimate prices in the historical periods represented by our datasets. We do not claim that these models provide current market appraisals.

### Slide 4 — Two datasets, two distinct markets

**Target: 55 seconds.**

**Cue:** Nhấn mạnh “separate models”; đọc số dòng và khoảng năm, không đọc mọi bullet.

**Say:**

We use two datasets. Ames contains two thousand nine hundred and thirty transactions from Iowa, covering two thousand and six to two thousand and ten. King County contains twenty-one thousand six hundred and thirteen transactions from Washington, covering two thousand and fourteen and fifteen.

These markets differ in price scale and feature definitions. For example, Ames records full bathrooms, while King County includes fractional bathroom counts. King County also has property IDs that help us group repeated sales. Our Ames snapshot does not have a reliable property identifier.

For these reasons, we train and evaluate a separate model for each market.

### Slide 5 — Price distributions motivate a log target

**Target: 45 seconds.**

**Cue:** Chỉ vào hai phân phối; giải thích tác dụng biến đổi thay vì đọc công thức từng ký hiệu.

**Say:**

These histograms show price distributions on a logarithmic horizontal axis. The vertical axis is the share of transactions within each market. The two markets have different typical price levels, and high-priced properties create a long upper tail.

During training, we transform the target using log one plus price. This compresses the range of prices and changes the emphasis of the learning problem. After prediction, we reverse the transformation to return values in dollars.

The plot uses log base ten for readability, while training uses the natural logarithm through log-one-plus. These are different purposes, and the transformation does not eliminate expensive-house errors.

### Slide 6 — Choose features available at prediction time

**Target: 50 seconds.**

**Cue:** Giải thích lý do chọn đặc trưng; không nói đã dùng tất cả cột của dataset.

**Say:**

We use living area, lot area, bedrooms, bathrooms, construction year, sale year, and location. We also derive house age from the difference between sale year and construction year.

These features are practical because they can be supplied when a prediction is requested. However, this compact set omits many aspects of property quality.

We also inspect data quality. Some records have a construction year later than the sale year. We retain those records and clip the derived age at zero, rather than assume that we know the correct values. We keep imputation in the pipeline even though the selected snapshot inputs have no missing values.

### Slide 7 — Split before fitting anything

**Target: 65 seconds.**

**Cue:** Chỉ vào ba vùng màu; giải thích vai trò từng tập. Không cần đọc cả sáu số đếm trong bảng.

**Say:**

We divide each dataset into three parts: approximately sixty-four percent for fitting, sixteen percent for calibration, and twenty percent for testing. Their roles are different.

The fitting subset supports cross-validation, model selection, and final fitting. The calibration subset determines the adjustment used for prediction intervals. The test subset is used to report performance and inspect errors.

For King County, we split by property ID so that repeated sales of the same property do not cross these partitions. In Ames, each row is treated as a group because a reliable property ID is unavailable. This means repeated properties may still create a leakage risk.

The key rule is to create the partitions before fitting any preprocessing or model.

### Slide 8 — Preprocessing belongs inside cross-validation

**Target: 65 seconds.**

**Cue:** Chỉ vào `Pipeline` và `TransformedTargetRegressor`; không đọc mã từng dòng.

**Say:**

Our preprocessing handles numerical and categorical inputs separately. Numerical features use median imputation and standard scaling. Scaling is useful for Ridge because its coefficient penalty depends on feature scale. Tree models generally do not require it.

Location uses most-frequent imputation and one-hot encoding. This prevents ZIP codes from being treated as an ordered numerical quantity.

The important implementation choice is that preprocessing is part of the fitted pipeline. During cross-validation, each fold learns its own imputation values, scaling parameters, and encoding from its training portion only.

The outer target transformer applies log-one-plus during fitting and reverses it for prediction. This keeps the complete procedure consistent and helps prevent leakage.

### Slide 9 — Compare simple and flexible model families

**Target: 50 seconds.**

**Cue:** Nêu vai trò từng nhóm mô hình; nhấn mạnh thiết lập so sánh chung.

**Say:**

We compare four model families rather than assume that a complex model will work best.

The median baseline predicts a constant training-set median and provides a minimum reference. Ridge represents a regularized linear relationship. Random Forest can capture nonlinear patterns by averaging randomized trees. XGBoost builds a sequence of regularized trees, and we compare two maximum depths.

All candidates use the same selected inputs, the same partitions, and the same target transformation. This makes their validation scores more comparable. Our conclusion applies to the tested candidates and settings, rather than claiming that one algorithm is universally best.

### Slide 10 — XGBoost learns through incremental corrections

**Target: 60 seconds.**

**Cue:** Dùng sơ đồ cây để giải thích “sequential”; phân biệt với Random Forest.

**Say:**

The central idea of boosting is to improve a prediction through a sequence of corrections. Each new tree is added to the existing ensemble with a learning-rate factor.

The objective combines prediction loss with a penalty on tree complexity. The purpose is to fit useful patterns while controlling how complicated the ensemble becomes. This differs from Random Forest, which averages randomized trees rather than adding sequential corrections in the same way.

The selected configuration uses two hundred and fifty trees, maximum depth four, and a learning rate of zero point zero five. Row and feature subsampling are both zero point eight five. We also fix the random seed to make the experiment repeatable.

### Slide 11 — Select by validation error, then evaluate

**Target: 55 seconds.**

**Cue:** Chỉ `GroupKFold`, sau đó `scoring`; không đọc toàn bộ code.

**Say:**

This code summarizes our selection procedure. We apply five-fold GroupKFold inside the fitting subset and evaluate each candidate using the full preprocessing-and-model pipeline.

Our selection criterion is the lowest mean validation RMSE. We also record MAE and R-squared to provide additional information. Because the target transformation is reversed during prediction, the error metrics are calculated in original dollar units.

After selecting a candidate, we fit it once on the full fitting subset. The calibration labels are reserved for interval adjustment. The original point-model selection does not use the test scores. Later CQR analysis reuses that examined test set, so we describe it as exploratory.

### Slide 12 — One score cannot describe every error

**Target: 50 seconds, including the handover.**

**Cue:** Đọc ý nghĩa, không đọc công thức từng ký hiệu. Kết thúc bằng lời chuyển người.

**Say:**

We interpret several metrics together. MAE measures the average absolute error in dollars. RMSE gives more weight to large errors, so a few badly predicted expensive houses can have a strong effect on it.

R-squared compares squared error with a mean-based reference. It describes aggregate fit, not a causal explanation. We also examine bias: a negative value means that predictions are too low on average.

We have now defined the data, training procedure, and evaluation metrics. I will hand over to [Presenter 2], who will discuss what the models achieved, where they fail, and how we communicate uncertainty.

