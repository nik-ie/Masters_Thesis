# 07-thesis

The thesis in LaTeX. `./build.sh` → `thesis.pdf` (uses latexmk if MacTeX is installed, else Tectonic).

| Path | What |
|---|---|
| `thesis.tex` | Main file: title page, front matter, chapters, bibliography |
| `chapters/` | One file per chapter. `1-introduction.tex` starts from the CS6513 intro (your prose, verbatim) + RQs/hypotheses table. Since 27/11/2026 every chapter has a bullet-point scaffold (marked SCAFFOLD at the top) showing where each point goes: red `\todo` = decision/text needed, blue `\you` = your prose |
| `frontmatter/` | Abstract (from CS6513), declaration incl. GenAI-use declaration (yours to write), acknowledgements |
| `references.bib` | **The** bibliography (moved here from `02-literature/`). Zotero's Better BibTeX "keep updated" export should point at this file |
| `Latex/` | UL thesis class + macros, from Giuseppe Torre's UL template (CC-BY 4.0, [zenodo 3908239](https://doi.org/10.5281/zenodo.3908239)). Patched (marked `[thesis]`) to build with XeTeX/Tectonic as well as pdfLaTeX |

Citations: natbib + `agsm` (Harvard, as UL's "Cite it Right"). `\citep{key}` → (Henry et al. 2020),
`\citet{key}` → Henry et al. (2020). `\todo{...}` prints red; `build.sh` counts what's left.

## Overleaf

Either upload this folder as a zip (New Project → Upload Project; main document `thesis.tex`), or, with
Overleaf's Git integration, add the Overleaf project as a remote and push this folder with
`git subtree push --prefix 07-thesis overleaf master`. Overleaf compiles with pdfLaTeX by default, which
this class supports.
