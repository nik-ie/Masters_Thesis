# Thesis timeline

*Skeleton, 28/10/2026. Supervisor: "timeline up to me". Interim and final deadlines aren't
known yet, so get them from the handbook / supervisor, then fill in the dates.*

## Fixed dates (to find out)

| Milestone | Date | Source |
|---|---|---|
| **Interim report**, 20% of the block grade, 3,000–4,500 words, PDF | **1 December 2026** | supervisor, Nov 2026; brief `interim-brief.md` |
| Thesis submission | TBC | programme office |
| Viva / presentation | TBC | programme office |

## Plan

| Phase | What "done" means | Status | Target |
|---|---|---|---|
| Organise project | `thesis/` repo, git | ✅ 28/10 | |
| Lit: protocol | `02-literature/protocol.md` reviewed and owned | draft ✅ | `[ ]` |
| Lit: survey + snowball round 1 | screening decisions made in `screening.csv` | AI first pass ✅, your decisions pending | 18 Dec 2026 |
| Lit: snowball round 2 | from all iteration-1 includes (decided 08/12) | not started | 10 Jan 2027 |
| Lit: extraction table | full-text read of includes, "how mine differs" for each `*` | not started | 10 Jan 2027 |
| Revisit research questions | after extraction | | 15 Jan 2027 |
| Tech spike | nanoGPT + TinyStories on MPS, run logging | ✅ 28/10 (smoke tests only) | |
| Writing framework | LaTeX thesis skeleton (`07-thesis/`), bibliography, Zotero | ✅ skeleton 10/11; Zotero + Overleaf yours | |
| Pre-registration | `06-experiments/preregistration.md` decisions filled + committed | draft ✅; design choices decided 08/12 | 23 Dec 2026 |
| Pilot | time one full-size run; fix per-run budget | | 15 Dec 2026 |
| Mechanism logging | attention-logit / entropy / kurtosis hooks | ✅ built + tested 10/11; which to use is a pre-reg decision | |
| Main sweep | QK on/off × LR grid × depth × seeds | | 17 Jan 2027 |
| Analysis + write-up | first full draft | | 14 Feb 2027 (feedback + buffer to 14 Mar 2027) |

## Run-up to the interim (1 Dec) — suggestion only, the dates are your call

Interim content (supervisor): what you've done so far, what you're planning, and results so far
(no conclusions expected). Facts to draw on: `interim-report-inputs.md`.

| Week | Suggested focus |
|---|---|
| 10–16 Nov | Screening decisions in `screening.csv` (237 + 243 records); pick the snowball round-2 seeds |
| 17–23 Nov | Full-text read + extraction table for the `*` papers first; fill the pre-registration decisions and commit it |
| 24–30 Nov | One pilot run at full size (timing → per-run budget); write the interim; send it to Chris/Eoin a few days early |

## Next meeting

Open actions from all meetings are listed at the top of `meeting-notes-todo.md`.

- [ ] survey for lit done (screening decisions); `search/paper-attributes.csv` can set the order
- [x] started on snowball (round 1 done; flow table in protocol.md section 7)
- [x] timeline (this file, with dates)
- [x] tech spike: done early, discussed 12/11 (large-logit probe follow-up in `06-experiments/analysis/`)
- [ ] predictions written into the pre-registration (12/11)
- [ ] send anything for him to read **early**, e.g. `protocol.md`
