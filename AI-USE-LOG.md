# GenAI use log

Record of significant AI-assisted sessions on the thesis, as with the CS6513 notebook's
transparency log. Permission and UL policy are below the table.

| Date | Tool | What it did | What I (Cormac) decided / checked |
|---|---|---|---|
| 28/10/2026 | Claude Code (Opus 5.5) | Organised files into `thesis/` + git. Generated `references.bib` from arXiv metadata and found reference errors in the CS6513 paper (`citation-check.md`). Wrote literature-search scripts; ran logged searches (OpenAlex, arXiv) and one snowball round (Semantic Scholar); drafted `protocol.md`; made a first-pass title/abstract screening suggestion (`ai_proposal` column). Set up nanoGPT + TinyStories + run logging (`06-experiments/`); added the `qk_norm` flag; ran 4 smoke-test runs. Drafted `preregistration.md` and `timeline.md` skeletons | `[Your note]` |
| 10/11/2026 | Claude Code (Opus 5.5) | Reviewed progress against the supervisor checklist. Added a pytest suite with snapshot tests (`06-experiments/tests/`); fixed a resume bug in `train.py` and the dataset path in `run.py`'s log. Checked the Wortsman et al. LR-sensitivity formula against the paper. Looked up UL's GenAI principles (below). Updated `timeline.md` with the 1 Dec interim; wrote `00-supervisor/interim-report-inputs.md` (a list of facts and numbers, not prose). For Eoin's list: LaTeX thesis skeleton from the UL template (`07-thesis/`, with my CS6513 intro and abstract copied in verbatim); BibTeX for all extraction-table papers (`tools/candidates2bib.py`); a one-page condensation of `protocol.md` (no new decisions); attention-metric logging (`attn_metrics.py`) with tests | `[Your note]` |
| 12/11/2026 | Claude Code (Opus 5.5) | Acted on meeting 3 notes. Wrote and ran an exploratory probe of the large attention logit (`06-experiments/analysis/logit_probe.py`; two new logged 40-step runs). Fetched Semantic Scholar reference lists for the search corpus and built a per-paper attribute table and an interactive citation map (`02-literature/tools/citation_graph.py`, `citation_map.py`). Added a `\todo` marker (not prose) for the missing Rybakov et al. citation in the intro, and an empty "Predictions" section plus a "conditions compared" row in the pre-registration. Reorganised `meeting-notes-todo.md` (notes kept verbatim) | `[Your note]` |
| 25/11/2026 | Claude Code (Opus 5.5) | Wrote a meeting 4 prep sheet (`00-supervisor/meeting-4-prep.md`): progress since meeting 3 and open items counted from the repo, a suggested agenda and suggested questions (no decisions or prose) | `[Your note]` |
| 27/11/2026 | Claude Code (Opus 5.5) | Acted on meeting 4 notes. Wrote a static citation-graph figure script (`02-literature/tools/citation_figure.py`) and an exploratory attention-logit / weight plot (`06-experiments/analysis/weight_plot.py`) with a results table (observations only). Filed the meeting notes and the interim brief verbatim. Reorganised `00-supervisor/interim-report-inputs.md` into facts, numbers and file pointers under the brief's headings, incl. licences and UL ethics guidance to check (no report prose; decisions marked `[Your call]`). Transcribed Cormac's dictated notes per report section with corrections (`00-supervisor/interim-author-notes.md`). Wrote Mermaid diagram sources (`07-thesis/figures/diagrams/`), a screening-order ranking script with documentation (`02-literature/tools/rank.py`, `ranking.md`; orders screening, makes no decisions), added 6 references to `references.bib`, and, at Cormac's request, a bullet-point scaffold of the interim report (`08-interim-report/interim.tex`) showing where each point goes, for Cormac to rewrite. Then, at Cormac's request, the same kind of bullet-point scaffold in the thesis chapters 2–6, Appendix A and new intro sections (aim/objectives, contributions, structure), with existing numbers and citations placed and `\todo`/`\you` markers; the CS6513 intro prose was left untouched. Reviewed the rendered Mermaid diagrams (Cormac rendered them) and fixed layout and notation issues in the sources. At Cormac's suggestion, moved the Python environment to `06-experiments/pyproject.toml` + `uv.lock` (same pinned versions; tests pass) and added a repo-root `package.json` pinning Mermaid CLI with a `pnpm diagrams` script. Reviewed the thesis draft and, at Cormac's request: checked the cited papers' claims and metadata against arXiv/Crossref/publisher pages and corrected the bibliography (arXiv IDs, group authors, venues); restructured the introduction (Cormac's CS6513 prose kept, typos and British spelling fixed, factual errors corrected and marked, literature/method paragraphs moved to Ch2/Ch3; no new arguments); moved ethics into the method chapter from Cormac's notes; added generated tables, the QK-norm equation and code listing, test coverage, an abbreviations list and the search-cache archive; set out open decisions with options in `00-supervisor/decisions.md` (no choices made) | `[Your note]` |

## Permission

- **10/11/2026, Chris Exton (supervisor), by email:** "Am ok with it just declare and be upfront",
  in reply to a request to use AI agents to write code, with design decisions, review and the
  written thesis done by Cormac. `[Forward or cc Eoin O'Brien (co-supervisor) so both have it on record.]`

## UL policy (checked 10/11/2026)

[UL GenAI principles](https://www.ul.ie/provost/functions-processes/academic-integrity-unit/generative-artificial-intelligence-principles):
students may use GenAI "as permitted within their teaching, learning and assessment context", and
must follow the assessment regulations for it. Using AI in an unauthorised way is a breach of the
Academic Integrity Policy ([assessment and GenAI](https://www.ul.ie/provost/functions-processes/academic-integrity-unit/assessment-and-gen-ai)).
Researchers must "clearly acknowledge the use of Generative AI" and follow the UL Research
Integrity Policy. **No thesis-specific rule was found.** `[Check the MSc programme/thesis handbook
for a declaration form or template; if unclear, ask academicintegrity@ul.ie.]`

## Scope (what AI is and isn't used for)

- **Used for:** writing and testing code; search/merge scripts; a first-pass screening suggestion
  (kept in a separate column); checking reference metadata; drafting templates and checklists.
- **Not used for:** screening decisions, extraction of claims, research design decisions,
  pre-registration decisions, interpreting results, or writing thesis/report prose.
