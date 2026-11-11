# Supervisor meeting notes / to-do

*Copied verbatim from Cormac's notes, 28/10/2026. Meeting date: [fill in].*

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

---

# Meeting 2 notes / to-do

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

**Status 10/11/2026:** interim date → `timeline.md`; facts for the report → `interim-report-inputs.md`;
tests → `06-experiments/tests/`; AI permission (Chris, 10/11) and UL policy → `AI-USE-LOG.md`.

---

# Eoin O'Brien — email after first meeting (earlier; date not recorded)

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
