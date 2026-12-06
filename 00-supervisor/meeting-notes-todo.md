# Supervisor meetings: notes and actions

Newest first. Each meeting's notes are copied **verbatim** from Cormac's notes. The status tables
under them track what has been done. Supervisors: Chris Exton, Eoin O'Brien.

## Open actions (all meetings)

These need you. Anything Claude can do has been done (see the status tables).

| Action | From | Where |
|---|---|---|
| **Write the interim report (due 1 Dec, 20% of the block grade)** | Meeting 2, brief | Brief: `interim-brief.md`. Notes per section: `interim-report-inputs.md` |
| Ethics section: write it (approval confirmed not needed, 27/11) | Meeting 4 | `interim-author-notes.md` §12 |
| Mention the SLR / snowballing scripts in the lit review | Meeting 4 | Script list: `interim-report-inputs.md` §5 |
| Decide whether the weight plot goes in the interim / gets pre-registered | Meeting 4 | `06-experiments/analysis/README.md` → `weight_plot.py` |
| Title/abstract screening decisions: 0 of 480 done | Meeting 1 | `02-literature/search/screening.csv` (order by `02-literature/search/paper-attributes.csv` if useful) |
| Review the ranking method (`tools/rank.py`, 27/11), then screen top-down | Meeting 3 | `02-literature/ranking.md`, `search/screening-ranked.csv` |
| Extraction-table annotations: claim, question asked, `*`, how mine differs | Meeting 1, Eoin's email | `02-literature/extraction-table.csv` |
| Cite Rybakov et al. (2024) in the intro and say which variant this study tests | Meeting 3 | `\todo` in `07-thesis/chapters/1-introduction.tex` |
| Write predictions ("what I think will happen") for H1–H3 before the main runs | Meeting 1, Meeting 3 | `06-experiments/preregistration.md` → Predictions |
| Fill the other pre-registration decisions, incl. whether to add a softmax-capping arm | Meeting 1, Meeting 3 | `06-experiments/preregistration.md` |
| Revise the intro; revisit the RQs after reading ("how", not "if") | Meeting 1, Eoin's email | `07-thesis/chapters/1-introduction.tex` |
| Decide whether to take the large-logit probe further (more seeds, more checkpoints) | Meeting 3 | `06-experiments/analysis/README.md` |
| Install Zotero + Better BibTeX, import the bib; upload `07-thesis/` to Overleaf if wanted | Eoin's email | `07-thesis/README.md` |
| Forward Chris's AI-use approval to Eoin | Meeting 2 | `AI-USE-LOG.md` |
| Send things to read early | Meeting 1 | |
| Act on Eoin's interim review (rewrite gap, H3 motivation, timeline dates, risk L/I, rewrite scaffold text) | Eoin's review email | table under that email below |

---

## Eoin O'Brien: interim review email (received by 05/12/2026)

> Hi Cormac,
>
> First things first, definitely include a risk register, dated timeline, progress table vs the plan, and a note on where the screening for the lit review and pre-registration stand.
>
> Addressing the TODOs will clear up most of the problems with the draft as-is, like missing sections and so on.
>
> There are some citation issues worth cleaning up or clarifying before submission:
>
> - §2.4: neither Sun et al. nor Gu et al. tests QK-norm. Are you sure you have the right citations there?
> - IMU-1: Check whether QK-norm was ablated in isolation or alongside the other elements you mention. The wording in the draft is a little ambiguous as to whether they were "alongside" in the sense of being in the same paper or the same experimental step. I don't see seeds or error bars in the paper though, so definitely critique it along those lines. Looks like a single run.
> - Bhatti: the RoPE result comes from models of about 430K parameters on TinyShakespeare, not "up to ~9M". The 9M model is from a different experiment, I think?
> - Zhai et al.: they report high gradient norms, not vanishing ones. Wortsman et al. doesn't support this either (from my most recent skim, at any rate).
> - NormFormer: it addresses gradient-magnitude mismatch, so it isn't (strictly speaking) a logit-control method. Worth clarifying that it's an indirect effect, not the primary motivation for its use.
> - Gap framing: Henry et al. (2020) showed QK-norm helping at about 48M parameters, in NMT. Acknowledge this rather than saying the small-model benefit is unestablished, and/or constrain/reference your definition of what counts as a small model.
> - H3: Wortsman et al. find that depth raises LR sensitivity faster than width does (with caveats). That's directly relevant to H3 and worth citing to motivate it.
>
> On the GenAI declaration, the AI-use log says no report prose was AI-written, but some the chapter bullets were Claude-drafted according to the file headers. Rewrite any of the generated prose that remains (or declare that use).
>
> Best regards,
> Eoin

