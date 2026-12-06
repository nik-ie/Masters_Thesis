# Review for Cormac: what's left, in one place

*Started 05/12/2026 (Claude Code) after Eoin's interim review. Everything that needs you is here:
claims to rethink, things only you can write or decide, things that couldn't be checked, and every
`\todo` / `\you` marker in the drafts. Design decisions with options are in `decisions.md`; this file
points to them rather than repeating them.*

Regenerate the marker list (section 6) after editing: `python3 07-thesis/tools/list_markers.py`

---

## 1. What has been checked and fixed

Every cited claim in thesis Ch1–3, the Ch4 numbers and the interim scaffold was checked against the
paper (arXiv full text) or the repo files. Fixes are marked `[corrected 05/12]` in a `.tex` comment
next to the change, and logged in `AI-USE-LOG.md`. Eoin's points are tracked under his email in
`meeting-notes-todo.md`.

Second pass (05/12), fixed:
- ViT-22B's QK LayerNorm has no centring or bias (§2: "all LayerNorms were applied without bias and
  centering"); ours centres. Fixed in Ch3, the interim tech table, `decisions.md` item 5, and the
  comment in `model.py` that the Ch3 listing shows (comment only; tests pass, line numbers unchanged).
- Ch4: "3–4 orders of magnitude" → 400–7,000× (14–20 vs 8,000–97,100).
- Interim: `requirements.txt` → `pyproject.toml` + `uv.lock`; coverage now reported (was "not
  measured"); search cache now archived (was "git-ignored"); TinyStories V2 is GPT-4 only (was
  "GPT-3.5/4").

Checked and correct (no change): run index and spike/probe numbers, step time, token counts, weight
table, Gaussian top-1% figure (8.5%), QK-norm logit bound in Eq. 3.2, code listing lines, versions,
48 GB, test count (33, passing), corpus counts (2,127 / 129 / 1,518 / 480 / 1,968 / 14,392 /
1,804 / 59 / 264), seed ranks, OLMo 2's QK-norm reason, Gemma 2/3, Qwen3, Chameleon, μP, TinyStories
licence, BCS "Public interest", public GitHub mirror (at HEAD `5b9a55a`).

---

## 2. Claims to rethink (true-ish, but need your argument, not a word swap)

