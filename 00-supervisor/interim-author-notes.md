# Interim report: Cormac's notes per section

*Cormac's notes on each heading of the brief (`interim-brief.md`), dictated 27/11/2026. Corrections
and facts from the repo are folded into the notes. The section-by-section fact sheet is
`interim-report-inputs.md`. `[Your call]` marks open decisions.*

## 1. Title page and administrative details

- Already have it all:
  - Working title: *When Does a Small Language Model Need QK-Norm?*
  - Changed from the proposal title (see `interim-report-inputs.md` §1).
  - Student number 23366303, MSc Immersive Software Engineering.
- Supervisors: Chris Exton (Chris.Exton@ul.ie) and Eoin O'Brien (eoin@eoin.ai).
- Repository: public GitHub mirror, https://github.com/nik-ie/Masters_Thesis (primary: git.nik.ie).
- Still to sort: the word count.

## 2. Abstract / executive summary

- Reuse the abstract from the submitted CS6513 paper (`draft.tex`), already copied into
  `07-thesis/frontmatter/abstract.tex`. Not the one in `main.tex`, which is a rough version ending in a TODO.
- It needs extending: it is ~60 words and covers the problem and aim only. The brief asks for
  150–250 words, including the approach so far and progress / preliminary results. Numbers to draw on:
  `interim-report-inputs.md` §2.

## 3. Introduction and problem statement

- Most of it is already in the draft intro (`07-thesis/chapters/1-introduction.tex`, from the CS6513
  paper). Keep it short (brief: "much shorter than the final introduction"), expanding where needed.
- Open: cite Rybakov et al. (2024) (`\todo` in the intro).
- Other material to draw on:
  - `02-literature/qknorm-research-findings.md` (July/Aug prior-art notes).
  - `01-proposal/pitch-script.md` and `pitch-slides.md`.
  - `04-cs6513-notebook/`.
- `[Awaiting: other notes of yours]`

## 4. Aims, objectives and research questions

- RQs and hypotheses H1–H3 are in the draft (intro) and in `06-experiments/preregistration.md`.
- Lay out what we expect to happen **before** running: this is **pre-registration** (the expected
  results are its "Predictions" section). It shows in the defence that the results weren't tailored to
  the hypotheses. Supervisor said the same at meeting 3.
- To pin down:
  - Predictions for H1, H2, H3 and the mechanism (all 4 rows empty).
  - The "supported if / not supported if" success criteria.
  - Measurable objectives (candidates in `interim-report-inputs.md` §4).

## 5. Literature and technology review (progress to date)

- Progress to date, so it's fine that it isn't finished.
- **Domain:** 2,127 unique papers from logged searches + snowballing. 1,968 of them are linked by
  14,392 in-corpus citations (figure: `07-thesis/figures/citation-graph.pdf`).
- **Culled set:** 480 papers passed the date and keyword filters into title/abstract screening:
  237 QK-norm and 243 LLM-for-review. Their attributes (venue, citations, in-corpus cited-by / cites,
  seed flag) are in `02-literature/search/paper-attributes.csv`.
- **Foundational 6 (seeds):**
  - Henry et al. 2020
  - Dehghani et al. 2023 (ViT-22B)
  - Zhai et al. 2023
  - Wortsman et al. 2023
  - IMU-1 2026
  - Rybakov et al. 2024
- **The titans of the domain**, the most-cited papers in the corpus. They come mostly from backward
  snowballing. Most are pre-2020 or off-topic, so they are background citations rather than search
  results (criterion I1):

| Paper | Year | S2 citations | Cited by in corpus |
|---|---|---|---|
| Attention Is All You Need | 2017 | 202,694 | 778 |
| Adam | 2014 | 175,265 | 134 |
| ImageNet | 2009 | 78,746 | 335 |
| An Image is Worth 16x16 Words (ViT) | 2020 | 74,465 | 587 |
| CLIP (Learning Transferable Visual Models…) | 2021 | 60,127 | 403 |
| PyTorch | 2019 | 58,158 | 118 |
| Going deeper with convolutions | 2014 | 49,280 | 55 |
| Batch Normalization | 2015 | 48,710 | 105 |

  By in-corpus citations, the seed ViT-22B is the most cited (947). `[Your call: which to name]`
