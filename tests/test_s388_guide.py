"""S388: the Guide of the new look: what it counts of past prices, its examples, and that every part another page links to is there."""
from __future__ import annotations

import json
import re
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np
import pandas as pd
import pytest

from src.newlook.figures import guide
from src.newlook.lib import guide_counts as counts
from src.newlook.lib import rule_numbers

PAGE = Path(__file__).resolve().parents[1] / "static" / "newlook" / "pages" / "guide"
T = pd.Timestamp


# ── the past ──────────────────────────────────────────────────────────────────

def test_a_month_and_a_week_count_once_they_are_over():
    days = pd.bdate_range("2026-09-01", "2026-12-23")
    ends, weeks = counts.days_of(days, first="2026-10")
    assert ends[1] == [T("2026-10-30"), T("2026-11-30")] and ends[2] == [T("2026-10-29"), T("2026-11-27")] and ends[3][0] == T("2026-10-28")
    assert weeks[0] == T("2026-11-13") and weeks[-1] == T("2026-12-18")


def _ranked(rows: dict[str, dict[str, float]], out=()) -> pd.DataFrame:
    """rows: {day: {code: score}}"""
    return pd.DataFrame([{"date": T(d), "symbol": s, "score": v, "in_index": s not in out, "qualifies": (v or 0) > 0} for d, g in rows.items() for s, v in g.items()])


def test_the_best_are_held_against_the_middle_member_a_month_later():
    days = [T("2026-01-30"), T("2026-02-27"), T("2026-03-31")]
    r = _ranked({"2026-01-30": {"A": 3., "B": 2., "C": 1., "D": 0., "E": -1., "X": 9.}, "2026-02-27": {"A": 1., "B": 3., "C": 2., "D": 0., "E": np.nan, "X": 9.}}, out=("X",))
    px = pd.DataFrame({"A": [100., 130, 130], "B": [100., 80, 90], "C": [100., 101, 80], "D": [100., 100, 100], "E": [100., 102, np.nan], "X": [100., 500, 900]}, index=days)
    got = counts.next_month(r, px, days, top=2)
    # January: A and B are the two best; A beats the middle (C, +1%), B fell 20%. February: B and C; B beats the middle (D, 0%), C fell over 10%.
    assert got["months"] == 2 and got["of_100"] == 50 and got["under"] == 0 and got["years"] == {2026: 50}
    assert got["fell"] == 50 and got["fell_all"] == pytest.approx(20)


def test_a_place_moves_from_one_weeks_end_to_the_next():
    names = [f"S{i:03}" for i in range(600)]
    order = {"2026-01-02": names, "2026-01-09": [names[1], names[2], names[25], *names[:1], *names[3:25], *names[26:]]}
    r = _ranked({d: {s: -float(i) for i, s in enumerate(o)} for d, o in order.items()})
    got = counts.place_moves(r, [T(d) for d in order], top=3)
    assert got == {"others": 1.0, "top": 1.0, "mid": 0.0, "weeks": 1}


def test_how_many_passed_both_filters():
    r = _ranked({"2020-03-31": {"A": 1., "B": -1., "X": 2.}}, out=("X",))
    assert counts.passed(r, [T("2020-03-31"), T("2008-10-31")]) == [1, 0]


# ── the order ─────────────────────────────────────────────────────────────────

def test_the_five_parts_add_up_to_the_published_score():
    from src.engine.calendar_momentum import winsorised_z
    rng = np.random.default_rng(3)
    r = pd.DataFrame({f"{w} Sharpe": rng.normal(size=60) for w in guide.WINDOWS})
    r.loc[5, ["9M Sharpe", "12M Sharpe"]] = np.nan
    w = pd.Series([10, 30, 30, 20, 10], index=guide.WINDOWS)
    z = pd.DataFrame({k: winsorised_z(r[f"{k} Sharpe"]) for k in guide.WINDOWS})
    r["Score"] = (z * w).sum(axis=1) / (z.notna() * w).sum(axis=1)
    parts, off = guide.parts_of(r, w)
    assert off < 1e-12 and np.isnan(parts.at[5, "12M"]) and parts.max().max() <= 3
    r.loc[7, "Score"] += .4
    assert guide.parts_of(r, w)[1] == pytest.approx(.4)


def test_the_rules_are_the_ones_the_next_check_applies():
    for day in ("2026-12-24", "2026-12-30", "2027-03-01"):
        now = rule_numbers.rule_figures(T(day))
        assert (now["line"], now["keep"], now["buy"], now["high"], now["n"]) == (90, 200, 50, 20, 20) and now["old"] == {"line": 40, "keep": 50}
        assert sum(now["parts"]) == 100
    assert guide.checks(T("2026-12-30"))[:2] == [["2026-12-30", "2026-12-31"], ["2027-01-28", "2027-01-29"]]


def test_a_share_has_the_size_of_the_first_group_it_stands_in():
    r = pd.DataFrame({"Symbol": ["A", "B", "C", "D"], "Indices": ["N50", "NN50, N500", "MICRO250", ""]})
    assert guide.group_of(r).tolist()[:3] == ["N50", "NN50", "MICRO250"] and guide.group_of(r).isna()["D"]


# ── the examples ──────────────────────────────────────────────────────────────

def _year(growth: dict[str, tuple[float, float]]) -> NS:
    days = pd.bdate_range("2025-11-03", "2026-12-30")
    n = len(days)
    px = pd.DataFrame({s: 100 * np.exp(np.linspace(0, np.log(1 + g), n) + np.resize([0, wild], n)) for s, (g, wild) in growth.items()}, index=days)
    return NS(deep=px, as_of=days[-1], ranking=pd.DataFrame({"Symbol": list(growth), "Market Cap (Cr)": range(len(growth), 0, -1)}))


