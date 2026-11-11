"""Checks on nanogpt/attn_metrics.py (the mechanism metrics)."""
import math

import numpy as np
import pytest
import torch

from attn_metrics import attention_logits, attention_metrics, fixed_batch, kurtosis
from test_model import CFG, batch, make


@pytest.mark.parametrize("qk_norm", [False, True])
def test_logits_are_the_ones_the_model_uses(qk_norm):
    """softmax(our logits) @ v, through c_proj, must reproduce the attention module's own output."""
    m = make(qk_norm).eval()
    attn, h = m.transformer.h[0].attn, torch.randn(2, CFG["block_size"], CFG["n_embd"])
    with torch.no_grad():
        p = torch.softmax(attention_logits(attn, h), dim=-1)
        _, _, v = attn.c_attn(h).split(CFG["n_embd"], dim=2)
        B, T, C = h.shape
        v = v.view(B, T, attn.n_head, C // attn.n_head).transpose(1, 2)
        y = attn.c_proj((p @ v).transpose(1, 2).reshape(B, T, C))
        assert torch.allclose(y, attn(h), atol=1e-5)


def test_metrics_shape_and_ranges():
    m = make(False)
    out = attention_metrics(m, batch()[0])
    assert set(out) == {"max_logit", "entropy", "kurtosis"}
    assert all(len(v) == CFG["n_layer"] for v in out.values())
    assert all(0 <= e <= math.log(CFG["block_size"]) for e in out["entropy"])
    assert m.training  # restores train mode


def test_qk_norm_bounds_max_logit():
    """Scaling W_q, W_k by 10 multiplies the logits by 100 without QK-norm, and leaves them alone with it."""
    x = batch()[0]

    def max_logit(qk_norm, scale):
        m = make(qk_norm)
        with torch.no_grad():
            for blk in m.transformer.h:
                blk.attn.c_attn.weight[: 2 * CFG["n_embd"]] *= scale
        return attention_metrics(m, x)["max_logit"][0]

    assert max_logit(False, 10.0) == pytest.approx(100 * max_logit(False, 1.0), rel=1e-2)
    # not exactly equal: LayerNorm's eps matters a little while q, k are tiny at init
    assert max_logit(True, 10.0) == pytest.approx(max_logit(True, 1.0), rel=1e-2)


def test_entropy_collapses_when_logits_blow_up():
    m = make(False)
    x = batch()[0]
    before = attention_metrics(m, x)["entropy"][0]
    with torch.no_grad():
        m.transformer.h[0].attn.c_attn.weight[: 2 * CFG["n_embd"]] *= 30.0
    assert attention_metrics(m, x)["entropy"][0] < 0.5 * before


def test_kurtosis_of_known_distributions():
    g = torch.Generator().manual_seed(0)
    assert kurtosis(torch.randn(200_000, generator=g)) == pytest.approx(3.0, abs=0.05)
    assert kurtosis(torch.rand(200_000, generator=g)) == pytest.approx(1.8, abs=0.05)
    outliers = torch.randn(200_000, generator=g)
    outliers[:20] = 100.0
    assert kurtosis(outliers) > 30


def test_fixed_batch_is_deterministic_and_uses_no_rng(tmp_path):
    np.arange(1000, dtype=np.uint16).tofile(tmp_path / "val.bin")
    state = torch.get_rng_state()
    a = fixed_batch(str(tmp_path / "val.bin"), 32, 4, "cpu")
    assert torch.equal(state, torch.get_rng_state())
    assert torch.equal(a, fixed_batch(str(tmp_path / "val.bin"), 32, 4, "cpu"))
    assert a.shape == (4, 32) and a[1, 0].item() == 32


@pytest.mark.skipif(not torch.backends.mps.is_available(), reason="no Apple GPU")
@pytest.mark.parametrize("qk_norm", [False, True])
def test_metrics_run_on_mps_and_match_cpu(qk_norm):
    """The real runs use MPS; the metrics must work there and agree with CPU."""
    m, x = make(qk_norm), batch()[0]
    cpu = attention_metrics(m, x)
    mps = attention_metrics(m.to("mps"), x.to("mps"))
    for k in cpu:
        assert mps[k] == pytest.approx(cpu[k], rel=1e-3, abs=1e-3), k
