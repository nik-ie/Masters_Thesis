# Interim report (1 Dec 2026): notes per section

*Facts, numbers, figures and file pointers for the interim report, laid out under the brief's
headings (`interim-brief.md`). Gathered 10/11/2026, reorganised 27/11/2026. This is source material,
not report text: the report, its arguments and its wording are yours (AI-use limits in
`AI-USE-LOG.md`). `[Your call]` marks decisions; `[Check]` marks something to confirm.*

**The brief in one look:** 3,000–4,500 words excluding references and appendices; numbered sections;
Harvard is allowed (the thesis template already uses Harvard/agsm); PDF; diagrams don't count towards
the word limit. Worth 20% of the block grade. This is a **research-led** project, so the brief puts
the weight on the literature review, RQs, methodology, data and experiments, and preliminary results.

**Sources since the last version of this file:** the repo has no commits after 14/11/2026. If you
did work outside the repo since then (reading, screening on paper, notes), add it here before writing.

---

## 1. Title page and administrative details

| Field | Value |
|---|---|
| Working title | *When Does a Small Language Model Need QK-Norm?* (`07-thesis/thesis.tex`) |
| Proposal title (CS6513 pitch) | *When Does a Small Model Need QK-Norm? A reproducible, isolated learning-rate characterization of Query–Key Normalization at <100M parameters* (`01-proposal/pitch-slides.md`) |
| Change from proposal | "Small Model" → "Small Language Model"; subtitle dropped. `[Your call: keep the subtitle, and say so]` |
| Student | Cormac Shannon, 23366303 |
| Programme | MSc Immersive Software Engineering |
| Supervisors | Chris Exton, Eoin O'Brien |
| Repository | https://github.com/nik-ie/Masters_Thesis (public mirror of git.nik.ie) |
| Word count | `[fill at the end]` |

## 2. Abstract (150–250 words)

Items it needs to cover (brief): problem, proposed investigation, approach so far, progress/preliminary
results. Numbers you might use:
- 2,127 unique records from 7 logged searches + snowballing from 6 seeds; 480 to title/abstract screening.
- nanoGPT + TinyStories pipeline with QK-norm as one on/off flag, every run logged with commit SHA; 33 tests.
- 7 logged runs so far, all pipeline checks / exploratory, none pre-registered evidence.
- Exploratory: without QK-norm at LR 0.1, attention logits reach ~97,000 vs ≤ 20 with it.

## 3. Introduction and problem statement

Brief: domain, who is affected, why it matters, gap. "Much shorter than the final introduction."
- Starting material: your CS6513 intro, now in `07-thesis/chapters/1-introduction.tex` (copied verbatim 10/11).
- Pitch slides 1–2 (`01-proposal/pitch-slides.md`) have the problem / significance / gap in short form:
  small models (on-device, cost, energy, reproducibility); QK-norm validated mostly at large scale or
  bundled with other fixes (Wortsman et al. 2023; IMU-1 2026); no dense LR sweep for isolated QK-norm
  at 10–100M; how the "becomes necessary" LR moves with depth is uncharted.
- Open `\todo`: Rybakov et al. (2024) is not cited in the intro yet; say which variant this study
  tests (QK-norm alone vs + softmax capping) (meeting 3).

## 4. Aims, objectives and research questions

Current RQs (thesis intro, from the notebook 21/08/2026):
- RQ1: At <100M parameters, does isolated QK-norm improve training convergence and raise the maximum stable learning rate?
- RQ2: At what learning rate does it become necessary?
- RQ3: How does that threshold shift with model depth?

Hypotheses H1–H3: `06-experiments/preregistration.md` (H1 LR-conditional effect; H2 higher max stable
LR, lower LR-sensitivity; H3 threshold LR falls with depth). The H → RQ mapping is a `\todo` in the intro.

Things the brief asks for that are still open:
- **Measurable objectives.** The brief wants "specific, measurable". Candidate objectives drawn from the
  repo (`[Your call]` which and how to word them): (O1) complete the SLR to extraction; (O2) fix and commit
  the pre-registration before the main sweep; (O3) run the QK on/off × LR grid × depth × seeds sweep;
  (O4) report max stable LR and LR-sensitivity per depth; (O5) release the code, configs and run logs so
  every number can be re-run.
