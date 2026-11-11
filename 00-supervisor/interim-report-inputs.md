# Interim report (1 Dec 2026) — inputs

*Facts, numbers and file pointers for the interim report, gathered 10/11/2026. This is source material,
not report text: the report is yours to write. Supervisor's outline: what you've done so far, what you're
planning to do, and what you have so far (no conclusions expected).*

## 1. Done so far

### Literature review
- Protocol: pared-down SLR (Kitchenham-style via Xiao & Watson 2017) + snowballing (Wohlin 2014).
  `02-literature/protocol.md`
- 4 "how" review questions (RQ-L1…L4), 6 seed papers, 7 logged search strings.
- 19 logged searches/snowball steps: 5 OpenAlex, 2 arXiv, 12 Semantic Scholar (6 seeds × backward + forward).
  `02-literature/search/search-log.csv`
- Snowball iteration 1 complete for all 6 seeds.
- Flow so far: 2,127 unique records → 129 dropped pre-2020 → 1,518 dropped by keyword filter →
  237 (QK-norm) + 243 (LLM-for-review) for title/abstract screening.
- LLM-assisted screening justified from the literature (Kitchenham et al. 2026 GUEST guidelines,
  Felizardo et al. 2024/2025, Wang et al. 2023, Khraisha et al. 2024, Lieberum et al. 2025). protocol §9
- Bibliography: `07-thesis/references.bib`, 65 entries (CS6513 refs + every extraction-table paper, keyed via the `bibkey` column).
- One-page protocol for supervisors: `02-literature/protocol-one-page.md` / `.pdf`.
- Extraction table template: 58 candidate rows, columns follow the supervisor's list
  (question asked, main claim, close to my RQ `*`, how my study differs). `02-literature/extraction-table.csv`
- `references.bib` + citation check: 9 metadata errors found in the CS6513 paper's references.

### Experimental setup ("tech spike", 28/10)
- nanoGPT vendored unmodified (upstream 3adf61e), then one change: a `qk_norm` on/off flag
  (LayerNorm on each head's q and k). Every change listed in `06-experiments/nanogpt/README-thesis.md`.
- TinyStories V2 (GPT-4) prep with SHA-256 checksums of the raw data.
- Automatic run logging: commit SHA + dirty flag + diff, full config, data checksums, hardware/software,
  outcome, per-step metrics; one row per run in `runs/index.csv`. Divergence stop (NaN/inf or loss threshold).
- 4 smoke-test runs + 1 divergence-stop test on an M4 Pro (MPS), ~0.29 s/step at 4 layers × 256 wide.
  Re-running a config reproduced the same val loss (3.4590).
- Mechanism metrics (10/11): optional per-layer max attention logit, attention entropy and activation kurtosis, logged at each eval without changing training.
- Test suite (10/11): 33 pytest tests incl. snapshot tests. Shows QK-off is bit-identical to upstream
  nanoGPT, and QK-on/off start from identical weights for the same seed. `06-experiments/README.md` → Tests

### Writing framework
- LaTeX thesis skeleton on the UL template class (`07-thesis/`), Harvard references (agsm), builds locally (`./build.sh`) and on Overleaf. Intro chapter starts from the CS6513 introduction + RQ/hypotheses table.

### Process
- Git history from 28/10/2026; GenAI use declared in `AI-USE-LOG.md`, with supervisor approval (10/11/2026).

## 2. Planned
- Finish screening → snowball iteration 2 from the `*` includes → full-text extraction.
- Revisit the research questions after extraction (the "how" rewrite in protocol §1).
- Fix and commit the pre-registration before the main runs (open decisions: divergence definition,
  max-stable-LR, LR grid, depths, seeds, step budget, QK-norm variant, mechanism metrics).
- Pilot: time one full-size run to set the per-run budget.
- Main sweep: QK on/off × LR grid × depth × seeds. Then analysis and write-up.
- Timeline: `00-supervisor/timeline.md`.

## 3. Results so far (preliminary only)
- Spike runs (one seed, 300 steps, 4.9M-token subset) are a pipeline check and **not evidence**. One
  observation worth reporting as a method issue: at LR 0.1, QK-off was worse (val 5.29 vs 3.90) but **did
  not diverge**, because grad clipping kept the loss finite. So "diverged" needs a definition beyond NaN.
- Method issue: with the GPT-2 50k vocab, ~13M of a 16M-param spike model is embedding, which affects how
  model size is reported (non-embedding count, as in Kaplan et al. / Wortsman et al.).

## 4. Open questions to raise
- Which QK-norm variant (LayerNorm vs Henry et al.'s L2 + learnable scale vs RMSNorm)?
- Tokenizer: GPT-2 BPE vs a small TinyStories tokenizer (affects the param count)?
- Does "@ 20%" mean the interim's weight in the grade, or how far along you should be?