- **Next:** cull the 480 further programmatically, then review the more nuanced select papers with
  some assistance.
  - The ranking rule (which attributes, what cut-off) is the open meeting 3 action.
  - The `venue_rank` column is still empty.
- Technology review: comparison table of choices vs alternatives in `interim-report-inputs.md` §5.

## 6. Requirements and scope

- Standard FR/NFR headings fit loosely. This is a technique for researchers, and the project pins down
  its behaviour rather than building a system.
- **Functional requirements = concrete results on when QK-norm is required, one per hypothesis.** They
  become concrete once the pre-registration definitions and success criteria are filled:
  - H1: on/off difference at low vs high LR.
  - H2: max stable LR on vs off, and LR-sensitivity.
  - H3: threshold LR at each depth.
- **Performance:** QK-norm adds a step, so it costs a little. In this implementation it is **added on
  top of** the existing pre-LN LayerNorms (`ln_1`, `ln_2`, `ln_f` all stay), not in place of them: two
  extra LayerNorms per layer, on q and k. Measured on the spike config:
  - Parameters: +512 on 16.03M (0.003%).
  - Wall time: about +2% (104.8 s vs 102.9 s, and 105.7 s vs 103.4 s). One run each on MPS, so not a
    benchmark. `[Your call: time it in the pilot]`
- **Scalability:** the extra cost is a per-vector normalisation, linear in width. Attention grows with
  sequence length squared, so QK-norm's share should shrink as models grow. *(Analytical, not measured.)*
- **Usability:** turning it on is a single switch (`qk_norm=True`).
- **Security:** not affected by QK-norm.
- **Personas:** researchers, and LLM developers building small models. The pitch's framing: a
  small-model builder who wants "below this LR you can skip it; above it you can't".
- Optional: the experiment code itself has concrete FR/NFR-style requirements (isolation, logging,
  reproducibility, laptop budget), listed in `interim-report-inputs.md` §6.

## 7. Methodology and development approach

- More to say here than in most sections.
- **Literature method, cited:**
  - Kitchenham-style SLR (via Xiao & Watson 2017, doi:10.1177/0739456X17723971).
  - Snowballing per Wohlin (2014, EASE, doi:10.1145/2601248.2601268).
  - LLM assistance per Kitchenham et al. (2026) GUEST guidelines and protocol §9.
  - These aren't in `references.bib` yet; add them.
- **Experimental method, from Wortsman et al. (2023)**, *Small-scale proxies for large-scale Transformer
  training instabilities* (ICLR 2024, `wortsman2024`), one of the foundational 6:
  - They reproduce large-scale instabilities (attention-logit growth, output-logit divergence) in
    small models.
  - They use dense learning-rate sweeps across model sizes, summarised by **LR-sensitivity**. The
    pre-registration adopts their metric (§2.2).
  - How this study differs: `[Your call, after reading the full text; the pitch says their QK-norm
    result comes bundled with other fixes]`
- **Done to date:**
  - **A reproducible, logged literature search defines the domain.** Every query string, date and hit
    count is in `search-log.csv` (19 steps). Raw API responses are cached, so the searches re-run
    identically.
    - Caveat: the cache is git-ignored, so this holds on this machine only.
    - `[Your call: commit or archive the 25 MB cache]`
  - **Pruning:** de-duplicate (2,127) → drop pre-2020 (−129) → keyword filter (−1,518) → 480 to
    screen. AI first pass kept as suggestions only.
  - **The citation graph and attribute table rank the papers for screening** (`tools/rank.py`,
    documented in `02-literature/ranking.md`). Six methods: in-corpus citations, PageRank, seed links,
    number of sources, citations per year, topic keywords. They're combined as a weighted mean of
    percentiles.
    - Check: the seeds rank 1–4, 27 and 52, and 23 of the 33 AI "include" suggestions are in the top 50.
    - The rank orders the screening; it doesn't decide inclusion.
    - The screening itself is still to do.
