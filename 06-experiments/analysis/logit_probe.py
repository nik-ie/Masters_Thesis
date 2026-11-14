"""Probe the largest attention logit in a saved checkpoint: where it is, what it does, what happens without it.

Exploratory (asked for in the 12/11/2026 supervisor meeting), not part of the pre-registered study.

Usage:
    .venv/bin/python analysis/logit_probe.py runs/<run_id> [--batch 8] [--device cpu]

Reads <run_id>/ckpt.pt and the run's validation data. Uses the same fixed batch as the
mechanism metrics (the first --batch blocks of val.bin), so the numbers line up with the
"attn" lines in metrics.jsonl. Prints a report and writes <run_id>/logit_probe.json.

What it reports, per layer:
  - the largest logits (value, head, query/key position and the tokens there)
  - percentiles of all logits, so "31,000" can be compared with a typical value
  - for the row holding the max: the next-highest logit in that row, and how much
    softmax probability the max takes (1.0 = that query attends to a single key)
  - how many attention rows are effectively one-hot (max prob > 0.99)
Then, for the layer with the largest logit, knockout experiments on the batch loss:
  - knock out the single max entry (set to -inf, so attention moves to the other keys)
  - knock out each query's top key (every row), so attention falls back to its second choice
  - cap the layer's logits at a value (a crude stand-in for softmax capping)
  - zero the whole head holding the max
  - controls: the same knockouts on random entries / a random other head
  - reference: uniform attention in every head of every layer ("attention carries no information")
"""
import argparse
import json
import math
import os
import sys

import numpy as np
import torch
import torch.nn.functional as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "nanogpt"))
from attn_metrics import attention_logits, fixed_batch  # noqa: E402
from model import GPT, GPTConfig  # noqa: E402


def load(run_dir, device):
    ck = torch.load(os.path.join(run_dir, "ckpt.pt"), map_location=device, weights_only=False)
    model = GPT(GPTConfig(**ck["model_args"]))
    sd = {k.removeprefix("_orig_mod."): v for k, v in ck["state_dict" if "state_dict" in ck else "model"].items()}
    model.load_state_dict(sd)
    return model.to(device).eval(), ck


