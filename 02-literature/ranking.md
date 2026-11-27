# Ranking the screening set

*Added 27/11/2026 (meeting 3 action: "create a table of each paper with columns of various attributes,
then stack rank"). Script: `tools/rank.py`. Output: `search/screening-ranked.csv`.*

**What the rank is for:** the order in which to screen the 480 records at the title/abstract stage, so
the likely includes are read first. **It is not an inclusion criterion.** Every record still gets a human
decision; a low rank never excludes anything on its own. `[Your call: if you decide to stop screening
below some rank, that becomes a criterion and goes in protocol.md §5 and the deviations log.]`

## Usage

```sh
cd 02-literature
python3 tools/rank.py                       # rank -> search/screening-ranked.csv
# screen in screening-ranked.csv: fill decision (include / exclude / maybe) and reason, top down
python3 tools/rank.py --save                # copy decision/reason back into search/screening.csv
python3 tools/rank.py --weights keywords=2  # optional: change a weight (others keep their defaults)
```

`screening.csv` stays the record of decisions (`merge.py` keeps them on re-runs). Re-ranking keeps
any decisions already typed into `screening-ranked.csv`.

## The two sets

Ranked separately, because they answer different review questions:
- **qknorm** (237): everything in SCREEN found by a QK-norm / logit-instability search or a seed's snowball.
- **llm-review** (243): found only by the L1/L2 searches (LLMs as a literature-review tool, protocol §9).

## Methods

Six methods, each giving a score where higher = screen earlier:

| Method | What it measures | How |
|---|---|---|
| `local_cites` | centrality in this domain | times cited by other papers in the corpus (`citation-edges.csv`) |
| `pagerank` | centrality, weighted by who cites | PageRank (damping 0.85) over the in-corpus citation graph; a citation from a well-cited paper counts more |
| `seed_links` | closeness to the 6 seeds | number of distinct seeds the paper cites or is cited by |
| `n_sources` | found by many routes | number of separate searches / snowball steps that returned it |
| `cites_per_yr` | impact, fair to recent papers | Semantic Scholar citations ÷ (years since publication + 1) |
| `keywords` | topical match to the RQ | weighted count of topic terms in title + abstract; title hits count double (terms below) |

**Combining them:** each method is turned into a percentile rank within its set (0–1; ties share a
percentile), so a method with big raw numbers (citations) can't swamp one with small ones (seed links).
The combined `score` is the weighted mean of the percentiles, and `rank` orders by it.

**Default weights:** the six methods measure four things, and each thing gets one vote:

| Signal | Methods (weight) | Why grouped |
|---|---|---|
| Graph centrality | `local_cites` (0.5), `pagerank` (0.5) | correlate at 0.97 (qknorm) / 0.99 (llm-review) |
| Closeness to the seeds | `seed_links` (0.5), `n_sources` (0.5) | correlate at 0.74, because each seed's snowball steps are sources |
| Impact | `cites_per_yr` (1) | |
| Topic | `keywords` (1) | nearly independent of the citation measures (≤ 0.30) |

A method that is constant within a set is dropped from that set's score: `seed_links` in llm-review
(no seed touches that set).

**Keyword terms** (regex, weight; 3 = the technique, 2 = the outcome the RQ is about, 1 = context):

| Set | Terms (weight) |
|---|---|
| qknorm | QK-norm / qk-layernorm / query-key normalisation (3); attention logit, logit growth, entropy collapse, softmax/logit capping, z-loss (2); LR sensitivity, max stable LR, training instability, loss spike, divergence (2); stabil- (1); small-scale, small models, proxy, ablation (1); LayerNorm, RMSNorm, normalisation (1) |
| llm-review | systematic (literature) review, SLR, snowball (3); screening, study selection, search string/query/strategy, Boolean query (2); software engineering (2); large language model, LLM, GPT, ChatGPT (1); guideline, evaluation, accuracy, recall, precision, replicat- (1) |

## Checks (27/11/2026)

- **Seeds come out on top.** In the qknorm set the seeds rank 1, 2, 3, 4, 27 (ViT-22B) and 52 (IMU-1:
  from 2026, so few citations yet, and few links into an older corpus).
- **Agreement with the AI first pass** (`ai_proposal`, made independently on 28/10):
  - qknorm: of 33 AI "include" suggestions, 23 are in the top 50 and 27 in the top 100. The lowest is at rank 193.
  - llm-review: of 6 "include" suggestions, 5 are in the top 50.
  - This shows the two broadly agree. It doesn't show either is right: that's what the human screen is for.
- **Known weaknesses:**
  - New papers have few citations: 122 of 237 qknorm records have no in-corpus citations, so they rank on
    keywords and seeds. `cites_per_yr` and `keywords` partly offset this.
  - Records with no abstract (8 qknorm, 37 llm-review) are scored on the title alone for keywords.
  - Keyword terms and weights are a judgement. They were chosen from the RQ and the review questions
    (protocol §1). `[Your call: review them]`
  - Citation counts are Semantic Scholar's, as fetched on 12/11/2026.

## Columns in `screening-ranked.csv`

`set, rank, score, decision, reason, ai_proposal, year, title, first_author, venue`, then the six raw
method values, the six percentiles (`*_pct`, blank where a method was dropped for that set), `key`, `abstract`.
