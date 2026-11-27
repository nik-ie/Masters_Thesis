#!/usr/bin/env bash
# Render Mermaid sources to PDF with the pinned Mermaid CLI from the repo's package.json.
# Usage (from the repo root): pnpm diagrams            # all *.mmd
#                             pnpm diagrams 4-run-sequence.mmd
# Needs `pnpm install` once at the repo root.
set -euo pipefail
cd "$(dirname "$0")"
files=("$@"); [ ${#files[@]} -eq 0 ] && files=(*.mmd)
for f in "${files[@]}"; do
  pnpm exec mmdc -i "$f" -o "${f%.mmd}.pdf" -c config.json --pdfFit --quiet
  echo "rendered ${f%.mmd}.pdf"
done
