# Presentation script — two presenters

**Deck:** `slides/ml-focused/Machine_Learning_Presentation.tex` (24 main slides + 4 appendix slides).

**Working version:** English speaking script with Vietnamese delivery cues; approximately 20 minutes including brief pauses. The spoken script is approximately 2,260 English words, balanced almost equally between the two presenters. At about 120–125 words per minute, allow roughly 20 minutes including pauses and slide changes. Use 20–22 minutes for the first rehearsal if either speaker needs a slower pace. The per-slide target plan totals 20 minutes; it is not a measured recording. Replace `[Presenter 1]`, `[Presenter 2]` and team placeholders before practice.

| Presenter | Slides | Main responsibility | Target |
|---|---|---|---|
| Presenter 1 | 1–12 | Problem, data, preprocessing, training and metrics | About 10 minutes |
| Presenter 2 | 13–24 | Results, uncertainty, explanation and conclusions | About 10 minutes |

Only the text under **Say** is spoken. Notes marked **Cue** are instructions, not additional speech. Do not present the appendix routinely; use it to answer questions.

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

## Presenter 2 — results and interpretation

### Slide 13 — XGBoost wins the tested CV comparison

**Target: 50 seconds.**

**Cue:** Bắt đầu với một câu nhận chuyển; chỉ thanh XGBoost rồi baseline. Các thanh sai số là độ lệch chuẩn giữa fold, không phải confidence interval.

**Say:**

Thank you, [Presenter 1]. We can now look at the results.

In these charts, shorter bars indicate lower validation RMSE. XGBoost with depth four has the lowest mean score in both markets. Compared with the median baseline, the reduction is approximately sixty-two percent in Ames and forty-nine percent in King County.

The small lines show variation across the five folds. They are descriptive fold standard deviations, not formal confidence intervals. Also, the dollar scales differ between markets, so we compare candidates within each panel rather than directly comparing the bar lengths across markets.

### Slide 14 — Held-out point estimates: good fit, uneven errors

**Target: 50 seconds.**

**Cue:** Có thể đọc số đã làm tròn; tránh đọc cả bảng quá nhanh.

**Say:**

On the held-out test set, Ames has an MAE of about twenty-one thousand dollars and an R-squared of zero point eight six four. King County has an MAE of about one hundred and three thousand dollars and an R-squared of zero point seven two five.

These results support useful aggregate fit, but they do not mean that every individual prediction is close to the actual price. King County's RMSE is much larger than its MAE, which indicates the influence of larger errors.

The recent project audit confirmed that the saved models match these reported results; it did not create a new accuracy improvement.

### Slide 15 — The expensive-house segment is the weak point

**Target: 55 seconds.**

**Cue:** Chỉ cột Q4 màu cam; phân biệt “actual-price quartile” với giá mô hình dự đoán.

**Say:**

To understand the errors, we divide the test transactions into four groups using their actual prices. Q-four is the most expensive group.

Each panel uses its own labeled vertical scale, so compare dollar values rather than bar heights across markets. In both markets, mean absolute error is highest in that group. For King County, its mean bias is approximately minus one hundred and sixty-seven thousand dollars, and about seventy-eight percent of these houses are underpredicted.

This demonstrates why aggregate metrics are insufficient. It also gives us a concrete direction for future investigation. However, these groups are diagnostic: the actual sale price is only known after the transaction. We cannot assign a new input to an actual-price quartile before observing its price.

### Slide 16 — Split conformal: calibrate a prediction interval

**Target: 70 seconds.**

**Cue:** Chỉ điểm giữa và khoảng hai đầu. Nhấn mạnh từ “marginal”.

**Say:**

A point prediction hides the size of possible errors. Split conformal prediction adds an interval using a separate calibration set.

First, we fit the point model. Then we calculate the absolute errors on calibration observations. A conformal quantile of these errors becomes the radius around a new prediction. We also clip the lower price bound at zero.

