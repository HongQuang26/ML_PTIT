"""Summarize saved held-out predictions; this script never fits or selects a model."""
import bisect
import csv
import math
from pathlib import Path
from statistics import mean, median

ROOT = Path(__file__).resolve().parent


def quantile(values, q):
    ordered = sorted(values)
    position = (len(ordered) - 1) * q
    low = math.floor(position)
    high = math.ceil(position)
    return ordered[low] + (ordered[high] - ordered[low]) * (position - low)


def summarize(rows, field):
    cuts = [quantile([r[field] for r in rows], q) for q in (.25, .5, .75)]
    groups = [[] for _ in range(4)]
    for row in rows:
        groups[bisect.bisect_left(cuts, row[field])].append(row)
    result = []
    for group in groups:
        if not group:
            result.append(None)
            continue
        errors = [r['predicted'] - r['actual'] for r in group]
        coverage = sum(r['covered'] for r in group) / len(group)
        # Wilson interval describes uncertainty in a proportion under independent sampling.
        z, n = 1.96, len(group)
        denominator = 1 + z*z/n
        center = (coverage + z*z/(2*n)) / denominator
        margin = z * math.sqrt(coverage*(1-coverage)/n + z*z/(4*n*n)) / denominator
        result.append({'n': n, 'median': median(r['actual'] for r in group),
                       'mae': mean(abs(e) for e in errors), 'bias': mean(errors),
                       'under': sum(e < 0 for e in errors)/n, 'coverage': coverage,
                       'ci_low': max(0, center-margin), 'ci_high': min(1, center+margin)})
    return cuts, result


def load(name):
    with (ROOT / 'artifacts' / f'{name}_test_predictions.csv').open(newline='', encoding='utf-8') as file:
        rows = []
        for row in csv.DictReader(file):
            covered = row['covered'].strip().lower()
            if covered not in ('true', 'false'):
                raise ValueError('Invalid coverage value')
            rows.append({'actual': float(row['actual']), 'predicted': float(row['predicted']),
                         'covered': covered == 'true'})
    if not rows or any(not math.isfinite(r[k]) for r in rows for k in ('actual', 'predicted')):
        raise ValueError('Empty or non-finite predictions')
    return rows


def table(rows, field):
    cuts, groups = summarize(rows, field)
    lines = [f"Ngưỡng tứ phân vị (USD): {', '.join(f'{v:,.0f}' for v in cuts)}.", '',
             '| Nhóm | Số căn | Giá thực trung vị ($) | MAE ($) | Sai lệch ($) | Dự đoán thấp | Bao phủ | KTC Wilson 95% |',
             '|---|---:|---:|---:|---:|---:|---:|---:|']
    for i, group in enumerate(groups, 1):
        if group is None:
            lines.append(f'| Q{i} | 0 | — | — | — | — | — | — |')
            continue
        lines.append(f"| Q{i} | {group['n']:,} | {group['median']:,.0f} | {group['mae']:,.0f} | {group['bias']:,.0f} | {group['under']:.1%} | {group['coverage']:.1%} | {group['ci_low']:.1%}–{group['ci_high']:.1%} |")
    return '\n'.join(lines)


def main():
    report = ['# Phân tích sai số dự đoán theo phân khúc', '',
              'Phân tích mô tả từ các dự đoán kiểm thử đã lưu của mô hình hiện tại, không huấn luyện hay chọn lại mô hình. Sai lệch = dự đoán − giá thực; âm nghĩa là trung bình dự đoán thấp. Bao phủ là tỉ lệ giá thực nằm trong khoảng split conformal hiện tại.', '',
              'Các nhóm dùng ngưỡng tứ phân vị nội bộ của chính tập kiểm thử; giá trị bằng ngưỡng được xếp vào nhóm thấp hơn nên số căn có thể không bằng nhau. Nhóm theo giá thực chỉ biết sau giao dịch. Nhóm theo giá dự đoán có thể nhận biết khi dự đoán, nhưng ngưỡng dưới đây chỉ mang tính mô tả tập kiểm thử và không phải ngưỡng triển khai.', '',
              'Khoảng Wilson cho độ bao phủ là phép xấp xỉ mô tả, giả định các quan sát độc lập; giao dịch liên quan hoặc thay đổi theo thời gian có thể vi phạm giả định. Đây không phải bảo đảm độ bao phủ cho từng phân khúc. Không dùng kết quả này vừa để điều chỉnh mô hình vừa báo cáo là kiểm thử độc lập.', '']
    for name, label in [('ames', 'Ames'), ('king_county', 'King County')]:
        rows = load(name)
        report += [f'## {label}', '', '### Phân nhóm theo giá thực', '', table(rows, 'actual'), '',
                   '### Phân nhóm theo giá dự đoán', '', table(rows, 'predicted'), '']
    report += ['## Hướng kiểm chứng tiếp theo', '',
               '- Thử khoảng dự đoán thích ứng và so sánh độ bao phủ, độ rộng và sai lệch theo nhóm trên bộ kiểm thử mới.',
               '- Đánh giá đặc trưng chất lượng, vị trí và các mô hình khác bằng dữ liệu huấn luyện; chỉ chọn đặc trưng có thể thu thập khi dự đoán.',
               '- Dữ liệu giao dịch là lịch sử; không suy diễn kết quả thành định giá hiện tại hay quan hệ nhân quả.', '']
    output = ROOT / 'artifacts' / 'high_price_analysis.md'
    output.write_text('\n'.join(report), encoding='utf-8')
    print(output)


if __name__ == '__main__':
    main()
