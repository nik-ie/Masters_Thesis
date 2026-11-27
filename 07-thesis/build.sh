#!/usr/bin/env bash
# Build thesis.pdf. Uses latexmk (MacTeX/TeX Live) if installed, else Tectonic (brew install tectonic).
set -euo pipefail
cd "$(dirname "$0")"
python3 tools/gen_tables.py >/dev/null   # tables generated from the repo logs
for d in /Library/TeX/texbin /usr/local/texlive/*/bin/*; do [ -d "$d" ] && PATH="$d:$PATH"; done
if command -v latexmk >/dev/null; then
  latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir=build thesis.tex && cp build/thesis.pdf .
elif command -v tectonic >/dev/null; then
  mkdir -p build && tectonic -X compile thesis.tex --outdir build --keep-logs && cp build/thesis.pdf .
else
  echo "No LaTeX found: brew install tectonic (small) or install MacTeX" >&2; exit 1
fi
n() { cat thesis.tex chapters/*.tex frontmatter/*.tex | grep -oF "\\$1{" | wc -l | tr -d ' '; }
echo "$(n todo) \\todo and $(n you) \\you markers left"
