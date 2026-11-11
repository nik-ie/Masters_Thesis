"""Checks on data/prepare_tinystories.py (story splitting and token files). No downloads."""
import numpy as np
import tiktoken

from conftest import HERE, load_module

prep = load_module("prepare_tinystories", f"{HERE}/data/prepare_tinystories.py")


def test_stories_split_on_endoftext(tmp_path):
    p = tmp_path / "s.txt"
    p.write_text("Once upon a time.\nThe end.\n<|endoftext|>\nA cat sat.<|endoftext|>Last one\n\n<|endoftext|>\n\n")
    assert list(prep.stories(p)) == ["Once upon a time.\nThe end.", "A cat sat.", "Last one"]


def test_stories_keeps_final_story_without_separator(tmp_path):
    p = tmp_path / "s.txt"
    p.write_text("One.<|endoftext|>Two.")
    assert list(prep.stories(p)) == ["One.", "Two."]


def test_write_bin_round_trip(tmp_path):
    enc = tiktoken.get_encoding("gpt2")
    out = tmp_path / "x.bin"
    n = prep.write_bin(["Hello there.", "Bye."], out, enc)
    ids = np.fromfile(out, dtype=np.uint16)
    assert len(ids) == n
    assert ids[-1] == enc.eot_token
    assert enc.decode(ids.tolist()) == "Hello there.<|endoftext|>Bye.<|endoftext|>"
    assert ids.max() < 2 ** 16  # GPT-2 vocab fits in uint16


def test_spike_dataset_matches_its_record():
    """If the spike data is present locally, its .bin files match the token counts in prep.json."""
    import json, os, pytest
    d = os.path.join(HERE, "data", "tinystories_spike")
    if not os.path.exists(os.path.join(d, "prep.json")):
        pytest.skip("spike dataset not prepared on this machine")
    meta = json.load(open(os.path.join(d, "prep.json")))
    for split in ("train", "val"):
        assert os.path.getsize(os.path.join(d, f"{split}.bin")) == 2 * meta["tokens"][split]