- **Change in scope since the proposal.** Supervisor (meeting 1): ask "how", not "if". A possible "how"
  rewrite is in `02-literature/protocol.md` §1. Meeting 3 raised a possible softmax-capping arm.
  `[Your call: is the RQ wording changing, and is capping in or out?]`

## 5. Literature and technology review (progress to date)

**Method (all scripted and logged; meeting 4: mention the scripts, it helps in defence and review):**

| Step | Script (`02-literature/tools/`) | Output |
|---|---|---|
| Keyword search, OpenAlex + arXiv APIs | `search.py` | `search/results/*.csv`, row in `search/search-log.csv` |
| Backward + forward snowballing, Semantic Scholar API | `s2.py refs` / `s2.py cites` | `snowball-back-*` / `snowball-fwd-*` |
| De-duplicate (arXiv ID / DOI / title), date + keyword filters | `merge.py` | `search/screening.csv` (keeps human decisions on re-run) |
| AI first-pass screening suggestion (separate column) | `ai_first_pass.py` | `ai_proposal` column |
| BibTeX from arXiv / extraction table | `arxiv2bib.py`, `candidates2bib.py` | `07-thesis/references.bib` (65 entries) |
| Citation graph + paper attributes | `citation_graph.py` | `search/paper-attributes.csv`, `search/citation-edges.csv` |
| Citation map (interactive) / figure | `citation_map.py` / `citation_figure.py` | `citation-map.html` / `07-thesis/figures/citation-graph.pdf` |

1,124 lines of Python, stdlib only (numpy/matplotlib for the map/figure). API responses cached so
every search re-runs to the same result. Re-run commands: `02-literature/README.md`.

**Protocol:** pared-down SLR (Kitchenham-style, via Xiao & Watson 2017) + snowballing (Wohlin 2014).
`protocol.md` (+ one-page version). 4 "how" review questions (RQ-L1…L4); 6 seeds (Henry 2020,
Dehghani 2023, Zhai 2023, Wortsman 2023, IMU-1 2026, Rybakov 2024); 7 search strings; inclusion
criteria I1–I3, exclusion codes E1–E6, include codes SEED/IC/IA/IM/IS/BG/LLM and `*` for close to the RQ.

**Flow so far (protocol §7):**

| Stage | Count |
|---|---|
| Logged searches / snowball steps | 19 (5 OpenAlex, 2 arXiv, 12 Semantic Scholar = 6 seeds × back + forward) |
| Unique records after de-duplication | 2,127 |
| Dropped pre-2020 | 129 |
| Dropped by keyword filter | 1,518 |
| To title/abstract screening | 237 (QK-norm) + 243 (LLM-for-review) |
| AI first pass (suggestion only), QK-norm set | include 33 / maybe 25 / exclude 179 |
| Human screening decisions | **0** |
| Extraction table rows (candidates) / annotated | 58 / **0** |
| Snowball iterations | 1 done, 2 waits on screening |

**Figure (meeting 4):** `07-thesis/figures/citation-graph.pdf`. 1,968 of 2,127 papers linked by 14,392
in-corpus citations, seeds labelled. Interactive version: `02-literature/citation-map.html`.

**Themes available for organising the review** (from the include codes and RQ-L1…L4; `[Your call]`):
QK-norm and its variants (LayerNorm / L2 + learnable scale / RMSNorm); alternatives (softmax capping,
z-loss, μP); mechanism (logit growth, attention entropy collapse, sinks, massive activations);
small-scale proxy studies; using LLMs in literature reviews.

**Using an LLM in the review (protocol §9), with the papers that back it:** Kitchenham et al. 2026
(GUEST guidelines: human oversight, AI for repetitive tasks); Felizardo et al. 2024, 2025; Wang et al.
2023; Khraisha et al. 2024 (caution); Lieberum et al. 2025. `[Your note: why this level of use is defensible]`

**Technology choices and alternatives considered** (brief: "critical comparison… justify"):

