#!/usr/bin/env bash
# Build interim.pdf (scaffold). Same toolchain as ../07-thesis/build.sh.
set -euo pipefail
cd "$(dirname "$0")"
for d in /Library/TeX/texbin /usr/local/texlive/*/bin/*; do [ -d "$d" ] && PATH="$d:$PATH"; done
if command -v latexmk >/dev/null; then
  latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir=build interim.tex && cp build/interim.pdf .
elif command -v tectonic >/dev/null; then
  mkdir -p build && tectonic -X compile interim.tex --outdir build --keep-logs && cp build/interim.pdf .
else
  echo "No LaTeX found: brew install tectonic (small) or install MacTeX" >&2; exit 1
fi
echo "$(grep -o '\\todo{' interim.tex | wc -l | tr -d ' ') \\todo and $(grep -o '\\you{' interim.tex | wc -l | tr -d ' ') \\you markers left"
