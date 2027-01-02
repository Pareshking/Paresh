"""S390 on the pages: who waits after a check, and for which sale. A later evening's sale is no check of its own, no share that waits is named for the
next check, and while nobody waits the pages get nothing new (src/newlook/lib/book_figures.py, lib/record.py, figures/, src/ui/model_plan.py)."""
from __future__ import annotations

from types import SimpleNamespace as NS

import pandas as pd
import pytest

from src.core import config
from src.engine import buy_after_sale as bas, model_record as mr, track_record as tr
from src.engine.actions import Plan
from src.newlook.figures import actions, guide, portfolio
from src.newlook.lib import book_figures as bf, record, version
from src.newlook.pages import STATIC
from src.ui import model_plan as mp
from tests.test_s458_a_holding_without_a_close import _row
from tests.test_s390_buy_after_sale import FEB, after, bench, covered, february, plain, px, rows, run  # noqa: F401 - its made-up market

PAGES = STATIC / "pages"
T = pd.Timestamp
OPEN = T("2027-02-10")


def seen(r, frame, end):
    """The record as the pages hold it."""
    book = r["live_book"].copy()
    book.attrs.update(fill_date=r["live_meta"]["fill_date"], as_of=r["live_meta"]["as_of"])
    return NS(record=r, as_of=T(end), deep=frame, prices=frame, book=book, unread=None, ledger={"months": {}}, system="750", series=NS(marks=frame, equity=r["equity_curve"]))


@pytest.fixture(scope="module")
def on(px, bench, february):  # noqa: F811
    """The record at the close of a day: February's first sale is locked to 9 February, and the last of the shares to be bought waits for it."""
    s, kept = february[0][0], {}

    def at(end, stuck=None):
        if (end, str(stuck)) not in kept:
            frame = px.loc[:end]
            kept[end, str(stuck)] = seen(mr.with_live_month(run(frame, bench, after(frame, [(s, "L", FEB, "2027-02-09")] if stuck is None else stuck))), frame, end)
        return kept[end, str(stuck)]
    return at


def test_the_pages_know_the_two_files_the_portfolio_is_made_from_from_29_january_on():
    """Without them in its name the night left the Guide and Sectors out ("read a file that is not in its name")."""
    assert {"at_limit.csv", "price_limits.json"} <= set(version.LISTS)


@pytest.mark.parametrize("end", ["2027-01-29", "2027-02-09"])
def test_who_waits_and_for_which_sale(on, february, end):  # noqa: F811
    sold, bought = february
    assert bf.waiting(on(end)) == {"d": "2027-01-29", "locked": [sold[0]], "for": [[bought[-1], "sale"]]}


def test_nobody_waits_says_nothing(on, px, february):  # noqa: F811
    for y in (on("2027-02-10"), on("2027-02-09", []), on("2026-12-31")):
        assert bf.waiting(y) == {} and bas.still(y.record) is None
    assert actions.waiting(on("2027-02-09", []), px.loc[:"2027-02-09"]) == {} and bf.later_evenings(on("2027-02-09", [])) == []
    assert bf.reviews(on("2026-12-31"))[-1][0] == bf.periods(on("2026-12-31"))[-1][0] == bf.last_review(on("2026-12-31"))
    sold, bought = february
    got = actions.waiting(on("2027-02-11"), px.loc[:"2027-02-11"])["waits"]
    assert got == {"d": "2027-01-29", "locked": [], "for": [], "deals": [["2027-02-10", [sold[0]], [[bought[-1], bought[-1], ""]]]]}, "the evening it went through is told for a week"
    assert actions.waiting(on("2027-02-24"), px.loc[:"2027-02-24"]) == {}


def test_on_the_evening_of_the_next_check_all_are_judged_afresh(on, february):  # noqa: F811
    long = [(february[0][0], "L", FEB, "2027-03-10")]
    assert bf.waiting(on("2027-02-24", long)) and bf.waiting(on("2027-02-25", long)) == {}


