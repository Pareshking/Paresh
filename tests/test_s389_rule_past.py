"""S389 second part: the rule on past prices, counted once a week from the engine's runs, and what the pages say with it and without it."""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.engine import rule_past as rp
from src.newlook.figures import actions, dashboard, guide, market, portfolio
from src.newlook.lib import past_prices

pytestmark = pytest.mark.usefixtures("warnings_heard")           # tests/conftest.py
T = pd.Timestamp
PAGES = Path(__file__).resolve().parents[1] / "static" / "newlook" / "pages"
DAYS = pd.bdate_range("2021-12-31", "2024-12-31")


def line(points: dict) -> pd.Series:
    """A curve through the given closes, straight between them."""
    return pd.Series({T(d): float(v) for d, v in points.items()}).reindex(DAYS).interpolate()


def lists(*rows) -> dict:
    """{day: the list bought}, from (day, {share: part}, the new ones)."""
    out = {}
    for d, parts, new in rows:
        out[T(d)] = pd.DataFrame({"weight": pd.Series(parts), "new": [s in new for s in parts]}, index=list(parts))
        out[T(d)].attrs["sold"] = []
    return out


def test_the_deepest_fall_has_a_high_a_low_and_a_way_back():
    eq = line({"2021-12-31": 100, "2022-06-01": 200, "2022-09-01": 120, "2023-03-01": 210, "2024-12-31": 300})
    index = line({"2021-12-31": 100, "2022-06-01": 100, "2022-09-01": 90, "2024-12-31": 90})
    f = rp.deepest(eq, index)
    assert (f["pct"], f["from"], f["low"], f["index_pct"], f["short_now_pct"]) == (-40, "2022-06-01", "2022-09-01", -10, 0) and "2023-02-01" < f["back"] < "2023-03-01"
    assert rp.deepest(eq[:"2022-12-30"], index)["back"] is None                          # not back yet
    weeks = rp.by_weeks(eq, "2022-06-01")
    assert weeks[0][0] >= "2022-06-01" and min(v for _, v in weeks) == pytest.approx(-40, abs=2) and all(v <= 0 for _, v in weeks)


def test_a_wait_is_counted_from_the_best_lead_to_the_week_it_is_passed():
    index = pd.Series(100., index=DAYS)
    eq = line({"2021-12-31": 100, "2022-06-30": 120, "2022-12-30": 110, "2023-07-31": 121, "2024-12-31": 140})
    a, *_ = rp.longest_by_weeks(eq, index)
    assert a["months"] == 12 and a["from"].startswith("2022-0") and a["to"].startswith("2023-0") and a["pct"] == pytest.approx(-8.3, abs=.4)
    w = rp.waits(eq, index)["longest"][0]
    assert w["months"] == 12 and w["to"] == "2023-07"
    assert rp.longest_by_weeks(eq[:"2023-03-31"], index)[0]["to"] is None                 # it still waits


def test_a_recovered_index_and_its_shares(monkeypatch):
    monkeypatch.setattr(rp, "HELD_THEN", 2)
    days = pd.bdate_range("2000-01-03", periods=60)
    index = pd.Series(np.tile([100., 85., 100.5], 20) * np.repeat(1.01 ** np.arange(20), 3), index=days)                    # down 15% and back, twenty times
    px = pd.DataFrame({"UP": np.linspace(10, 20, 60), "DOWN": np.linspace(20, 10, 60), "GONE": [50.] * 5 + [np.nan] * 55, "LATER": 7.}, index=days)
    got = rp.recovered(index, px, lambda d: ["UP", "DOWN", "GONE", "NOFILE"])
    assert len(got["rows"]) == 20 and got["rows"][0][:3] == [f"{days[0]:%Y-%m-%d}", -15, f"{days[2]:%Y-%m-%d}"]
    assert got["usual"] == round(200 / 3, 4) and got["most"][0] == got["most"][1] and got["rows"][5][4] == 0        # up, down, and one that keeps its last price
    assert rp.recovered(index[:20], px, lambda d: ["UP", "DOWN"]) is None                       # seven recoveries say little
    assert rp.recovered(pd.Series(np.linspace(1, 2, 60), index=days), px, lambda d: ["UP", "DOWN"]) is None


