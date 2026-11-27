# analysis/

Exploratory analysis scripts. These are **not** part of the pre-registered study: anything here
that turns into a thesis claim needs its own pre-registered run.

## `logit_probe.py`: the large attention logit (asked for 12/11/2026)

Eoin's questions: *what does the ~31,000 logit do, what happens if you knock it out, and what is the
next-highest value?*

```sh
.venv/bin/python analysis/logit_probe.py runs/<run_id>     # needs runs/<run_id>/ckpt.pt
```

Writes `logit_probe.json` and `logit_probe.txt` into the run folder. Uses the same fixed batch as the
mechanism metrics (first 8 × 256 tokens of `val.bin`). The knockouts edit the attention logits of
the layer with the largest logit and measure the cross-entropy on that batch.

### Results, 12/11/2026

Six checkpoints: the four 300-step spike runs (28/10) and two new 40-step runs
(`runs/20261112-*_probe-*`, logged with `run.py`; LR 0.1, `attn_metrics=True`). All have the spike config:
4 layers × 256 wide, one seed, 4.9M-token subset. These are pipeline-scale models, so treat this as a
**look, not evidence**.

The "31,000" was from an unlogged scratch run on 10/11. The logged re-run of the same config
(`20261112-162323_probe-qkFalse-lr1e-1-40it`) gives 28,708: MPS is not bit-for-bit deterministic, so
expect this kind of run-to-run drift.

**Where the largest logit sits and what is around it** (layer with the largest logit; "choice max" is
the largest logit for a query that has more than one key to choose from)

| Checkpoint | Val loss | Layer | Max | Choice max | Next-highest in same row | Median logit | 90th pct | One-hot rows* |
|---|---|---|---|---|---|---|---|---|
| QK-off, LR 0.1, step 40 | 5.94 | 1 | 28,708 | 28,708 | 26,420 | 46 | 5,295 | 99% |
| QK-on, LR 0.1, step 40 | 5.95 | 1 | 14.8 | 14.8 | −6.5 | −8.0 | 1.0 | 78% |
| QK-off, LR 0.1, step 300 | 5.29 | 1 | 97,100 | 84,534 | 68,246 | 12.7 | 15,903 | 100% |
| QK-on, LR 0.1, step 300 | 3.90 | 2 | 19.8 | 19.8 | 14.4 | 1.1 | 9.8 | 1% |
| QK-off, LR 1e-3, step 300 | 3.46 | 4 | 19.9 | 19.9 | 19.7 | −1.7 | 1.0 | 0% |
| QK-on, LR 1e-3, step 300 | 3.43 | 3 | 7.7 | 7.7 | 6.5 | −3.3 | 0.6 | 0% |

\* share of attention rows where one key gets > 99% of the probability.

**Knockouts** (change in batch loss, in nats, when the logits of that layer are edited)

| Edit | QK-off LR 0.1 s40 | QK-off LR 0.1 s300 | QK-on LR 0.1 s300 | QK-off LR 1e-3 s300 |
|---|---|---|---|---|
| Knock out the single max entry | +0.000 | +0.000 | +0.001 | −0.000 |
| Knock out each query's top key (whole layer) | +0.002 | +0.053 | +0.041 | +0.059 |
| control: a random key in every row | +0.000 | +0.004 | +0.009 | +0.003 |
| Cap the layer's logits at 15 (≈ QK-on's max) | +0.008 | +0.143 | +0.004 | +0.001 |
| Uniform attention, whole layer | +0.034 | +0.911 | +0.267 | +0.089 |
| Uniform attention, every layer | +0.035 | +0.908 | +4.252 | +0.448 |

All six checkpoints, with per-head detail and the tokens involved, are in each run's `logit_probe.txt`.

### Observations (for you to interpret)

- **The large value is not a lone outlier.** Without QK-norm at LR 0.1, the whole layer's logit
  distribution is scaled up (90th percentile 5,000–16,000). The next-highest logit in the same row
  is about 92% of the max at step 40 (26,420 vs 28,708) and about 81% at step 300.
- **What it does:** at these magnitudes softmax is a hard argmax. 99–100% of layer-1 attention rows put
  all their weight on one key. So the logit's size carries no information beyond *which* key wins.