def test_a_later_evening_is_no_check(on, february):  # noqa: F811
    sold, bought = february
    y = on("2027-02-11")
    assert y.record["live_meta"]["fill_date"] == OPEN and bf.last_review(y) == FEB and bf.later_evenings(y) == [OPEN]
    assert bf.periods(y)[-1][0] == OPEN and bf.reviews(y)[-1][0] == FEB
    assert record.lists(y, T("2026-10-01"))[-1] == ["2027-01-29", record.LIVE, 3, 3, 5], "February's check changed three, whenever the third was sold"
    assert record.lists(on("2027-02-09"), T("2026-10-01"))[-1] == ["2027-01-29", record.LIVE, 2, 2, 6]
    assert bf.sold_at(y, FEB) == 2


@pytest.mark.parametrize("end", ["2027-02-09", "2027-02-10", "2027-02-11", "2027-02-25"])
def test_what_each_share_brought_adds_up_to_the_month(on, end):
    y = on(end)
    meta = y.record["live_meta"]
    assert sum(r[1] for r in bf.steps(y)["rows"]) == pytest.approx(meta["strategy_mtd"] * 100, abs=0.01)
    fees = record.costs(y)
    assert fees[FEB] > 0 and (OPEN in fees) == (T(end) >= OPEN) and sum(v for d, v in fees.items() if d >= FEB) == pytest.approx(meta["mtd_cost"], abs=1e-15)
    month = float(meta["strategy_mtd"]) * 100
    points, taken = record.brought(y, record.frame(y), T(meta["mtd_from"]), T(end))
    assert points.iloc[-1].sum() - taken == pytest.approx(month, abs=0.01)


def test_a_frozen_months_costs_stand_on_their_own_days(on):
    y = on("2027-03-31")
    fees, m = record.costs(y), y.record["monthly"].set_index("Period Start")
    assert fees[FEB] + fees[OPEN] == pytest.approx(float(m.loc[FEB, "Cost Drag %"]) / 100, abs=1e-15)


def planned(monkeypatch, y, sells=(), check="2027-02-25", standing=True):
    """model_plan with the rule's own choice replaced: who is given to it, and what becomes of its answer."""
    asked = {}

    def rule(ranked, held, **kw):
        asked.update(held=list(held), standing=kw["standing"])
        out = [s for s in held if s in sells]
        return Plan(sells=out, buys=[f"NEW{n}" for n in range(len(out))], holds=[s for s in held if s not in out], next_in_line=[])
    monkeypatch.setattr(mp, "plan_rebalance", rule)
    monkeypatch.setattr(mp, "off_list_sells", lambda *a: {})
    monkeypatch.setattr("src.ui.book_series.book_equity", lambda *a: 1.0)
    return mp.model_plan(y.book, y.record, pd.DataFrame(), y.deep, None, "750", T(check)), asked


def test_the_next_checks_plan_names_neither_the_share_that_waits_nor_the_locked_one(monkeypatch, on, february):  # noqa: F811
    sold, bought = february
    y, locked, waits = on("2027-02-09"), sold[0], bought[-1]
    plan, asked = planned(monkeypatch, y, sells={locked})
    assert locked not in asked["held"] and waits in asked["held"] and len(asked["held"]) == len(y.book)
    assert asked["standing"][waits] == y.record["waits"][-1]["plan"][waits] and locked not in asked["standing"]
    assert plan.locked == [locked] and not plan.sells and not plan.buys and sorted([*plan.holds, locked]) == sorted(y.book["Symbol"])


def test_a_waiting_share_past_a_selling_limit_leaves_its_place_to_the_sale_it_waits_for(monkeypatch, on, february):  # noqa: F811
    y = on("2027-02-09")
    other = next(s for s in y.book["Symbol"] if s != february[0][0])
    plan, _ = planned(monkeypatch, y, sells={february[1][-1], other})
    assert plan.sells == [other] and len(plan.buys) == 1