def test_months_to_tell_skill_from_luck():
    lead = pd.Series([3., -1.] * 20)
    got = rp.months_to_tell(lead)
    assert got["lead"] == 1 and got["needed"] == round((2 * lead.std(ddof=0)) ** 2) and got["wide_gaps"] == 0 and rp.months_to_tell(-lead)["needed"] is None


def test_the_books_hold_the_first_list_and_the_changes_that_wait():
    """The first list stands in no trade of its own, the last changes wait for a finished month: without the two a count is short of checks."""
    cols = ["Period Start", "Symbol", "Action", "Weight %"]
    run = {"tradebook": pd.DataFrame([["2022-02-01", "A", "HOLD", 50], ["2022-02-01", "B", "SELL", 0], ["2022-02-01", "C", "BUY", 50]], columns=cols),
           "monthly": pd.DataFrame({"Period Start": ["2022-01-03"]}),
           "pending_changes": [{"fill_date": "2022-03-01", "changes": pd.DataFrame([["A", "SELL", 0], ["C", "HOLD", 50], ["D", "BUY", 50]], columns=cols[1:])}]}
    got = rp.books(run)
    assert [f"{d:%Y-%m-%d}" for d in got] == ["2022-01-03", "2022-02-01", "2022-03-01"]
    first, second, third = got.values()
    assert sorted(first.index) == ["A", "B"] and first["weight"].tolist() == [.5, .5] and first["new"].all()
    assert second.attrs["sold"] == ["B"] and second.index[second["new"]].tolist() == ["C"] and third.index[third["new"]].tolist() == ["D"]
    assert rp.changes(got)["checks"] == 2 and rp.changes(got)["usual"] == 1                # the first list is bought whole and is no change


def test_the_best_three_shares_of_a_usual_month():
    px = pd.DataFrame({"A": [100., 104.], "B": [100., 103.], "C": [100., 103.], "D": [100., 100.], "E": [100., 100.]}, index=[T("2022-01-03"), T("2022-02-01")])
    held = lists(("2022-01-03", dict.fromkeys("ABCDE", .2), ""), ("2022-02-01", dict.fromkeys("ABCDE", .2), ""))
    assert rp.best_three(held, px) == {"months": 1, "best_three_pct": 100}                 # 2% made by three of five
    assert rp.best_three(held, px.assign(A=[100., 180.])) is None                          # a month of 17%: not one of the usual ones


def test_lists_drawn_by_chance_keep_as_many_shares_as_the_rule_and_pay_its_cost():
    days = [T("2022-01-03"), T("2022-02-01"), T("2022-03-01")]
    px = pd.DataFrame(100., index=days, columns=[f"S{i}" for i in range(12)])
    pool = list(px)
    got = rp.random_lists(days[:2], days[1:], [4, 1], [pool, pool], px, 60, size=4, lists=50)
    assert got.shape == (50, 2) and np.allclose(got[:, 0], -.003) and np.allclose(got[:, 1], -.006 / 4)      # prices stand still: what is left is the cost
    assert np.array_equal(got, rp.random_lists(days[:2], days[1:], [4, 1], [pool, pool], px, 60, size=4, lists=50))
    row, dots = rp.strip("x", "year", got, 1.)
    assert row[-1] == 100 and len(dots) == 99
    gone = rp.random_lists(days[:2], days[1:], [4, 0], [pool, pool[:2]], px, 0, size=4, lists=20)
    assert np.allclose(gone, 0)                                                             # a kept share must still pass: two left, no fault


def test_how_an_early_plan_held():
    final = {1: ({"A"}, {"X"}), 2: ({"B", "C"}, {"Y", "Z"})}
    plans = [{"check": 1, "before": 1, "out": ["A"], "come": ["X"], "line": ["X", "Q"]}, {"check": 2, "before": 1, "out": ["B", "D"], "come": ["Y"], "line": ["Y"]}]
    r, = rp.how_plans_held(plans, final)
    assert (r["checks"], r["whole"], r["out"], r["in"], r["unseen"], r["line"]) == (2, 1, [2, 3, 67], [2, 2, 100], 33, [2, 3, 67])


def test_what_little_room_meant():
    seen = pd.DataFrame([[3, 2., False, True], [3, 4., False, False], [3, 30., False, False], [3, -1., True, True]], columns=["before", "room", "past", "left"])
    r, = rp.what_room_meant(seen)
    assert r["room"] == [[1, 2, 50], [0, 0, None], [0, 1, 0]] and r["past"] == [1, 1, 100]


