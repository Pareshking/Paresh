"""S310, audit L4 / U03_record-08: the canonical parity gate's check 5 (Actions' planner against the record's latest
rebalance) for Nano Cap and the Nifty 1000, beside the 750's.

The gate runs on every pull request and on main, so a system it cannot check is SKIP with the reason, never FAIL
and never a crash. The scenarios run in one subprocess: the script configures logging when it is imported, which
must not leak into the rest of the suite (as in test_s264_c10_038_python_warnings.py).
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]

SCENARIOS = r"""
import json, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import pandas as pd
import requests
from scripts import canonical_parity_check as c

# Ninety-five ranked names, all through both filters: S00..S89, then X01..X05 below the top 90, the place a holding is
# kept to at a 2027 signal (40 to the November one).
syms = [f"S{i:02d}" for i in range(90)] + [f"X{i:02d}" for i in range(1, 6)]
rank = pd.DataFrame({"Symbol": syms, "Rank": range(1, 96), "Above 50 EMA": True, "Above 200 EMA": True, "Near 52W High": True,
                     "Data Gap": "", "Industry": [f"I{i % 10}" for i in range(95)]})
prior = [f"S{i:02d}" for i in range(5, 20)] + [f"X{i:02d}" for i in range(1, 6)]
signal = pd.Timestamp("2027-01-28")


def record_result(book):
    return {"live_meta": {"signal_date": signal},
            "month_books": {"2027-01": pd.DataFrame({"Symbol": prior}), "2027-02": pd.DataFrame({"Symbol": book})},
            "live_book": pd.DataFrame({"Symbol": book, "Weight %": 5.0})}


struck = [f"S{i:02d}" for i in range(20)]       # the record sells X01..X05 (below the top 90), buys S00..S04
# Ranked on the signal session; the frame's last row (the fingerprint's date) is the fill session after it.
on_signal = {"price_as_of": "2027-01-28", "price_fingerprint": "2027-01-29 00:00:00_45x45_abc"}
c.off_list_sells = lambda symbols, system, check: {}
out = {}


def verdict(name, got):
    ok, detail = got
    out[name] = {"ok": ok, **{k: v for k, v in detail.items() if k != "max_weight_diff_pp"}}


verdict("pass_750", c._plan_matches_record(rank, on_signal, record_result(struck), "750"))
verdict("not_on_signal", c._plan_matches_record(rank, {"price_as_of": "2027-01-29"}, record_result(struck), "750"))
verdict("record_bought_another", c._plan_matches_record(
    rank, on_signal, record_result([s if s != "S04" else "S25" for s in struck]), "750"))

# A holding off the list the new book is ranked on is sold whatever its rank, as model_plan sells it.
c.off_list_sells = lambda symbols, system, check: {"S06": "off the list"} if "S06" in symbols else {}
# S06 leaves the ranking, so X01 moves up to 90th and is kept, in the plan as in the record (members only).
off_book = [s for s in struck if s != "S06"] + ["X01"]
verdict("off_list_sold", c._plan_matches_record(rank, on_signal, record_result(off_book), "nano"))
c.off_list_sells = lambda symbols, system, check: {}
verdict("off_list_ignored", c._plan_matches_record(rank, on_signal, record_result(off_book), "nano"))

# S10 had no close on the signal, and a stock without prices for weeks kept it out of the ranking (S458): the record sells it and keeps X01, 90th now.
shut = pd.DataFrame(1.0, index=pd.bdate_range("2027-01-04", "2027-02-01"), columns=syms)
shut.loc[signal, "S10"] = float("nan")
shut_rank = rank[rank["Symbol"] != "S10"]
shut_book = [s for s in struck if s != "S10"] + ["X01"]
verdict("no_close_sold", c._plan_matches_record(shut_rank, on_signal, record_result(shut_book), "nano", None, shut))

# Nano Cap plans on TradingView's sector, and on NSE's from the January 2027 book (model_record.nse_cap_since).
from src.loaders import nse_classification, tv_loader
tv_loader.load_tv_classification = lambda: {"AAA": {"TV_Sector": "Technology", "TV_Industry": "x"}}
nse_classification.fetch_sector_map = lambda: {"BBB": "Financial Services"}
three = pd.DataFrame({"Symbol": ["AAA", "BBB", "CCC"], "Industry": ["list A", "list B", "list C"]})
out["labels"] = {
    "nano_november": c._plan_labels(three, "nano", pd.Timestamp("2026-11-30"))["Industry"].tolist(),
    "nano_december": c._plan_labels(three, "nano", pd.Timestamp("2026-12-30"))["Industry"].tolist(),
    "1000": c._plan_labels(three, "1000", pd.Timestamp("2026-12-30"))["Industry"].tolist(),
    "750": c._plan_labels(three, "750", pd.Timestamp("2026-12-30"))["Industry"].tolist(),
}

# _system_plan_check: what it cannot read is SKIP.
closes = pd.DataFrame(1.0, index=pd.bdate_range("2026-01-01", periods=5), columns=syms)


def missing(url, into, tries=4):
    raise requests.HTTPError("HTTP 404")