- **Knocking out the single max does nothing** in any checkpoint. The row just switches to its
  next-highest key, which is also near-certain. Knocking out every query's top key costs about as
  much (+0.04 to +0.06 nats) in healthy and unhealthy runs alike.
- **Capping at QK-on's scale** costs +0.14 nats in the step-300 QK-off LR 0.1 model, versus ~0 in the
  others. That model has learned to depend on the extreme logits, but it is also the worst model
  (val 5.29). Making attention uniform in layer 1 alone costs about as much as making it uniform
  everywhere (+0.91 both).
- At step 40 neither LR 0.1 model uses attention much (uniform everywhere: +0.03 nats). So step 40 is
  too early to say what the logit "does" for the model.

Possible next steps if you want to take this further (`[Your call]`): repeat on a few seeds, track
the same probe over training (save checkpoints at more steps), and check whether the one-hot heads
lock onto fixed positions. Per-head "attends to" stats are in the `.txt` files; at step 40, QK-off
heads each favour one position, e.g. key 8 for 22% of rows in head 1.

## `weight_plot.py`: logits next to the weights behind them (asked for 26/11/2026)

Supervisor: *"Interesting to plot the logits and their weights, visualise if most weights are exploding."*

```sh
.venv/bin/python analysis/weight_plot.py runs/<run_id> [runs/<run_id> ...]   # matplotlib: `uv sync` (plots group)
```

For each checkpoint and layer, on the same fixed batch as `logit_probe.py`: the attention-logit
distribution; the distribution of |w| over the entries of W_q, W_k (and W_v, which never enters the
logits, as a control) in units of the init std (0.02); and the norms of the query and key vectors.
Writes `figures/logits-weights.{png,pdf,json}`.

### Results, 27/11/2026

Five of the six probe checkpoints (all spike config, one seed; **a look, not evidence**). Figure:
`figures/logits-weights.png`. Numbers below are ranges over the 4 layers, from `figures/logits-weights.json`.

| Checkpoint | Logit max | W_q, W_k Frobenius norm vs init | Entries beyond 3 init stds | Top 1% of entries' share of ‖W‖² | Median \|q\|, \|k\| |
|---|---|---|---|---|---|
| QK-off, LR 0.1, step 40 | 2,000–28,700 | 11.5–15.1× | 88–98% | 3–7% | 98–288 |
| QK-off, LR 0.1, step 300 | 8,000–97,100 | 9.1–23.3× | 72–90% | 8–15% | 115–335 |
| QK-on, LR 0.1, step 300 | 14–20 | 12.3–22.2× | 77–85% | 10–13% | 111–302 |
| QK-off, LR 1e-3, step 300 | 15–20 | 1.1–1.2× | 1% | 8–9% | 4–6 |
| QK-on, LR 1e-3, step 300 | 7–8 | 1.1× | 1% | 8–9% | 3–5 |

Reference point: for weights still Gaussian (as at init), the top 1% of entries hold about 8–9% of ‖W‖²,
which is what the LR 1e-3 models show.

### Observations (for you to interpret)

- **At LR 0.1 most weights grow, not a few.** W_q and W_k are 9–23× their init norm and 72–98% of
  entries sit beyond 3 init stds. The top 1% of entries hold 3–15% of the squared norm, close to the
  Gaussian 8–9%. So the growth is spread across the matrix rather than concentrated in a handful of
  exploding weights. At step 40 it is even flatter than Gaussian (3–7%).
- **W_v grows too** (4.6–16.6× in QK-off, 9.1–11.5× in QK-on), so the growth is not specific to the
  weights that make the logits.
- **QK-norm does not stop the weights growing.** The QK-on LR 0.1 model has W_q/W_k as large as QK-off
  (12–22× init) and |q| up to ~300, but its logits stay at 14–20 because the norm divides the scale out.
  The logits differ by 3–4 orders of magnitude while the weights look alike.
- At LR 1e-3 the weights barely move from init (1.1–1.2×), with or without QK-norm.
- Logit size follows |q|·|k|: the QK-off LR 0.1 models have |q|, |k| of ~100–300 per head (vs ~5 at
  LR 1e-3), so dot products of order 10⁴ follow without any single weight being extreme.

`[Your call]`: whether this goes in the interim as an exploratory figure, and whether to pre-register
weight-norm growth as a mechanism metric alongside the max logit.
