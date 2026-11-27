# 02-literature

| File | What |
|---|---|
| `protocol.md` | **Start here.** Review questions, seeds, search strings, criteria, snowballing, flow counts, LLM-use justification |
| `search/search-log.csv` | Every search and snowball step that was run: date, source, exact query, hit count |
| `search/screening.csv` | All 2,127 de-duplicated records. Fill the `decision` (include/exclude/maybe) and `reason` columns. `ai_proposal` is Claude's first-pass suggestion only |
| `search/results/*.csv` | Raw results, one file per search / snowball step |
| `extraction-table.csv` | One row per proposed include. Bibliographic columns + `bibkey` (the `\cite` key) prefilled; the rest is for your full-text reading |
| `protocol-one-page.md` | One-page summary of `protocol.md` (for supervisors) |
| `../07-thesis/references.bib` | The bibliography (moved to the thesis folder 10/11/2026): CS6513 references + every extraction-table paper. Import into Zotero |
| `ranking.md` | How the screening set is ranked (6 methods, weights, checks). `search/screening-ranked.csv` is the ranked sheet to screen from |
| `search/paper-attributes.csv` | One row per paper: venue, citation counts, cited by / cites within the corpus, seed flag, screening stage. For ranking papers (`venue_rank` column is yours) |
| `search/citation-edges.csv` | Who cites whom inside the corpus (from Semantic Scholar + the snowball searches) |
| `citation-map.html` | Interactive map of those citations, seeds highlighted. Open in a browser |
| `citation-check.md` | Errors found in the CS6513 paper's references |
| `qknorm-research-findings.md` | Earlier (July/Aug) prior-art notes |
| `tools/` | Scripts (Python stdlib only, no installs) |

## Re-running

```sh
cd 02-literature
python3 tools/search.py openalex '"qk-norm"|"query-key normalization"' --out S1-openalex-qknorm
python3 tools/search.py arxiv 'abs:"qk norm"' --out A1-arxiv-qknorm
python3 tools/s2.py refs 2309.14322 --out snowball-back-wortsman2024     # backward snowball
python3 tools/s2.py cites 2309.14322 --out snowball-fwd-wortsman2024     # forward snowball
python3 tools/merge.py          # rebuilds screening.csv, keeps your decisions
python3 tools/arxiv2bib.py key=2309.14322 >> ../07-thesis/references.bib
python3 tools/candidates2bib.py --write   # BibTeX + bibkey for new extraction-table rows
python3 tools/citation_graph.py           # paper-attributes.csv + citation-edges.csv (re-run after merge.py)
python3 tools/rank.py                     # search/screening-ranked.csv (screening order; see ranking.md)
python3 tools/rank.py --save              # copy decisions from the ranked sheet back into screening.csv
../06-experiments/.venv/bin/python tools/citation_figure.py   # 07-thesis/figures/citation-graph.pdf (needs matplotlib)
../06-experiments/.venv/bin/python tools/citation_map.py   # citation-map.html (needs numpy)
```

Raw API responses are cached in `search/.cache/` (git-ignored, 25 MB), so re-runs give the same
results. A snapshot of the cache as used for the thesis ships as `search/search-cache-2026-11-27.tar.gz`
(6.8 MB, 74 responses: searches 28/10/2026, reference lists 12/11/2026; no keys in it). Restore it with `tar -xzf search/search-cache-2026-11-27.tar.gz -C search`.

Semantic Scholar rate-limits unauthenticated use badly. A free key
(semanticscholar.org/product/api) set as `S2_API_KEY` fixes it.

## Zotero

1. Install Zotero + the **Better BibTeX** plugin.
2. File → Import → `07-thesis/references.bib`.
3. Better BibTeX → right-click the collection → Export → "Keep updated" → `07-thesis/references.bib`,
   so Zotero becomes the source of truth from then on. Better BibTeX keeps the imported citation
   keys, so `\citep{...}` in the thesis and the `bibkey` column stay valid. After this switch, add new
   papers through Zotero rather than by appending to the file (an auto-export would overwrite it).
