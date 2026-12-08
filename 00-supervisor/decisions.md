# Open decisions for the thesis

*Set out 27/11/2026 (Claude Code) from the thesis review. Each entry gives the options, the evidence
already in the repo, and what each choice changes. **No choice is made here.** Cormac's choices of 08/12/2026 are recorded under each heading as "Decided"; 18 was skipped. Record your decision in
the place listed under "Where it lands", and for anything pre-registered, commit before the main sweep.*

Legend: 🔒 blocks the pilot or sweep · 📝 needed for the write-up · ⚙️ admin

---

## Research questions and framing

### 1. RQ wording 📝
> **Decided 08/12/2026 (Cormac, in chat):** **B**, switch to a "how" question. Final wording still to write.
- **A. Keep the notebook wording** ("does isolated QK-norm improve… at what LR… how does that threshold shift"). Matches the proposal and CS6513 paper; RQ1 is a yes/no question.
- **B. Switch to the "how" rewrite** (protocol.md §1): "How does isolated QK-norm change the maximum stable learning rate and LR sensitivity of <100M models, and how does the LR at which it becomes necessary vary with depth?" Follows supervisor advice ("ask how, not if"); merges RQ1–RQ3 into one question with parts.
- Either way, the change since the proposal needs one sentence.
- *Where it lands:* Ch1 §1.4, preregistration.md, protocol.md §1.

### 2. Which RQ each hypothesis answers 📝
> **Decided 08/12/2026 (Cormac, in chat):** **A**, one-to-one: H1→RQ1, H2→RQ1, H3→RQ3. Relabel once the "how" RQ is worded.
- **A. One-to-one:** H1→RQ1, H2→RQ1 (max stable LR, sensitivity), H3→RQ3; RQ2 answered by the threshold definition (item 13) rather than a hypothesis.
- **B. H1→RQ2** (the LR-conditional effect *is* the "at what LR" question), H2→RQ1, H3→RQ3.
- **C.** Add an H for RQ2 explicitly.
- *Where it lands:* Ch1 Table 1.1.

### 3. Objectives 📝
> **Decided 08/12/2026 (Cormac, in chat):** keep all five objectives; no merge, no mechanism objective.
Five candidates are in Ch1 §1.3 (finish the review, commit the pre-registration, run the grid, report max stable LR and LR sensitivity per depth, release everything). Options: keep all five; merge 2–3 ("run the pre-registered grid"); add one for the mechanism metrics if those become a result. Objectives should be checkable at the end.

### 4. The gap argument after the Bhatti (2025) correction 📝 **(new from the fact-check)**
> **Decided 08/12/2026 (Cormac, in chat):** **A**, drop the "disagreement" framing.
The CS6513 intro said the two literatures "disagree at effectively the same scale" (70M). Checked 27/11: Bhatti tests only RoPE (not RMSNorm or GQA), at one fixed LR, with no compute-optimal budget. **Corrected 05/12 (Eoin):** the RoPE result is on ~430K-parameter character-level Tiny Shakespeare models (Table 3: 430,785 vs 414,401 params, not matched); the ~9M model is a WikiText-2 run with no technique comparison.
- **A. Drop the "disagreement" framing.** The gap stands on its own: no study isolates QK-norm across LRs or depths.
- **B. Restate it as a scale tension:** at ~430K a large-model technique (RoPE) did not help; at 70M QK-norm was the biggest architectural gain (IMU-1). Your study sits between and isolates one component.
- **C. Find a better counter-paper** during screening (e.g. a ≥10M study where a large-model component fails) and cite that instead.
- *Where it lands:* Ch1 §1.2 (marked `\todo`), Ch2 §2.6.

### 4b. What "small" means, and the gap after Henry et al. and Wortsman et al. 📝 **(new, Eoin 05/12)**
> **Decided 08/12/2026 (Cormac, in chat):** **A**, define "small" (e.g. <100M decoder-only LMs, non-embedding parameters) and say Henry is NMT, not LM.
Checked against the papers 05/12:
- Henry et al. (2020): QK-norm introduced in 31–48M-parameter NMT models; +0.928 BLEU mean over 5 pairs. Baseline also swaps ScaleNorm→LayerNorm (not isolated); no LR sweep; no seeds.
- Wortsman et al. (2024): LR sweeps with and without qk-layernorm, everything else fixed (z-loss 1e-4 on by default), from width-256 models up; depth vs width scaled with and without it. No seeds or error bars.
So "no study isolates QK-norm across learning rates" is too strong. Options:
- **A. Define small** (e.g. <100M decoder-only LMs, non-embedding count; ties to item 6) and say Henry is NMT, not LM.
- **B. Narrow the gap** to what neither does: a threshold LR per depth; seeds; z-loss off; small models as the object of study, not a proxy.
- **C. Both.**
- *Where it lands:* Ch1 §1.1–1.2 and Ch2 §2.6 (`\todo`s), interim §3.

