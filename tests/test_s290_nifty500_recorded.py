"""S290 (owner, 7 Dec 2026: "may be we don't have full universe of indices, let's do it now"): the Nifty 500, the
Backtest's default universe, is recorded every night like the Nifty 1000, and is still not ranked."""
from __future__ import annotations

import copy
import importlib.util
import json
from pathlib import Path

from src.core import config
from src.loaders import indices_loader as il

ROOT = Path(__file__).resolve().parents[1]


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_the_nifty_500_is_recorded_under_its_history_key_and_not_ranked():
    assert "NIFTY 500" in config.RECORDED_INDICES_URLS and "NIFTY 500" in config.RECORDED_INDICES_LOCAL
    assert "NIFTY 500" not in config.INDICES_URLS                  # the ranked universe is unchanged
    umh = _load("update_membership_history", ROOT / "scripts" / "update_membership_history.py")
    assert umh.INDEX_KEYS["NIFTY 500"] == "nifty_500"             # the key the Backtest reads
    history = json.loads((ROOT / "data" / "membership_history.json").read_text(encoding="utf-8"))
    assert "nifty_500" in history["indices"]                       # so the first night diffs, not re-baselines


def test_its_bound_is_the_owner_s_10_percent():
    # Owner, 8 Dec 2026: "We should have 10% limit". 50 of 500, both ways (S295); every review since 2016 fits
    # (largest 33 of 500, 28 Mar 2024).
    umh = _load("update_membership_history", ROOT / "scripts" / "update_membership_history.py")
    assert umh.MAX_REMOVED_SHARE["nifty_500"] == 0.10
    previous = {f"S{i}" for i in range(500)}
    assert umh.removal_refused("nifty_500", previous, {f"S{i}" for i in range(50)}) is None
    assert "nifty_500" in umh.removal_refused("nifty_500", previous, {f"S{i}" for i in range(51)})
    assert umh.addition_refused("nifty_500", previous, {f"N{i}" for i in range(50)}) is None
    assert "add 51 of its 500" in umh.addition_refused("nifty_500", previous, {f"N{i}" for i in range(51)})


def test_a_short_nifty_500_download_keeps_the_committed_list():
    assert "fewer than 475" in il._list_problem("NIFTY 500", "Symbol,Industry\n" + "A,X\n" * 400)
    assert il._list_problem("NIFTY 500", "Symbol,Industry\n" + "".join(f"S{i},X\n" for i in range(500))) == ""


def test_a_nifty_500_change_after_the_freeze_does_not_move_the_frozen_hash():
    fh = _load("freeze_history", ROOT / "nse_index_rebuild" / "freeze_history.py")
    hist = json.loads((ROOT / "data" / "membership_history.json").read_text(encoding="utf-8"))
    later = copy.deepcopy(hist)
    later["indices"]["nifty_500"]["changes"].append({"date": "2026-12-08", "added": ["NEWCO"], "removed": ["OLDCO"]})
    assert fh.digest(fh.frozen_view(later)) == fh.digest(fh.frozen_view(hist))
