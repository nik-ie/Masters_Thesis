"""Plot attention logits next to the query/key weights that produce them: are most weights growing, or a few?

Exploratory (asked for in the 26/11/2026 supervisor meeting), not part of the pre-registered study.

Usage (needs matplotlib: the `plots` group in ../pyproject.toml, installed by `uv sync`):
    .venv/bin/python analysis/weight_plot.py runs/<run_id> [runs/<run_id> ...] [--out analysis/figures/logits-weights]

For each checkpoint and layer, on the same fixed batch as the mechanism metrics and logit_probe.py:
  - the distribution of pre-softmax attention logits
  - the distribution of |w| over the entries of W_q, W_k (and W_v as a control: it never enters the logits),
    in units of the init std (nanoGPT initialises every Linear with std 0.02)
  - the norms of the query and key vectors |q|, |k| per token and head (before QK-norm, if it's on)
Writes <out>.png/.pdf and <out>.json (per run and layer: logit percentiles, Frobenius norm of each
weight vs its init value, share of entries beyond 3 init stds, share of ||W||^2 held by the top 1%
of entries; a few exploding weights give a high top-1% share, uniform growth a low one).
"""
import argparse
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "nanogpt"))
from attn_metrics import attention_logits, fixed_batch  # noqa: E402
from logit_probe import load  # noqa: E402

INIT_STD = 0.02  # nanoGPT GPT._init_weights


def data_path(ck):
    cfg = ck["config"]
    d = os.path.join(cfg.get("data_root", "data"), cfg["dataset"])
    if not os.path.isabs(d):
        d = os.path.join(HERE, "..", d)
    if not os.path.exists(d):  # repo moved since the run
        d = os.path.join(HERE, "..", "data", cfg["dataset"])
    return os.path.join(d, "val.bin")