| Point | Status (05/12) | Yours to do |
|---|---|---|
| Risk register | table in interim §11 | likelihood / impact |
| Dated timeline | table in interim §14 | fill target dates |
| Progress table vs plan | added to interim §9 (from `timeline.md`) | the candid account |
| Screening / pre-reg status note | facts added to interim §9 | when each will be done |
| §2.4 Sun / Gu | confirmed: neither tests QK-norm; claim narrowed, unsupported sentence removed | find a source or say the link is untested |
| IMU-1 | confirmed isolated (Table 5, AdamW + z-loss baseline); wording fixed; no seeds/error bars noted | the critique |
| Bhatti | confirmed ~430K, Tiny Shakespeare; 9M = WikiText-2, no technique test; fixed | restate or drop the "tension" (decision 4) |
| Zhai / Wortsman gradients | confirmed; "vanishing" removed (Ch1, Ch2) | — |
| NormFormer | confirmed (gradient mismatch; only FP16 q·k overflow remark, §4.1); fixed | keep it in §2.5 or not |
| Gap / Henry | confirmed 31–48M; also Wortsman sweeps LR with/without qk-layernorm | decision 4b; rewrite gap |
| H3 / Wortsman depth | confirmed §3.2.3, Fig. 7, with caveats | cite it in your H3 motivation |
| GenAI declaration | log Scope corrected; statements in drafts fixed | rewrite scaffold text or declare it |

---

## Meeting 4: 26/11/2026

*Copied verbatim from Cormac's notes, 27/11/2026.*

Add a image of the references graph
Make sure to mention your slr and snowballing scripts in your literature review, helps in defence and review

Put somehitng into the ethical section, even if it’s nothing. A quick check for a llm ethics boilerplate is warranted

Interesting to plot the logits and their weights, visualise if most weights are exploding 

**Status 27/11/2026:**

| Item | Status |
|---|---|
| Image of the references graph | ✅ `07-thesis/figures/citation-graph.pdf` / `.png` (same data and layout as the interactive map; seeds labelled). Script: `02-literature/tools/citation_figure.py` |
| Mention the SLR and snowballing scripts in the lit review | Script list, what each does, and the re-run commands gathered in `interim-report-inputs.md` §5. **Wording is yours** |
| Ethics section, LLM-ethics boilerplate check | Facts gathered in `interim-report-inputs.md` §12: no human participants or personal data; UL S&E REC contact; dataset/code licences; GenAI use and its declaration. **Whether UL needs any form, and the text, are yours** |
| Plot logits and their weights: are most weights exploding? | ✅ `06-experiments/analysis/weight_plot.py`, figure `analysis/figures/logits-weights.png`. At LR 0.1 most W_q/W_k entries grow (9–23× init norm, 72–98% of entries beyond 3 init stds), spread across the matrix rather than a few weights. QK-on weights grow just as much; the norm keeps the logits at 14–20. Details: `06-experiments/analysis/README.md`. **Interpretation is yours** |

---

## Meeting 3: 12/11/2026

*Copied verbatim from Cormac's notes, 12/11/2026.*

The 31000 logit value, what does it do? What happens if you knock it out? What is the next highest value in that logit?
- may not be relevant to my paper, but I would like to investigate

How to pick a paper from the domain?
- Impact factor, ieee relevance
- Other proxy is citation count (weak)

Perhaps create a table of each paper with columns of various attributes, then stack rank

Literature review is very good

Take a look at the 2100 domain papers, its incredible likely thats it a graph of citations.
Get Claude to plot whats being cited by others papers.
Also highlight the seed papers in said plot.