def test_a_late_trade_and_a_missed_check_are_measured_against_the_day_itself():
    days = pd.bdate_range("2022-01-03", "2023-12-29")
    first = [g.iloc[0] for _, g in pd.Series(days, index=days).groupby(days.to_period("M"))]
    px = pd.DataFrame({"A": 100 * 1.001 ** np.arange(len(days)), "B": 100.}, index=days)
    held = lists(*[(d, {"A": .5, "B": .5}, "") for d in first])
    late = rp.always_late(held, px, days[-1], 60)
    assert abs(late["late"]["1"]["points"]) < .6 and set(late["late"]) == {"1", "5", "10"} and late["late"]["1"]["range"][0] <= late["late"]["1"]["range"][1]
    missed = rp.one_missed(held, px, days[-1], 0)
    assert missed["checks"] == len(first) - 2 and abs(missed["mean_pct"]) < .1              # the same list again: next to nothing lost
    swap = lists(*[(d, {"A": 1.} if i % 2 else {"B": 1.}, "") for i, d in enumerate(first)])
    assert rp.one_missed(swap, px, days[-1], 60)["checks"] == len(first) - 2


# ── the file and its pages ────────────────────────────────────────────────────

def put(path: Path, **parts) -> Path:
    path.write_text(json.dumps({"prices_to": "2026-12-24", **parts}))
    return path


@pytest.fixture
def held(monkeypatch, tmp_path):
    from src.loaders import app_pack
    monkeypatch.setattr(app_pack, "resolve", lambda p: p)
    monkeypatch.setattr(past_prices, "WEEKLY", tmp_path / "rule_on_past_prices.json")
    return tmp_path


def test_a_part_that_is_missing_or_old_is_none(held):
    f, day = held / "rule_on_past_prices.json", T("2026-12-31")
    assert past_prices.counted("checks", day) is None                                       # no file
    f.write_text("not json")
    assert past_prices.counted("checks", day) is None
    put(f, checks={"checks": 62})
    assert past_prices.counted("checks", day) == {"checks": 62} and past_prices.counted("since_1999", day) is None
    assert past_prices.counted("checks", T("2027-02-08")) is None                          # 46 days on


def test_the_way_is_shown_only_when_both_files_tell_of_one_fall(held):
    ref = held / "backtest_reference.json"
    ref.write_text(json.dumps({"total_market_universe": {"rule": [.238, -.3683], "total_market": [.1, -.19], "from": "2021-11-01", "to": "2026-12-24"}}))
    way = {"fall": {"pct": -36.8347}}
    put(held / "rule_on_past_prices.json", on_past_prices=way, since_1999={"fall": {}})
    got = past_prices.rule_on_past_prices(ref, T("2026-12-31"), way=True)
    assert got["way"] == way and got["fell_pct"] == 36.8 and "way" not in past_prices.rule_on_past_prices(ref, T("2026-12-31"))
    put(held / "rule_on_past_prices.json", on_past_prices={"fall": {"pct": -38.}})
    assert "way" not in past_prices.rule_on_past_prices(ref, T("2026-12-31"), way=True)


def test_the_fall_since_1999_is_the_backtest_pages_once_it_is_there(held, caplog, warnings_heard):
    """Two engines, two falls (63.9 and 67.1%, S388): the pages tell one, the Backtest page's, with what it would be if every share could always be sold."""
    ref = held / "backtest_reference.json"
    ref.write_text(json.dumps({"total_market_universe": {"rule": [.238, -.3683], "total_market": [.1, -.19], "from": "2021-11-01", "to": "2026-12-24"}}))
    told = lambda: past_prices.rule_on_past_prices(ref, T("2026-12-31"), way=True).get("since_1999")
    early = {"pct": -63.8955, "from": "2000-03-07", "since": "1999-06-30", "again": {"rows": []}}
    assert told() is None
    put(held / "rule_on_past_prices.json", since_1999=early)
    assert told() == early
    page = {"R": {"jan": {"deep": {"pct": 67.1399, "from": "2000-03-07", "low": "2001-09-17", "whole": "2005-01-03"}}}, "own": {"sets": [{"fall": -67.1399}]}, "F": {"last": "2026-12-31"},
            "locked": [{"setting": "trade anyway", "worst_fall": -64.4341}], "buys": [[0, "1999-07-30"], [1, "1999-06-30"]]}
    (held / "backtest_page.json").write_text(json.dumps(page))
    assert told() == {**early, "pct": -67.1399, "low": "2001-09-17", "back": "2005-01-03", "to": "2026-12-31", "at_once": -64.4341, "other_days": None}
    (held / "rule_on_past_prices.json").unlink()
    assert told()["pct"] == -67.1399 and "again" not in told()
    (held / "backtest_page.json").write_text("{}")
    assert told() is None and "backtest_page.json" in caplog.text
    for page in ("guide", "dashboard"):
        assert "at_once" in (PAGES / page / "page.js").read_text(encoding="utf-8")
        assert "backtest_page.json" in {"guide": guide, "dashboard": dashboard}[page].FILES


