# Current ML presentation

Use `Machine_Learning_Presentation.tex` as the single editable source. Its graphs are inline TikZ, so compiling requires no images or data files. The PDF is compiled from this source; there are 24 main slides and 4 appendix slides.

Compile with XeLaTeX twice or Tectonic. Replace the member-name, student-ID and group/class commands near the top of the file. The instructor is already set to Thầy N.X Đức.

For an artifact update, regenerate `assets/plotting_data.json` with `assets/make_ml_figures.py`, run `insert_inline_charts.py` and compile. The code replaces marked generated blocks; it leaves the manually edited slide content intact. Labels and source notes identify independent error scales, historical USD and exploratory CQR results.

The matching script is `../../speaking-script/Presentation_Script_Two_Speakers.md`. Presenter 1 handles slides 1–12; presenter 2 handles slides 13–24. Appendix footer numbers restart at 1, while PDF pages continue 25–28.