| Choice | Alternatives | Facts that bear on it |
|---|---|---|
| nanoGPT (vendored at upstream `3adf61e`) | HF Transformers, litGPT, OLMo code | ~300-line model file; QK-off proven bit-identical to upstream by tests; change is 32 lines in model/train |
| TinyStories V2 (GPT-4 subset) | OpenWebText, FineWeb, Shakespeare | small models learn fluent text on it (Eldan & Li 2023); fits a laptop budget |
| GPT-2 BPE tokenizer | small TinyStories tokenizer | GPT-2 vocab puts ~13M of 16M spike params in embeddings (open decision) |
| LayerNorm QK-norm | Henry et al. L2 + learnable scale; RMSNorm (OLMo 2) | Dehghani 2023 and Wortsman 2023 use LayerNorm (open decision) |
| M4 Pro, PyTorch MPS, fp32 | cloud GPU | ~0.29 s/step at 4×256; free; nanoGPT autocasts only on CUDA, so fp32 |
| OpenAlex + arXiv + Semantic Scholar | Google Scholar, Scopus | Scholar has no API and scraping breaks its terms; S2 search rate-limited (deviation log, protocol §10) |
| Harvard (agsm) in LaTeX on the UL template | IEEE, UL Cite it Right | brief allows Harvard |

**What remains to review:** screening (480), snowball iteration 2, full-text extraction of includes,
"how my study differs" for each `*` paper, Google Scholar spot-check (protocol §2), RQ revisit.

## 6. Requirements and scope

The brief's FR/NFR framing fits a build project; for research-led, the closest equivalents in the repo:
- **What the experiment apparatus must do (FR-like):** toggle QK-norm with nothing else changing; vary
  LR, depth, seed by config; log every run (config, commit SHA + diff, data checksums, hardware,
  per-step metrics, outcome); stop and record divergence; log mechanism metrics without changing
  training.
- **Constraints (NFR-like):** reproducible (same seed → same loss; checked: 3.4590 twice); runs on one
  laptop (M4 Pro); per-run budget ~1–1.5 h (pre-reg); every result traceable to tested code.
- **In scope:** decoder-only LMs <100M params; isolated QK-norm on/off; dense LR grid; depth; seeds;
  TinyStories.
- **Out of scope (candidates, `[Your call]`):** >100M params; other datasets; μP; optimiser changes;
  mixed precision; QK-norm variant comparison; softmax capping (open, meeting 3).
- **How requirements were gathered:** RQs → protocol → supervisor meetings (meeting logs, appendix) →
  method templates from Wortsman et al. (LR-sensitivity definition checked against arXiv:2309.14322v2).

## 7. Methodology and development approach

**Research design:** controlled experiment, one independent variable (QK-norm on/off), crossed with
LR grid × depth × seeds, everything else fixed. Pre-registered hypotheses and analysis plan
(`06-experiments/preregistration.md`, draft v0.1, decisions open). Exploratory work kept separate
(`06-experiments/analysis/`, labelled "not evidence").

**Definitions still to fix before the sweep** (pre-reg): diverged; max stable LR; LR-sensitivity
(Wortsman formula, written out); "becomes necessary"; convergence speed; depths; LR grid; seeds;
steps per run; held-fixed settings; mechanism metrics; conditions compared. Spike finding that
matters here: at LR 0.1, QK-off did **not** diverge (grad clipping kept loss finite), so "diverged"
needs a definition beyond NaN.

**Analysis plan (draft):** final val loss vs LR (log axis), QK on/off, one panel per depth, seeds as
points; divergence counts per cell; statistics `[Your call]`.

**Engineering practice:**
- Version control: git from 28/10/2026, 14 commits to 14/11. Vendored upstream code committed
  unmodified first, then every change marked `[thesis]` (`06-experiments/nanogpt/README-thesis.md`).
- "Commit before running": `run.py` records the SHA and saves a `diff.patch` if the tree is dirty.
- Testing: pytest, 33 tests incl. snapshot tests (§10). No CI (single developer, laptop). `[Your call: say why]`
- Run logging: `runs/<id>/run.json`, `metrics.jsonl`, `config.json`; one row per run in `runs/index.csv`.
- Data: TinyStories prep script records SHA-256 of the raw files.
- Environment pinned: `requirements.txt` (exact versions), Python 3.12 via `uv`.
- Writing: LaTeX on the UL template, `references.bib`; Zotero + Better BibTeX planned.
- Project management: supervisor meeting notes and status tables (`00-supervisor/meeting-notes-todo.md`),
  `timeline.md`.
- GenAI use: declared in `AI-USE-LOG.md` per session, approved by Chris 10/11/2026 for code.

**Ethics approval status:** see §12.

## 8. Design and architecture

Components and data flow (diagram suggestions; Mermaid source below renders in many editors, or redraw):

