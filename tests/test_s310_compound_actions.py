"""S310 L10 (audit 23 Dec 2026, U05a-07): a split and a bonus on one ex-date are one step, read from NSE's list.

BOSCHLTD went ex on 23 Dec 2026 for a split (Rs 10 to Rs 2, x0.2) and a 3:1 bonus (x0.25): together x0.05.
The check named row steps from a table of single ratios only, so the step read "unclassified", and an F&O
stock's unclassified step stays in the ranking's prices until Screener restates (owner, 25 Sep 2026). The
check now reads NSE's announced actions (corporate_actions_recent.json) before the table.
"""

from __future__ import annotations

import json

import numpy as np
import pandas as pd

from scripts import check_corporate_actions as cc
from src.engine import corporate_actions as ca

# The two BOSCHLTD rows of data/reference/nse/corporate_actions_recent.json, copied as committed on 24 Dec 2026
# (the file is a 66-day window the morning sync rewrites, so the test keeps its own copy).
BOSCH_ROWS = [
    {"bcEndDate": "-", "bcStartDate": "-", "caBroadcastDate": None, "comp": "Bosch Limited", "exDate": "23-Dec-2026",
     "faceVal": "2", "ind": "-", "isin": "INE323A01026", "ndEndDate": "-", "ndStartDate": "-",
     "recDate": "23-Dec-2026", "series": "EQ",
     "subject": "Face Value Split (Sub-Division) - From Rs 10/- Per Share To Rs 2/- Per Share", "symbol": "BOSCHLTD"},
    {"bcEndDate": "-", "bcStartDate": "-", "caBroadcastDate": None, "comp": "Bosch Limited", "exDate": "23-Dec-2026",
     "faceVal": "2", "ind": "-", "isin": "INE323A01026", "ndEndDate": "-", "ndStartDate": "-",
     "recDate": "23-Dec-2026", "series": "EQ", "subject": "Bonus 3:1", "symbol": "BOSCHLTD"},
]
DAYS = pd.DatetimeIndex(["2026-12-16", "2026-12-17", "2026-12-18", "2026-12-21", "2026-12-22",
                         "2026-12-23", "2026-12-24"])
# BSE's bhavcopy (scrip 500530): 22 Dec close 55,800; 23 Dec open 2,823.45, close 3,265 (x0.0585: the action
# and a 17% rise on the day). The days before and after are illustrative.
BOSCH = [56000.0, 55900.0, 56600.0, 56600.0, 55800.0, 3265.0, 3250.0]


def _announced(tmp_path, rows=BOSCH_ROWS):
    p = tmp_path / "corporate_actions_recent.json"
    p.write_text(json.dumps(rows))
    return cc.announced_actions(p)


def _prices(**extra):
    return pd.DataFrame({"BOSCHLTD": BOSCH, "FLAT": [100.0] * 7, **extra}, index=DAYS)


def test_nses_announced_rows_parse_to_a_split_and_a_bonus(tmp_path):
    acts = _announced(tmp_path)
    assert list(acts["kind"]) == ["split", "bonus"]
    assert np.allclose(acts["price_factor"], [0.2, 0.25])
    assert (acts["ex_date"] == pd.Timestamp("2026-12-23")).all()


def test_the_compound_step_is_a_split_bonus_at_nses_combined_factor(tmp_path):
    found = ca.detect(_prices(), actions=_announced(tmp_path))
    assert len(found) == 1
    row = found.iloc[0]
    assert (row["Symbol"], row["Date"], row["Kind"]) == ("BOSCHLTD", pd.Timestamp("2026-12-23"), "split/bonus")
    assert np.isclose(row["Ratio"], 0.05) and np.isclose(row["Observed Ratio"], 3265 / 55800)
    assert row["Looks Like"].startswith("NSE split 23 Dec 2026") and "bonus 23 Dec 2026" in row["Looks Like"]
    # Without NSE's list the table names it nothing, as before the fix.
    alone = ca.detect(_prices()).iloc[0]
    assert alone["Kind"] == "unclassified"


def test_it_is_neutralised_for_an_fo_stock_and_keeps_the_days_own_move(tmp_path):
    row = ca.detect(_prices(), actions=_announced(tmp_path)).iloc[0]
    event = {"date": "2026-12-23", "symbol": "BOSCHLTD", "ratio": float(row["Ratio"]), "kind": row["Kind"]}
    assert not ca.needs_confirmation(event, {"BOSCHLTD"})              # applied although Bosch trades in F&O
    out, applied = ca.adjust_prices(_prices(), [event])
    assert len(applied) == 1
    assert np.isclose(out["BOSCHLTD"].iloc[5] / out["BOSCHLTD"].iloc[4], 3265 / (55800 * 0.05))   # +17%, not -94%