def test_the_pair_is_the_drawings_while_it_holds_and_another_one_after():
    y = _year({"QPOWER": (1.3, .05), "AUROPHARMA": (.6, .02), "OTHER": (.9, .05), "CALM": (.4, .02)})
    co = lambda order, year: [[s, 0, 0, 0, [None] * 4 + [year[s]], [], [], 0] for s in order]  # noqa: E731
    fill = [f"F{i}" for i in range(40)]
    rise = {"QPOWER": 130, "AUROPHARMA": 60, "OTHER": 90, "CALM": 40, **dict.fromkeys(fill)}
    got = guide.pair(y, co(["AUROPHARMA", *fill, "QPOWER", "OTHER", "CALM"], rise))
    assert [i[0] for i in got["info"]] == ["QPOWER", "AUROPHARMA"] and got["a"][0] == got["b"][0] == 100 and got["info"][0][3] > 2 * got["info"][1][3]
    got = guide.pair(y, co(["QPOWER", "CALM", *fill, "OTHER", "AUROPHARMA"], rise))        # QPOWER leads now: it is no example any more
    assert [i[0] for i in got["info"]] == ["OTHER", "CALM"]
    assert guide.pair(y, co(["QPOWER", "OTHER", "AUROPHARMA", "CALM"], rise)) is None


def test_the_vodafone_idea_example_says_what_it_does_not_have():
    r = pd.DataFrame({"Symbol": ["IDEA"], "CMP": [10.0], "Market Cap (Cr)": [108_340.0]})
    assert guide.low_price(r) == {"p0": 37.75, "s0": 874, "p1": 10.0, "s1": 10834}
    assert guide.low_price(r.assign(Symbol="ITC"))["p1"] is None


def test_the_sold_shares_are_counted_apart_by_when_they_were_bought_and_sold():
    t = pd.DataFrame([("01 Feb 2026", "01 Jul 2026", .1, "Closed"), ("01 Feb 2026", "01 Jul 2026", -.1, "Closed"), ("01 Sep 2026", "01 Oct 2026", .2, "Closed"),
                      ("01 Oct 2026", "02 Nov 2026", -.2, "Closed"), ("01 Oct 2026", "Not exited (mark 30 Dec 2026)", .3, "Open")],
                     columns=["Entry Date", "Exit Date", "Return %", "Status"])
    book = pd.DataFrame({"Period Start": [T("2026-09-01")] * 3 + [T("2026-10-01")] * 2 + [T("2026-11-02")] * 4 + [T("2026-12-01")], "Action": ["BUY (Entry)"] * 10})
    y = NS(ledger={"months": {"2026-09": {"origin": "backfill"}, "2026-10": {"origin": "recorded"}}}, record={"closed_trades": t, "tradebook": book},
           series=NS(table=pd.DataFrame({"Return since Entry %": [3., -1.]})))
    got = guide.sold(y)
    assert (got["w"], got["mixed"], got["live"], got["up"]) == ([1, 2], [1, 1], [0, 1], 1) and got["within_a_year"] and got["to"] == "2026-09"
    assert got["check"] == {"usual": 2, "of": 3, "from": "2026-10-01", "to": "2026-12-01", "new": 0}       # the first list is all new and not counted


def test_two_indices_over_whole_years_only():
    days = pd.bdate_range("2021-10-14", "2026-12-30")
    up = pd.Series(np.linspace(100, 200, len(days)), index=days)
    got = guide.two_indices(up, up)
    assert (got["from"], got["to"], got["first"]) == (2022, 2025, "2021-10-14") and got["ntm"] == got["n500"]


def test_what_the_guide_does_not_have_has_a_file_and_a_writer():
    assert not guide.NOT_HELD and "rule_on_past_prices.json" in guide.FILES


# ── the page ──────────────────────────────────────────────────────────────────

ANCHORS = """advice place rise goon in leave when record deep tax made sum more words rules formula averages new places2 cash three others price low costs sell
    sizes profit loss counting points before2021 who charts stuck pass onlist delivery splitoff deepest ayear
    changed replay"""


def test_every_part_another_page_links_to_is_there():
    js, html = ((PAGE / f"page.{k}").read_text(encoding="utf-8") for k in ("js", "html"))
    here = {*re.findall(r"\bid:'(\w+)'", js), *re.findall(r"\['(\w+)',", js), *re.findall(r'id="(\w+)"', html)}
    assert not [a for a in ANCHORS.split() if a not in here]
    assert re.search(r"const OLD=\{live:'record',workedout:'replay',", js)           # two words that left the list (S453): an old link lands on what answers it


def test_the_rows_that_moved_to_the_guide_are_in_it():
    """docs/PAGE_MOVES.md: the price once, the index before October 2021, cash, the sizes, the rules in words, a return "a year"."""
    js = (PAGE / "page.js").read_text(encoding="utf-8")
    for words in ("It was ₹38 once. Can it go back?", "What was the index before October 2021?", "Does it move to cash?", "What do large, small and micro mean?",
                  "The rules in full", "A return “a year”"):
        assert words in js, words


def test_no_figure_of_the_day_is_typed_into_the_page():
    js = (PAGE / "page.js").read_text(encoding="utf-8")
    js = js[js.index("/* ---------- Guide:"):]
    for typed in ("84% of", "17 of 100", "2,700", "750 shares", "20 shares", "about 2 points", "one in three", "24 December.", "25 November"):
        assert typed not in js, typed
    assert json.loads((PAGE / "page.json").read_text(encoding="utf-8"))["title"] == "Guide"
