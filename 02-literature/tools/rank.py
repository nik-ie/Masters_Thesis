#!/usr/bin/env python3
"""Rank the papers awaiting title/abstract screening, to decide what to read first (asked for 27/11/2026).

Usage (stdlib only):
    python3 tools/rank.py            # writes ../search/screening-ranked.csv
    python3 tools/rank.py --save     # copies your decision/reason from screening-ranked.csv back into screening.csv

Ranks the 480 records with auto_stage SCREEN, separately for the two sets (QK-norm: 237, LLM-for-review:
243), with six methods (below), then combines them into one order. A rank is an ordering aid for the
human screen, NOT an inclusion criterion: every record still gets a decision. The method and weights
are documented in ../ranking.md.

Methods (each gives a score; higher = read earlier):
  local_cites   times cited by other papers in the corpus (citation-edges.csv). Centrality within this domain.
  pagerank      PageRank over the in-corpus citation graph (damping 0.85). Like local_cites, but a citation
                from a well-cited paper counts for more.
  seed_links    how many of the 6 seeds the paper cites or is cited by. Closeness to the core papers.
  n_sources     how many separate searches / snowball steps found it. Found by many routes = likely central.
  cites_per_yr  Semantic Scholar citations / years since publication (incl. this year). Impact, fair to new papers.
  keywords      weighted hits of the set's topic terms in title + abstract (title hits count double).

Combined score = weighted mean of each method's percentile rank within the set (0-1, ties share a percentile),
so no single method's scale dominates. The six methods measure four things, so the default weights give each
thing one vote: graph centrality (local_cites 0.5 + pagerank 0.5; they correlate at 0.97+), closeness to the
seeds (seed_links 0.5 + n_sources 0.5; correlate at 0.74 because the seeds' snowball steps are sources),
impact (cites_per_yr 1) and topic (keywords 1). Change them with --weights. A method that is constant within a
set (e.g. seed_links in the LLM-for-review set, which no seed touches) is left out of that set's score.
"""
import argparse
import csv
import datetime as dt
import os
import re
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
SEARCH = os.path.normpath(os.path.join(HERE, "..", "search"))
SCREENING = os.path.join(SEARCH, "screening.csv")
OUT = os.path.join(SEARCH, "screening-ranked.csv")

# corpus keys of the 6 seeds (as citation_graph.SEED_KEYS); Henry 2020 also has an arXiv key
SEED_KEYS = {"doi:10.18653/v1/2020.findings-emnlp.379", "arxiv:2010.04245", "arxiv:2302.05442",
             "arxiv:2303.06296", "arxiv:2309.14322", "arxiv:2602.02522", "arxiv:2410.16682"}

# topic terms per set: (regex, weight). Weights: 3 = the technique itself, 2 = outcome the RQ is about, 1 = context.
TERMS = {
    "qknorm": [
        (r"qk[- ]?(layer)?norm|query[- ]key normali[sz]ation|qk normali[sz]ation", 3),
        (r"attention logit|logit growth|entropy collapse|softmax cap|logit cap|z[- ]loss", 2),
        (r"learning[- ]rate sensitivity|maximum (stable )?learning rate|training instabilit|loss spike|divergen", 2),
        (r"\bstabil", 1),
        (r"small[- ]scale|small (language )?models?|proxy|proxies|ablation", 1),
        (r"layer ?norm|rms ?norm|normali[sz]ation", 1),
    ],
    "llm-review": [
        (r"systematic (literature )?review|\bslr\b|snowball", 3),
        (r"screening|study selection|search (string|query|strateg)|boolean query", 2),
        (r"software engineering", 2),
        (r"large language model|\bllms?\b|gpt|chatgpt", 1),
        (r"guideline|evaluation|accuracy|recall|precision|replicat", 1),
    ],
}
METHODS = ["local_cites", "pagerank", "seed_links", "n_sources", "cites_per_yr", "keywords"]
DEFAULT_WEIGHTS = {"local_cites": 0.5, "pagerank": 0.5, "seed_links": 0.5, "n_sources": 0.5,
                   "cites_per_yr": 1.0, "keywords": 1.0}


def paper_set(row):
    """LLM-for-review set = found only by the L1/L2 searches; everything else in SCREEN is the QK-norm set."""
    return "llm-review" if all(s.startswith("L") for s in row["found_by"].split(";")) else "qknorm"


def pagerank(nodes, edges, d=0.85, iters=100):
    out = defaultdict(list)
    for a, b in edges:
        out[a].append(b)
    n = len(nodes)
    pr = dict.fromkeys(nodes, 1.0 / n)
    for _ in range(iters):
        dangling = sum(pr[k] for k in nodes if not out[k])
        nxt = dict.fromkeys(nodes, (1 - d) / n + d * dangling / n)
        for a in nodes:
            if out[a]:
                share = d * pr[a] / len(out[a])
                for b in out[a]:
                    nxt[b] += share
        pr = nxt
    return pr


