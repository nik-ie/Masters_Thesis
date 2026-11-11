"""Checks on the QK-norm change to nanoGPT's model.py (the independent variable)."""
import torch

from conftest import check_snapshot
from model import GPT, GPTConfig

CFG = dict(n_layer=2, n_head=4, n_embd=64, block_size=32, vocab_size=512, dropout=0.0, bias=False)


def make(qk_norm, seed=0, module=None, **over):
    torch.manual_seed(seed)
    cfg = {**CFG, **over}
    if module is None:
        return GPT(GPTConfig(**cfg, qk_norm=qk_norm))
    return module.GPT(module.GPTConfig(**cfg))  # upstream has no qk_norm field


def batch(seed=1):
    g = torch.Generator().manual_seed(seed)
    x = torch.randint(0, CFG["vocab_size"], (2, CFG["block_size"]), generator=g)
    y = torch.randint(0, CFG["vocab_size"], (2, CFG["block_size"]), generator=g)
    return x, y


def test_qk_off_is_exactly_upstream(upstream_model):
    """qk_norm=False must be bit-for-bit the vendored nanoGPT: same weights, same output."""
    ours, theirs = make(False), make(False, module=upstream_model)
    a, b = ours.state_dict(), theirs.state_dict()
    assert a.keys() == b.keys()
    for k in a:
        assert torch.equal(a[k], b[k]), k
    x, y = batch()
    ours.eval(), theirs.eval()
    with torch.no_grad():
        la, lossa = ours(x, y)
        lb, lossb = theirs(x, y)
    assert torch.equal(la, lb) and torch.equal(lossa, lossb)


def test_qk_on_and_off_start_from_the_same_weights():
    """Same seed -> every shared weight is identical, so the on/off comparison is fair."""
    off, on = make(False).state_dict(), make(True).state_dict()
    extra = set(on) - set(off)
    assert set(off) <= set(on)
    assert extra == {f"transformer.h.{i}.attn.{n}.weight" for i in range(CFG["n_layer"]) for n in ("q_norm", "k_norm")}
    for k in off:
        assert torch.equal(off[k], on[k]), k


def test_qk_norm_adds_two_norm_scales_per_layer():
    head_dim = CFG["n_embd"] // CFG["n_head"]
    diff = make(True).get_num_params() - make(False).get_num_params()
    assert diff == CFG["n_layer"] * 2 * head_dim
    with_bias = make(True, bias=True).get_num_params() - make(False, bias=True).get_num_params()
    assert with_bias == CFG["n_layer"] * 4 * head_dim  # weight + bias for q and k


def test_qk_norm_normalises_each_head_of_q_and_k():
    model = make(True).eval()
    seen = {}
    attn = model.transformer.h[0].attn
    attn.q_norm.register_forward_hook(lambda m, i, o: seen.__setitem__("q", (i[0], o)))
    attn.k_norm.register_forward_hook(lambda m, i, o: seen.__setitem__("k", (i[0], o)))
    with torch.no_grad():
        model(batch()[0])
    head_dim = CFG["n_embd"] // CFG["n_head"]
    for name in ("q", "k"):
        before, after = seen[name]
        assert after.shape == (2, CFG["n_head"], CFG["block_size"], head_dim)  # per head, not over all channels
        assert torch.allclose(after.mean(-1), torch.zeros(()), atol=1e-5)
        # LayerNorm eps (1e-5) pulls variance a little under 1 when q/k are small at init
        assert torch.allclose(after.var(-1, unbiased=False), torch.ones(()), atol=1e-2)
        assert not torch.allclose(before.var(-1, unbiased=False), torch.ones(()), atol=1e-1)


def test_qk_norm_bounds_logits_when_qk_weights_grow():
    """The point of QK-norm: scaling W_q, W_k up blows up the loss without it, not with it."""
    x, y = batch()

    def loss_with_scaled_qk(qk_norm, scale):
        m = make(qk_norm).eval()
        with torch.no_grad():
            for blk in m.transformer.h:
                w = blk.attn.c_attn.weight  # rows: [q; k; v]
                w[: 2 * CFG["n_embd"]] *= scale
            return m(x, y)[1].item()

    off = loss_with_scaled_qk(False, 1.0), loss_with_scaled_qk(False, 100.0)
    on = loss_with_scaled_qk(True, 1.0), loss_with_scaled_qk(True, 100.0)
    assert on[0] == on[1] or abs(on[0] - on[1]) < 1e-4  # LayerNorm is scale-invariant
    assert abs(off[0] - off[1]) > 1e-3


def test_forward_snapshot():
    """Locks the exact initial loss and logits for a fixed seed, for both settings."""
    x, y = batch()
    out = {}
    for qk in (False, True):
        m = make(qk).eval()
        with torch.no_grad():
            logits, loss = m(x, y)
        out[f"qk_{qk}"] = {
            "loss": round(loss.item(), 6),
            "logits_sum": round(logits.sum().item(), 4),
            "logits_first5": [round(v, 6) for v in logits[0, 0, :5].tolist()],
            "num_params": m.get_num_params(),
        }
    check_snapshot("model_forward", out)
