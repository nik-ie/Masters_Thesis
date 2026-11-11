"""Shared test helpers.

Run from 06-experiments/:   .venv/bin/python -m pytest
Refresh snapshots after an intended change:   UPDATE_SNAPSHOTS=1 .venv/bin/python -m pytest
(then check the snapshot diff in git before committing it).
"""
import importlib.util
import json
import math
import os
import subprocess
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # 06-experiments/
NANOGPT = os.path.join(HERE, "nanogpt")
SNAPSHOTS = os.path.join(HERE, "tests", "snapshots")
UPSTREAM_COMMIT = "971caa8"  # the commit that vendored nanoGPT unmodified

for p in (HERE, NANOGPT):
    if p not in sys.path:
        sys.path.insert(0, p)


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="session")
def upstream_model(tmp_path_factory):
    """nanoGPT's model.py exactly as vendored, before any [thesis] change."""
    src = subprocess.run(["git", "show", f"{UPSTREAM_COMMIT}:06-experiments/nanogpt/model.py"],
                         cwd=HERE, capture_output=True, text=True, check=True).stdout
    path = tmp_path_factory.mktemp("upstream") / "upstream_model.py"
    path.write_text(src)
    return load_module("upstream_model", str(path))


@pytest.fixture(scope="session")
def tiny_dataset(tmp_path_factory):
    """A small fake token dataset in nanoGPT's format: <root>/fake/{train,val}.bin."""
    root = tmp_path_factory.mktemp("data")
    d = root / "fake"
    d.mkdir()
    rng = np.random.default_rng(0)
    rng.integers(0, 50257, size=20_000, dtype=np.uint16).tofile(d / "train.bin")
    rng.integers(0, 50257, size=4_000, dtype=np.uint16).tofile(d / "val.bin")
    return str(root)


def check_snapshot(name, actual, rel=1e-5, abs_=1e-6):
    """Compare `actual` (a JSON-able dict) with tests/snapshots/<name>.json.

    Floats are compared with a small tolerance. UPDATE_SNAPSHOTS=1 rewrites the file instead.
    """
    path = os.path.join(SNAPSHOTS, f"{name}.json")
    if os.environ.get("UPDATE_SNAPSHOTS") == "1" or not os.path.exists(path):
        os.makedirs(SNAPSHOTS, exist_ok=True)
        with open(path, "w") as f:
            json.dump(actual, f, indent=2, sort_keys=True)
            f.write("\n")
        if os.environ.get("UPDATE_SNAPSHOTS") != "1":
            pytest.fail(f"snapshot {name} did not exist; wrote it. Check it, then re-run.")
        return
    expected = json.load(open(path))
    _compare(expected, actual, name, rel, abs_)


def _compare(exp, act, where, rel, abs_):
    if isinstance(exp, dict):
        assert isinstance(act, dict) and set(exp) == set(act), f"{where}: keys differ: {set(exp) ^ set(act)}"
        for k in exp:
            _compare(exp[k], act[k], f"{where}.{k}", rel, abs_)
    elif isinstance(exp, list):
        assert isinstance(act, list) and len(exp) == len(act), f"{where}: length differs"
        for i, (e, a) in enumerate(zip(exp, act)):
            _compare(e, a, f"{where}[{i}]", rel, abs_)
    elif isinstance(exp, float) or isinstance(act, float):
        assert math.isclose(exp, act, rel_tol=rel, abs_tol=abs_), (
            f"{where}: expected {exp}, got {act}. If this change is intended, "
            "re-run with UPDATE_SNAPSHOTS=1 and commit the new snapshot.")
    else:
        assert exp == act, f"{where}: expected {exp!r}, got {act!r}"