def test_a_step_nses_actions_do_not_explain_is_not_put_down_to_them(tmp_path):
    # Bosch's list, but a stock that rose 60% (nearer no move than x0.05): the table decides, as before.
    rising = _prices(BOSCHLTD=[100.0, 100.0, 100.0, 100.0, 100.0, 160.0, 161.0])
    row = ca.detect(rising, actions=_announced(tmp_path)).iloc[0]
    assert row["Kind"] == "unclassified" and np.isclose(row["Ratio"], 1.6)
    assert pd.isna(row.get("Observed Ratio"))
    # And another stock's -55% day on the same date is not Bosch's action.
    other = _prices(OTHER=[100.0, 100.0, 100.0, 100.0, 100.0, 45.0, 46.0])
    by_symbol = ca.detect(other, actions=_announced(tmp_path)).set_index("Symbol")
    assert by_symbol.loc["OTHER", "Kind"] == "unclassified"


def test_one_action_in_two_lists_counts_once_and_a_row_naming_both_matches_alone(tmp_path):
    announced = _announced(tmp_path)
    # actions.parquet worded differently: the same split (x0.2) and bonus (x0.25) again.
    pack = pd.DataFrame([{"symbol": "BOSCHLTD", "series": "EQ", "kind": "split", "ex_date": pd.Timestamp("2026-12-23"),
                          "purpose": "FV SPLT FRM RS 10 TO RS 2", "price_factor": 0.2, "face_value": 10.0},
                         {"symbol": "BOSCHLTD", "series": "EQ", "kind": "bonus", "ex_date": pd.Timestamp("2026-12-23"),
                          "purpose": "BONUS 3:1", "price_factor": 0.25, "face_value": 10.0}])
    row = ca.detect(_prices(), actions=pd.concat([pack, announced], ignore_index=True)).iloc[0]
    assert np.isclose(row["Ratio"], 0.05)                              # not 0.0025
    # One row that names both (CCL 2013's wording) beside the two separate rows: the one row is the match.
    both = pd.DataFrame([{"symbol": "BOSCHLTD", "series": "EQ", "kind": "split", "ex_date": pd.Timestamp("2026-12-23"),
                          "purpose": "Bonus 3:1 And Face Value Split Rs 10 To Rs 2", "price_factor": 0.05}])
    row = ca.detect(_prices(), actions=pd.concat([both, announced], ignore_index=True)).iloc[0]
    assert np.isclose(row["Ratio"], 0.05) and row["Kind"] == "split/bonus"


def test_the_nightly_check_reads_the_announced_list_beside_the_action_file(tmp_path):
    p = tmp_path / "corporate_actions_recent.json"
    p.write_text(json.dumps(BOSCH_ROWS))
    acts = cc.nse_actions(recent=p)
    assert {"symbol", "kind", "ex_date", "price_factor"} <= set(acts.columns)
    # The action file may hold the same two under NSE's other series (BE, since 1 Jan 2027): one action counts once, as it is read.
    bosch = acts[(acts["symbol"] == "BOSCHLTD") & (acts["ex_date"] == pd.Timestamp("2026-12-23"))]
    assert sorted(set(zip(bosch["kind"], bosch["price_factor"].round(6)))) == [("bonus", 0.25), ("split", 0.2)]
    # The committed list parses (its rows change nightly; only the shape is checked here).
    live = cc.announced_actions()
    assert live is not None and {"symbol", "kind", "ex_date", "price_factor"} <= set(live.columns)
    # A missing list is a warning, not a failure: the action file is still read.
    assert cc.announced_actions(tmp_path / "missing.json") is None
    assert cc.nse_actions(recent=tmp_path / "missing.json") is not None


def test_a_step_logged_unclassified_is_reclassified_once_nse_explains_it(tmp_path):
    row = ca.detect(_prices(), actions=_announced(tmp_path)).iloc[0]
    logged = {"date": "2026-12-23", "symbol": "BOSCHLTD", "move": -0.941487, "ratio": 0.058513,
              "looks_like": "unmatched — possible demerger or spin-off", "kind": "unclassified",
              "first_seen": "2026-12-24", "source": "screener"}
    assert cc.reclassify(logged, row)
    assert logged["kind"] == "split/bonus" and logged["ratio"] == 0.05 and "reclassified" in logged
    assert not ca.needs_confirmation(logged, {"BOSCHLTD"})
    # A verdict stands: a person's (or the restatement check's) word is not changed.
    held = {**logged, "kind": "unclassified", "verdict": ca.PRICE_MOVE}
    assert not cc.reclassify(held, row) and held["kind"] == "unclassified"