c._download = missing
verdict("no_asset", c._system_plan_check("nano", Path("."), closes, pd.Series(dtype=float)))
c._download = lambda url, into, tries=4: Path(into) / url.rsplit("/", 1)[-1]
c.read_snapshot = lambda path: (None, None)
verdict("unreadable", c._system_plan_check("nano", Path("."), closes, pd.Series(dtype=float)))
c.read_snapshot = lambda path: (rank, {**on_signal, "universe": syms})
verdict("top_name_absent", c._system_plan_check("1000", Path("."), closes.drop(columns=["S03"]),
                                                 pd.Series(dtype=float)))
asked = []
c.current_book = lambda deep, bench, system: (asked.append((system, deep.shape[1])) or (None, record_result(struck)))
verdict("nano_compared", c._system_plan_check("nano", Path("."), closes, pd.Series(dtype=float)))
out["asked"] = asked


# _system_plans: a check that raises is that system's SKIP, never the gate's crash.
def boom(system, into, closes, bench, store=None):
    raise RuntimeError(f"boom {system}")


c._system_plan_check = boom
recorded = {}
c._system_plans(lambda name, ok, **detail: recorded.__setitem__(name, {"ok": ok, **detail}), Path("."), closes,
                pd.Series(dtype=float))
out["raised"] = recorded
print("JSON" + json.dumps(out, default=str))
"""


@pytest.fixture(scope="module")
def outcome() -> dict:
    env = {k: v for k, v in os.environ.items() if not k.startswith(("AWS_", "R2_"))}
    done = subprocess.run([sys.executable, "-c", SCENARIOS, str(ROOT)], capture_output=True, text=True, cwd=ROOT,
                          env=env, timeout=300)
    assert done.returncode == 0, done.stderr[-3000:]
    line = next(ln for ln in done.stdout.splitlines() if ln.startswith("JSON"))
    return json.loads(line[4:])


def test_the_plan_that_matches_the_record_passes_on_its_signal_session(outcome):
    got = outcome["pass_750"]
    assert got["ok"] is True
    assert got["buys"] == got["expected_buys"] == ["S00", "S01", "S02", "S03", "S04"]
    assert got["sells"] == got["expected_sells"] == ["X01", "X02", "X03", "X04", "X05"]


def test_a_ranking_of_another_session_is_skipped_not_failed(outcome):
    got = outcome["not_on_signal"]
    assert got["ok"] is None
    assert got["reason"] == "ranking as_of 2027-01-29 00:00:00 is not the latest signal 2027-01-28 00:00:00"


def test_a_record_that_bought_another_name_fails(outcome):
    got = outcome["record_bought_another"]
    assert got["ok"] is False
    assert got["expected_buys"] == ["S00", "S01", "S02", "S03", "S25"] and "S04" in got["buys"]


def test_a_holding_off_the_new_list_is_sold_as_model_plan_sells_it(outcome):
    assert outcome["off_list_sold"]["ok"] is True
    assert outcome["off_list_sold"]["off_list"] == ["S06"]
    assert outcome["off_list_sold"]["sells"] == ["S06", "X02", "X03", "X04", "X05"]
    # Without the off-list rule the plan holds S06 while the record sold it: the gate would read a false FAIL.
    assert outcome["off_list_ignored"]["ok"] is False


def test_a_holding_without_a_close_is_sold_as_model_plan_sells_it(outcome):
    """The gate stops every merge on a plan that is not the record's: this one was the record's in all but the word (S458)."""
    got = outcome["no_close_sold"]
    assert got["ok"] is True, got
    assert got["sells"] == got["expected_sells"] == ["S10", "X02", "X03", "X04", "X05"]


def test_nano_plans_on_the_labels_the_app_gives_it(outcome):
    labels = outcome["labels"]
    assert labels["nano_november"] == ["Technology", "list B", "list C"]
    assert labels["nano_december"] == ["Technology", "Financial Services", "list C"]
    assert labels["1000"] == labels["750"] == ["list A", "list B", "list C"]


def test_a_system_whose_ranking_cannot_be_read_is_skipped(outcome):
    assert outcome["no_asset"]["ok"] is None and "no published ranking" in outcome["no_asset"]["reason"]
    assert outcome["unreadable"]["ok"] is None and "unreadable" in outcome["unreadable"]["reason"]
    absent = outcome["top_name_absent"]
    assert absent["ok"] is None and "lacks S03" in absent["reason"]


def test_a_readable_system_is_compared_on_its_own_universe(outcome):
    assert outcome["nano_compared"]["ok"] is True
    assert outcome["asked"] == [["nano", 95]]


def test_a_check_that_raises_is_a_skip_for_its_system_only(outcome):
    raised = outcome["raised"]
    assert set(raised) == {"actions_plan_nano", "actions_plan_1000"}
    for system in ("nano", "1000"):
        got = raised[f"actions_plan_{system}"]
        assert got["ok"] is None and got["reason"] == f"not checked: RuntimeError: boom {system}"


def test_the_gate_lists_the_systems_it_plans():
    from src.engine.extra_universe import SYSTEM_1000, SYSTEM_NANO

    text = (ROOT / "scripts" / "canonical_parity_check.py").read_text(encoding="utf-8")
    assert "PLAN_SYSTEMS = (SYSTEM_NANO, SYSTEM_1000)" in text
    assert (SYSTEM_NANO, SYSTEM_1000) == ("nano", "1000")