- Rest of the section (experiment design, engineering practice, testing, run logging, ethics status):
  `interim-report-inputs.md` §7.

## 8. Design and architecture

- Overlaps with methodology but focuses on technical decisions: languages, frameworks, APIs, and the
  use of Claude Code.
- **Diagrams:** 6 Mermaid sources in `07-thesis/figures/diagrams/`:
  1. Project overview.
  2. Literature pipeline.
  3. Experiment pipeline.
  4. UML sequence diagram of a logged run.
  5. UML class diagram of the model.
  6. ER diagram of the data files.

  Not rendered yet: run the command in that folder's README, or use mermaid.live.
- **Deployment diagram:** not applicable, nothing is deployed. Say so in one line.
- **Stack:**

| Layer | Choice | Version / detail |
|---|---|---|
| Language | Python | 3.12 (experiments venv, via `uv`); literature tools are stdlib only |
| ML framework | PyTorch, MPS backend, fp32 | torch 2.15.0 |
| Model code | nanoGPT, vendored | upstream commit `3adf61e`, MIT; 32 lines added / 4 removed in `model.py` + `train.py` |
| Tokenizer | GPT-2 BPE via tiktoken | tiktoken 0.14.0 |
| Numerics / plots | numpy, matplotlib | 2.5.4, 3.11.2 |
| Testing | pytest | 9.2.0; 33 tests incl. snapshot tests |
| Dataset | TinyStories V2 (GPT-4 subset), Hugging Face | CDLA-Sharing-1.0; SHA-256 recorded |
| Literature APIs | OpenAlex, arXiv, Semantic Scholar Graph API; Crossref/arXiv for checking references | responses cached locally |
| Writing | LaTeX on the UL thesis template, Harvard (agsm), BibTeX | Zotero + Better BibTeX planned |
| Version control | git, self-hosted (git.nik.ie) | 14 commits 28/10–14/11 |
| Hardware | Apple M4 Pro (MPS) | ~0.29 s/step at 4 layers × 256 |

- **Claude Code:**
  - Model: Claude Opus 5.5 (`claude-opus-5-5`).
  - Use: a terminal agent in the repo that writes code, scripts, tests and figures, and runs searches
    and tests.
  - Limits: approved by Chris (10/11/2026) for code. Design decisions, screening, extraction and
    report prose are mine.
  - Every session is logged in `AI-USE-LOG.md`.
- **Design decisions with rationale and alternatives:** `interim-report-inputs.md` §5 (technology
  choices) and §8 (single QK-norm flag, variant, read-only metrics, divergence stop, logging format,
  open decisions).

## 9. Implementation progress to date

The core section. Pull it from the repo; full status table with evidence in `interim-report-inputs.md` §9.

- **Literature tooling (done):**
  - 9 scripts, 1,124 lines of Python (stdlib only, except numpy/matplotlib for the map and figure).
  - 19 logged searches / snowball steps, 2,127 records, 480 to screen.
  - AI first-pass suggestions.
  - Citation graph, attribute table, interactive map and figure.
  - 65-entry `references.bib`. The citation check found 9 metadata errors in the CS6513 paper's references.
- **Experiment apparatus (done):**
  - nanoGPT vendored unmodified, then a `qk_norm` flag (32 lines added / 4 removed).
  - TinyStories prep with SHA-256 checksums.
  - `run.py` logging: commit SHA, dirty diff, config, data checksums, hardware, per-step metrics, outcome.
  - Divergence stop.
  - Mechanism metrics: max attention logit, attention entropy, activation kurtosis.
  - Experiment code 830 lines + 495 lines of tests.
- **Analysis tools (done, exploratory):** large-logit probe (`logit_probe.py`) and logit / weight plot
  (`weight_plot.py`).