The attraction is a finite-sample marginal coverage statement under exchangeability. Informally, this requires the calibration examples and new observations to behave like comparable, exchangeable draws.

A ninety-percent target does not guarantee that every particular house or price subgroup is covered ninety percent of the time. A single dollar radius may also be too wide for inexpensive houses and too narrow for expensive ones. That motivates our adaptive-interval experiment.

### Slide 17 — CQR adapts the interval to the property

**Target: 70 seconds.**

**Cue:** Đọc CQR là “C-Q-R”; giải thích score bằng lời, không đọc nguyên công thức.

**Say:**

CQR stands for Conformalized Quantile Regression. Instead of beginning with one point estimate and one fixed radius, it begins with two quantile predictions.

We train models for the fifth and ninety-fifth percentiles using the fitting subset. After converting their outputs back to dollars, we sort the endpoints to handle crossings.

On calibration data, a signed score compares the observed price with both endpoints. Positive scores indicate observations outside the interval. We use its conformal quantile to expand the endpoints; our implementation keeps that correction non-negative.

The resulting width can change with property characteristics. This can represent uneven error scales more effectively. However, CQR still relies on coverage assumptions, and its bounds come from separate models. They do not have to contain the estimate from our point predictor.

### Slide 18 — Adaptive intervals bring a measurable trade-off

**Target: 70 seconds.**

**Cue:** Chỉ legend, Q4 King, rồi Q1 King và hàng độ rộng. Đây là phần cần nói rõ đánh đổi.

**Say:**

Here, purple represents fixed conformal intervals and teal represents CQR. The dashed line marks the ninety-percent target.

The clearest improvement is in King County's high-price group: observed coverage rises from sixty-five point four to eighty-two point four percent. But the low-price group's coverage falls from ninety-eight point three to eighty-two point two percent.

There is also a width trade-off. The average King County interval becomes wider, increasing from roughly four hundred and nineteen thousand to four hundred and eighty-three thousand dollars. In Ames, the average interval becomes narrower, with a smaller improvement in high-price coverage.

We therefore do not claim that CQR is better in every group. This comparison is exploratory because we reused an already examined test set; a fresh independent evaluation is needed.

### Slide 19 — Explain global reliance and local predictions

**Target: 60 seconds.**

**Cue:** Chỉ “global” rồi “local”; nhấn mạnh đóng góp SHAP không có đơn vị USD.

**Say:**

We use two complementary explanation methods.

Permutation importance describes global model reliance. We shuffle one input and measure how much the MAE increases. Living area is highly important in both markets, while location is particularly important in King County.

TreeSHAP explains an individual output relative to a reference value. Our implementation uses XGBoost's native contributions and groups the one-hot columns that represent location.

These contributions add up on the log-one-plus-price scale. They are not directly additive dollar amounts. In addition, correlated inputs can share contributions. Neither permutation importance nor SHAP proves that changing a feature would cause a specific change in the sale price.

### Slide 20 — One hypothetical property, a complete response

**Target: 50 seconds.**

**Cue:** Gọi đây là “hypothetical example”; không nói đã đo được sai số của căn mẫu.

**Say:**

This example connects the methodology to one model response. We enter a hypothetical Ames property in Bloomington Heights, with eighteen hundred square feet of living area, three bedrooms, two full bathrooms, and a sale year of two thousand and ten.

The predicted historical price is approximately one hundred and sixty-three thousand dollars. The fixed interval is roughly one hundred and four to two hundred and twenty-two thousand; the CQR interval is approximately one hundred and twenty-three to two hundred and fifteen thousand.

We can also inspect local contributions. This example has no observed sale price, so it illustrates the output rather than demonstrating prediction accuracy.

### Slide 21 — A time-based check tests a different scenario

**Target: 45 seconds.**

**Cue:** Chỉ mũi tên thời gian; nêu đây là diagnostic chứ không phải external test mới.

**Say:**

