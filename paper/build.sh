#!/usr/bin/env bash
# Build the manuscript: Markdown sections -> HTML (MathML, citeproc) -> PDF (Chromium); also LaTeX source.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p build
SECTIONS=(front.md sections/*.md)
pandoc "${SECTIONS[@]}" --from markdown+tex_math_dollars+pipe_tables+implicit_figures \
  --citeproc --bibliography references.bib --mathml --standalone --number-sections --css ../style.css \
  --resource-path=. --metadata link-citations=true -o build/manuscript.html
sed -i 's#src="figures/#src="../figures/#g' build/manuscript.html
node render_pdf.js
pandoc "${SECTIONS[@]}" --from markdown+tex_math_dollars+pipe_tables+implicit_figures \
  --citeproc --bibliography references.bib --standalone -o manuscript.tex
echo "built paper/manuscript.pdf and paper/manuscript.tex"
