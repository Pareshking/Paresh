"""S311: the parity gate's check 5 ranks the store at the record's latest signal itself (HANDOVER, found not fixed).

The record strikes a book only once its fill is in the prices, and the published ranking is dated the fill by then,
so check 5 skipped on almost every night, 30 and 31 Dec 2026 included. The gate now cuts the store at the signal and
ranks it as the app does; whatever it cannot rank as it was that night stays a SKIP with the reason, and a plan that
differs from the record's book fails. In one subprocess, as tests/test_s310_parity_plan_systems.py.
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
import numpy as np
import pandas as pd
from scripts import canonical_parity_check as c
from src.engine import pipeline
from src.engine.actions import plan_rebalance
from src.engine.exit_watch import with_exit_average

rng = np.random.default_rng(7)
syms = [f"S{i:02d}" for i in range(60)]
index = pd.bdate_range("2025-06-02", "2027-01-29")          # signal Thu 28 Jan 2027, fill Fri 29 Jan
signal = pd.Timestamp("2027-01-28")
drift = np.linspace(0.0025, -0.0005, 60)
closes = pd.DataFrame(100 * np.exp(np.cumsum(drift + rng.normal(0, 0.012, (len(index), 60)), axis=0)),
                      index=index, columns=syms)
# The fill session turns the order over: a ranking dated the fill is another ranking.
closes.iloc[-1] = closes.iloc[-2] * np.linspace(0.80, 1.60, 60)
store = pd.concat({"Close": closes, "Volume": closes * 0 + 1000.0}, axis=1).swaplevel(axis=1)
membership = {"schema_version": 1, "index": "T", "baseline": {"date": "2025-01-01", "symbols": syms}, "changes": []}
industry = {s: f"I{i % 12}" for i, s in enumerate(syms)}
published = pd.DataFrame({"Symbol": syms, "Rank": range(1, 61), "Industry": [industry[s] for s in syms]})
meta = {"price_as_of": "2027-01-29"}

c.systems.membership_for = lambda system: membership
c.nse_prices.middle_close = lambda names: closes[[n for n in names if n in closes.columns]]
c.former_members.with_former_members = lambda frame, history=None, **k: frame
c.load_events = lambda: []
c.record_cap = lambda symbols, system=None, cfg=None: ({}, {})
c.off_list_sells = lambda symbols, system, check: {}


def ranked(upto):
    f = closes.loc[:upto]
    info, caps = pd.DataFrame({"Symbol": syms}), pd.Series(dtype=float)
    calc = pipeline.build_engine(f, None, None, f, f * 0 + 1000.0, info, caps)
    w = [x / sum(c.DEFAULT_LOOKBACK_WEIGHTS) for x in c.DEFAULT_LOOKBACK_WEIGHTS]
    table = pipeline.rank_with_weights(calc, w, info, caps, f)[1].assign(Industry=lambda d: d["Symbol"].map(industry))
    return with_exit_average(table, f)


prior = syms[4:24]


def book(table):
    # The rule of a January 2027 signal: kept above the 200D EMA and to place 90 (track_record.live_config_at).
    p = plan_rebalance(table, prior, top_n=20, buffer_n=90, stock_cap=0.05, sector_cap=0.40, exit_ema=200)
    return p.holds + p.buys


struck = book(ranked(signal))


def record_result(held):
    return {"live_meta": {"signal_date": signal},
            "month_books": {"2027-01": pd.DataFrame({"Symbol": prior}), "2027-02": pd.DataFrame({"Symbol": held})},
            "live_book": pd.DataFrame({"Symbol": held, "Weight %": 5.0})}


out = {"struck": struck, "at_fill": book(ranked(index[-1]))}


def verdict(name, held=struck, use=store):
    ok, detail = c._plan_matches_record(published, meta, record_result(held), "750", use)
    out[name] = {"ok": ok, **detail}


verdict("matches")
swapped = next(s for s in ranked(signal)["Symbol"] if s not in struck)
planted = [s for s in struck if s != struck[-1]] + [swapped]
verdict("planted", planted)
out["swap"] = [struck[-1], swapped]

# A difference the owner accepted passes only while it is that very difference.
accepted = Path(sys.argv[2]) / "accepted.json"
c.ACCEPTED_DRIFT_PATH = accepted
entry = {"plan_only": [struck[-1]], "record_only": [swapped], "decided": "owner, 1 Feb 2027"}
accepted.write_text(json.dumps({"plans": {"750": {"2027-01-28": entry}}}))
verdict("accepted", planted)
other = next(s for s in ranked(signal)["Symbol"] if s not in struck and s != swapped)
verdict("accepted_another", [s for s in struck if s != struck[-1]] + [other])
accepted.write_text("{}")

# What cannot be ranked as it was that night is a reason.
verdict("no_store", use=None)
rule = c.TRACK_RECORD_CONFIG["window_rule_from"]
c.TRACK_RECORD_CONFIG["window_rule_from"] = "2027-01-29"
verdict("rule_later")
c.TRACK_RECORD_CONFIG["window_rule_from"] = rule
membership["baseline"]["date"] = "2027-02-02"
verdict("no_list")
membership["baseline"]["date"] = "2025-01-01"
middle, c.nse_prices.middle_close = c.nse_prices.middle_close, lambda names: None
verdict("no_nse")
c.nse_prices.middle_close = lambda names: middle(names).drop(columns=syms[:6])
thin = store.copy()
thin.loc[signal, [(s, "Close") for s in syms[:6]]] = np.nan
verdict("session_too_thin", use=thin)
c.nse_prices.middle_close = middle
c.former_members.with_former_members = lambda frame, history=None, **k: frame.assign(S03=1.0)
verdict("left_the_store", use=store.drop(columns=[("S03", "Close"), ("S03", "Volume")]))
c.former_members.with_former_members = lambda frame, history=None, **k: frame

# A label a recorded change moved after the signal is read as it was: the record's cap reads it so.
three = pd.DataFrame({"Symbol": ["AAA", "BBB"], "Industry": ["now A", "now B"]})
c.record_cap = lambda symbols, system=None, cfg=None: ({}, {"2027-01-10": {"AAA": "before the signal"},
                                                            "2027-02-05": {"AAA": "then A"}})
out["labels"] = c._labels_then(three, "nano", signal)["Industry"].tolist()
print("JSON" + json.dumps(out, default=str))
"""