```mermaid
flowchart LR
  subgraph Literature["02-literature"]
    S[search.py<br/>OpenAlex, arXiv] --> R[(search/results/*.csv)]
    B[s2.py<br/>Semantic Scholar snowball] --> R
    R --> M[merge.py<br/>dedupe + filters]
    M --> SC[(screening.csv)]
    A[ai_first_pass.py] -->|suggestion column| SC
    H((human decision)) --> SC
    SC --> X[(extraction-table.csv)]
    X --> BIB[(references.bib)]
    R --> G[citation_graph.py] --> CM[citation map / figure]
  end
```

```mermaid
flowchart LR
  C[configs/*.py + CLI overrides] --> RUN[run.py]
  RUN -->|git SHA, dirty diff, data SHA-256, hardware| J[(runs/id/run.json)]
  RUN --> T[nanogpt/train.py<br/>qk_norm flag]
  D[data/prepare_tinystories.py] --> BIN[(train.bin / val.bin)] --> T
  T --> MET[(metrics.jsonl<br/>loss + attn metrics)]
  T --> CK[(ckpt.pt, git-ignored)]
  RUN --> IDX[(runs/index.csv)]
  CK --> P[analysis/logit_probe.py<br/>analysis/weight_plot.py]
  TESTS[tests/ 33 pytest] -.checks.-> T
```

Main design decisions and rationale (facts):
- **QK-norm as a single flag; QK-off = upstream bit for bit** (tested), and QK-on/off start from
  identical weights for the same seed (tested). This is what "isolated" rests on.
- **Variant:** LayerNorm, no bias, per head, `1/sqrt(d)` kept. Alternatives: L2 + learnable scale
  (Henry 2020), RMSNorm (OLMo 2). **Open**, `[Your call]`.
- **Metrics measured read-only** on a fixed validation batch, no RNG use, so turning them on leaves
  losses identical (tested). Cost: one extra forward pass per eval.
- **Divergence stop** (NaN/inf or loss threshold) to save compute; logged as status `diverged`.
- **Logging format:** JSON/JSONL + one CSV index (supervisor, meeting 1: "json/yaml with commit SHAs").
- **Open decisions and how they'll be resolved:** variant, tokenizer / param reporting, depths, LR grid,
  seeds, step budget → fixed in the pre-registration after the pilot run, committed before the sweep.

## 9. Implementation progress to date

| Item | Status | Evidence |
|---|---|---|
| Project repo, structure | ✅ 28/10 | git history |
| Lit protocol + one-page version | ✅ draft | `02-literature/protocol*.md` |
| Searches + snowball iteration 1 | ✅ 28/10 | `search-log.csv`, 19 steps |
| Screening tooling + AI first pass | ✅ | `screening.csv` |
| Screening decisions | ❌ 0 / 480 | |
| Extraction table | template ✅, annotations ❌ 0 / 58 | |
| Bibliography + citation check of the CS6513 paper | ✅ 65 entries; 9 metadata errors found | `citation-check.md` |
| Citation graph, attribute table, map, figure | ✅ 12/11, figure 27/11 | `paper-attributes.csv`, `citation-map.html`, `citation-graph.pdf` |
| nanoGPT vendored + `qk_norm` flag | ✅ 28/10 | `nanogpt/README-thesis.md` |
| TinyStories prep with checksums | ✅ | `data/prepare_tinystories.py` |
| Run logging + divergence stop | ✅ 28/10 | `run.py`, `runs/index.csv` |
| Tech spike (4 runs + 1 stop test) | ✅ 28/10 | `06-experiments/README.md` |
| Test suite (33 tests, snapshots) | ✅ 10/11 | `06-experiments/tests/` |
| Mechanism metrics (max logit, entropy, kurtosis) | ✅ 10/11 | `nanogpt/attn_metrics.py` |
| Large-logit probe (2 new runs) | ✅ 12/11, exploratory | `analysis/README.md` |
| Logit / weight plot | ✅ 27/11, exploratory | `analysis/figures/logits-weights.png` |
| LaTeX thesis skeleton (UL template) | ✅ 10/11 | `07-thesis/` |
| Pre-registration | draft v0.1; decisions + predictions ❌ | `preregistration.md` |
| Pilot run at full size | ❌ not started | |
| Main sweep | ❌ not started | |

Code size: experiments 830 lines (run, data, analysis, metrics) + 495 lines of tests; literature
tools 1,124 lines; changes to upstream nanoGPT: 32 lines added, 4 removed in `model.py`/`train.py`.