We also perform a time-based diagnostic. Ames uses earlier transactions to predict the year two thousand and ten. King County uses two thousand and fourteen to predict two thousand and fifteen, excluding earlier transactions that share IDs with test properties.

The results provide another view of performance, but we interpret them cautiously. The configuration and dataset had already been examined, and the test periods and sample sizes differ from the random holdout. Therefore, these scores are exploratory; they do not establish independent future-market accuracy or a causal improvement over the original split.

### Slide 22 — What should be tested next?

**Target: 45 seconds.**

**Cue:** Giữ trọng tâm ML; chỉ nhắc web/pipeline một câu, không mở demo dài.

**Say:**

Our next priority is stronger evidence of generalization. We need fresh temporal and geographic holdouts, more recent data, and informative property-quality features that are available when predicting.

The current study is limited to two historical US markets. Ames lacks reliable property IDs, and CQR has been examined on a reused test set. We should therefore avoid repeatedly tuning against the same test results.

The web application and local data pipeline help reproduce and demonstrate the workflow. However, the main contribution for this course is the learning procedure, evaluation, uncertainty analysis, and interpretation.

### Slide 23 — Selected references

**Target: 15 seconds.**

**Cue:** Không đọc từng URL hoặc tên bài báo.

**Say:**

These are the main sources for our datasets and methods, including XGBoost, conformalized quantile regression, and SHAP. The slide links provide further details, and the implementation is documented in our project source.

### Slide 24 — Conclusions and discussion

**Target: 20 seconds.**

**Cue:** Nhìn lên lớp, nói chậm câu kết, dừng trước khi mời câu hỏi.

**Say:**

To conclude, this project combines house-price regression with group-aware evaluation, calibrated uncertainty, and transparent explanations. Our main lesson is that predictive accuracy should be considered together with error patterns and reliability. Thank you for listening. We are ready for your questions.

## Appendix routing — use only when asked

The deck restarts the visible footer counter in the appendix. Use these mappings when navigating the PDF:

| PDF page | Appendix label | Topic | First responder |
|---|---|---|---|
| 25 | 1 | Feature mapping and source semantics | Presenter 1 |
| 26 | 2 | Ridge and Random Forest theory | Presenter 1 |
| 27 | 3 | Finite-sample conformal correction | Presenter 2 |
| 28 | 4 | Defense questions | Whoever owns the topic |

### If asked about the feature mapping

**Presenter 1:** “We map the two source schemas into a compact set of common inputs. However, common column names do not make all semantics identical. For example, Ames uses full bathrooms while King County includes fractional counts. We keep the market models separate and retain the source definitions.”

### If asked about Ridge versus Random Forest

**Presenter 1:** “Ridge models a regularized linear relationship in transformed target space. Its L-two penalty shrinks coefficients, which is why scaling matters. Random Forest averages randomized decision trees to capture nonlinear effects and reduce variance. We include both to compare different learning assumptions under the same experimental setup.”

### If asked how the conformal quantile is selected

**Presenter 2:** “We sort the calibration scores and select rank ceiling of n-calibration plus one, multiplied by one minus alpha. Here alpha is zero point one. This finite-sample rank differs from simply taking an arbitrary interpolation of the ninetieth percentile. The calibration observations must not have fitted the predictor, and the coverage statement still depends on exchangeability.”

## Likely defense questions — short answers

### 1. Why did you choose XGBoost?

**Presenter 1:** “It had the lowest mean grouped validation RMSE among the candidates and configurations we tested. That is an experimental choice for these datasets, not a claim that XGBoost always outperforms other algorithms.”

### 2. Why use log-one-plus for the target?

**Presenter 1:** “It compresses the large price range and reduces the relative influence of the upper tail in the training objective. Predictions are converted back to dollars for evaluation. It also changes what the loss emphasizes, so it does not guarantee the best dollar RMSE or remove high-price bias.”

### 3. How did you prevent leakage?

