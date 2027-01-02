"""S264 X00-014: a job that commits files reads its own checkout, never the last published app pack.

`app_pack.resolve` serves the pack's copy of 36 files whenever R2 keys are in the environment. A sync job's step
that holds the keys (to read the Screener store) so read the pack published after the previous night's commit, not
the files the same job had just written. 4 Dec 2026 (daily_sync 47417548521): sync_data wrote a Smallcap 250 list
without HEGRAPHITE and the membership record took it out, but the former-member rebuild read "751 unique stocks"
from the pack, so HEGRAPHITE was neither priced nor listed unavailable, and `test_former_members` failed on main.
Every workflow that holds R2 keys and commits sets APP_PACK_OFF, and `resolve` then returns the path as given.
"""
from __future__ import annotations

import re
from pathlib import Path

import yaml

from src.loaders import app_pack as ap

ROOT = Path(__file__).resolve().parents[1]


class _R2:
    def __init__(self, body):
        self.body = body

    def resolve_current(self, dataset):
        return type("Ref", (), {"revision_sha256": ap.sha256(self.body)})()

    def read_bytes(self, ref):
        return self.body


def test_a_job_reads_its_checkout_even_with_a_pack_held(monkeypatch, tmp_path):
    monkeypatch.setitem(ap.__dict__, "_STATE", {"dir": None, "revision": None, "checked": 0.0, "files": {}})
    monkeypatch.setenv("APP_PACK_DIR", str(tmp_path / "packdir"))
    monkeypatch.delenv(ap.OFF_ENV, raising=False)
    (tmp_path / "data" / "indices").mkdir(parents=True)
    rel = "data/indices/ind_niftysmallcap250list.csv"
    (tmp_path / rel).write_text("Symbol\nHEGRAPHITE\n")                 # last night's list, in the pack
    ap.refresh(_R2(ap.build(tmp_path, files=(rel,))), force=True)
    target = ROOT / rel
    assert ap.resolve(target) != target, "a page reads the pack"
    monkeypatch.setenv(ap.OFF_ENV, "1")
    assert ap.resolve(target) == target and ap.resolve(str(target)) == str(target), "a job reads the checkout"


def _workflows():
    for p in sorted((ROOT / ".github" / "workflows").glob("*.yml")):
        yield p, p.read_text(encoding="utf-8")


def test_every_workflow_that_holds_r2_keys_and_commits_sets_the_switch():
    named = []
    for p, text in _workflows():
        if "R2_ACCESS_KEY_ID" not in text or not re.search(r"git (add|commit)", text):
            continue
        named.append(p.stem)
        env = yaml.safe_load(text).get("env") or {}
        assert str(env.get(ap.OFF_ENV)) == "1", f"{p.name}: commits and holds R2 keys, so set {ap.OFF_ENV}"
    assert {"daily_sync", "monthly_track_record", "screener_sync"} <= set(named)


def test_no_page_or_check_workflow_turns_the_pack_off():
    for p, text in _workflows():
        # these two make nse_long_prices.yml's prices again, so from what that job reads
        if ap.OFF_ENV in text and p.name not in ("own_test_tables.yml", "nse_long_ohlcv.yml"):
            assert re.search(r"git (add|commit)", text), f"{p.name} commits nothing; it should read what pages read"
