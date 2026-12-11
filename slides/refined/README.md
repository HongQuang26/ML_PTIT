# Residential Property Market Analysis — presentation

The English presentation contains 21 main slides and 13 appendix slides, including detailed theory, code, references and defense questions. The deployed application screenshot is in Vietnamese.

## Files

- `main.tex`: editable LaTeX Beamer source for the complete presentation.
- `figures/`: the images and vector diagrams required to compile the source.
- `Presentation.pdf`: the 21-slide main presentation.
- `Presentation_With_Appendix.pdf`: the complete 34-slide presentation.

## Add team details

At the top of `main.tex`, replace the values of `\teamname`, `\supervisor`, `\memberone`, `\membertwo` and `\memberthree` with the real details. Add or remove member lines in the `Meet the team` frame if necessary. No student names or IDs have been invented.

## Compile

From this folder, run `tectonic main.tex` or run XeLaTeX twice with Beamer, PGF/TikZ, listings and hyperref installed. This creates the complete `main.pdf`. Export its first 21 pages if a separate presentation-only PDF is required. Initial Tectonic compilation may require Internet access for LaTeX packages.

The figures are already supplied. The optional regeneration scripts require Python and ReportLab; chart regeneration also needs the project data and experiment artifacts. Do not interpret CQR's previously examined test set as an independent evaluation. The pipeline operates on historical local snapshots and does not automatically scrape or deploy models.
