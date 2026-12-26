# Manuscript

`manuscript.pdf` is built from `front.md` and `sections/*.md` (pandoc 3.1 with MathML and citeproc, printed by the pre-installed Chromium) by `build.sh`; `manuscript.tex` is the same source exported to LaTeX for submission. Figures: `figures/make_figures.py` (theory) and `experiments/confirmatory/report.py` (confirmatory). Bibliography: `references.bib`, every entry verified (`docs/bibliography.md`).