**Presenter 1:** “We split before fitting preprocessing, fit each transform within its training fold, and group repeated King County sales by property ID. We cannot fully address repeated-property leakage in Ames because the snapshot has no reliable property identifier.”

### 4. Why can Ridge have a lower MAE but still not be selected?

**Presenter 1:** “Our predefined selection criterion is mean CV RMSE. MAE and RMSE reward different error patterns: a model can make smaller errors on many transactions but still have a few very large errors. We report both rather than switch criteria after seeing the results.”

### 5. Does a 90% interval mean this particular house has a 90% probability of being inside it?

**Presenter 2:** “We should not interpret it that way. Split conformal provides a repeated-sampling marginal coverage property under exchangeability. It does not automatically guarantee ninety-percent coverage conditional on a specific house or subgroup.”

### 6. Is CQR better than fixed conformal?

**Presenter 2:** “It improves observed high-price coverage, especially in King County, but low-price coverage falls and average interval width increases there. We need an independent test to decide whether that trade-off is appropriate for the intended use.”

### 7. Why might a point prediction lie outside its CQR interval?

**Presenter 2:** “The point prediction and the two quantile endpoints come from separate fitted models. We do not force their outputs to be mutually consistent or expand CQR merely to contain the point. We disclose this in the application.”

### 8. Why are expensive houses underpredicted?

**Presenter 2:** “The error analysis establishes that pattern, but it does not identify one proven cause. Plausible factors include sparse luxury examples, omitted quality attributes, and the emphasis of the log-space objective. We would test those explanations with additional features, controlled comparisons, and a fresh holdout.”

### 9. Does SHAP tell us how much adding a bedroom increases the real price?

**Presenter 2:** “No. SHAP allocates the fitted model's output relative to a reference on the log-price scale. It does not estimate a causal renovation effect, particularly when the inputs are correlated.”

### 10. Can your model predict today's house prices?

**Presenter 2:** “It can generate outputs for supported historical inputs, but we have not validated it as a current appraisal tool. The training periods are old, so current use would require recent data and new validation.”

### 11. Did the latest audit improve accuracy?

**Presenter 1:** “The audit improved validation, artifact consistency, and request handling. It confirmed the saved models and reported metrics; it did not retrain the point model or establish a new accuracy gain.”

### 12. What is the role of the website?

**Either presenter:** “It demonstrates how users supply features and inspect predictions, intervals, and explanations. It is supporting software. Our main Machine Learning work is the experimental design, model comparison, diagnostics, and uncertainty analysis.”

## Rehearsal notes

- Replace all names and practice the single handover after slide 12. Presenter 2 should begin with “Thank you, [Presenter 1]” rather than repeat the project introduction.
- Rehearse once with a timer. If over time, shorten source descriptions, configuration details and the temporal diagnostic; preserve the split design and the CQR limitations.
- Do not read code line by line or recite each formula symbol. Explain the purpose, then point to the relevant part.
- Use rounded dollar amounts while speaking. The exact values remain on the slides.
- Do not promise coverage for individual houses, present SHAP as causality, or describe the hypothetical example as a real test transaction.
- Keep appendix pages closed unless a question calls for them.

### Pronunciation and meaning cues

| Term | How to say it | Reminder |
|---|---|---|
| XGBoost | “ex-gee-boost” | Sequential boosted trees |
| MAE | “M-A-E” | Average absolute error |
| RMSE | “R-M-S-E” | Emphasizes large errors |
| R² | “R-squared” | Aggregate fit |
| CQR | “C-Q-R” | Calibrated quantile intervals |
| SHAP | “shap” | Model attribution |
| log1p | “log one plus” | Natural log of one plus price |
| calibration | “calibration” | Hiệu chỉnh khoảng dự đoán |
| leakage | “data leakage” | Rò rỉ thông tin giữa các tập |
| exchangeability | “exchangeability” | Giả định cho độ bao phủ conformal |