---

## Experiment design (🔒 all of these go in preregistration.md before the sweep)

### 5. QK-norm variant 🔒
> **Decided 08/12/2026 (Cormac, in chat):** **LayerNorm on q, k** (current code).
| Option | Used by | Notes |
|---|---|---|
| **LayerNorm on q, k** (current code) | Wortsman et al., Chameleon; ViT-22B but **without centring or bias** (§2: "all LayerNorms were applied without bias and centering") | Matches the method template; mean-centres (unlike ViT-22B); already built and tested |
| **RMSNorm on q, k** | OLMo 2 | Closest to modern LMs; no mean-centring; small code change + re-test |
| **L2 + learnable scale** (no 1/√d) | Henry et al. (origin) | Different temperature behaviour; furthest from current practice |

Comparing variants is a second independent variable (scope; see item 12).

### 6. Parameter count and tokeniser 🔒
> **Decided 08/12/2026 (Cormac, in chat):** **A**, keep GPT-2 BPE; "<100M" means non-embedding parameters.
At 4×256 with GPT-2's 50,257-token vocabulary, ~13M of 16.03M parameters are embeddings.
- **A. Keep GPT-2 BPE, report non-embedding parameters**, and state that "<100M" means non-embedding. Standard in scaling work; no code change.
- **B. Train a small tokeniser on TinyStories** (e.g. 4k–8k tokens). Parameters go mostly to the transformer; faster runs; but a new artefact to build, test and document, and the spike runs no longer comparable.
- **C. Keep GPT-2, report total parameters.** Simplest, but depth changes look small relative to the embedding.
- Also fixes the intro's old "10–15M" figure (now a `\todo` in Ch3 §3.1).