def test_the_money_in_cash_is_counted_from_the_backtest_pages_month_ends(held, caplog, warnings_heard):
    """S378, approved 30 December 2026: "89% in October 2008" and 47% in March 2020, each time's fullest month, by that page's own line of a fifth."""
    file = held / "backtest_page.json"
    assert past_prices.in_cash(file) == [] and not caplog.text
    ends = [("2005-02-28", 11.42), ("2008-08-29", 10.914), ("2008-09-30", 25.0), ("2008-10-31", 89.2434), ("2008-11-28", 70.1779), ("2009-05-29", 15.3299),
            ("2020-03-31", 47.1742), ("2020-04-30", .2)]
    file.write_text(json.dumps({"lists": [[d, c, []] for d, c in ends]}))
    assert past_prices.in_cash(file) == [["2008-10", 89.24], ["2020-03", 47.17]]
    file.write_text(json.dumps({"lists": [["2009-05-29", 19.94, []], ["2009-06-30", 19.96, []]]}))
    assert past_prices.in_cash(file) == [["2009-06", 19.96]]
    file.write_text("{}")
    assert past_prices.in_cash(file) == [] and "money in cash" in caplog.text
    words = (PAGES / "guide" / "page.js").read_text(encoding="utf-8")
    assert "D.idle" in words and "of the money lay in cash" in words and not re.search(r"\b(89|47)%", words)


def test_actions_and_portfolio_take_their_parts(held):
    day = T("2026-12-31")
    assert actions.past_checks(day) is None and portfolio.before(day) is None
    put(held / "rule_on_past_prices.json", checks={"change": {"usual": 5}, "plans": []}, on_past_prices={"change_old": 9}, record_rule={"lists": 2000})
    assert actions.past_checks(day) == {"plans": [], "usual": 5, "usual_old": 9} and portfolio.before(day) == {"lists": 2000}


def test_the_strongest_inside_each_size():
    months = pd.period_range("2016-01", "2026-12", freq="M")
    t = pd.DataFrame({"month": months.astype(str), **{k: np.where(np.arange(len(months)) % 4, 1., -1.) for _, k in market.SIZES}})
    t.loc[t["month"] < "2021-04", market.SIZES[-1][1]] = np.nan
    got = market.inside_sizes(t, T("2026-12-31"))
    assert [r[1] for r in got["rows"]][:4] == [75] * 4 and got["rows"][-1][3] == "2021" and got["to"] == "2026-12"
    assert got["new"] is None and market.inside_sizes(t.assign(new_of_100=[np.nan, *[35.] * (len(t) - 1)]), T("2026-12-31"))["new"] == 35
    assert market.inside_sizes(t, T("2027-03-31")) is None and market.inside_sizes(None, T("2026-12-31")) is None and market.inside_sizes(t.drop(columns=market.SIZES[0][1]), T("2026-12-31")) is None


def test_every_page_names_the_file_it_reads_and_says_what_is_missing_without_it():
    for page in (dashboard, guide, portfolio, actions):
        assert "rule_on_past_prices.json" in page.FILES and not page.NOT_HELD, page.__name__
    for name in ("dashboard", "guide", "portfolio", "actions", "market"):
        js = (PAGES / name / "page.js").read_text(encoding="utf-8")
        assert "Not here yet" in js or "LATER" in js, name


def test_the_past_is_a_test_on_past_prices_and_never_the_record():
    text = "".join((PAGES / n / "page.js").read_text(encoding="utf-8") for n in ("dashboard", "guide", "portfolio", "actions"))
    assert text.count("on past prices") >= 5 and "Every quarter is of one kind" in text