@pytest.fixture(scope="module")
def outcome(tmp_path_factory) -> dict:
    env = {k: v for k, v in os.environ.items() if not k.startswith(("AWS_", "R2_"))}
    done = subprocess.run([sys.executable, "-c", SCENARIOS, str(ROOT), str(tmp_path_factory.mktemp("s311"))],
                          capture_output=True, text=True, cwd=ROOT, env=env, timeout=300)
    assert done.returncode == 0, done.stderr[-3000:]
    line = next(ln for ln in done.stdout.splitlines() if ln.startswith("JSON"))
    return json.loads(line[4:])


def test_the_gate_ranks_the_store_at_the_signal_when_the_published_table_is_later(outcome):
    got = outcome["matches"]
    assert got["ok"] is True, got
    assert (got["ranking"], got["signal"]) == ("gate", "2027-01-28")
    assert got["buys"] == got["expected_buys"] and got["sells"] == got["expected_sells"]
    # The fill session alone gives another book, so the pass above is the signal's ranking and no later one's.
    assert set(outcome["at_fill"]) != set(outcome["struck"])


def test_a_book_that_is_not_the_plans_fails(outcome):
    got = outcome["planted"]
    assert got["ok"] is False
    assert got["plan_only"] == [outcome["swap"][0]] and got["record_only"] == [outcome["swap"][1]]


def test_an_accepted_difference_passes_only_as_itself(outcome):
    assert outcome["accepted"]["ok"] is True and outcome["accepted"]["accepted"] == "owner, 1 Feb 2027"
    assert outcome["accepted_another"]["ok"] is False


@pytest.mark.parametrize("case, words", [
    ("no_store", "is not the latest signal 2027-01-28"),
    ("rule_later", "before window_rule_from 2027-01-29"),
    ("no_list", "no list on file for 01 Feb 2027"),
    ("no_nse", "NSE's closes could not be read"),
    ("session_too_thin", "the app ranks 2027-01-27, not the signal"),
    ("left_the_store", "no longer holds S03"),
])
def test_what_cannot_be_ranked_as_it_was_is_a_skip_with_the_reason(outcome, case, words):
    got = outcome[case]
    assert got["ok"] is None and words in got["reason"], got


def test_a_label_changed_since_the_signal_is_read_as_it_was(outcome):
    assert outcome["labels"] == ["then A", "now B"]


def test_every_accepted_plan_says_what_why_and_who():
    """An entry in the real file is the owner's decision: it names the difference, the reason and the decision."""
    from src.engine.parity_audit import ACCEPTED_DRIFT_PATH

    plans = json.loads(ACCEPTED_DRIFT_PATH.read_text(encoding="utf-8")).get("plans", {})
    for system, signals in plans.items():
        for day, entry in signals.items():
            assert entry.get("reason") and entry.get("decided"), (system, day)
            assert {"plan_only", "record_only"} <= set(entry), (system, day)
