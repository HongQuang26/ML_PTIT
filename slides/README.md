# Residential Property Market Analysis — Beamer slides

**Current presentation:** use [`ml-focused/Machine_Learning_Presentation.tex`](ml-focused/Machine_Learning_Presentation.tex) and its [PDF](ml-focused/Machine_Learning_Presentation.pdf). It has 24 main slides plus 4 appendix slides and matches the [two-presenter script](../speaking-script/Presentation_Script_Two_Speakers.md).

The instructions below describe the older `main.tex` presentation, retained as a historical version.

English academic presentation. `main.tex` is the editable LaTeX Beamer source; `figures/` contains the figures needed to compile it. The screenshots depict the existing Vietnamese-language application. On the title slide, fill in the student and instructor fields before presenting.

## Build

Run from this folder with Tectonic:

```sh
tectonic main.tex
```

Alternatively, compile `main.tex` twice with an up-to-date XeLaTeX distribution including Beamer, PGF/TikZ, listings and hyperref. The first Tectonic build may need network access to download TeX packages.

The figures are based on the local project at `../residential-property-market-analysis`. Vector chart generators are `figures/generate_figures.py` and `figures/make_architecture_diagrams.py`; the figures are already included so regeneration is unnecessary for compilation. Python figure generation requires ReportLab and access to the project data and artifacts. The web screenshot was captured 2 December 2026.

CQR comparisons are exploratory on a previously examined test set; empirical subgroup coverage is not a guarantee. Prices are historical USD, and the local Airflow pipeline does not automatically scrape or publish models.
