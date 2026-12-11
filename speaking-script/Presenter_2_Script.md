# Rehearsal copy — slides 13–24

Read only the **Say** sections; **Cue** notes are instructions. Target about 10 minutes; practice with a timer. Full defense answers are in Presentation_Script_Two_Speakers.md.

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

