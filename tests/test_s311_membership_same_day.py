"""S311, audit U06-05: two runs on one India date record the day's last list, in both Total Market timelines.

Run 1 downloads a list without X, run 2 (a catch-up, or GitHub's own slot after a dispatched one) has X back. The day's
event became {added: [X], removed: [X]}, which members_on reads as out, on a day both lists should have held X."""
from __future__ import annotations

import json
from datetime import date

import pytest

from scripts import build_membership_history as bmh
from scripts import update_membership_history as umh
from src.core import membership_history as mh
from src.engine.membership import members_on

FULL = [f"S{i:02d}" for i in range(20)] + ["XYZ"]
DAY, NEXT = "2026-12-30", "2026-12-31"
JUDGE = umh.index_rules.judge


@pytest.fixture
def night(tmp_path, monkeypatch):
    """One nightly run of both writers on `day` with NSE's list `symbols`; returns the history it leaves."""
    base = {"baseline": {"date": "2026-12-01", "symbols": FULL}, "changes": []}
    hist = tmp_path / "membership_history.json"
    hist.write_text(json.dumps({"schema_version": 2, **base, "indices": {"nifty_total_market": json.loads(json.dumps(base))}}))
    csv = tmp_path / "list.csv"
    monkeypatch.setattr(mh, "HISTORY_FILE", str(hist))
    monkeypatch.setattr(umh, "RECORDED", {"NIFTY TOTAL MARKET": str(csv)})
    monkeypatch.setattr(umh, "NOTICES", {})
    monkeypatch.setattr(umh.index_rules, "judge", lambda *a, **k: {})   # made-up lists, not of NSE's sizes (S295)
    monkeypatch.setattr(bmh, "ROOT", tmp_path)
    monkeypatch.setattr(bmh, "_git", lambda *a: "abc 2026-12-01")
    monkeypatch.setattr(bmh, "_symbols_at", lambda commit, path: FULL)

    def run(day: str, symbols: list[str]) -> dict:
        csv.write_text("Symbol\n" + "\n".join(symbols) + "\n")
        monkeypatch.setattr(umh, "india_today", lambda: day)
        monkeypatch.setattr(bmh, "ist_today", lambda: date.fromisoformat(day))
        umh.main()
        bmh.build_history("list.csv", hist, index_name="nifty_total_market", change_limit=0.15)
        return json.loads(hist.read_text())
    return run


def _both(history: dict, day: str) -> list[set]:
    return [members_on(history, day), members_on(history["indices"]["nifty_total_market"], day)]


def test_a_stock_back_in_the_second_run_never_left(night):
    first = night(DAY, FULL[:-1])
    assert all("XYZ" not in m for m in _both(first, DAY))
    second = night(DAY, FULL)
    assert _both(second, DAY) == [set(FULL), set(FULL)]
    assert second["changes"] == [] and second["indices"]["nifty_total_market"]["changes"] == []
    assert bmh.copies_differ(second, today=date(2026, 12, 30)) == ([], [])


def test_the_net_change_of_the_day_is_kept_and_an_ordinary_second_run_changes_nothing(night):
    night(DAY, FULL[:-1] + ["NEW"])                       # X out, NEW in
    after = night(DAY, FULL[1:-1] + ["NEW", "NEW2"])      # S00 out and NEW2 in as well
    want = {"date": DAY, "added": ["NEW", "NEW2"], "removed": ["S00", "XYZ"]}
    assert after["changes"] == [want] and after["indices"]["nifty_total_market"]["changes"] == [want]
    assert night(DAY, FULL[1:-1] + ["NEW", "NEW2"]) == after
    nxt = night(NEXT, FULL[1:-1] + ["NEW2"])
    assert _both(nxt, DAY) == [set(FULL[1:-1]) | {"NEW", "NEW2"}] * 2
    assert _both(nxt, NEXT) == [set(FULL[1:-1]) | {"NEW2"}] * 2


def test_a_second_list_that_breaks_a_rule_leaves_the_day_as_recorded(night, monkeypatch):
    monkeypatch.setattr(umh, "committed_list", lambda path: None)
    monkeypatch.setattr(umh.index_rules, "judge", JUDGE)
    monkeypatch.setattr(umh.index_rules, "SIZES", {"nifty_total_market": 20})   # this made-up index's size
    first = night(DAY, FULL[:-1])
    after = night(DAY, FULL[8:])
    assert after["changes"] == first["changes"]
    assert after["indices"]["nifty_total_market"]["changes"] == first["indices"]["nifty_total_market"]["changes"]


def test_a_notice_followed_index_takes_the_net_change_too():
    entry = {"baseline": {"date": "2026-12-01", "symbols": ["A", "X"]}, "changes": []}
    umh.record_dated(entry, DAY, [], ["X"], [])
    umh.record_dated(entry, DAY, ["X"], [], [])
    assert entry["changes"] == []