Progress against the plan (`timeline.md`, run-up table): screening was planned for 10–16 Nov,
extraction and pre-registration for 17–23 Nov, pilot for 24–30 Nov. None of the three has started
in the repo. `[Your call: how to account for this; brief: "report incomplete work candidly"]`

## 10. Testing, evaluation and preliminary results

**Testing (software):** 33 pytest tests, ~10 s on CPU, no downloads, all passing on 27/11/2026.
- QK-off output and weights identical to upstream nanoGPT at commit 971caa8.
- QK-on/off identical initial weights for a seed (only the norm scales added).
- QK-norm normalises q and k, adds `2 × head_dim` params per layer, loss unchanged when W_q, W_k are
  scaled (QK-off isn't).
- `run.py` writes a complete log; overrides reach nanoGPT; divergence stop works; same seed → same
  losses, different seed → different.
- Data prep splits stories correctly; `.bin` files round-trip.
- Attention metrics measure exactly the logits the model uses; QK-norm bounds the max logit; entropy
  collapses when logits blow up; kurtosis right on known distributions; metrics don't change training;
  MPS agrees with CPU.
- Snapshot tests lock the initial loss/logits and a 20-step loss curve, QK on and off.
- Coverage % not measured. `[Your call: run pytest-cov if you want a number]`

**Evaluation plan (research):** from the pre-registration: max stable LR per depth, QK on vs off;
LR-sensitivity (Wortsman et al. 2023 §2.2); threshold LR where QK-norm becomes necessary vs depth;
mechanism metrics alongside. **Success criteria** = the "supported if / not supported if" columns in
the pre-reg, currently `[Your call]`. The brief: "If you cannot say how the project will be evaluated,
the plan is not yet complete", so these are the most important blanks for this report.

**Preliminary results (all one seed, 4 layers × 256, spike-scale; pipeline checks and exploratory only):**

| Run | QK | LR | Steps | Best val loss |
|---|---|---|---|---|
| spike | off | 1e-3 | 300 | 3.459 |
| spike | on | 1e-3 | 300 | 3.430 |
| spike | off | 1e-1 | 300 | 5.295 |
| spike | on | 1e-1 | 300 | 3.903 |
| probe | off | 1e-1 | 40 | 5.944 |
| probe | on | 1e-1 | 40 | 5.954 |

- Reproducibility check: re-running QK-off at 1e-3 gave the identical 3.4590. MPS is not bit-exact
  across runs in general (the 10/11 scratch run's 31,000 logit re-ran as 28,708).
- Large-logit probe (`analysis/README.md`): QK-off at LR 0.1 reaches max logits of 28,708 (step 40)
  and 97,100 (step 300) vs ≤ 20 with QK-norm. 99–100% of layer-1 attention rows are one-hot. Knocking
  out the single max logit changes loss by 0.000; capping the layer at 15 costs +0.14 nats in the
  step-300 QK-off model.
- Logit / weight plot (meeting 4, `analysis/README.md`): at LR 0.1, W_q/W_k grow 9–23× their init norm
  with 72–98% of entries beyond 3 init stds, spread across the matrix (top 1% of entries hold 3–15% of
  ‖W‖², close to Gaussian's 8–9%). QK-on weights grow as much; QK-norm keeps the logits at 14–20.
  At LR 1e-3 weights stay at ~1.1× init.
- Figures available: `06-experiments/analysis/figures/logits-weights.pdf`; a val-loss-vs-step plot of
  the spike runs could be made from `metrics.jsonl` if wanted.

## 11. Challenges, risks and issues

**Issues met so far (facts):**
- Semantic Scholar search API returned HTTP 429 unauthenticated → keyword search moved to OpenAlex +
  arXiv; S2 kept for snowballing (protocol §10 deviation log).
- OpenAlex has no reference lists for arXiv preprints → can't snowball there.
- Google Scholar has no API → manual spot-check only.
- "Diverged" ill-defined: grad clipping kept a clearly failed run finite.
- GPT-2 vocab dominates parameter count (~13M of 16M) → report non-embedding params or change tokenizer.
- MPS: fp32 only (nanoGPT autocasts only on CUDA); not bit-for-bit deterministic run to run;
  nanoGPT's MFU estimate assumes an A100 and is meaningless here.
- Screening backlog: 480 records undecided, 1 week before the interim.

**Risk register (candidates; likelihood / impact / mitigation are `[Your call]`):**

| Risk | Facts that bear on it | Possible mitigations seen so far |
|---|---|---|
| Compute: the sweep doesn't fit in the time left | ~0.29 s/step at 4×256; budget ~1–1.5 h/run; grid = 2 × LRs × depths × seeds | pilot first; fewer LR points / depths; divergence stop ends bad runs early |
| Lit review not finished in time | 0/480 screened, 0/58 extracted | rank by `paper-attributes.csv`; screen `*` / seed neighbours first |
| Results not separable from noise | 1 seed so far; MPS non-determinism | ≥ 2–3 seeds; report seed spread |
| Definitions chosen after seeing data | pre-reg not yet committed | commit pre-reg before the sweep; amendments table |
| Scope creep (capping arm, probe follow-ups, variants) | three open "maybe" items | pre-reg "conditions compared" row; exploratory label |
| Hardware failure / data loss | single laptop | git remote on git.nik.ie; checkpoints git-ignored `[Check: backed up?]` |

**Fallback / minimum viable result (`[Your call]`):** e.g. one depth, coarser LR grid, 2 seeds still
answers RQ1–RQ2; RQ3 (depth) is the part that can shrink.

## 12. Professional, legal, ethical and security considerations

Meeting 4: "Put something into the ethical section, even if it's nothing. A quick check for an LLM
ethics boilerplate is warranted."

**Human participants / personal data:** none. No surveys, interviews or user data. Data = TinyStories
(synthetic stories generated by GPT-3.5/GPT-4) and bibliographic metadata from public APIs.
UL guidance: approval is required for research involving human participants (including anonymous
data), animals, and "certain other types" in the REC application checklist. `[Check: S&E faculty
"Do I need ethical approval?" guidance, https://ul.ie/scieng/scieng-research/research-ethics, or ask
the S&E REC (scieng@ul.ie) whether a no-participants computational study needs a form or a
declaration. Record the answer either way.]`

**Licences:**

| Component | Licence |
|---|---|
| nanoGPT (vendored) | MIT (`06-experiments/nanogpt/LICENSE` kept) |
| TinyStories | CDLA-Sharing-1.0 (Hugging Face dataset card). Note: share-alike applies to redistributing the *data*; trained model weights are not obviously "data". `[Check, if you release weights]` |
| PyTorch, numpy, tiktoken, matplotlib | BSD / BSD / MIT / PSF-based. `[Check exact licences if you list them]` |
| OpenAlex metadata | CC0 |
| arXiv metadata | CC0 for metadata `[Check]` |
| Semantic Scholar API | API licence agreement (non-commercial research use) `[Check terms]` |
| UL thesis template | `[Check]` |
| Your code | `[Your call: licence for the repo, e.g. MIT]` |

**Responsible AI / LLM-ethics points to consider (the brief asks for "responsible AI considerations
where ML is involved"):**
- Models trained here are tiny (≤16M params so far, <100M planned), trained on child-level synthetic
  stories; not deployed, not released as a product. Low misuse potential. `[Your call how to phrase]`
- TinyStories was generated by GPT-3.5/GPT-4: inherits any biases of those models; synthetic data limits
  generalisation of findings.
- Compute and energy: laptop-scale by design (M4 Pro); a reason for the small-scale framing. Could report
  total GPU-hours / wall-clock at the end (`run.json` records wall time per run).
- Reproducibility and openness as an ethical good: every run logged with commit SHA; protocol + scripts.
- **GenAI use in the project:** declared in `AI-USE-LOG.md`; approved by Chris for code 10/11/2026;
  design decisions, screening/extraction and prose are yours; AI screening suggestions kept in a
  separate column; UL GenAI principles summarised in the log. Backing literature in protocol §9.
  `[Check: does UL require a specific GenAI declaration form/wording in submissions?]`

**Data protection / security:** no personal data processed → GDPR not engaged (bibliographic author
names are public metadata). API key (`S2_API_KEY`) read from the environment, not committed. Repo
is private on a self-hosted server. Accessibility: not applicable to a research codebase beyond figure
legibility.

**Professional codes:** ACM Code of Ethics / BCS Code of Conduct, e.g. honesty about results,
acknowledging others' work (vendored code attributed, licences kept). `[Your call which to cite]`

## 13. Reflection and critical evaluation

Yours entirely. Facts you might reflect on:
- Tech spike done early (28/10) instead of later; tooling and tests ahead of the plan.
- Lit screening behind the plan (timeline vs 0/480).
- Spike surprises that changed the method: no NaN divergence under grad clipping; embedding-dominated
  parameter count; MPS non-determinism.
- The probe/weight results raised a question the RQs don't cover (logit magnitude vs dependence on it).
- AI assistance: what it sped up, what you kept for yourself, where its suggestions needed checking
  (e.g. 9 reference metadata errors found in the CS6513 paper).

## 14. Plan for completion and timeline

Known dates: interim 1 Dec 2026. Thesis submission and viva: `[blank in timeline.md, find out]`.

Remaining work, in order (from `timeline.md` and the pre-reg), for a milestone table or Gantt
(`[Your call]` on dates and buffer):
1. Screening decisions (480) → snowball iteration 2 → full-text extraction of includes.
2. Revisit RQs ("how" wording) after extraction.
3. Decide open design choices (variant, tokenizer/param reporting, depths, LR grid, seeds, budget, capping arm).
4. Pilot: one full-size run, timed → per-run budget.
5. Write predictions; commit the pre-registration (the timestamp is the proof).
6. Main sweep.
7. Analysis (plots per pre-reg) + exploratory mechanism analysis.
8. Write-up: lit review chapter, method, results, discussion; supervisor feedback round; buffer.

Sweep size, to size the compute milestone: runs = 2 (QK) × n_LR × n_depth × n_seeds; e.g. 2 × 10 × 4 × 2 = 160
runs; at 1 h each = 160 h of laptop time. `[Your numbers]`

## 15. Proposed structure of the final dissertation

Chapters already in `07-thesis/chapters/` (word counts `[Your call]`):

| Chapter | Planned contents (from the skeleton's `\todo`s) |
|---|---|
| 1 Introduction | context, gap, RQs + hypotheses table |
| 2 Literature Review | protocol, flow, themes, extraction synthesis, "how my study differs" |
| 3 Method | setup (nanoGPT, TinyStories, M4 Pro, fp32), QK-norm variant, varied vs fixed, pre-registered definitions + analysis plan, metrics |
| 4 Results | pre-registered results per hypothesis; exploratory section separate |
| 5 Discussion | |
| 6 Conclusion | |
| A Reproducibility | repo, commit SHAs, run index, software versions, how to re-run |

## 16. References

`07-thesis/references.bib`, 65 entries, Harvard (agsm) in the thesis. Rybakov et al. 2024 is in the bib
but not yet cited in the intro. If the interim is a separate LaTeX document, reuse the same `.bib`.

## 17. Appendices (candidates)

- Meeting logs: `00-supervisor/meeting-notes-todo.md` (verbatim notes + status tables).
- Literature protocol (one-page) and search log: `protocol-one-page.pdf`, `search-log.csv`.
- Pre-registration draft: `06-experiments/preregistration.md`.
- Run index: `06-experiments/runs/index.csv`; example `run.json`.
- Test list: §10 above / `06-experiments/README.md` → Tests.
- AI-use declaration: `AI-USE-LOG.md`.
- Project plan: `00-supervisor/timeline.md`.

---

## Assessment criteria → where the evidence is

| Criterion | Evidence in the repo | Gap |
|---|---|---|
| Problem definition and scope | RQs, hypotheses, pitch | measurable objectives; in/out of scope stated |
| Technical and literature review | protocol, flow counts, citation graph, tech-choice table | screening + extraction not done; critical comparison is yours |
| Design quality | data-flow diagrams (§8), `[thesis]` change log, tests proving isolation | open decisions listed with how they'll be resolved |
| Evidence of progress | commits, 7 logged runs, 33 tests, probe + weight figures | no pilot or main runs yet |
| Evaluation planning | pre-reg definitions, Wortsman metric | success criteria blank (`[Your call]`) |
| Risk management | issues list, candidate risk register | likelihood/impact/fallback are yours |
| Professional practice | licences, AI-use log, no-participants status | UL ethics check |
| Planning | timeline phases | dates for submission/viva; Gantt |
| Writing and presentation | LaTeX template, figures | |

## Figures ready to use

| Figure | File |
|---|---|
| Citation graph, seeds labelled | `07-thesis/figures/citation-graph.pdf` / `.png` |
| Attention logits vs weights, 5 checkpoints | `06-experiments/analysis/figures/logits-weights.pdf` / `.png` |
| Data-flow diagrams (literature, experiments) | Mermaid source in §8 |
| Interactive citation map (not for the PDF) | `02-literature/citation-map.html` |