| Where | Claim | Problem | Evidence |
|---|---|---|---|
| **Ch1:75, Ch2:216, interim §3 gap** | "No study isolates QK-norm across learning rates" / "Neither line of work runs the isolated LR experiment" | **Wortsman et al. do**: LR sweeps with and without qk-layernorm, all else fixed (z-loss 1e-4 on), and depth/width scaled with and without it | Wortsman §2.1, Fig. 1–2, §3.2.3, Fig. 7, E.2. Decision 4b |
| Ch1 gap, interim gap | Small-model benefit of QK-norm unestablished | Henry et al. introduced it at 31–48M (NMT), +0.928 BLEU | Henry Table 1–2. Decision 4b |
| Abstract:6 | Transfer to small models "is actively disputed" | After the Bhatti correction the dispute rests on one RoPE comparison at ~430K params | Bhatti Table 3 |
| Ch1:26 | "for several of these components the evidence is contradictory" | Only cited contradiction is Bhatti's RoPE result (one component, one run, unmatched params). Which components, which sources? | Decision 4 |
| Ch1:23 | Components "validated on models billions of parameters in size" (vit22b, olmo2) | ViT-22B covers QK-norm only; OLMo 2 covers RoPE, RMSNorm, SwiGLU, QK-norm; GQA only in OLMo 2 32B. Consider citing each component's source | OLMo 2 §2.1, §2.3 |
| Ch1:18–19 | Edge inference "growing success"; efficient models with "a few tens of millions" of parameters | No citation | — |
| Ch1:81 | "most of this work relies on expensive GPUs" | No citation; Bhatti and TinyStories-scale work don't | — |
| Ch1:46, Ch2:128 | QK-norm "near-standard" in frontier LMs | Four examples (OLMo 2, Gemma 3, Qwen3, Chameleon); several frontier models don't use it. Hedge or cite a survey | — |
| Ch1:51–52 | μP must be off so it doesn't mask the LR effect | μP transfers LR across *width*; this study varies *depth*, where μP's transfer comes with caveats (pre-LN only, init std doesn't transfer). Say why it matters here | μP §1, §6.1 |
| Ch3:17 | QK-norm "the sole independent variable" | LR and depth are also varied. "The only architectural change" is more accurate | — |
| Ch2:180 | Logit controls "are frequently studied together" | True of Wortsman (z-loss on by default), IMU-1 (z-loss in baseline), Rybakov; say so with these | — |
| Ch2:213 | "These papers do not stand without objection" | Bhatti doesn't object to Wortsman or IMU-1 specifically; it's a different question at ~430K | — |
| Ch2 §2.4 | Link between QK-norm and massive activations / sinks | No cited source tests it (Sun, Gu don't) | `\todo` there |
| Ch2 §2.5 | NormFormer in the logit-control section | Its motivation is gradient-magnitude mismatch; only an FP16 q·k overflow remark (§4.1) | `\todo` there |

Critique material for IMU-1 (Ch2 bullets have the facts): one result per row, no seeds or error
bars; optimiser gains measured on a different stack; its own tables disagree on baseline values
(3.247 vs 3.297; 3.194 vs 3.250); abstract says 430M, Table 9 ~440M. For Henry: gl→en model is 31M,
others ~48M; baseline also swaps ScaleNorm → LayerNorm. For Rybakov: QK-norm's perplexity lead is
0.01 inside a ±0.1 CI.

---

## 3. Statements and decisions required from you

**For Eoin / the interim (do first):**
- [ ] Rewrite all scaffold bullets as your own prose, or declare what remains (Eoin). Applies to
      `interim.tex` and Ch2–6 (headers say "SCAFFOLD").
- [ ] GenAI declaration in your words (`frontmatter/declaration.tex`; facts in `AI-USE-LOG.md`, Scope
      section now accurate). Fill each `[Your note]` column in the log.
- [ ] Gap paragraph rewritten after Henry + Wortsman (section 2 above; decision 4b), and what "small" means.
- [ ] H3 motivation citing Wortsman §3.2.3 / Fig. 7, with the caveats.
- [ ] IMU-1 critique (single run, no error bars).
- [ ] Risk register: likelihood and impact for each risk; fallback / minimum viable result.
- [ ] Dated timeline: every Target date in interim §14 (and `timeline.md`); submission and viva dates.
- [ ] Progress vs plan: your candid account (table is in interim §9).
- [ ] Screening and pre-registration status: when each will be done (facts are in interim §9).
- [ ] Interim abstract (150–250 words), date, word count, title-change line.
- [ ] Reflection (interim §13, Ch5 §5.5), broader-impact argument (ethics), interpretation of the
      exploratory results (hedged: one seed, one config).

**Design decisions** (options in `decisions.md`; pre-registered ones before the sweep):
RQ wording (1), H→RQ mapping (2), objectives (3), gap framing (4, 4b), QK-norm variant (5),
parameter count / tokeniser (6), held-fixed settings (7), grid (8), definitions (9), predictions and
success criteria (10), statistics (11), conditions compared incl. capping arm (12), screening cut-off
(13), snowball-2 seeds (14), Google Scholar spot-check (15), British spellings in search strings (16),
exploratory results placement (17), Ch3 split (18), repository licence (19), department (20).

**Literature work:** screening (0/480), snowball iteration 2, extraction (0/58), "how my study
differs" per `*` paper, RQ revisit.

**Admin:** forward Chris's AI-use approval to Eoin; UL declaration-of-originality wording; tag the
submitted commit (Appendix A).

---

## 4. Couldn't verify (check by hand)

- ACM Code of Ethics wording for 1.1, 1.2, 2.5 (acm.org refused automated access). Ch3 quotes them.
- Venues the papers' own pages don't state: Wortsman (ICLR 2024), ViT-22B, Zhai, Cramming (ICML
  2023), Henry (Findings of EMNLP 2020), Wang (SIGIR 2023), Khraisha (Research Synthesis Methods).
  Check on OpenReview / PMLR / ACL Anthology / the DOI.
- Khraisha title: the arXiv title is "…replace humans in the systematic review process?…"; the bib
  has "…in Systematic Reviews?…". Use whichever the journal version prints.
- Kitchenham et al.: `protocol.md:171` describes your approach as "human makes every decision; AI
  suggests" next to the citation. The paper says GenAI "cannot be relied upon to perform unsupervised
  systematic reviews" and researchers "remain responsible"; it doesn't say the first phrase. Keep it
  as your description, not theirs.
- "Ethics approval not required (confirmed with supervisors, 27/11)": no written record in the repo.
- Nguyen and Salazar (2019) (Henry's baseline) is cited in a Ch2 bullet but isn't in `references.bib`.

---

## 5. Not checked (out of scope)

`00-supervisor/interim-author-notes.md` (your dictated notes, transcribed) and the submitted CS6513
paper (`03-cs6513-paper/`) were not edited. The CS6513 paper has the original versions of the errors
fixed in the thesis (vanishing gradients, Bhatti, NormFormer, IMU-1).

---

## 6. Every remaining marker

<!-- markers:start -->
158 `\todo` (decision or fact needed) and 36 `\you` (your writing) markers.

**`08-interim-report/interim.tex`** (64)

- [ ] `08-interim-report/interim.tex:36` TODO: date
- [ ] `08-interim-report/interim.tex:50` TODO: fill at the end; brief: 3,000--4,500 excl.\ references and appendices
- [ ] `08-interim-report/interim.tex:54` TODO: one line on why, and whether the subtitle stays
- [ ] `08-interim-report/interim.tex:68` WRITE: write 150--250 words
- [ ] `08-interim-report/interim.tex:80` TODO: [Eoin] acknowledge \citet{henry2020}: QK-norm helped at 31--48M parameters in low-resource NMT (+0.928 BLEU mean; not isolated, one LR, no seeds); and/or define ``small''. Also \citet{wortsman2024} already sweep LR with …
- [ ] `08-interim-report/interim.tex:82` TODO: cite Rybakov et al.\ (2024) properly and say which variant this study tests (QK-norm alone vs + softmax capping)
- [ ] `08-interim-report/interim.tex:95` TODO: keep or switch to the ``how'' rewrite in protocol.md \S1; explain any change since the proposal
- [ ] `08-interim-report/interim.tex:96` TODO: map H $\to$ RQ
- [ ] `08-interim-report/interim.tex:96` TODO: [Eoin] motivate H3 with \citet[\S3.2.3, Fig.~7]{wortsman2024}: ``scaling depth increases LR sensitivity at a faster rate than scaling width'' (caveats in Ch.~2 bullets)
- [ ] `08-interim-report/interim.tex:99` TODO: predictions for H1, H2, H3, mechanism (all empty)
- [ ] `08-interim-report/interim.tex:100` TODO: success criteria: ``supported if / not supported if'' per hypothesis
- [ ] `08-interim-report/interim.tex:102` TODO: choose and word
- [ ] `08-interim-report/interim.tex:134` WRITE: why this level of use is defensible
- [ ] `08-interim-report/interim.tex:153` TODO: caption
- [ ] `08-interim-report/interim.tex:159` TODO: which others to name: Adam, ViT, CLIP, BatchNorm ...
- [ ] `08-interim-report/interim.tex:164` TODO: confirm
- [ ] `08-interim-report/interim.tex:174` TODO: decide
- [ ] `08-interim-report/interim.tex:175` TODO: decide
- [ ] `08-interim-report/interim.tex:179` WRITE: critical comparison in your words
- [ ] `08-interim-report/interim.tex:186` TODO: make concrete via the pre-reg definitions
- [ ] `08-interim-report/interim.tex:192` TODO: confirm
- [ ] `08-interim-report/interim.tex:201` TODO: how this study differs
- [ ] `08-interim-report/interim.tex:204` TODO: statistics or descriptive + seed spread
- [ ] `08-interim-report/interim.tex:211` TODO: why: single developer, laptop
- [ ] `08-interim-report/interim.tex:214` TODO: [Eoin] rewrite all scaffold text in your words before submission, or declare it
- [ ] `08-interim-report/interim.tex:225` TODO: confirm vs L2+scale / RMSNorm
- [ ] `08-interim-report/interim.tex:236` TODO: caption
- [ ] `08-interim-report/interim.tex:240` TODO: caption
- [ ] `08-interim-report/interim.tex:244` TODO: caption
- [ ] `08-interim-report/interim.tex:248` TODO: caption
- [ ] `08-interim-report/interim.tex:252` TODO: caption
- [ ] `08-interim-report/interim.tex:256` TODO: caption
- [ ] `08-interim-report/interim.tex:301` WRITE: account for this candidly; brief asks for it
- [ ] `08-interim-report/interim.tex:313` TODO: date sent
- [ ] `08-interim-report/interim.tex:316` WRITE: your sentence on when each will be done
- [ ] `08-interim-report/interim.tex:317` TODO: code excerpt: the \texttt{[thesis]} QK-norm lines from \path{model.py}
- [ ] `08-interim-report/interim.tex:335` TODO: success criteria per hypothesis -- the brief: ``if you cannot say how the project will be evaluated, the plan is not yet complete''
- [ ] `08-interim-report/interim.tex:353` WRITE: interpretation; keep it hedged
- [ ] `08-interim-report/interim.tex:357` TODO: caption
- [ ] `08-interim-report/interim.tex:371` TODO: decide
- [ ] `08-interim-report/interim.tex:378` TODO: likelihood / impact are yours (Eoin: definitely include)
- [ ] `08-interim-report/interim.tex:387` TODO: checkpoint backups?
- [ ] `08-interim-report/interim.tex:390` TODO: e.g.\ one depth, coarser LR grid, 2 seeds still answers RQ1--RQ2; RQ3 is what shrinks
- [ ] `08-interim-report/interim.tex:397` WRITE: your argument
- [ ] `08-interim-report/interim.tex:404` TODO: check exact wording before quoting
- [ ] `08-interim-report/interim.tex:405` TODO: choose
- [ ] `08-interim-report/interim.tex:407` TODO: UL GenAI declaration wording?
- [ ] `08-interim-report/interim.tex:412` WRITE: short, yours entirely
- [ ] `08-interim-report/interim.tex:427` TODO: (empty)
- [ ] `08-interim-report/interim.tex:428` TODO: (empty)
- [ ] `08-interim-report/interim.tex:429` TODO: (empty)
- [ ] `08-interim-report/interim.tex:430` TODO: (empty)
- [ ] `08-interim-report/interim.tex:431` TODO: (empty)
- [ ] `08-interim-report/interim.tex:432` TODO: (empty)
- [ ] `08-interim-report/interim.tex:433` TODO: (empty)
- [ ] `08-interim-report/interim.tex:434` TODO: (empty)
- [ ] `08-interim-report/interim.tex:435` TODO: dates unknown
- [ ] `08-interim-report/interim.tex:437` TODO: [Eoin] dated timeline required: fill every Target date above (a Gantt chart is optional)
- [ ] `08-interim-report/interim.tex:444` TODO: (empty)
- [ ] `08-interim-report/interim.tex:445` TODO: (empty)
- [ ] `08-interim-report/interim.tex:446` TODO: (empty)
- [ ] `08-interim-report/interim.tex:447` TODO: (empty)
- [ ] `08-interim-report/interim.tex:448` TODO: (empty)
- [ ] `08-interim-report/interim.tex:449` TODO: (empty)

**`07-thesis/thesis.tex`** (3)

- [ ] `07-thesis/thesis.tex:17` TODO: ...
- [ ] `07-thesis/thesis.tex:36` TODO: confirm: UL's website does not say which department ISE belongs to
- [ ] `07-thesis/thesis.tex:40` TODO: month year

**`07-thesis/frontmatter/acknowledgement.tex`** (1)

- [ ] `07-thesis/frontmatter/acknowledgement.tex:2` TODO: acknowledgements

**`07-thesis/frontmatter/declaration.tex`** (2)

- [ ] `07-thesis/frontmatter/declaration.tex:2` TODO: UL declaration of originality: use the wording your programme handbook requires.
- [ ] `07-thesis/frontmatter/declaration.tex:5` TODO: Your declaration of AI use, in your own words (Chris, 10/11/2026: ``just declare and be upfront''). Facts to draw on: AI-USE-LOG.md at the repo root --- tools, dates, what AI did (code, search scripts, screening suggesti…

**`07-thesis/chapters/1-introduction.tex`** (12)

- [ ] `07-thesis/chapters/1-introduction.tex:30` TODO: [Eoin, 05/12] QK-norm's small-model benefit is not unestablished: \citet{henry2020} introduced it in models of 31--48M parameters (Table~1; four of the five language pairs are $\sim$48M) and report +0.928 BLEU on average…
- [ ] `07-thesis/chapters/1-introduction.tex:77` TODO: [05/12] Check this sentence against \citet{wortsman2024}: their Fig.~1--2 sweep the learning rate with and without qk-layernorm, all else fixed (z-loss 1e-4 on by default, Sec.~2.1), and Fig.~7/E.2 scale depth and width …
- [ ] `07-thesis/chapters/1-introduction.tex:84` TODO: The CS6513 intro argued that the two literatures ``disagree at effectively the same scale''. \citet{slmtradeoffs} tests only RoPE (not RMSNorm or grouped-query attention), on $\sim$430K-parameter character-level models t…
- [ ] `07-thesis/chapters/1-introduction.tex:96` TODO: choose and word
- [ ] `07-thesis/chapters/1-introduction.tex:116` TODO: keep this wording, or switch to the ``how'' rewrite in protocol.md \S1; explain any change since the proposal
- [ ] `07-thesis/chapters/1-introduction.tex:124` TODO: (empty)
- [ ] `07-thesis/chapters/1-introduction.tex:125` TODO: (empty)
- [ ] `07-thesis/chapters/1-introduction.tex:126` TODO: (empty)
- [ ] `07-thesis/chapters/1-introduction.tex:129` TODO: [Eoin, 05/12] Motivate H3 with \citet[\S3.2.3, Fig.~7]{wortsman2024}: ``scaling depth increases LR sensitivity at a faster rate than scaling width''. Caveats they state: depth scaled at width 512, width scaled at 6 layer…
- [ ] `07-thesis/chapters/1-introduction.tex:137` TODO: e.g.\ isolated, dense learning-rate characterisation of QK-norm at $<$100M; threshold learning rate vs depth; laptop-reproducible, public, fully logged apparatus; scripted and logged literature review. Match Chapter~\ref…
- [ ] `07-thesis/chapters/1-introduction.tex:143` TODO: caption
- [ ] `07-thesis/chapters/1-introduction.tex:153` WRITE: one paragraph

**`07-thesis/chapters/2-literature-review.tex`** (30)

- [ ] `07-thesis/chapters/2-literature-review.tex:15` WRITE: 1 paragraph: what this chapter does (how the review was done, what the literature says, where the gap is). Structure follows the review questions RQ-L1 to RQ-L4.
- [ ] `07-thesis/chapters/2-literature-review.tex:22` WRITE: reproducibility, defensibility in the viva, the domain is small enough to enumerate
- [ ] `07-thesis/chapters/2-literature-review.tex:30` TODO: run the spot-check (top 50) and log it, or drop it from the protocol
- [ ] `07-thesis/chapters/2-literature-review.tex:31` TODO: one line each on why it is a seed
- [ ] `07-thesis/chapters/2-literature-review.tex:34` TODO: the strings use US spelling only (``normalization''): check whether OpenAlex/arXiv match ``normalisation'', and add British spellings if not
- [ ] `07-thesis/chapters/2-literature-review.tex:69` TODO: if screening stops below some rank, that is a criterion: say so here and in the deviations log
- [ ] `07-thesis/chapters/2-literature-review.tex:73` WRITE: why this level of use is defensible
- [ ] `07-thesis/chapters/2-literature-review.tex:74` TODO: agreement between your decisions and the AI pass, once screened; findings from the screened LLM-for-review set (243 records)
- [ ] `07-thesis/chapters/2-literature-review.tex:83` TODO: fill the pending rows after screening; consider a PRISMA-style diagram
- [ ] `07-thesis/chapters/2-literature-review.tex:92` TODO: (empty)
- [ ] `07-thesis/chapters/2-literature-review.tex:92` TODO: (empty)
- [ ] `07-thesis/chapters/2-literature-review.tex:93` TODO: (empty)
- [ ] `07-thesis/chapters/2-literature-review.tex:93` TODO: (empty)
- [ ] `07-thesis/chapters/2-literature-review.tex:94` TODO: (empty)
- [ ] `07-thesis/chapters/2-literature-review.tex:100` TODO: caption in your words; say what the reader should see (seed clusters, the titans in the middle)
- [ ] `07-thesis/chapters/2-literature-review.tex:106` TODO: caption
- [ ] `07-thesis/chapters/2-literature-review.tex:112` TODO: name the others you want: Adam, ViT, BatchNorm/LayerNorm, \ldots
- [ ] `07-thesis/chapters/2-literature-review.tex:113` TODO: snowball iteration 2: from which includes (suggest the \texttt{*} ones), and whether it reached saturation
- [ ] `07-thesis/chapters/2-literature-review.tex:134` TODO: add to bib
- [ ] `07-thesis/chapters/2-literature-review.tex:136` TODO: which variant this thesis uses and why (Section~\ref{sec:qknorm-impl})
- [ ] `07-thesis/chapters/2-literature-review.tex:137` WRITE: synthesis: RQ-L1 -- at what scales has it been evaluated?
- [ ] `07-thesis/chapters/2-literature-review.tex:157` TODO: [Eoin, 05/12] Neither \citet{sun_massive} nor \citet{attnsink} tests QK-norm. Either find a source that tests QK-norm against massive activations / sinks (screening), or say the link is untested.
- [ ] `07-thesis/chapters/2-literature-review.tex:164` WRITE: synthesis: RQ-L4 -- do the explanations agree? which metrics follow (max logit, entropy, kurtosis are logged)
- [ ] `07-thesis/chapters/2-literature-review.tex:179` TODO: [Eoin, 05/12] Say whether NormFormer stays in this section, as an indirect effect only (see bullet).
- [ ] `07-thesis/chapters/2-literature-review.tex:187` TODO: say which of these conditions this study tests (Section~\ref{sec:design})
- [ ] `07-thesis/chapters/2-literature-review.tex:188` WRITE: synthesis: RQ-L3 -- how (if at all) does each study isolate QK-norm?
- [ ] `07-thesis/chapters/2-literature-review.tex:218` TODO: [05/12] \citet{wortsman2024} do sweep the learning rate with and without qk-layernorm, all else fixed (z-loss on by default), so ``neither runs the isolated learning-rate experiment'' needs narrowing: say what is missing…
- [ ] `07-thesis/chapters/2-literature-review.tex:229` WRITE: synthesis: RQ-L2 -- what is known about dependence on learning rate, depth and size
- [ ] `07-thesis/chapters/2-literature-review.tex:236` TODO: table: one row per \texttt{*} paper -- scale, QK-norm isolated?, learning-rate points, depth varied?, $\mu$P? -- and two sentences on how this study differs (from the extraction table)
- [ ] `07-thesis/chapters/2-literature-review.tex:237` WRITE: closing paragraph: the gap, stated once, leading into the method

**`07-thesis/chapters/3-method.tex`** (41)

- [ ] `07-thesis/chapters/3-method.tex:19` TODO: N
- [ ] `07-thesis/chapters/3-method.tex:23` TODO: confirm and word
- [ ] `07-thesis/chapters/3-method.tex:26` TODO: conditions compared: QK-norm alone vs nothing; or add a soft-capping arm, as in \citet{rybakov2024methods} -- say why or why not
- [ ] `07-thesis/chapters/3-method.tex:31` TODO: caption
- [ ] `07-thesis/chapters/3-method.tex:47` WRITE: small and readable; one place to change; QK-off is upstream bit for bit
- [ ] `07-thesis/chapters/3-method.tex:49` TODO: decide: smaller TinyStories tokeniser, or report non-embedding parameters (and which count the ``$<$100M'' refers to)
- [ ] `07-thesis/chapters/3-method.tex:51` TODO: confirm in the pre-registration
- [ ] `07-thesis/chapters/3-method.tex:57` TODO: caption
- [ ] `07-thesis/chapters/3-method.tex:80` TODO: check notation; put in your words
- [ ] `07-thesis/chapters/3-method.tex:86` TODO: confirm the variant vs L2 + learnable scale \citep{henry2020} and RMSNorm \citep{olmo2}, and say why
- [ ] `07-thesis/chapters/3-method.tex:106` TODO: (empty)
- [ ] `07-thesis/chapters/3-method.tex:107` TODO: (empty)
- [ ] `07-thesis/chapters/3-method.tex:108` TODO: (empty)
- [ ] `07-thesis/chapters/3-method.tex:109` TODO: (empty)
- [ ] `07-thesis/chapters/3-method.tex:110` TODO: from the pilot
- [ ] `07-thesis/chapters/3-method.tex:114` TODO: set from the pilot
- [ ] `07-thesis/chapters/3-method.tex:115` TODO: (empty)
- [ ] `07-thesis/chapters/3-method.tex:126` TODO: e.g.\ loss NaN/inf, or final loss above the initial loss.
- [ ] `07-thesis/chapters/3-method.tex:127` TODO: e.g.\ largest grid learning rate at which all seeds finish without diverging
- [ ] `07-thesis/chapters/3-method.tex:128` TODO: range $[a,b]$; check the formula against the paper's PDF
- [ ] `07-thesis/chapters/3-method.tex:129` TODO: e.g.\ lowest learning rate at which QK-off diverges (or is worse by $>X$) and QK-on does not
- [ ] `07-thesis/chapters/3-method.tex:130` TODO: steps to reach validation loss $L^*$
- [ ] `07-thesis/chapters/3-method.tex:138` TODO: all cells: yours, before the main sweep
- [ ] `07-thesis/chapters/3-method.tex:142` TODO: (empty)
- [ ] `07-thesis/chapters/3-method.tex:142` TODO: (empty)
- [ ] `07-thesis/chapters/3-method.tex:142` TODO: (empty)
- [ ] `07-thesis/chapters/3-method.tex:143` TODO: (empty)
- [ ] `07-thesis/chapters/3-method.tex:143` TODO: (empty)
- [ ] `07-thesis/chapters/3-method.tex:143` TODO: (empty)
- [ ] `07-thesis/chapters/3-method.tex:144` TODO: (empty)
- [ ] `07-thesis/chapters/3-method.tex:144` TODO: (empty)
- [ ] `07-thesis/chapters/3-method.tex:144` TODO: (empty)
- [ ] `07-thesis/chapters/3-method.tex:145` TODO: (empty)
- [ ] `07-thesis/chapters/3-method.tex:155` TODO: statistical test, or descriptive with seed spread (and why)
- [ ] `07-thesis/chapters/3-method.tex:169` TODO: caption
- [ ] `07-thesis/chapters/3-method.tex:175` TODO: caption
- [ ] `07-thesis/chapters/3-method.tex:189` TODO: no CI (single developer, one laptop): say why that is acceptable
- [ ] `07-thesis/chapters/3-method.tex:196` WRITE: your argument
- [ ] `07-thesis/chapters/3-method.tex:200` TODO: total for the main sweep; energy estimate needs a power figure for the laptop
- [ ] `07-thesis/chapters/3-method.tex:203` TODO: ACM wording is from memory: acm.org blocked automated access, so check it before submission
- [ ] `07-thesis/chapters/3-method.tex:204` TODO: repository licence

**`07-thesis/chapters/4-results.tex`** (17)

- [ ] `07-thesis/chapters/4-results.tex:10` WRITE: 1 paragraph: what was run (grid, number of runs, compute used), then the order: pre-registered results per hypothesis, then exploratory.
- [ ] `07-thesis/chapters/4-results.tex:15` TODO: main sweep: number of runs, completed / diverged / stopped, total wall time (from \path{runs/index.csv})
- [ ] `07-thesis/chapters/4-results.tex:17` TODO: any deviation from the pre-registration (amendments table)
- [ ] `07-thesis/chapters/4-results.tex:23` TODO: figure: final val loss vs LR (log axis), QK on/off, one panel per depth, seeds as points
- [ ] `07-thesis/chapters/4-results.tex:24` TODO: on/off difference at the lowest vs highest LRs, against the H1 criterion
- [ ] `07-thesis/chapters/4-results.tex:25` WRITE: supported / not supported, by the pre-registered criterion; compare with your prediction
- [ ] `07-thesis/chapters/4-results.tex:31` TODO: table: max stable LR (on, off) and LR-sensitivity (on, off) per depth, with seed spread
- [ ] `07-thesis/chapters/4-results.tex:32` TODO: divergence counts per cell
- [ ] `07-thesis/chapters/4-results.tex:33` WRITE: verdict vs criterion and prediction
- [ ] `07-thesis/chapters/4-results.tex:39` TODO: figure: threshold LR vs depth
- [ ] `07-thesis/chapters/4-results.tex:40` WRITE: verdict vs criterion and prediction
- [ ] `07-thesis/chapters/4-results.tex:46` TODO: max attention logit, attention entropy, activation kurtosis over training, QK on/off, at LRs either side of the threshold
- [ ] `07-thesis/chapters/4-results.tex:47` TODO: does the QK-off max logit grow before the loss diverges? (the mechanism prediction)
- [ ] `07-thesis/chapters/4-results.tex:53` TODO: decide whether this stays here, moves to an appendix, or becomes a "pilot" section in the method
- [ ] `07-thesis/chapters/4-results.tex:82` WRITE: interpretation; keep it hedged (one seed, one config)
- [ ] `07-thesis/chapters/4-results.tex:89` TODO: caption in your words
- [ ] `07-thesis/chapters/4-results.tex:108` WRITE: interpretation

**`07-thesis/chapters/5-discussion.tex`** (15)

- [ ] `07-thesis/chapters/5-discussion.tex:13` WRITE: RQ1: does isolated QK-norm improve convergence and raise the max stable LR at $<$100M?
- [ ] `07-thesis/chapters/5-discussion.tex:14` WRITE: RQ2: at what LR does it become necessary?
- [ ] `07-thesis/chapters/5-discussion.tex:15` WRITE: RQ3: how does the threshold move with depth?
- [ ] `07-thesis/chapters/5-discussion.tex:16` WRITE: against the literature: agree or disagree with \citet{wortsman2024}, \citet{rybakov2024methods}, \citet{imu1}, \citet{slmtradeoffs}, and why
- [ ] `07-thesis/chapters/5-discussion.tex:17` WRITE: the mechanism: what the logit/weight results say (QK-norm leaves the weights growing but bounds the logits)
- [ ] `07-thesis/chapters/5-discussion.tex:23` WRITE: the rule, if the results support one
- [ ] `07-thesis/chapters/5-discussion.tex:30` TODO: seed count enough?
- [ ] `07-thesis/chapters/5-discussion.tex:31` TODO: sensitivity of the conclusions to these choices?
- [ ] `07-thesis/chapters/5-discussion.tex:32` TODO: which of these limit the claim most
- [ ] `07-thesis/chapters/5-discussion.tex:33` TODO: descriptive vs statistical
- [ ] `07-thesis/chapters/5-discussion.tex:34` TODO: how you mitigated it
- [ ] `07-thesis/chapters/5-discussion.tex:40` TODO: per the tokeniser decision
- [ ] `07-thesis/chapters/5-discussion.tex:41` TODO: numbers
- [ ] `07-thesis/chapters/5-discussion.tex:42` TODO: per the conditions decision
- [ ] `07-thesis/chapters/5-discussion.tex:48` WRITE: short and yours

**`07-thesis/chapters/6-conclusion.tex`** (6)

- [ ] `07-thesis/chapters/6-conclusion.tex:11` WRITE: the problem, what was done, in 1 paragraph
- [ ] `07-thesis/chapters/6-conclusion.tex:16` WRITE: one or two sentences
- [ ] `07-thesis/chapters/6-conclusion.tex:17` WRITE: (empty)
- [ ] `07-thesis/chapters/6-conclusion.tex:18` WRITE: (empty)
- [ ] `07-thesis/chapters/6-conclusion.tex:23` TODO: e.g.\ a dense, isolated LR characterisation of QK-norm at $<$100M; the threshold LR vs depth; a laptop-reproducible apparatus with every run logged and public; a scripted, logged literature review
- [ ] `07-thesis/chapters/6-conclusion.tex:28` TODO: keep the ones the results justify

**`07-thesis/chapters/A-reproducibility.tex`** (3)

- [ ] `07-thesis/chapters/A-reproducibility.tex:11` TODO: tag the submitted commit and give its SHA here
- [ ] `07-thesis/chapters/A-reproducibility.tex:13` TODO: SHA, date
- [ ] `07-thesis/chapters/A-reproducibility.tex:47` TODO: the sweep driver / configuration for the main grid, once written
<!-- markers:end -->