def percentiles(values):
    """Percentile rank in [0, 1]; ties get the mean rank."""
    order = sorted(range(len(values)), key=lambda i: values[i])
    pct = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        p = ((i + j) / 2) / max(1, len(values) - 1)
        for k in order[i:j + 1]:
            pct[k] = p
        i = j + 1
    return pct


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0


def rank(weights):
    rows = list(csv.DictReader(open(SCREENING)))
    attrs = {r["key"]: r for r in csv.DictReader(open(os.path.join(SEARCH, "paper-attributes.csv")))}
    edges = [(r["citing_key"], r["cited_key"]) for r in csv.DictReader(open(os.path.join(SEARCH, "citation-edges.csv")))]
    nodes = sorted({k for e in edges for k in e} | {r["key"] for r in rows})
    pr = pagerank(nodes, edges)
    cited_by = defaultdict(int)
    seed_nbrs = defaultdict(set)
    for a, b in edges:
        cited_by[b] += 1
        if b in SEED_KEYS:
            seed_nbrs[a].add(b)
        if a in SEED_KEYS:
            seed_nbrs[b].add(a)
    year_now = dt.date.today().year
    prev = {}
    if os.path.exists(OUT):  # keep decisions typed into the ranked sheet but not yet saved back
        prev = {r["key"]: r for r in csv.DictReader(open(OUT))}

    out = []
    for r in rows:
        if r["auto_stage"] != "SCREEN":
            continue
        s = paper_set(r)
        text = r["title"].lower(), (r["abstract"] or "").lower()
        kw = sum(w * (2 * len(re.findall(p, text[0])) + len(re.findall(p, text[1]))) for p, w in TERMS[s])
        year = int(num(r["year"])) or year_now
        a = attrs.get(r["key"], {})
        cites = num(a.get("citations_s2") or r["citations"])
        p = prev.get(r["key"], {})
        out.append({
            "set": s, "key": r["key"], "year": r["year"], "title": r["title"], "first_author": r["first_author"],
            "venue": r["venue"], "local_cites": cited_by[r["key"]], "pagerank": pr.get(r["key"], 0.0),
            "seed_links": len(seed_nbrs[r["key"]] - {r["key"]}), "n_sources": int(num(r["n_sources"])),
            "cites_per_yr": round(cites / (year_now - year + 1), 1), "keywords": kw,
            "ai_proposal": r["ai_proposal"],
            "decision": p.get("decision") or r["decision"], "reason": p.get("reason") or r["reason"],
            "abstract": r["abstract"],
        })

    for s in TERMS:
        group = [o for o in out if o["set"] == s]
        pcts = {m: percentiles([o[m] for o in group]) for m in METHODS}
        used = [m for m in METHODS if len({o[m] for o in group}) > 1 and weights[m] > 0]  # constant = no signal
        total_w = sum(weights[m] for m in used)
        for i, o in enumerate(group):
            for m in METHODS:
                o[f"{m}_pct"] = round(pcts[m][i], 3) if m in used else ""
            o["score"] = round(sum(weights[m] * pcts[m][i] for m in used) / total_w, 3)
        group.sort(key=lambda o: -o["score"])
        for i, o in enumerate(group, 1):
            o["rank"] = i
    out.sort(key=lambda o: (o["set"] != "qknorm", o["rank"]))
    for o in out:
        o["pagerank"] = f"{o['pagerank']:.2e}"

    cols = ["set", "rank", "score", "decision", "reason", "ai_proposal", "year", "title", "first_author", "venue"] + \
        METHODS + [f"{m}_pct" for m in METHODS] + ["key", "abstract"]
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(out)
    for s in TERMS:
        group = [o for o in out if o["set"] == s]
        print(f"\n{s}: {len(group)} records. Methods used: {', '.join(m for m in METHODS if group[0][m + '_pct'] != '')}. Top 10:")
        for o in group[:10]:
            print(f"  {o['rank']:>3}  {o['score']:.2f}  {o['year']}  {o['title'][:80]}")
    print(f"\n-> {OUT}")


def save():
    ranked = {r["key"]: r for r in csv.DictReader(open(OUT))}
    rows = list(csv.DictReader(open(SCREENING)))
    n = 0
    for r in rows:
        k = ranked.get(r["key"])
        if k and (k["decision"], k["reason"]) != (r["decision"], r["reason"]):
            r["decision"], r["reason"] = k["decision"], k["reason"]
            n += 1
    with open(SCREENING, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"{n} decisions copied into {SCREENING}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--save", action="store_true", help="copy decision/reason from the ranked sheet into screening.csv")
    ap.add_argument("--weights", default="", help="e.g. keywords=2,n_sources=0 (others keep their defaults)")
    args = ap.parse_args(argv)
    if args.save:
        return save()
    weights = dict(DEFAULT_WEIGHTS)
    for part in filter(None, args.weights.split(",")):
        m, v = part.split("=")
        if m not in weights:
            ap.error(f"unknown method {m!r}; choose from {METHODS}")
        weights[m] = float(v)
    rank(weights)


if __name__ == "__main__":
    main()
