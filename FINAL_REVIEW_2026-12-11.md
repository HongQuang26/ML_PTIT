# Final review — 11 December 2026

Scope: project source, trained-artifact consistency, current ML slides, two-presenter script and submission documents.

## Corrections

- Made slide chart regeneration repeatable using named generated blocks; two consecutive runs produce identical TeX from unchanged inputs.
- Added relative-frequency y-axis labels to the price histograms and numerical scales to the error panels. Explicitly state that error panels have independent scales.
- Fixed the conformal appendix example to handle the rank exceeding calibration size, consistent with the actual implementation.
- Clarified that grouping by ID does not establish exchangeability or subgroup conformal coverage.
- Extended release validation to check partition counts and every CQR price group's count, coverage and average width. Corrupt subgroup metadata is rejected before packaging.
- Recheck the silver checksum immediately before pipeline training; reject nonfinite targets and infinite numeric inputs during quality checks.
- Updated the main report's outdated CQR claim, refreshed the source appendix/ZIP, and identified current versus historical slide versions in PROJECT_GUIDE.md.

## Verification

29 tests passed: 11 ML/analysis/release tests, 5 per API package, 3 pipeline tests and 5 frontend tests. Frontend production build passed. Point-model artifacts and test scores remain consistent; no new predictive-accuracy improvement is claimed.

The current slide source compiles to 28 pages with no overflow or missing-glyph diagnostics. Graph labels and formula/code slides were rendered for visual review. The two-presenter script covers main slides 1–24 in order, with one handover after slide 12; the per-slide target timings sum to 20 minutes. Names and IDs remain editable placeholders.

## Limits

This is not a new independent evaluation, a full Airflow run, a load test or a CVE database audit. Historical data and subgroup errors remain substantive ML limitations. No production runtime change was required in this review; the new code changes affect packaging checks and local pipeline validation.
