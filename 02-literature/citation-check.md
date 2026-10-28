# Citation check — CS6513 paper references vs arXiv (28/10/2026)

The CS6513 paper (`03-cs6513-paper/draft.tex`) has several `[TO VERIFY]` references.
Checked against the arXiv API (the authors' own metadata). Mismatches found:

| Key | Paper says | arXiv record says |
|---|---|---|
| `henry2020` | A. Henry, **P. R. Dahl**, et al. | Henry, **Prudhvi Raj Dachapally**, Pawar, Chen |
| `imu1` | G. Grigorev **et al.** | **Single author:** George Grigorev |
| `sun_massive` | **ICML** 2024 | **COLM** 2024 |
| `mup` | 2022 (arXiv only) | **NeurIPS 2021** |
| `attnsink` | 2024, no venue / authors | **ICLR 2025** (Spotlight); Gu, Pang, Du, Liu, Zhang, Du, Wang, Lin |
| `olmo2` | 2025, arXiv | shorter version at **COLM 2025** |
| `slmtradeoffs` | title only, no authors | single author: Shivraj Singh Bhatti |
| `softcap` | Gemma 2 tech report, no arXiv id | arXiv:2408.00118 |
| `zloss` | PaLM, no arXiv id | arXiv:2204.02311 |

Venues still unconfirmed (arXiv has no comment; OpenAlex doesn't index these
conferences well; DBLP was rate-limiting): `wortsman2024` (ICLR 2024?),
`vit22b` (ICML 2023?), `cramming` (ICML 2023?), `zloss` (JMLR 2023?).
Check each on its OpenReview / PMLR / JMLR page before the thesis uses it.

All titles matched. All arXiv IDs resolved to the right paper.