- **Writing framework (done):** LaTeX thesis skeleton on the UL template, chapters 1–6 + reproducibility appendix.
- **In progress:**
  - Literature screening (0 / 480 decided).
  - Extraction table (template, 0 / 58 annotated).
  - Pre-registration (draft v0.1, decisions + predictions open).
- **Not started:** pilot run at full size, main sweep, analysis per pre-registration.
- **Against the plan (`timeline.md`):**
  - Ahead: the tech spike, tests and tooling (done early, 28/10–12/11).
  - Behind: screening (planned 10–16 Nov), extraction and pre-registration (17–23 Nov), pilot (24–30 Nov).
  - The brief asks for this to be reported candidly.
- Evidence to show: commit history (14 commits), `runs/index.csv`, test output, figures, code excerpts
  (e.g. the `[thesis]` QK-norm lines in `model.py`).

## 10. Testing, evaluation and preliminary results

Pull from the repo. Details in `interim-report-inputs.md` §10.

- **Testing:** 33 pytest tests, ~10 s on CPU, all passing (27/11/2026). What they establish:
  - **Isolation:** QK-off is bit-identical to upstream nanoGPT, and QK-on/off start from identical
    weights for a seed.
  - **QK-norm behaves as specified:** normalises q and k; adds 2 × head_dim params per layer; the loss
    is invariant to scaling W_q, W_k.
  - **Logging and reproducibility:** complete `run.json` / `metrics.jsonl` / index row; same seed → same
    losses; the divergence stop works.
  - **Data and metrics:** prep round-trips; metrics measure the logits the model uses and don't change
    training; MPS agrees with CPU.
  - **Snapshot tests** lock the initial loss/logits and a 20-step loss curve.
  - Coverage % not measured.
- **Evaluation plan:**
  - Pre-registered metrics: max stable LR per depth (on vs off), LR-sensitivity (Wortsman et al.), and
    the threshold LR where QK-norm becomes necessary vs depth, with mechanism metrics alongside.
  - Success criteria = the pre-reg "supported if / not supported if" columns, still to fill. The brief
    says the plan isn't complete without them.
- **Runs so far:** 7 logged (4 tech-spike, 1 divergence-stop test, 2 probe). All are one seed at 4
  layers × 256 (16M params), so pipeline checks and exploratory only, not evidence:

| Run | QK | LR | Steps | Best val loss |
|---|---|---|---|---|
| spike | off | 1e-3 | 300 | 3.459 |
| spike | on | 1e-3 | 300 | 3.430 |
| spike | off | 1e-1 | 300 | 5.295 |
| spike | on | 1e-1 | 300 | 3.903 |
| probe | off | 1e-1 | 40 | 5.944 |
| probe | on | 1e-1 | 40 | 5.954 |

- **Preliminary observations:**
  - Re-running a config reproduced the same val loss (3.4590).
  - At LR 0.1, QK-off was worse but did not diverge (grad clipping kept it finite), so "diverged" needs
    a definition beyond NaN.
  - Without QK-norm at LR 0.1, max attention logits reach 28,708 (step 40) and 97,100 (step 300) vs ≤ 20
    with it. 99–100% of layer-1 attention rows are one-hot. Knocking out the single max logit changes
    the loss by 0.000.
  - At LR 0.1 the query/key weights grow 9–23× their init norm across most entries, with or without
    QK-norm. QK-norm keeps that growth out of the logits.
- **Figures:** `06-experiments/analysis/figures/logits-weights.pdf`. A loss-vs-step plot of the spike
  runs can be made from `metrics.jsonl` if wanted.

## 11. Challenges, risks and issues

Technical challenges, risks and issues met so far, and how each was handled:

