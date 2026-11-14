#!/usr/bin/env python3
"""Interactive map of who cites whom inside the search corpus (asked for 12/11/2026).

Usage (needs numpy; the experiments venv has it):
    ../06-experiments/.venv/bin/python tools/citation_map.py

Reads ../search/paper-attributes.csv and ../search/citation-edges.csv (from citation_graph.py),
lays the graph out once (Fruchterman-Reingold force layout, fixed seed, so the picture is the
same every time), and writes ../citation-map.html: a self-contained page with no external files.
Papers with no in-corpus citations either way are left out of the picture (the count is shown).
"""
import csv
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
LIT = os.path.normpath(os.path.join(HERE, ".."))
SEARCH = os.path.join(LIT, "search")
SEED_NAMES = {"arxiv:2302.05442": "ViT-22B (Dehghani 2023)",
              "doi:10.18653/v1/2020.findings-emnlp.379": "QK-norm (Henry 2020)",
              "arxiv:2303.06296": "Entropy collapse (Zhai 2023)",
              "arxiv:2309.14322": "Small-scale proxies (Wortsman 2023)",
              "arxiv:2602.02522": "IMU-1 (2026)",
              "arxiv:2410.16682": "Training stability (Rybakov 2024)"}


def layout(n, edges, iters=400, seed=0):
    rng = np.random.default_rng(seed)
    pos = rng.normal(size=(n, 2))
    a, b = np.array(edges).T
    k = 1.0 / np.sqrt(n)
    pos *= 0.5
    t = 0.1
    for i in range(iters):
        delta = pos[:, None, :] - pos[None, :, :]
        d2 = (delta ** 2).sum(-1) + 1e-6
        disp = (delta * (k * k / d2)[..., None]).sum(1)  # repulsion, all pairs
        e = pos[a] - pos[b]
        el = np.sqrt((e ** 2).sum(-1, keepdims=True)) + 1e-9
        f = e * el / k  # attraction along edges
        np.add.at(disp, a, -f)
        np.add.at(disp, b, f)
        disp -= 0.02 * pos * n * k  # gentle gravity keeps loosely linked papers on screen
        ln = np.sqrt((disp ** 2).sum(-1, keepdims=True)) + 1e-9
        pos += disp / ln * np.minimum(ln, t)
        t = 0.1 * (1 - i / iters) + 0.002
    # scale to the dense core (1st-99th percentile) so a few far-off papers don't shrink the picture
    lo, hi = np.percentile(pos, 1, axis=0), np.percentile(pos, 99, axis=0)
    pos = (pos - (lo + hi) / 2) / (hi - lo).max() + 0.5
    return np.clip(pos, -0.02, 1.02)


def main():
    attrs = list(csv.DictReader(open(os.path.join(SEARCH, "paper-attributes.csv"))))
    edges = [(r["citing_key"], r["cited_key"]) for r in csv.DictReader(open(os.path.join(SEARCH, "citation-edges.csv")))]
    linked = {k for e in edges for k in e}
    papers = [p for p in attrs if p["key"] in linked]
    idx = {p["key"]: i for i, p in enumerate(papers)}
    pairs = [(idx[a], idx[b]) for a, b in edges]
    pos = layout(len(papers), pairs)

    def group(p):
        if p["is_seed"]:
            return "seed"
        return "screen" if p["auto_stage"] == "SCREEN" else "excluded"

    def url(k):
        kind, v = k.split(":", 1)
        return {"arxiv": f"https://arxiv.org/abs/{v}", "doi": f"https://doi.org/{v}"}.get(kind, "")

    nodes = [[round(float(x), 4), round(float(y), 4), p["title"], p["first_author"], p["year"], group(p),
              int(p["cited_by_in_corpus"]), int(p["cites_in_corpus"]), p["citations_s2"], p["venue"], url(p["key"]),
              SEED_NAMES.get(p["key"], "")]
             for p, (x, y) in zip(papers, pos)]
    data = {"nodes": nodes, "edges": pairs, "total": len(attrs), "unlinked": len(attrs) - len(papers),
            "n_edges": len(edges)}
    html = open(os.path.join(HERE, "citation_map_template.html")).read()
    html = html.replace("/*DATA*/null", json.dumps(data, separators=(",", ":"), ensure_ascii=False))
    out = os.path.join(LIT, "citation-map.html")
    open(out, "w").write(html)
    print(f"{len(papers)} linked papers, {len(edges)} citations, {data['unlinked']} unlinked -> {out}")


if __name__ == "__main__":
    main()
