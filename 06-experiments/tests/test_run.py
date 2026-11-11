"""Checks on run.py: parsing, logging, divergence stop, and end-to-end reproducibility.

The end-to-end tests launch real (tiny, CPU) training runs into a temp folder, so the
real runs/index.csv is never touched.
"""
import csv
import json
import os

import pytest

import run
from conftest import check_snapshot


# ---- parsing helpers --------------------------------------------------------

@pytest.mark.parametrize("raw, value", [
    ("3", 3), ("3e-3", 0.003), ("0.1", 0.1), ("True", True), ("False", False), ("mps", "mps"),
])
def test_parse_value(raw, value):
    assert run.parse_value(raw) == value and type(run.parse_value(raw)) is type(value)


def test_num_handles_nan_and_inf():
    assert run.num("1.5") == 1.5
    assert run.num("nan") != run.num("nan")
    assert run.num("inf") == float("inf")
    assert run.num("garbage") != run.num("garbage")  # unparsable -> nan, not a crash


def test_regexes_match_nanogpt_output():
    # these are the exact print formats in nanogpt/train.py and model.py
    m = run.ITER_RE.match("iter 120: loss 3.4512, time 290.11ms, mfu -100.00%")
    assert m and m.groups() == ("120", "3.4512", "290.11")
    m = run.ITER_RE.match("iter 7: loss nan, time 290.11ms, mfu -100.00%")
    assert m and m.group(2) == "nan"
    m = run.EVAL_RE.match("step 300: train loss 3.4012, val loss 3.4590")
    assert m and m.groups() == ("300", "3.4012", "3.4590")
    assert run.PARAMS_RE.search("number of parameters: 16.03M").group(1) == "16.03"


# ---- end-to-end -------------------------------------------------------------

TINY_CONFIG = """
dataset = 'fake'
device = 'cpu'
dtype = 'float32'
compile = False
n_layer = 2
n_head = 2
n_embd = 32
block_size = 32
bias = False
dropout = 0.0
qk_norm = False
batch_size = 4
gradient_accumulation_steps = 1
learning_rate = 1e-3
max_iters = 20
lr_decay_iters = 20
min_lr = 1e-4
warmup_iters = 2
weight_decay = 0.1
grad_clip = 1.0
eval_interval = 10
eval_iters = 2
log_interval = 5
always_save_checkpoint = False
seed = 1337
"""


@pytest.fixture
def launch(tmp_path, tiny_dataset, monkeypatch):
    """Run run.main() into a temp runs/ folder; return the run folder and parsed outputs."""
    runs = tmp_path / "runs"
    runs.mkdir()
    monkeypatch.setattr(run, "RUNS", str(runs))
    cfg = tmp_path / "tiny.py"
    cfg.write_text(TINY_CONFIG)

    def go(name, *overrides, diverge_loss=None):
        argv = [name, str(cfg), f"data_root={tiny_dataset}", *overrides, "--note", "pytest"]
        if diverge_loss is not None:
            argv += ["--diverge-loss", str(diverge_loss)]
        run.main(argv)
        (run_dir,) = [d for d in runs.iterdir() if d.is_dir() and d.name.endswith("_" + name)]
        record = json.load(open(run_dir / "run.json"))
        metrics = [json.loads(l) for l in open(run_dir / "metrics.jsonl")]
        index = list(csv.DictReader(open(runs / "index.csv")))
        return run_dir, record, metrics, index

    return go


def test_run_writes_complete_log(launch):
    run_dir, rec, metrics, index = launch("basic")
    assert rec["status"] == "completed"
    for key in ("run_id", "command", "config_requested", "git", "nanogpt_upstream_commit", "data",
                "environment", "summary", "started", "finished", "wall_seconds"):
        assert key in rec, key
    assert len(rec["git"]["commit"]) == 40
    assert rec["note"] == "pytest"
    assert rec["summary"]["diverged_at_iter"] is None
    assert rec["summary"]["best_val_loss"] is not None

    used = json.load(open(run_dir / "config.json"))  # written by train.py: what actually ran
    assert used["qk_norm"] is False and used["seed"] == 1337 and used["max_iters"] == 20

    assert [m["iter"] for m in metrics if m["type"] == "eval"] == [0, 10, 20]
    assert [m["iter"] for m in metrics if m["type"] == "train"] == [0, 5, 10, 15, 20]

    assert len(index) == 1
    row = index[0]
    assert row["status"] == "completed" and row["qk_norm"] == "False" and row["note"] == "pytest"
    assert row["git_commit"] == rec["git"]["commit"][:10]


def test_overrides_reach_nanogpt(launch):
    run_dir, rec, _, _ = launch("overrides", "qk_norm=True", "learning_rate=3e-3", "seed=7")
    used = json.load(open(run_dir / "config.json"))
    assert used["qk_norm"] is True and used["learning_rate"] == 0.003 and used["seed"] == 7
    assert rec["config_requested"]["qk_norm"] is True


def test_divergence_stop(launch):
    _, rec, metrics, index = launch("diverge", diverge_loss=1.0)  # initial loss ~10.8 > 1
    assert rec["status"] == "diverged"
    assert rec["summary"]["diverged_at_iter"] == 0
    assert index[0]["status"] == "diverged" and index[0]["diverged_at"] == "0"
    assert [m["type"] for m in metrics].count("train") == 1  # stopped straight away


def test_same_seed_same_result_different_seed_different_result(launch):
    def losses(name, *ov):
        return [m["loss"] for m in launch(name, *ov)[2] if m["type"] == "train"]

    a, b, c = losses("rep-a"), losses("rep-b"), losses("rep-c", "seed=2")
    assert a == b
    assert a != c


def test_training_snapshot(launch):
    """Locks the exact loss curve of a tiny CPU run with QK-norm off and on.

    If this fails after a code change that should not affect training, something changed
    the training maths. If the change was intended, refresh with UPDATE_SNAPSHOTS=1.
    """
    out = {}
    for qk in (False, True):
        _, rec, metrics, _ = launch(f"snap-qk{qk}", f"qk_norm={qk}")
        out[f"qk_{qk}"] = {
            "train": {str(m["iter"]): m["loss"] for m in metrics if m["type"] == "train"},
            "val": {str(m["iter"]): m["val_loss"] for m in metrics if m["type"] == "eval"},
            "params_M": rec["summary"]["params_millions_nanogpt_count"],
        }
    # the train log is rounded to 4 d.p. by nanoGPT, so compare at that precision
    check_snapshot("training_tiny_cpu", out, rel=0, abs_=2e-4)


def test_attn_metrics_logged_and_do_not_change_training(launch):
    """attn_metrics=True adds 'attn' lines but leaves every loss identical to a run without it."""
    _, _, plain, _ = launch("metrics-off")
    _, rec, with_m, _ = launch("metrics-on", "attn_metrics=True")
    losses = lambda ms: [(m["type"], m["iter"], m.get("loss"), m.get("val_loss")) for m in ms if m["type"] != "attn"]
    assert losses(plain) == losses(with_m)
    attn = [m for m in with_m if m["type"] == "attn"]
    assert [m["iter"] for m in attn] == [0, 10, 20]
    assert all(len(m["max_logit"]) == 2 and len(m["entropy"]) == 2 and len(m["kurtosis"]) == 2 for m in attn)
    assert rec["summary"]["last_attn_metrics"]["iter"] == 20
    assert not any(m["type"] == "attn" for m in plain)
