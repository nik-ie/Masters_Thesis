# Diagrams (Mermaid source)

| File | Type | Shows |
|---|---|---|
| `1-project-overview.mmd` | flowchart | the three strands (literature, experiments, writing), the pre-registration, supervisor meetings, where Claude Code is used, human decision points |
| `2-literature-pipeline.mmd` | flowchart / data flow | searches + snowballing → de-duplicate → filters → screening → extraction → bib, with counts |
| `3-experiment-pipeline.mmd` | flowchart / data flow | data prep → run.py → nanoGPT → logs → analysis, with tests |
| `4-run-sequence.mmd` | UML sequence | one logged run, step by step |
| `5-model-class.mmd` | UML class | nanoGPT model classes, `‹thesis›` marks the QK-norm changes |
| `6-data-model.mmd` | ER | the files the project produces and how they link (keys) |

## Rendering to PDF for LaTeX

Mermaid CLI 11.4.2, pinned in the repo-root `package.json` (+ `pnpm-lock.yaml`):

```sh
pnpm install --allow-build=puppeteer   # once, at the repo root; puppeteer's build step fetches headless Chrome
pnpm diagrams                          # renders every *.mmd here to PDF (render.sh)
pnpm diagrams 4-run-sequence.mmd       # or just one
```

Or paste a file into https://mermaid.live and export SVG/PNG. Overleaf doesn't render Mermaid,
so include the exported PDFs with `\includegraphics`.
