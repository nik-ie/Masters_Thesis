# Pre-registration — QK-norm at <100M parameters

*Draft v0.1, 28/10/2026. Write the final version **before** the main sweep, commit it, and don't
edit it afterwards: changes go in the amendments table at the bottom, with a date and reason.
The commit timestamp is the proof of when it was registered.*

Supervisor: "You have a question 1, and then you will have an answer 1 (or a set?) — i.e. does this
happen? If so, does this hold?" Each hypothesis below says what result would support it and what
would count against it, so a surprise is recognisable as a surprise.

## Research question

> How does isolated QK-norm change the maximum stable learning rate and LR-sensitivity of
> <100M-parameter language models, and how does the learning rate at which it becomes necessary
> vary with depth?

*(Decided 08/12/2026: the "how" rewrite from `02-literature/protocol.md` §1, replacing the notebook
wording of 21/08/2026. H1, H2 → first part; H3 → second part.)*

## Hypotheses (from the notebook, 21/08/2026)

| | Hypothesis | Supported if… | Not supported if… |
|---|---|---|---|
| H1 | QK-norm's effect is LR-conditional: negligible or slightly negative at low LR, decisive at high LR | both parts hold at every depth (decided 08/12) | either part fails at any depth |
| H2 | QK-norm raises the maximum stable LR and lowers LR-sensitivity | both hold at every depth (decided 08/12) | either fails at any depth |
| H3 | The LR at which QK-norm becomes necessary falls as depth increases | non-increasing over all four depths (decided 08/12) | it rises between any two consecutive depths |

## Predictions (what I think will happen)

Supervisor, 12/11/2026: "Preregister on what you think will happen — helps in defence." Write the
expected *numbers* down before the main sweep, so the results can be compared against them.

| | Prediction | Why (paper / pilot evidence) |
|---|---|---|
| H1 | At LR ≤ 1e-3, the absolute difference in median final val loss (on − off) ≤ 0.05 nats; at LR ≥ 3e-2, QK-on lower by ≥ 0.5 nats; at every depth. (decided 08/12) | `[ ]` |
| H2 | QK-on's maximum stable LR is ≥ 1 grid step (half a decade) higher, and its LR sensitivity lower, at every depth. (decided 08/12) | `[ ]` |
| H3 | The threshold LR is non-increasing across depths {2, 4, 8, 12}. (decided 08/12) | `[ ]` |
| Mechanism | At LRs where QK-off diverges, its maximum attention logit is ≥ 100× QK-on's, and attention entropy collapses before the loss diverges. (decided 08/12) | `[ ]` |

## Definitions to fix before running

These need to be decided up front, because they change the answer. Suggestions follow the
literature in `02-literature/`; the choices are yours.

| Term | Options / suggestion | Decision |
|---|---|---|
| **Diverged** | loss NaN/inf, or final loss above the initial loss (Wortsman et al. use a final-loss threshold) | loss NaN/inf, or final val loss > ℓ₀ (decided 08/12) |
| **Max stable LR** | largest grid LR where all seeds finish without diverging | largest grid LR where the majority of seeds don't diverge; a 1–1 tie is broken by a third seed at that cell (decided 08/12) |
| **LR-sensitivity** | Wortsman et al. (2023, §2.2), checked against arXiv:2309.14322v2 on 10/11/2026: `E_{η∈[a,b]}[min(ℓ(𝒜(η)), ℓ₀) − ℓ*]`, where ℓ = final val loss, ℓ₀ = loss at initialisation, ℓ* = best loss over the range. They use AdamW, η ∈ {3e-4, 1e-3, 3e-3, 1e-2, 3e-2, 1e-1, 3e-1} | this formula, [a,b] = the full grid (decided 08/12) |
| **Becomes necessary** | lowest LR where QK-off diverges (or is worse by > X) and QK-on doesn't | lowest grid LR where QK-off diverges and QK-on doesn't (decided 08/12) |
| **Convergence speed** | steps to reach val loss L* | area under the validation-loss curve (decided 08/12) |
| Model sizes / depths | e.g. depth ∈ {2, 4, 8, 12} at fixed width; report non-embedding params | depth ∈ {2, 4, 8, 12}; width 512, 8 heads; GPT-2 BPE; "<100M" = non-embedding params (decided 08/12) |
| LR grid | e.g. log-spaced, 3e-4 … 3e-1, ~10 points ("dense" vs prior 3-point sweeps) | Wortsman's 7 points (3e-4 … 3e-1) + refinement points between the last stable and first diverged LR (decided 08/12) |
| Seeds | ≥ 2 per cell (notebook says 2); 3 if time allows | 2 per cell (+ a third at 1–1 ties) (decided 08/12) |
| Tokens / steps per run | fixed across all cells; constrained by the ~1–1.5 h/run budget | `[from the pilot, target 15 Dec 2026]` |
| Held fixed | AdamW (β=0.9, 0.95), wd 0.1, warmup, cosine schedule, batch, grad-clip 1.0, μP off, fp32 | as listed, unchanged from the spike (decided 08/12) |
| Mechanism metrics | max attention logit, attention entropy, activation kurtosis. Logging built and tested 10/11/2026 (`attn_metrics=True`, definitions in `nanogpt/attn_metrics.py`) | all three logged; the mechanism prediction uses max attention logit and entropy (decided 08/12) |
| QK-norm variant | LayerNorm on q, k (current code); L2 + scale and RMSNorm not used | LayerNorm (decided 08/12) |
| Conditions compared | QK-norm alone vs nothing (as now). Rybakov et al. (2024), flagged by Eoin 12/11/2026, also test softmax capping and QK-norm + capping. Include a capping arm, or state why not? | QK-norm on vs off only; no capping arm (decided 08/12) |

## Analysis plan

- Plot final val loss vs LR (log axis), QK on/off, one panel per depth, seeds as points.
- Report divergence counts per cell.
- Descriptive: medians and min–max across seeds, divergence counts; bootstrap confidence intervals on max stable LR and LR-sensitivity (decided 08/12).

## Exploratory (not pre-registered)

Anything noticed during the runs that isn't H1–H3 goes here, clearly labelled as exploratory.

- 12/11/2026: large-logit probe on the spike checkpoints (Eoin's question: what does the ~31,000
  logit do, what happens if you knock it out?). Script and results: `analysis/README.md`.

## Amendments

| Date | Change | Reason |
|---|---|---|
| | | |