def real_plan(monkeypatch, y, shut, check="2027-02-25"):
    """model_plan with its own choice, on an evening on which `shut` have no close and so no row in the ranking (S458)."""
    monkeypatch.setattr(mp, "off_list_sells", lambda *a: {})
    monkeypatch.setattr("src.ui.book_series.book_equity", lambda *a: 1.0)
    frame, still = y.deep.copy(), y.record["waits"][-1]["still"]
    frame.loc[y.as_of, shut] = float("nan")
    names = [s for s in dict.fromkeys([*y.book["Symbol"], *(b["share"] for b in still["waiting"]), *(f"NEW{n}" for n in range(30))]) if s not in shut]
    past = {"Above 50 EMA": False, "% 50 EMA": -9.0, "Above 200 EMA": False, "% 200 EMA": -9.0, "Near 52W High": False, "% High": -40.0}     # why it was sold
    return mp.model_plan(y.book, y.record, pd.DataFrame([_row(s, n) | (past if s in still["locked"] else {}) for n, s in enumerate(names, 1)]), frame, None, "750", T(check))


def test_one_evening_with_a_share_without_a_close_and_two_that_wait_for_a_sale(monkeypatch, on, february):  # noqa: F811
    """Both rules at once: the held share without a close is named as the sale it is (S458), the locked one and the one that waits for it stay out of the
    plan (S390), and every place is counted once."""
    y, locked, waits = on("2027-02-09"), february[0][0], february[1][-1]
    other = next(s for s in y.book["Symbol"] if s != locked)
    stay = sorted(set(y.book["Symbol"]) - {locked, other})
    for shut in ([other], [other, locked]):             # a locked share may have no close either: it still is no sale of the next check
        plan = real_plan(monkeypatch, y, shut)
        assert plan.sells == [other] and plan.no_close == [other] and plan.locked == [locked]
        assert sorted(plan.holds) == stay and not {locked, waits, other} & {*plan.holds, *plan.buys}
        assert len(plan.buys) == 20 - len(stay) - 1, "one place is kept for the share that waits"


def test_a_share_that_waits_and_has_no_close_is_no_sale_and_keeps_its_place(monkeypatch, on, february):  # noqa: F811
    y, locked, waits = on("2027-02-09"), february[0][0], february[1][-1]
    plan = real_plan(monkeypatch, y, [waits])
    assert plan.sells == [] and plan.no_close == [] and plan.locked == [locked] and waits not in [*plan.holds, *plan.buys]
    assert len(plan.buys) == 20 - len(plan.holds) - 1


def test_on_the_evening_of_the_check_a_locked_share_without_a_close_is_a_sale_like_any_other(monkeypatch, on, february):  # noqa: F811
    locked = february[0][0]
    y = on("2027-02-25", [(locked, "L", FEB, "2027-03-10")])
    plan = real_plan(monkeypatch, y, [locked])
    assert plan.locked == [] and plan.sells == [locked] and plan.no_close == [locked]


def test_on_the_checks_evening_and_with_nobody_waiting_the_plan_is_made_on_the_book_itself(monkeypatch, on, february):  # noqa: F811
    for y in (on("2027-02-25", [(february[0][0], "L", FEB, "2027-03-10")]), on("2027-02-11")):
        plan, asked = planned(monkeypatch, y)
        assert asked["held"] == list(y.book["Symbol"]) and plan.locked == []


LATE = "It was to be sold on 29 January. It closed at its lowest allowed price; at its first close above that it is sold."


def test_the_watchlist_says_of_a_share_whose_sale_waits_since_when(on, february):  # noqa: F811
    """It said "at these prices it leaves at the check on 25 February": it can go on any evening."""
    from src.newlook.figures import watchlist
    locked = february[0][0]
    y = on("2027-02-09")
    other = next(s for s in y.book["Symbol"] if s != locked)
    row = {"CMP": 100.0, "52W High": 110.0, "% 50 EMA": 5.0, "% 200 EMA": 25.0}
    y = NS(**{**vars(y), "rules": NS(buffer_n=90, high_pct=.8, exit_ema=200), "ranking": pd.DataFrame([{**row, "Symbol": locked, "52W High": 160.0}, {**row, "Symbol": other}]),
              "assessed": pd.DataFrame([{"Symbol": s, "status": "clear", "EMA ok": True, "Qualified rank": 7.0} for s in (locked, other)]), "plan": NS(sells=[], off_list={}, locked=[locked])})
    got, _ = watchlist.plans({"total_market": y})
    assert got[locked][0][1:3] == [2, [["waits", "2027-01-29"]]] and got[other][0][1:3] == [0, []]
    js = (PAGES / "watchlist" / "page.js").read_text(encoding="utf-8")
    assert "p[1]===1" in js and "p[1]===2" in js and "It was to be sold on ${longDay(late[0][2][0][1])}. It closed at its lowest allowed price; at its first close above that it is sold." in js


