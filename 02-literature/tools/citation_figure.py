#!/usr/bin/env python3
"""Static image of the in-corpus citation graph, for the interim report / thesis (asked for 26/11/2026).

Usage (needs numpy + matplotlib: run `uv sync` in ../06-experiments, then use its .venv):
    ../06-experiments/.venv/bin/python tools/citation_figure.py

Same data and the same fixed-seed layout as citation_map.py, so the picture matches the interactive
map. Writes ../../07-thesis/figures/citation-graph.pdf and .png.
"""
import csv
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection

from citation_map import LIT, SEARCH, SEED_NAMES, layout

# label offsets in points; Henry and Wortsman sit next to each other, so Henry's label goes below
LABEL_OFFSET = {"doi:10.18653/v1/2020.findings-emnlp.379": (6, -12)}
OUT = os.path.normpath(os.path.join(LIT, "..", "07-thesis", "figures", "citation-graph"))


def main():
    attrs = list(csv.DictReader(open(os.path.join(SEARCH, "paper-attributes.csv"))))
    edges = [(r["citing_key"], r["cited_key"]) for r in csv.DictReader(open(os.path.join(SEARCH, "citation-edges.csv")))]
    linked = {k for e in edges for k in e}
    papers = [p for p in attrs if p["key"] in linked]
    idx = {p["key"]: i for i, p in enumerate(papers)}
    pairs = [(idx[a], idx[b]) for a, b in edges]
    pos = layout(len(papers), pairs)

    fig, ax = plt.subplots(figsize=(8, 8))
    ax.add_collection(LineCollection([(pos[a], pos[b]) for a, b in pairs], colors="#999999", linewidths=0.15, alpha=0.25))
    groups = [("excluded", "excluded by date / keyword filter", "#c8c8c8", 4),
              ("screen", "to title/abstract screening", "#3b75af", 7)]
    for g, label, colour, size in groups:
        sel = [i for i, p in enumerate(papers) if not p["is_seed"] and (p["auto_stage"] == "SCREEN") == (g == "screen")]
        ax.scatter(pos[sel, 0], pos[sel, 1], s=size, c=colour, linewidths=0, label=f"{label} ({len(sel)})", zorder=2)
    seeds = [i for i, p in enumerate(papers) if p["is_seed"]]
    ax.scatter(pos[seeds, 0], pos[seeds, 1], s=90, c="#d1495b", edgecolors="black", linewidths=0.6,
               label=f"seed papers ({len(seeds)})", zorder=3)
    for i in seeds:
        ax.annotate(SEED_NAMES.get(papers[i]["key"], papers[i]["title"]), pos[i], xytext=LABEL_OFFSET.get(papers[i]["key"], (6, 4)),
                    textcoords="offset points", fontsize=8, zorder=4,
                    bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.8))
    ax.set_xlim(-0.03, 1.03)
    ax.set_ylim(-0.03, 1.03)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.legend(loc="lower left", fontsize=8, frameon=False)
    ax.set_title(f"{len(papers):,} of {len(attrs):,} papers linked by {len(edges):,} in-corpus citations", fontsize=10)
    fig.tight_layout()
    for ext in ("pdf", "png"):
        fig.savefig(f"{OUT}.{ext}", dpi=200)
    print(f"-> {OUT}.pdf / .png")


if __name__ == "__main__":
    main()
