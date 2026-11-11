---
title: "Literature review protocol (one page)"
subtitle: "QK-norm at <100M parameters · Cormac Shannon · v0.1, 10/11/2026 · full version: protocol.md"
geometry: margin=1.6cm
fontsize: 10pt
---

<!-- Condensed from protocol.md (AI-drafted, for Cormac to review and own). No new decisions:
     anything marked [Your call] is still open. Render: pandoc protocol-one-page.md -o protocol-one-page.pdf --pdf-engine=tectonic -->

**Method.** A pared-down SLR (Kitchenham-style, as summarised by Xiao & Watson 2017) with snowballing (Wohlin 2014). Every search and snowball step is a script with a logged query, date and hit count (`search/search-log.csv`), so it can be re-run.

**Review questions** ("how", not "if").\
**L1** How has QK-norm (and related attention-logit control) been evaluated for training stability and LR-sensitivity, and at what scales?\
**L2** How do its reported benefits depend on learning rate, depth and model size?\
**L3** How do studies isolate QK-norm from confounds (µP, z-loss, soft-capping, optimiser, precision)?\
**L4** How do authors explain *why* it stabilises training (logit growth, entropy collapse, sinks, kurtosis)?

**Seeds (6).** Henry et al. 2020 (origin) · Dehghani et al. 2023, ViT-22B · Zhai et al. 2023, entropy collapse · Wortsman et al. 2023, small-scale proxies · Grigorev 2026, IMU-1 · Rybakov et al. 2024, stability methods.

**Sources and strings.** arXiv and OpenAlex for keyword search; Semantic Scholar for snowballing; Google Scholar as a manual spot-check `[Your call]`. Concepts: *technique* (qk-norm, query-key normalization, qk-layernorm) × *outcome* (training instability, attention logit, entropy collapse, learning rate) × *scale* (small language model, small-scale proxies). Exact strings S1–S3, A1–A2 in protocol.md §4.

**Inclusion.** I1: published 2020 or later (QK-norm dates from Oct 2020; earlier background such as Vaswani et al. 2017 is cited but not searched). I2: transformers, and about QK-norm, attention-logit control or training stability/LR-sensitivity. I3: English, full text available.
**Exclusion.** E1 another domain where QK-norm isn't studied · E2 inference/systems only · E3 RL "entropy collapse" · E4 duplicate · E5 off-topic.

**Snowballing.** Backward (references) and forward (citations) from each seed; criteria applied; new includes seed the next round; stop when a round adds nothing. **Iteration 1 done** for all six seeds (28/10/2026).

**Screening.** Automatic de-duplication → automatic date and keyword filters → title/abstract screening (an AI first pass suggests a decision in a separate column; **I make every decision**) → full-text read → extraction table.

| Iteration 1 flow | Count |
|---|---|
| Unique records (searches + snowballing) | 2,127 |
| Removed: before 2020 / off-topic keyword filter | 129 / 1,518 |
| Title/abstract screening (QK-norm set + LLM-for-review set) | 237 + 243 |
| My decisions / full texts read | `[pending]` |

**Extraction** (`extraction-table.csv`, one row per include): question asked, main claim, scale, what is varied vs fixed, QK-norm isolated?, µP?, LR sweep, depth varied?, metrics. Papers close to my RQ get a `*` and two sentences on how my study differs.

**Use of LLMs.** Scripts, search-string drafting, first-pass screening suggestions and metadata checks; never final decisions, extraction or thesis text. Justified by Kitchenham et al. (2026, GUEST guidelines: GenAI needs human oversight but helps with repetitive tasks) and evidence on LLM screening accuracy (Felizardo et al. 2024; Khraisha et al. 2024).