### 7. Held-fixed settings 🔒
> **Decided 08/12/2026 (Cormac, in chat):** keep all held-fixed settings as in the spike.
Spike values: AdamW (0.9, 0.95), wd 0.1, warmup then cosine, clip 1.0, no bias, fp32, μP off. Options: keep (they match Wortsman et al.'s defaults, which makes comparison easy), or change warmup length/batch size from the pilot. Each one you change after seeing data is an amendment.

### 8. Grid 🔒
> **Decided 08/12/2026 (Cormac, in chat):** LR: Wortsman's 7 points + refinement between the last stable and first diverged LR. Depths: {2, 4, 8, 12}. Width/heads: 512/8. Seeds: 2.
- **LR points:** Wortsman's 7 (3e-4…3e-1, ½-decade steps) vs ~10–13 log-spaced (denser near the threshold; the "dense sweep" claim needs more than 7). Option: 7 coarse + extra points between the last stable and first diverged LR.
- **Depths:** {2,4,8,12} vs {2,4,6,8} vs 3 depths. More depths = better H3 answer, more compute.
- **Width/heads:** 256/4 (spike) vs 384/6 or 512/8 (closer to 100M with depth 12).
- **Seeds:** 2 (budget) vs 3 (a median and a spread).
- **Steps/tokens:** fixed by the pilot to ~1–1.5 h per run.
- Budget check: 2 × LRs × depths × seeds runs. E.g. 2×10×4×2 = 160 runs ≈ 160 h; 2×7×3×3 = 126 runs.

### 9. Definitions 🔒
> **Decided 08/12/2026 (Cormac, in chat):** Diverged: (a) NaN/inf **or** (b) final loss > ℓ₀. Max stable LR: majority of seeds; a 1–1 tie is broken by a third seed at that cell. Sensitivity range: full grid. Threshold: lowest LR where QK-off diverges and QK-on doesn't. Convergence speed: area under the validation-loss curve.
| Term | Options |
|---|---|
| Diverged | (a) loss NaN/inf; (b) final loss > initial loss ℓ₀ (Wortsman-style); (c) final loss > best + X nats. The spike showed (a) alone misses divergence under grad clipping |
| Max stable LR | largest grid LR where **all** seeds don't diverge vs **majority** of seeds |
| LR sensitivity range [a,b] | full grid (as Wortsman) vs a fixed 3-decade window |
| Becomes necessary (threshold) | lowest LR where QK-off diverges and QK-on doesn't vs lowest LR where QK-off is worse by > X nats |
| Convergence speed | steps to val loss L* (L* from the QK-off best at the lowest LR?) vs area under the loss curve |

### 10. Predictions and success criteria 🔒
> **Decided 08/12/2026 (Cormac, in chat):** H1: at LR ≤ 1e-3 the absolute on−off difference in median final val loss ≤ 0.05 nats; at LR ≥ 3e-2 QK-on lower by ≥ 0.5 nats; every depth. H2: QK-on max stable LR ≥ 1 grid step higher and LR sensitivity lower, every depth. H3: threshold LR non-increasing over {2, 4, 8, 12}. Mechanism: where QK-off diverges, its max attention logit ≥ 100× QK-on's and entropy collapses before the loss diverges. Supported if the prediction holds at every depth; not supported if it fails at any. "Why" column in preregistration.md still yours.
Write expected numbers before the sweep (supervisor, meeting 3). For each of H1–H3 and the mechanism: a prediction, "supported if", "not supported if". The pilot gives a basis for numbers; the spike already shows QK-off much worse at LR 0.1 (5.29 vs 3.90) and equal at 1e-3.

### 11. Statistics 🔒
> **Decided 08/12/2026 (Cormac, in chat):** **A + C**, descriptive (medians, min–max, divergence counts) plus bootstrap CIs.
- **A. Descriptive:** medians and min–max across seeds; divergence counts. Honest with 2–3 seeds.
- **B. Paired test** per cell (e.g. Wilcoxon on QK-on vs QK-off across seeds × LRs). Needs more seeds to mean much.
- **C. Bootstrap CIs** on max stable LR / LR sensitivity across seeds.

### 12. Conditions compared 🔒
> **Decided 08/12/2026 (Cormac, in chat):** **A**, QK-norm vs nothing; no capping arm.
- **A. QK-norm vs nothing** (current). Cleanest isolation; Rybakov et al. then cited as related work.
- **B. Add a soft-capping arm** (cap 50, as Gemma 2 / Rybakov). Answers "is QK-norm special or just one logit control?"; +50% runs.
- **C. Add QK-norm + capping.** Directly comparable to Rybakov's 1.5× result; +100% runs.

---

## Literature review

### 13. Screening cut-off 🔒 for the review
> **Decided 08/12/2026 (Cormac, in chat):** **A**, screen all 480.
- **A. Screen all 480** (top-down by rank). No new criterion.
- **B. Stop after N consecutive excludes** (a common stopping rule) — becomes a criterion: protocol §5 + deviations log.
- **C. Screen the top K** by rank and spot-check below. Same: must be declared.

### 14. Snowball iteration 2 seeds
> **Decided 08/12/2026 (Cormac, in chat):** all iteration-1 includes.
Options: all iteration-1 includes; only the `*` (close-to-RQ) ones; only those not already in the corpus. Stop when an iteration adds nothing new (Wohlin).

### 15. Google Scholar spot-check
> **Decided 08/12/2026 (Cormac, in chat):** run it (S1 by hand, log top 50).
Protocol §2 plans it but it hasn't been run. Options: run S1 by hand and log the top 50; or drop it from the protocol and say why (no API; OpenAlex + arXiv cover the venues).

### 16. British spellings in the search strings **(new)**
> **Decided 08/12/2026 (Cormac, in chat):** add British variants and re-run S1/A1 now (logged deviation).
All strings use "normalization". Options: check whether OpenAlex/arXiv stem or match "normalisation" (one test query each); if not, add the variants and re-run S1/A1 (logged as iteration-1 deviations; the cache makes it cheap); or state it as a limitation.

---

## Write-up and structure

### 17. Where the exploratory results go 📝
> **Decided 08/12/2026 (Cormac, in chat):** **A**, stays in the Results chapter, last section.
- **A. Results chapter, last section** (now). Clearly labelled; reader sees them alongside the main results.
- **B. Appendix.** Keeps Ch4 to the pre-registered results only.
- **C. Method chapter, "pilot and motivation"** — they shaped the definitions (divergence under grad clipping).

### 18. Chapter 3 length 📝
> *Not decided yet (skipped 08/12/2026).*
Ch3 has 11 sections mixing research method and software (logging, 4 UML diagrams, tests).
- **A. Keep as is.**
- **B. New chapter "Experimental apparatus"** (logging, diagrams, tests, environment) between Method and Results. Shows the engineering, which the programme may reward.
- **C. Move apparatus + tests to an appendix.**

### 19. Repository licence 📝
> **Decided 08/12/2026 (Cormac, in chat):** **MIT**.
MIT (matches nanoGPT; permissive), Apache-2.0 (patent grant), or CC-BY-4.0 for text + MIT for code. TinyStories is CDLA-Sharing-1.0: if derived data ships, it keeps that licence.

---

## Admin ⚙️

### 20. Department on the title page
> **Decided 08/12/2026 (Cormac, in chat):** no department line; faculty (Faculty of Science and Engineering) only.
UL lists ISE under no department on its site. Options: Department of Computer Science and Information Systems (set now, marked `\todo`), or whatever the programme handbook / ISE office says. Ask the programme office.
