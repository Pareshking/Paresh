"""S388: Actions of the new look: the plan is today's page's own, a share's reason to leave, a change of shares and what it did since. The shares,
prices and dates are made up here."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np
import pandas as pd
import pytest

from src.engine.exit_watch import Rules, assess
from src.newlook.figures import actions

T = pd.Timestamp
PAGE = Path(__file__).resolve().parents[1] / "static" / "newlook" / "pages" / "actions"
NODE = shutil.which("node")
RULES = Rules(buffer_n=3, high_pct=.8, exit_ema=200)


def ranking(**more) -> pd.DataFrame:
    """Six shares by rank: B below both averages, C far below its high, E above the 200-day average only, F without a close of the day."""
    d = {"Symbol": list("ABCDEF"), "Company Name": [f"{s} Ltd." for s in "ABCDEF"], "Rank": range(1, 7), "CMP": [100.0] * 6, "Industry": ["Services"] * 6,
         "Above 50 EMA": [True, False, True, True, False, True], "% 50 EMA": [5, -4, 3, 2, -1, 4], "Above 200 EMA": [True, False, True, True, True, True],
         "% 200 EMA": [9, -8, 7, 6, 5, 4], "% High": [-1.0, -10, -37.92, -5, -6, -7], "Near 52W High": [True, True, False, True, True, True],
         "Data Gap": ["", "", "", "", "", "\u23f8 29 Dec"]}
    return pd.DataFrame(d | more)


def test_a_share_leaves_for_the_reason_the_record_books():
    a = assess(ranking(), list("ABCDEF"), RULES).set_index("Symbol")
    why = {s: actions.why_leaves(a.loc[s], None, RULES) for s in "BCEF"}
    assert why == {"B": "below its 200-day average and not above its 50-day one", "C": "37.9% below its one-year high", "E": why["E"], "F": "no close on the day of the check"}
    assert actions.why_leaves(a.loc["A"], "it is not on the list", RULES) == actions.LEFT_LIST
    late = a.loc["A"].copy()
    late["Qualified rank"] = 5
    assert actions.why_leaves(late, None, RULES) == "place 5, past the 3th".replace("3th", f"{RULES.buffer_n}th")


def test_a_fall_just_past_the_line_does_not_read_as_the_line_itself():
    row = pd.Series({"EMA ok": True, "High ok": np.False_, "vs 52W high %": -20.02, "why": "more than 20% below its 52-week high"})
    assert actions.why_leaves(row, None, RULES) == "20.02% below its one-year high"


def test_only_the_groups_that_move_are_shown():
    now, after = pd.Series({"Services": 10.04, "Power": 5.0, "Media": 4.0}), pd.Series({"Services": 10.0, "Power": 9.1, "Textiles": 4.0})
    assert actions.changed(now, after) == [["Power", 5.0, 9.1], ["Media", 4.0, 0.0], ["Textiles", 0.0, 4.0]] or \
        sorted(actions.changed(now, after)) == [["Media", 4.0, 0.0], ["Power", 5.0, 9.1], ["Textiles", 0.0, 4.0]]


def test_what_the_last_change_did_counts_from_its_close():
    days = pd.bdate_range("2026-12-01", periods=4)
    px = pd.DataFrame({"A": [100, 110, 120, 130.0], "B": [50, 50, 45, 40.0]}, index=days)
    change = {"day": "2026-12-01", "left": [["A", 100, 5, ""]], "came": [["B", 50, 5]]}
    got = actions.since(change, px, pd.Series([10, 10, 10, 11.0], index=days), days[-1])
    assert got["days"][-1] == ["2026-12-04", 30.0, -20.0, 10.0] and got["days"][0][1:] == [0, 0, 0] and got["left"] == [["A", 30.0]]
    assert actions.since(change, px, pd.Series([10.0], index=days[:1]), days[-1]) is None       # no close of the index yet
    assert actions.since(change, px[:2], pd.Series([10, 10.0], index=days[:2]), days[1]) is None      # a day after says nothing


@pytest.mark.skipif(NODE is None, reason="node is not here")
def test_the_browser_puts_own_shares_under_the_lines_as_the_site_does():
    """The page counts a reader's places itself, so that nothing he holds is sent: the same places and sides as exit_watch.assess. Each share
    is counted as if he held it alone: his other shares do not change its place (2 January 2027)."""
    rng = np.random.default_rng(5)
    n = 160
    up50, up200, near = rng.random(n) < .5, rng.random(n) < .6, rng.random(n) < .7
    r = pd.DataFrame({"Symbol": [f"S{i}" for i in range(n)], "Rank": rng.permutation(n) + 1, "CMP": 100.0, "Industry": "Services", "Above 50 EMA": up50,
                      "% 50 EMA": np.where(up50, 3.0, -3.0), "Above 200 EMA": up200, "% 200 EMA": np.where(up200, 5.0, -5.0), "Near 52W High": near,
                      "% High": np.where(near, -5.0, -30.0), "Data Gap": ["\u23f8" if i % 31 == 0 else "" for i in range(n)]})
    rules = Rules(buffer_n=40, high_pct=.8, exit_ema=200)
    rows = actions.everyone(NS(ranking=r, rules=rules), lambda s: s)
    mine = [f"S{i}" for i in range(0, n, 4)]
    js = (PAGE / "page.js").read_text(encoding="utf-8")
    part = re.search(r"^const ALL=.*$", js, re.M)[0], re.search(r"const U750=\[\.\.\.ALL\.values\(\)\]", js)[0] + ";", re.search(r"^const room20=.*$", js, re.M)[0], re.search(r"^const now=.*$", js, re.M)[0]
    code = f"const F={json.dumps({'all': rows})},RULE={{place:40,price:20}},MINE={json.dumps(mine)}.map(s=>({{s}}));{' '.join(part)};console.log(JSON.stringify(MINE.map(m=>{{const v=now(ALL.get(m.s));return[v.p,v.past,!!v.gap]}})))"
    got = json.loads(subprocess.run([NODE, "-e", code], capture_output=True, text=True, check=True).stdout)
    want = pd.concat([assess(r, [s], rules) for s in mine]).set_index("Symbol")
    for s, (place, past, gap) in zip(mine, got):
        w = want.loc[s]
        assert (None if pd.isna(w["Qualified rank"]) else int(w["Qualified rank"])) == place, s
        assert (w["status"] == "sell") == bool(gap or any(past)), s


def test_the_page_says_what_it_does_not_hold():
    js = (PAGE / "page.js").read_text(encoding="utf-8")
    assert "Not here yet" in js
    assert not re.search(r"\b(?:29 of 60|30 of 60|61 past checks|5 of 61|84 did leave)\b", js)        # no count of the drawing stands in for one
