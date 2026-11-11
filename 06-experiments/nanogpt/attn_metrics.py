"""[thesis] Attention / activation measurements for the mechanism metrics.

Not part of upstream nanoGPT. Read-only: it runs the model under no_grad on a fixed batch and
changes nothing about training (it uses no torch RNG, so losses are identical with it on or off;
tests/test_attn_metrics.py checks this).

Per layer, on one fixed batch of validation text:
  max_logit    largest pre-softmax attention logit q·k/sqrt(d) over unmasked positions, all heads.
               The quantity Dehghani et al. (2023) and Wortsman et al. (2023) report growing
               without bound before instability; QK-norm bounds it.
  entropy      mean Shannon entropy (nats) of the attention rows, averaged over heads, queries and
               batch. "Entropy collapse" (Zhai et al. 2023) is this going towards 0.
  kurtosis     kurtosis (Pearson, normal = 3) of the block's output activations, all values pooled.
               Large values = a few outlier features ("massive activations", Sun et al. 2024).
These follow the preregistration's candidate list; the exact definitions are a methods choice
to confirm (e.g. entropy per head rather than averaged, kurtosis per channel).
"""
import math

import numpy as np
import torch


def fixed_batch(data_path, block_size, n, device):
    """The first n consecutive blocks of a token file. Deterministic, uses no RNG."""
    data = np.memmap(data_path, dtype=np.uint16, mode="r")
    n = max(1, min(n, (len(data) - 1) // block_size))
    x = torch.from_numpy(np.array(data[: n * block_size], dtype=np.int64)).view(n, block_size)
    return x.to(device)


def attention_logits(attn, h):
    """Pre-softmax causal attention logits (B, nh, T, T) exactly as CausalSelfAttention computes them."""
    B, T, C = h.size()
    q, k, _ = attn.c_attn(h).split(attn.n_embd, dim=2)
    q = q.view(B, T, attn.n_head, C // attn.n_head).transpose(1, 2)
    k = k.view(B, T, attn.n_head, C // attn.n_head).transpose(1, 2)
    if getattr(attn, "qk_norm", False):
        q, k = attn.q_norm(q), attn.k_norm(k)
    logits = (q @ k.transpose(-2, -1)) * (1.0 / math.sqrt(k.size(-1)))
    mask = torch.ones(T, T, dtype=torch.bool, device=h.device).tril()
    return logits.masked_fill(~mask, float("-inf"))


def kurtosis(x):
    x = x.detach().cpu().double().flatten()  # move first: MPS has no float64
    d = x - x.mean()
    var = (d ** 2).mean()
    return ((d ** 4).mean() / var ** 2).item() if var > 0 else float("nan")


@torch.no_grad()
def attention_metrics(model, idx):
    """Per-layer lists of max_logit, entropy and kurtosis for token batch idx (B, T)."""
    was_training = model.training
    model.eval()
    tr = model.transformer
    pos = torch.arange(idx.size(1), dtype=torch.long, device=idx.device)
    x = tr.drop(tr.wte(idx) + tr.wpe(pos))
    out = {"max_logit": [], "entropy": [], "kurtosis": []}
    for block in tr.h:
        logits = attention_logits(block.attn, block.ln_1(x))
        p = torch.softmax(logits.float(), dim=-1)
        ent = -(p * torch.log(p.clamp_min(1e-30))).sum(-1)
        out["max_logit"].append(round(logits[torch.isfinite(logits)].max().item(), 4))
        out["entropy"].append(round(ent.mean().item(), 4))
        x = block(x)  # the real block forward, so later layers see exactly what training sees
        out["kurtosis"].append(round(kurtosis(x), 4))
    model.train(was_training)
    return out