def forward(model, idx, targets, edit=None):
    """Block-by-block forward that recomputes attention by hand, so logits can be edited.

    edit(layer, logits) -> logits (or None to leave a layer alone). Returns (loss, logits per layer).
    With edit=None this matches model(idx, targets) (checked in main()).
    """
    tr = model.transformer
    pos = torch.arange(idx.size(1), device=idx.device)
    x = tr.drop(tr.wte(idx) + tr.wpe(pos))
    per_layer = []
    for i, block in enumerate(tr.h):
        a = block.attn
        h = block.ln_1(x)
        B, T, C = h.shape
        logits = attention_logits(a, h)
        if edit is not None:
            logits = edit(i, logits.clone()) if edit(i, None) else logits
        per_layer.append(logits)
        _, _, v = a.c_attn(h).split(a.n_embd, dim=2)
        v = v.view(B, T, a.n_head, C // a.n_head).transpose(1, 2)
        y = (torch.softmax(logits, dim=-1) @ v).transpose(1, 2).reshape(B, T, C)
        x = x + a.c_proj(y)
        x = x + block.mlp(block.ln_2(x))
    out = model.lm_head(tr.ln_f(x))
    loss = F.cross_entropy(out.view(-1, out.size(-1)), targets.view(-1))
    return loss.item(), per_layer


def editor(layer, fn):
    """Wrap fn(logits) so it only applies to one layer. edit(i, None) asks 'do you touch layer i?'."""
    def edit(i, logits):
        if logits is None:
            return i == layer
        return fn(logits)
    return edit


def argmax_key_stats(p):
    """Where a head's attention goes: the most common argmax key position, and how often it is
    the query itself or position 0. p: (B, T, T) attention probabilities for one head."""
    am = p.argmax(-1)  # (B, T)
    T = am.size(1)
    q = torch.arange(T).expand_as(am)
    rows = q >= 8  # skip the first few queries, which have almost no choice of key
    vals, counts = torch.unique(am[rows], return_counts=True)
    j = counts.argmax()
    return {"most_common_key_pos": int(vals[j]), "share": round(counts[j].item() / rows.sum().item(), 4),
            "share_self": round((am == q)[rows].float().mean().item(), 4),
            "share_pos0": round((am == 0)[rows].float().mean().item(), 4)}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("--batch", type=int, default=8)
    ap.add_argument("--device", default="cpu")
    ap.add_argument("--top", type=int, default=5)
    args = ap.parse_args(argv)

    model, ck = load(args.run_dir, args.device)
    cfg = ck["config"]
    data_dir = os.path.join(cfg.get("data_root", "data"), cfg["dataset"])
    if not os.path.isabs(data_dir):
        data_dir = os.path.join(HERE, "..", data_dir)
    if not os.path.exists(data_dir):  # e.g. the repo has moved since the run; use this checkout's data
        data_dir = os.path.join(HERE, "..", "data", cfg["dataset"])
    T = cfg["block_size"]
    xy = fixed_batch(os.path.join(data_dir, "val.bin"), T + 1, args.batch, args.device)
    idx, targets = xy[:, :-1].contiguous(), xy[:, 1:].contiguous()  # same text as the metrics batch, plus next tokens

    import tiktoken
    enc = tiktoken.get_encoding("gpt2")
    tok = lambda b, t: enc.decode([int(idx[b, t])])

    with torch.no_grad():
        _, ref_loss = model(idx, targets)
        base_loss, layers = forward(model, idx, targets)
        assert abs(ref_loss.item() - base_loss) < 1e-4, (ref_loss.item(), base_loss)

        report = {"run": os.path.basename(os.path.normpath(args.run_dir)), "iter": ck.get("iter_num"),
                  "qk_norm": ck["model_args"].get("qk_norm", False), "batch_loss": round(base_loss, 4),
                  "layers": []}
        for li, lg in enumerate(layers):
            fin = lg[torch.isfinite(lg)]
            flat = lg.flatten()
            top_v, top_i = torch.topk(torch.where(torch.isfinite(flat), flat, torch.tensor(-math.inf)), args.top)
            tops = []
            for v, i in zip(top_v.tolist(), top_i.tolist()):
                b, h, q, k = np.unravel_index(i, lg.shape)
                tops.append({"logit": round(v, 2), "head": int(h), "batch": int(b), "query_pos": int(q),
                             "key_pos": int(k), "query_token": tok(b, q), "key_token": tok(b, k)})
            # the max among queries that have a choice (query 0 sees only key 0, so its attention is
            # 1.0 on itself whatever the logit; knocking that out would leave the row empty)
            sub = lg[:, :, 1:, :]
            b, h, q, k = (int(v) for v in np.unravel_index(int(torch.where(torch.isfinite(sub), sub, -math.inf).argmax()), sub.shape))
            q += 1
            row = lg[b, h, q]
            row_sorted = torch.sort(row[torch.isfinite(row)], descending=True).values
            p = torch.softmax(lg, dim=-1)
            pmax = p.max(-1).values  # (B, nh, T)
            report["layers"].append({
                "layer": li + 1,
                "max_logit": tops[0]["logit"],
                "top": tops,
                "percentiles": {f"p{q_}": round(torch.quantile(fin.double()[torch.randperm(fin.numel(), generator=torch.Generator().manual_seed(0))[:1_000_000]], q_ / 100).item(), 2)
                                for q_ in (50, 90, 99, 99.9)},
                "max_row": {"logit": round(lg[b, h, q, k].item(), 2), "head": h, "batch": b, "query_pos": q, "key_pos": k,
                            "query_token": tok(b, q), "key_token": tok(b, k),
                            "second_highest_logit": round(row_sorted[1].item(), 2) if row_sorted.numel() > 1 else None,
                            "gap_to_second": round((row_sorted[0] - row_sorted[1]).item(), 2) if row_sorted.numel() > 1 else None,
                            "prob_on_max_key": round(torch.softmax(row, -1).max().item(), 4)},
                "per_head_max_logit": [round(lg[:, hh][torch.isfinite(lg[:, hh])].max().item(), 2) for hh in range(lg.size(1))],
                "share_rows_one_hot": round((pmax > 0.99).float().mean().item(), 4),
                "argmax_key_per_head": [argmax_key_stats(p[:, hh]) for hh in range(lg.size(1))],
                "share_rows_one_hot_per_head": [round((pmax[:, hh] > 0.99).float().mean().item(), 4) for hh in range(lg.size(1))],
            })

        # knockouts on the layer with the largest logit
        L = max(range(len(layers)), key=lambda i: report["layers"][i]["max_logit"])
        top = report["layers"][L]["max_row"]
        b, h, q, k = top["batch"], top["head"], top["query_pos"], top["key_pos"]
        lg = layers[L]
        other_head = (h + 1) % lg.size(1)
        Tq = lg.size(-1)

        def knock_one(x):
            x[b, h, q, k] = -math.inf
            return x

        def knock_rand_one(x):
            kk = int(torch.randint(0, q + 1, (1,), generator=torch.Generator().manual_seed(1)))
            kk = kk if kk != k else (kk + 1) % (q + 1)
            x[b, h, q, kk] = -math.inf
            return x

        def knock_top_each_row(x):  # query 0 only has one key, so it is left alone
            top = x.argmax(-1, keepdim=True)
            m = torch.zeros_like(x, dtype=torch.bool).scatter_(-1, top, True)
            m[..., 0, :] = False
            return x.masked_fill(m, -math.inf)

        def knock_rand_each_row(x):
            g = torch.Generator().manual_seed(0)
            r = (torch.rand(x.shape[:-1], generator=g) * torch.arange(1, Tq + 1)).long().unsqueeze(-1)  # a random visible key
            m = torch.zeros_like(x, dtype=torch.bool).scatter_(-1, r, True)
            m[..., 0, :] = False
            return x.masked_fill(m, -math.inf)

        def cap(c):
            return lambda x: torch.where(torch.isfinite(x), x.clamp(max=c), x)

        def zero_head(hh):
            def f(x):  # head output = 0 is not reachable via logits; uniform attention is the "no information" stand-in
                x[:, hh] = torch.where(torch.isfinite(x[:, hh]), torch.zeros_like(x[:, hh]), x[:, hh])
                return x
            return f

        exps = {
            "baseline": None,
            "knock out the max entry": knock_one,
            "control: knock out a random entry in the same row": knock_rand_one,
            "knock out every query's top key in this layer": knock_top_each_row,
            "control: knock out a random key in every row": knock_rand_each_row,
            "cap layer logits at 50": cap(50.0),
            "cap layer logits at 15 (about QK-on's max)": cap(15.0),
            f"uniform attention in head {h + 1} (the max's head)": zero_head(h),
            f"control: uniform attention in head {other_head + 1}": zero_head(other_head),
            "uniform attention in every head of this layer": lambda x: torch.where(torch.isfinite(x), torch.zeros_like(x), x),
        }
        report["knockouts"] = {"layer": L + 1, "results": []}
        for name, fn in exps.items():
            loss = base_loss if fn is None else forward(model, idx, targets, editor(L, fn))[0]
            report["knockouts"]["results"].append({"experiment": name, "batch_loss": round(loss, 4),
                                                   "change": round(loss - base_loss, 4)})
        uniform_all = lambda i, x: True if x is None else torch.where(torch.isfinite(x), torch.zeros_like(x), x)
        loss = forward(model, idx, targets, uniform_all)[0]
        report["knockouts"]["results"].append({"experiment": "reference: uniform attention in every layer",
                                               "batch_loss": round(loss, 4), "change": round(loss - base_loss, 4)})

    out = os.path.join(args.run_dir, "logit_probe.json")
    json.dump(report, open(out, "w"), indent=1, ensure_ascii=False)
    print_report(report)
    print(f"\nwritten: {out}")


def print_report(r):
    print(f"run {r['run']}  iter {r['iter']}  qk_norm={r['qk_norm']}  batch loss {r['batch_loss']}")
    for l in r["layers"]:
        t = l["top"][0]
        print(f"\nlayer {l['layer']}: max {l['max_logit']:g} (head {t['head'] + 1}, query {t['query_pos']} "
              f"{t['query_token']!r} -> key {t['key_pos']} {t['key_token']!r})")
        print(f"  percentiles {l['percentiles']}")
        m = l["max_row"]
        if m["query_pos"] != t["query_pos"] or m["batch"] != t["batch"] or m["head"] != t["head"]:
            print(f"  (max is at query 0, which can only attend to itself; largest with a choice: {m['logit']:g}, "
                  f"head {m['head'] + 1}, query {m['query_pos']} {m['query_token']!r} -> key {m['key_pos']} {m['key_token']!r})")
        print(f"  in that row: 2nd highest {l['max_row']['second_highest_logit']}, gap {l['max_row']['gap_to_second']}, "
              f"prob on max key {l['max_row']['prob_on_max_key']}")
        print("  attends to (per head): " + "; ".join(
            f"h{i + 1} key {a['most_common_key_pos']} in {a['share']:.0%} of rows (self {a['share_self']:.0%}, pos0 {a['share_pos0']:.0%})"
            for i, a in enumerate(l["argmax_key_per_head"])))
        print(f"  per-head max {l['per_head_max_logit']}; one-hot rows {l['share_rows_one_hot']:.1%} "
              f"(per head {l['share_rows_one_hot_per_head']})")
        print("  top: " + "; ".join(f"{x['logit']:g} h{x['head'] + 1} {x['query_token']!r}->{x['key_token']!r} (k{x['key_pos']})"
                                   for x in l["top"]))
    k = r["knockouts"]
    print(f"\nknockouts in layer {k['layer']} (batch loss; change vs baseline)")
    for e in k["results"]:
        print(f"  {e['batch_loss']:8.4f}  {e['change']:+8.4f}  {e['experiment']}")


if __name__ == "__main__":
    main()