def test_the_stock_page_says_it_too(on, february):  # noqa: F811
    from src.newlook.figures import stock
    from tests.test_s388_stock import said, share
    locked, y = february[0][0], on("2027-02-09")
    assert stock._waits(y, locked) == "2027-01-29" and stock._waits(y, february[1][-1]) is None and stock._waits(on("2027-02-11"), locked) is None
    w, _ = said(list__waits="2027-01-29")
    assert w["rule"].endswith(LATE) and "next check" not in w["rule"] and w["goes"] == "it is sold at its first close above its lowest allowed price"
    left = {"k": "small", "of": 464, "held": True, "since": "2026-11-02", "bought": [100.0, 12.0], "plan": None, "waits": "2027-01-29"}
    w, _ = said(lists=[], left=[left], decided=False)
    assert w["rule"].endswith("It is no longer one of the smaller companies, so it was" + LATE[6:])
    w, _ = said(lists=[], left=[left | {"no_close": True}], decided=False)
    assert w["rule"].endswith("+12%.</b> " + LATE) and "no longer" not in w["rule"]
    two = [share().lists[0] | {"plan": None}, share().lists[0] | {"k": "n1000", "of": 1000, "since": "2026-12-01", "plan": None, "waits": "2027-01-29"}]
    w, _ = said(lists=two)
    assert w["rule"].endswith("The Nifty 1000 portfolio holds it too, and sells it at its first close above its lowest allowed price.")


def test_a_share_without_a_close_reaches_the_stock_page_as_one(monkeypatch):
    """S458 had the words and no page gave them the fact: a held share without a row was "no longer one of the smaller companies" all the same."""
    from src.newlook.figures import screener, stock
    day = T("2027-01-28")
    deep = pd.DataFrame({"KEPT": [1.0, 1.0], "SHUT": [1.0, float("nan")]}, index=[T("2027-01-27"), day])
    table = pd.DataFrame({"Symbol": ["SHUT", "LEFT"], "Entry Date": [T("2026-11-02")] * 2, "Entry Price": 100.0, "Return since Entry %": 12.0})
    y = NS(ranking=pd.DataFrame({"Symbol": ["KEPT"]}), deep=deep, series=NS(table=table), record=None, as_of=day, system="nano", plan=NS(sells=["SHUT", "LEFT"], buys=[]))
    monkeypatch.setattr(screener, "book_of", lambda y: table)
    g = NS(have={"smaller_companies": y}, order={"small": ["KEPT"]})
    assert [stock.outgrown(g, s, True)[0]["no_close"] for s in ("SHUT", "LEFT")] == [True, False]


def test_the_line_on_the_rule_comes_with_its_first_check():
    for day, said in (("2027-01-01", False), ("2027-01-27", False), ("2027-01-28", True), ("2027-06-01", True)):
        assert guide.rule_changes(T(day)).get("waits") == ("2027-01-29" if said else None)
        assert bas.began(T(day), tr.RECORD_CONFIG[bas.KEY]) == (FEB if said else None) and bas.began(T(day), None) is None
    assert config.BUY_AFTER_SALE_FROM == "2027-02"


def test_the_list_by_kinds_has_one_row_a_check(monkeypatch, on):
    from src.engine import book_exposure as bx, model_record
    monkeypatch.setattr(model_record, "record_cap", lambda symbols, system: ({}, None))
    monkeypatch.setattr(bx, "load", pd.DataFrame)
    monkeypatch.setattr(bx, "merge", lambda mine, kept: mine)
    monkeypatch.setattr(bx, "exposure", lambda tb, *a, **k: pd.DataFrame([{"date": d, "kind": "size"} for d in sorted(tb["Period Start"].unique())]))
    y = on("2027-02-11")
    y.series.prices = y.deep
    got = list(portfolio.exposures(y, {})["date"])
    assert OPEN in [d for d, _ in bf.periods(y)] and OPEN not in got and got[-1] == FEB
