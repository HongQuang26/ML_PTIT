"""Tạo báo cáo từ kết quả đã lưu; không huấn luyện hoặc lựa chọn lại mô hình."""
import json
from pathlib import Path
import pandas as pd

root = Path(__file__).resolve().parent
art = root / 'artifacts'

def money(value):
    return f'{value:,.0f} USD'

def table(frame):
    names = list(frame.columns)
    return '| ' + ' | '.join(names) + ' |\n|' + '|'.join(['---'] * len(names)) + '|\n' + '\n'.join('| ' + ' | '.join(str(v) for v in row) + ' |' for row in frame.itertuples(index=False, name=None))

parts = ['''# Báo cáo thực nghiệm: Residential Property Market Analysis

## Mục tiêu và phương pháp

Dự đoán giá giao dịch của từng căn nhà theo đặc điểm và vị trí, phân tích thị trường, sai số và độ bất định. Ames, Iowa (2006–2010) và King County, Washington (2014–2015) được huấn luyện riêng. Đơn vị là USD lịch sử; không điều chỉnh lạm phát và không sử dụng để định giá nhà hiện tại. Nguồn, điều kiện sử dụng và lệnh chạy có trong [README](README.md).

Phân chia theo nhóm căn nhà (King County dùng ID, Ames không có ID nên dùng mỗi dòng một nhóm). Tập kiểm thử và hiệu chỉnh được giữ ngoài việc chọn mô hình. Bên trong tập huấn luyện, sử dụng GroupKFold 5 fold để so sánh dự đoán trung vị, Ridge, Random Forest và hai cấu hình XGBoost; lựa chọn theo RMSE trung bình. Tiền xử lý được fit trong từng fold. Giá được biến đổi log1p khi fit và trở về USD bằng expm1. Các đặc trưng gồm diện tích sử dụng và đất, phòng ngủ, phòng tắm, năm xây, năm bán, khu vực và tuổi nhà. Số phòng tắm Ames chỉ tính phòng tắm đầy đủ, trong khi King County tính cả phòng tắm một phần.

Sai số và tầm quan trọng dưới đây chỉ dùng để phân tích sau lựa chọn, không dùng để chọn lại mô hình. Thí nghiệm theo năm là thăm dò trên cùng bộ dữ liệu, không phải đánh giá trên bộ dữ liệu ngoài độc lập.
''']
for name,title in [('ames','Ames'),('king_county','King County')]:
    m=json.loads((art / f'{name}_metrics.json').read_text())
    d=json.loads((art / f'{name}_data_profile.json').read_text())
    t=json.loads((art / f'{name}_temporal.json').read_text())
    cv=pd.read_csv(art / f'{name}_cv.csv')
    errors=pd.read_csv(art / f'{name}_test_predictions.csv')
    importance=pd.read_csv(art / f'{name}_importance.csv')
    yearly=pd.read_csv(art / f'{name}_yearly.csv')
    cv_display=cv.copy()
    for col in ['cv_rmse','cv_rmse_std','cv_mae']: cv_display[col]=cv_display[col].map(lambda v:f'{v:,.0f}')
    cv_display['cv_r2']=cv_display.cv_r2.map(lambda v:f'{v:.3f}')
    cv_display.columns=['Mô hình','RMSE CV ($)','Độ lệch RMSE ($)','MAE CV ($)','R² CV']
    errors['segment']=pd.qcut(errors.actual,4,labels=['Thấp','Trung bình thấp','Trung bình cao','Cao'])
    errors['abs_error']=errors.error.abs()
    seg=errors.groupby('segment',observed=True).agg(n=('actual','size'), median=('actual','median'), mae=('abs_error','mean'), bias=('error','mean'), coverage=('covered','mean')).reset_index()
    for col in ['median','mae','bias']: seg[col]=seg[col].map(lambda v:f'{v:,.0f}')
    seg['coverage']=seg.coverage.map(lambda v:f'{v:.1%}')
    high_coverage = float(errors.loc[errors.segment == 'Cao', 'covered'].mean())
    high_bias = float(errors.loc[errors.segment == 'Cao', 'error'].mean())
    baseline_rmse = float(cv.loc[cv.model == 'Median baseline', 'cv_rmse'].iloc[0])
    winner_rmse = float(cv.loc[cv.model == m['model'], 'cv_rmse'].iloc[0])
    seg.columns=['Phân khúc giá thực tế','Số căn','Giá trung vị ($)','MAE ($)','Sai lệch trung bình ($)','Bao phủ thực nghiệm']
    labels={'living_area':'diện tích sử dụng','lot_area':'diện tích đất','bedrooms':'phòng ngủ','bathrooms':'phòng tắm','year_built':'năm xây','sale_year':'năm giao dịch','location':'khu vực'}
    strongest=', '.join(labels[v] for v in importance.feature.head(3))
    yearly_display=yearly.copy()
    yearly_display['median']=yearly_display['median'].map(lambda v:f'{v:,.0f}')
    yearly_display['mean']=yearly_display['mean'].map(lambda v:f'{v:,.0f}')
    yearly_display.columns=['Năm','Số giao dịch','Giá trung vị ($)','Giá trung bình ($)']
    group_note = f"{d['repeated_group_rows']} dòng vượt quá số nhóm ID" if name == 'king_county' else 'không có ID căn nhà để xác định giao dịch lặp'
    parts.append(f'''## {title}: dữ liệu và kết quả

Có {m['rows']:,} dòng; giá trung vị {money(m['median_price'])}; các tập huấn luyện/hiệu chỉnh/kiểm thử có {m['fit_rows']:,}/{m['calibration_rows']:,}/{m['test_rows']:,} dòng. Dữ liệu có {sum(d['missing_features'].values())} giá trị thiếu trong các đặc trưng đầu vào, {d['built_after_sale']} dòng năm xây sau năm bán, {d['zero_bedrooms']} dòng có 0 phòng ngủ và {group_note}. Các bản ghi lạ được giữ nguyên; năm xây sau năm bán cho tuổi nhà bằng 0. Không tự suy diễn các giá trị này là lỗi chắc chắn.

### Thị trường theo năm

{table(yearly_display)}

Giá trung vị theo năm mô tả tập căn được bán trong năm đó; thay đổi có thể do cơ cấu căn nhà, không suy ra chỉ số tăng giá hay quan hệ nhân quả. King County chỉ bao phủ một phần của năm 2014 và 2015, nên số giao dịch từng năm không đại diện tổng giao dịch cả năm.

### Cross-validation và kiểm thử

{table(cv_display)}

Chọn **{m['model']}** theo RMSE CV; RMSE CV thấp hơn đối chứng trung vị {(1-winner_rmse/baseline_rmse):.1%}. Trên tập kiểm thử: RMSE **{money(m['rmse'])}**, MAE **{money(m['mae'])}**, R² **{m['r2']:.3f}**. Khoảng dự đoán hiệu chỉnh có bán kính {money(m['interval_radius'])}, độ bao phủ thực nghiệm {m['coverage']:.1%}, so với mức mục tiêu 90%.

### Sai số và độ bao phủ theo giá

{table(seg)}

Ở nhóm giá cao, độ bao phủ thực nghiệm là **{high_coverage:.1%}** và sai lệch trung bình là **{money(high_bias)}**. Kết quả này cho thấy độ bao phủ chung không phản ánh đồng đều mọi phân khúc. Sai lệch = dự đoán trừ giá thực. Phân khúc được xác định theo giá thực tế sau kiểm thử để chẩn đoán, không thể xác định từ giá thực chưa biết khi dự đoán. Bao phủ trong từng nhóm chỉ là thống kê quan sát; phương pháp không bảo đảm 90% cho từng nhóm. Theo permutation importance (tối đa 500 căn kiểm thử), ba đặc trưng đứng đầu là {strongest}. Các biến tương quan có thể chia sẻ tầm quan trọng; đây không phải kết luận nhân quả.

### Kiểm tra theo thời gian

Huấn luyện cấu hình XGBoost cố định trên các năm trước {t['test_year']} ({t['train_rows']:,} dòng), kiểm tra trên năm {t['test_year']} ({t['test_rows']:,} dòng): RMSE **{money(t['rmse'])}**, MAE **{money(t['mae'])}**, R² **{t['r2']:.3f}**. Đã bỏ {t['excluded_repeat_rows']:,} dòng trước đó có cùng nhóm với tập kiểm tra theo thời gian. Đây là phép thử bổ sung với cấu hình cố định đã từng được xét trên bộ dữ liệu này; kết quả mang tính thăm dò, không phải kiểm thử ngoài hay so sánh nhân quả với kết quả chia ngẫu nhiên vì tập và kích thước khác nhau.
''')
parts.append('''## Độ bất định, giới hạn và hướng mở rộng

Split conformal tính phân vị của sai số tuyệt đối trên tập hiệu chỉnh tách biệt; khoảng cố định theo USD có thể rộng với căn giá thấp và hẹp với căn giá cao. Bảo đảm độ bao phủ biên cần giả định tính trao đổi của điểm hiệu chỉnh và điểm mới; các căn cùng nhóm và thay đổi thời gian/không gian có thể vi phạm điều kiện này. Phân chia theo ID không tự nó bảo đảm giả định conformal cho các giao dịch phụ thuộc. Tham khảo [JMLR 2024](https://jmlr.org/papers/v25/23-1553.html) và [Conformal Prediction: A Data Perspective](https://doi.org/10.1145/3736575).

Rủi ro còn lại: dữ liệu cũ; Ames thiếu ID trong bản hiện dùng (có các dòng trùng tọa độ); chưa đánh giá trên thị trường ngoài mẫu hoặc theo vùng địa lý giữ riêng; chỉ dùng một số đặc trưng để hỗ trợ biểu mẫu. Dữ liệu ngoại lệ được giữ lại, vì vậy có thể ảnh hưởng RMSE. Không nên xem R² là tỷ lệ thay đổi giá do mô hình gây ra. Các kết quả kiểm thử đã được dùng để phân tích; muốn tiếp tục điều chỉnh mô hình cần một bộ kiểm thử mới hoặc đánh giá lồng nhau.

Hướng nghiên cứu thêm: [Skew-adaptive conformal prediction, bản thảo 2026](https://arxiv.org/abs/2605.16145) điều chỉnh khoảng theo độ lệch và thang sai số cục bộ; dự án này chưa triển khai hay đánh giá phương pháp đó. Có thể nghiên cứu thêm đánh giá theo không gian, dữ liệu mới và đặc trưng chất lượng nhà, với quy trình lựa chọn mô hình trên tập huấn luyện riêng.
''')
(root / 'BAO_CAO_KET_QUA.md').write_text('\n'.join(parts), encoding='utf-8')