| Issue | Type | How it was / will be handled |
|---|---|---|
| Semantic Scholar search API rate-limited (HTTP 429) without a key | third-party API | keyword search moved to OpenAlex + arXiv; S2 kept for snowballing; logged as a protocol deviation (§10) |
| OpenAlex has no reference lists for arXiv preprints | third-party API / data access | snowball via Semantic Scholar only |
| Google Scholar has no API; scraping breaks its terms | third-party API | manual spot-check only |
| Live APIs change over time | reproducibility | responses cached; results CSVs committed (cache itself git-ignored, see §7) |
| "Diverged" ill-defined: grad clipping kept a failed run finite | method | needs a loss-threshold definition in the pre-registration |
| GPT-2 vocab puts ~13M of 16M spike params in embeddings | method | report non-embedding params, or train a smaller tokenizer `[Your call]` |
| MPS: fp32 only; not bit-for-bit deterministic across runs (31,000 logit re-ran as 28,708) | hardware / reproducibility | state fp32 in methods; multiple seeds; report spread |
| nanoGPT's MFU estimate assumes an A100 | tooling | ignore MFU on Mac; report wall time |
| Single laptop for all compute | performance / time | pilot to fix the per-run budget; divergence stop ends bad runs early |
| Screening backlog (0 / 480) | time | rank and cull programmatically first (§5) |
| Scope creep: softmax-capping arm, probe follow-ups, QK-norm variants, weight-growth analysis | scope | pre-reg "conditions compared" row; extras labelled exploratory |

**Risk register:** candidates with mitigations in `interim-report-inputs.md` §11. Likelihood / impact
ratings are `[Your call]`.

**Fallback (minimum viable result):** `[Your call]`. E.g. one depth, coarser LR grid, 2 seeds still
answers RQ1–RQ2; RQ3 (depth) is the part that can shrink.

## 12. Professional, legal, ethical and security considerations

- **Not just "no human participants".** I first thought this section didn't apply: no human
  participants, no forms or interfaces for people. But contributing to AI development affects people
  worldwide, through how AI is changing work and, day by day, politics. That belongs here.
- **Where this project sits in that** (facts to weigh, `[Your call]` on the argument):
  - The contribution is a training-stability finding for small (<100M) models, not a deployed system
    or a capability jump. Models trained here are ≤16M params so far, on synthetic children's stories,
    and are not released as a product.
  - Small models cut both ways. They lower cost and energy and allow on-device use (privacy, access).
    They also make building and adapting models cheaper for everyone, misuse included.
  - Compute and energy: laptop-scale by design. Total wall time per run is recorded in `run.json`, so
    total compute can be reported at the end.
  - Openness: the code, configs and run logs make the result checkable. Same double edge as above.
- **Professional codes** (`[Check]` exact wording before quoting):
  - ACM Code of Ethics: 1.1 "contribute to society and to human well-being, acknowledging that all
    people are stakeholders in computing"; 1.2 avoid harm; 2.5 evaluate systems and their impacts,
    including possible risks.
  - BCS Code of Conduct: public interest.
  - ML venues' broader-impact statements (e.g. NeurIPS) are a format model for this section.
- **Ethics approval: not required.** Confirmed with the supervisors (27/11/2026). There are no human
  participants and no personal data. (UL requires approval for human participants, including anonymous
  data, animals, and "certain other types" on the REC checklist.)
- **Legal / licensing:**
  - nanoGPT: MIT, licence kept.
  - TinyStories: CDLA-Sharing-1.0.
  - Libraries: BSD / MIT / PSF-style.
  - OpenAlex metadata: CC0.
  - Semantic Scholar: API terms.
  - Repo licence `[Your call]`.
  - Table in `interim-report-inputs.md` §12.
- **Data protection / security:**
  - No personal data, so GDPR is not engaged (author names are public bibliographic metadata).
  - The API key is read from the environment, not committed. The repo is public on GitHub (mirror of git.nik.ie). Nothing secret is committed.
  - QK-norm itself has no security implications.
- **Responsible AI in the project itself:**
  - TinyStories was generated by GPT-3.5/GPT-4, so it inherits their biases, and synthetic data limits
    how far findings generalise.
  - GenAI use (Claude Code) is declared in `AI-USE-LOG.md` and approved for code. Decisions and prose
    are mine. `[Check: does UL require a specific GenAI declaration in submissions?]`

## 13–17

`[Awaiting your next message]`