def weight_stats(w):
    a = w.abs().flatten()
    sq = np.sort((a ** 2).numpy())[::-1]
    top = max(1, len(sq) // 100)
    init_fro = INIT_STD * np.sqrt(a.numel())
    return {"fro": round(float(w.norm()), 2), "fro_vs_init": round(float(w.norm()) / init_fro, 2),
            "max_abs_in_init_std": round(float(a.max()) / INIT_STD, 1),
            "share_beyond_3_init_std": round(float((a > 3 * INIT_STD).float().mean()), 4),
            "top1pct_share_of_sq_norm": round(float(sq[:top].sum() / sq.sum()), 4)}


def probe(run_dir, batch):
    model, ck = load(run_dir, "cpu")
    T = ck["config"]["block_size"]
    idx = fixed_batch(data_path(ck), T + 1, batch, "cpu")[:, :-1].contiguous()  # same text as logit_probe.py
    name = os.path.basename(os.path.normpath(run_dir))
    label = (f"QK-{'on' if ck['model_args'].get('qk_norm') else 'off'}, "
             f"LR {ck['config']['learning_rate']:g}, step {ck.get('iter_num')}")
    layers = []
    with torch.no_grad():
        tr = model.transformer
        x = tr.drop(tr.wte(idx) + tr.wpe(torch.arange(T)))
        for block in tr.h:
            a = block.attn
            h = block.ln_1(x)
            C = h.size(-1)
            logits = attention_logits(a, h)
            q, k, _ = a.c_attn(h).split(C, dim=2)
            hs = C // a.n_head
            Wq, Wk, Wv = a.c_attn.weight.split(C, dim=0)
            layers.append({
                "logits": logits[torch.isfinite(logits)].numpy(),
                "w": {n: (W.abs() / INIT_STD).flatten().numpy() for n, W in (("W_q", Wq), ("W_k", Wk), ("W_v", Wv))},
                "qnorm": q.view(-1, a.n_head, hs).norm(dim=-1).flatten().numpy(),
                "knorm": k.view(-1, a.n_head, hs).norm(dim=-1).flatten().numpy(),
                "stats": {n: weight_stats(W) for n, W in (("W_q", Wq), ("W_k", Wk), ("W_v", Wv))},
            })
            x = block(x)
    return name, label, layers


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--batch", type=int, default=8)
    ap.add_argument("--out", default=os.path.join(HERE, "figures", "logits-weights"))
    args = ap.parse_args(argv)
    os.makedirs(os.path.dirname(args.out), exist_ok=True)

    results = [probe(r, args.batch) for r in args.runs]
    n_layer = len(results[0][2])
    fig, axes = plt.subplots(n_layer, 3, figsize=(13, 2.6 * n_layer), squeeze=False)
    colours = plt.rcParams["axes.prop_cycle"].by_key()["color"]
    for (name, label, layers), c in zip(results, colours):
        for i, L in enumerate(layers):
            ax = axes[i, 0]
            lo = L["logits"]
            bins = np.concatenate([-np.logspace(5, -1, 60), np.logspace(-1, 5, 60)])
            ax.hist(lo, bins=bins, histtype="step", color=c, density=False, label=label)
            ax.set_xscale("symlog", linthresh=1)
            ax.set_xticks([-1e4, -1e2, -1, 0, 1, 1e2, 1e4], ["−10⁴", "−10²", "−1", "0", "1", "10²", "10⁴"])
            ax.set_yscale("log")
            ax = axes[i, 1]
            for n, ls in (("W_q", "-"), ("W_k", "--"), ("W_v", ":")):
                v = np.sort(L["w"][n])
                ax.plot(v, 1 - np.arange(len(v)) / len(v), ls, color=c)
            ax.set_xscale("log")
            ax.set_yscale("log")
            ax.set_xlim(1e-2, 3e2)
            ax = axes[i, 2]
            bins = np.logspace(-1, 4, 80)
            ax.hist(L["qnorm"], bins=bins, histtype="step", color=c)
            ax.hist(L["knorm"], bins=bins, histtype="step", color=c, linestyle="--")
            ax.set_xscale("log")
    for i in range(n_layer):
        axes[i, 0].set_ylabel(f"layer {i + 1}\ncount")
        axes[i, 1].set_ylabel("share of entries ≥ x")
        axes[i, 2].set_ylabel("count")
    axes[0, 0].set_title("attention logits (pre-softmax)")
    axes[0, 1].set_title("|weight| / init std  (— W_q, -- W_k, ··· W_v)")
    axes[0, 2].set_title("|q| (—) and |k| (--) per token and head")
    axes[-1, 0].set_xlabel("logit (symlog)")
    axes[-1, 1].set_xlabel("|w| in init stds")
    axes[-1, 2].set_xlabel("vector norm")
    axes[0, 0].legend(fontsize=7, loc="upper left")
    fig.suptitle("Exploratory: attention logits and the weights behind them (one seed, spike-size models; not evidence)",
                 fontsize=10)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(f"{args.out}.{ext}", dpi=160)

    summary = []
    for name, label, layers in results:
        for i, L in enumerate(layers):
            p = np.percentile(L["logits"], [50, 90, 99, 100])
            summary.append({"run": name, "label": label, "layer": i + 1,
                            "logit_p50_p90_p99_max": [round(float(x), 1) for x in p],
                            "q_norm_median": round(float(np.median(L["qnorm"])), 2),
                            "k_norm_median": round(float(np.median(L["knorm"])), 2),
                            **L["stats"]})
    json.dump(summary, open(f"{args.out}.json", "w"), indent=1)
    print(f"-> {args.out}.png/.pdf/.json")
    for s in summary:
        print(f"{s['label']:<28} L{s['layer']}  logit p90/max {s['logit_p50_p90_p99_max'][1]:>9}/{s['logit_p50_p90_p99_max'][3]:>9}"
              f"  |q|,|k| med {s['q_norm_median']:>7},{s['k_norm_median']:>7}  " +
              "  ".join(f"{n} fro×init {s[n]['fro_vs_init']:>5} >3σ {s[n]['share_beyond_3_init_std']:.2f} top1% {s[n]['top1pct_share_of_sq_norm']:.2f}"
                        for n in ("W_q", "W_k", "W_v")))


if __name__ == "__main__":
    main()