There is a missing citation (perhaps wortsman)
Ribacov (whether the qk norm is softmax plus nothing or plus softmax capping or plus baseline qk-norm)

Look into preregistration hypothesis,
Preregister on what you think will happen
—> helps in defence

**Status 12/11/2026:**

| Item | Status |
|---|---|
| The ~31,000 logit: what it does, knock it out, next-highest value | ✅ Probe script + results: `06-experiments/analysis/README.md`. The logged re-run gives 28,708. The next-highest logit in the same row is 26,420, and the whole layer is scaled up (90th percentile ~5,300). At that size softmax is a hard argmax (99% of rows one-hot). Knocking out the max changes the loss by 0.0000, because attention moves to the next key. Two new runs logged (`runs/20261112-*_probe-*`). **Whether to take it further is yours** |
| Rank papers by attributes | Table ✅ `02-literature/search/paper-attributes.csv`: venue, venue type, total and influential citations (Semantic Scholar), cited by / cites within the corpus, seed flag, screening stage. Sorted by in-corpus citations. **Ranking rule is yours**; impact factor / venue rank isn't available from an API, so `venue_rank` is left for you |
| Citation graph of the ~2,100 papers, seeds highlighted | ✅ Interactive map: `02-literature/citation-map.html` ([online copy](https://claude.ai/artifact/LPySZwifmESNSMHSWXJFZ8), private). 1,968 of 2,127 papers are linked by 14,392 in-corpus citations, so it is indeed one connected citation graph. Built by `tools/citation_graph.py` + `tools/citation_map.py` |
| Missing citation (Wortsman / Rybakov) | Wortsman: already cited in the thesis intro at the two places the CS6513 draft named him without a citation. Rybakov et al. 2024 (a seed, already in `references.bib`) is not cited in the intro: `\todo` added where the alternatives are discussed. Pre-registration gets a "conditions compared" row (QK-norm alone vs + softmax capping). **Wording and decision are yours** |
| Pre-register what you think will happen | "Predictions" section added to `06-experiments/preregistration.md`, empty. **Predictions are yours** |

---

## Meeting 2: 10/11/2026

*Copied verbatim from Cormac's notes, 10/11/2026.*

Interim report, find out dates
- December 1st @ 20%

Review work, patch bullet holes
- what have you done so far
- what are you planning to do
- wont have anything for conclusions, but what you have so far

- toss in some tests for the project
- snapshot tests

- check ai perms for ul papers

**Status 10/11/2026:**

| Item | Status |
|---|---|
| Interim date | ✅ 1 Dec in `timeline.md`. "@ 20%" = 20% of the block grade (brief, 27/11) |
| What's done / planned / have so far | ✅ Fact sheet `interim-report-inputs.md` (no prose). **Report is yours** |
| Tests, snapshot tests | ✅ `06-experiments/tests/` (33 tests) |
| AI permissions for UL | ✅ Chris approved 10/11; UL policy summarised in `AI-USE-LOG.md` |

---

## Eoin O'Brien: email after meeting 1 (date not recorded)

*Copied verbatim, 10/11/2026.*

For next time (not that these have to be fully finished by then):

- A one-page (or less) protocol for your lit review plus one snowballing iteration.
- The start of your bibliography/extraction table with papers, RQs and your annotation for what the paper is claiming.
- Revised intro (probably iterative as you research, read and synthesise) with RQs plus hypotheses for each.
- Framework set up with LaTeX/Overleaf for writing, Zotero/EndNote/Bibtex etc for citations/bibliography, and a GitHub repo for experimental code and results.
- A technical spike in the repo (time-boxed) to get something running, e.g. getting nanoGPT running on your target dataset and/or setting up the metrics/measurements you'll need.

Resources:

- Wohlin's snowballing paper: https://dl.acm.org/doi/10.1145/2601248.2601268
- SLR GitBook: https://drshahizan.gitbook.io/slr
- UNC Writing Centre guide to Latin abbreviations: https://writingcenter.unc.edu/tips-and-tools/latin-terms-and-abbreviations/

**Status 10/11/2026:**

| Item | Status |
|---|---|
| One-page protocol + one snowball iteration | ✅ `02-literature/protocol-one-page.md/.pdf`; iteration 1 done 28/10 |
| Bibliography / extraction table | ✅ 65-entry `07-thesis/references.bib`, `bibkey` column. **Your annotations (claims, RQs asked) pending** |
| Revised intro with RQs + hypotheses | Skeleton ✅ `07-thesis/chapters/1-introduction.tex` (your CS6513 intro + RQ/H table). **Revision is yours; map each H to its RQ** |
| LaTeX/Overleaf, Zotero, repo | LaTeX ✅ `07-thesis/`; repo ✅ (git.nik.ie, not GitHub). **Zotero install/import and Overleaf upload are yours** |
| Technical spike + metrics | ✅ spike 28/10; attention metrics 10/11 |

---

## Meeting 1: date not recorded (notes copied 28/10/2026)

*Copied verbatim from Cormac's notes.*

SLR
MLR

Zotero
Endnote
Better bib tex/text/tec

Paired down sir protocol

- review question
- seed set
- search strings
— archive, google scholar
- snowballing
— what did these guys cite? So on so forth
—  can have criteria for exclusion,
— probably nothing useful on qknorm pre 2020, can haver a cut off from before that,
— same goes for Attention is all you need

- extraction table
— here's a "roper paper",
—— what claim, what questions were asked,
- what questions are people asking across the literature,
— is there anything similar to my research question? Put an Asterix on it
— how does my question differentiate from theirs?
— maybe im asked for a small model but theyre asking for a large one, maybe its a cost difference
— if you do find something similar, make sure you can give two sentences on why your paper is different

- in an interview, can defend your lit review by saying
— this is how I found these papers,
— this is how

Semantic scholar
Some automated tooling
If you want to use llms for paper search, find a paper that backs up the tactic

Based on what you read/find, review if you want to update/change any of your questions.

How to ask questions that give you the scope that you want,
Ask how not if

Because theres an experimental component, you could find an interesting surprise during the experiment.
Pre register hypothesis
You have a question 1, and then you will have an answer 1 (or a set?)

i.e. does this happen? If so? Does this hold?

Whenever you do an experimental run, log it: learning rate, size, epochs, dataset, so on so forth
- make sure you are never in the situation where you are reviewing your work and you cant remember how you came to a result
- get into a habit of documenting experimental runs
- perhaps automate it in a nice json/yaml format, with commit SHAs?

"Technical spike", a day to get tech stuff set up.
- nanogpt, tiny stories, etc
- get a scaffold setup

Get dates for due interims and so on

Goal for next day:
- survey for lit done
- started on snowball
- timeline up to me
- maybe I want to do tech spike later/earlier
— chat about that the next day
- if theres something I want him to read, send it onto him (early)

**Status (as of 12/11/2026):**

| Item | Status |
|---|---|
| Pared-down SLR protocol: review questions, seeds, search strings, exclusion criteria, pre-2020 cut-off | ✅ `02-literature/protocol.md` (+ one-page version) |
| Search arXiv / Google Scholar | arXiv ✅. Google Scholar not used (no API; scraping breaks its terms). OpenAlex and Semantic Scholar used instead (`search-log.csv`) |
| Snowballing | ✅ Iteration 1 for all 6 seeds. Iteration 2 waits on screening |
| Extraction table (claim, question, `*`, how mine differs) | Template ✅ `extraction-table.csv`. **Annotations are yours** |
| "This is how I found these papers" | ✅ `protocol.md` §7 flow + `search-log.csv` |
| Paper backing LLM-assisted search | ✅ `protocol.md` §9 |
| Review/update RQs after reading; ask "how" not "if" | Suggested rewrite in `protocol.md` §1. **Yours, after extraction** |
| Pre-register hypotheses | Draft ✅ `06-experiments/preregistration.md`. **Decisions yours** |
| Log every run with commit SHA | ✅ `06-experiments/run.py` → `runs/index.csv` |
| Technical spike (nanoGPT, TinyStories) | ✅ 28/10 |
| Interim dates | ✅ 1 Dec (meeting 2) |
| Goals: survey done / snowball started / timeline | Screening **not started**; snowball ✅; timeline ✅ `timeline.md` |
