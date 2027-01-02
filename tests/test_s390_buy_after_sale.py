"""S390: a new share is bought only for an old one that could really be sold (src/engine/buy_after_sale.py; user, 1 January 2027). On for February 2027's
book and every later one: with the switch off nothing differs, and whatever it says no month to January 2027 does. Then the rule itself, on made-up prices."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
import pytest

from src.core import config
from src.engine import backtester as bt, buy_after_sale as bas, freeze_bundle as fb, model_record as mr, track_record as tr
from src.engine.rank_history import month_books
from src.loaders import nse_calendar
from tests._synthetic import index_walk, walk

T = pd.Timestamp
DAYS = pd.DatetimeIndex([d for d in pd.bdate_range("2025-05-01", "2027-05-14") if d.year != 2027 or not nse_calendar.not_a_session(d.date())])
N, COST = 8, 0.003
ON = {**tr.RECORD_CONFIG, bas.KEY: "2027-02"}
OFF = {k: v for k, v in tr.RECORD_CONFIG.items() if k != bas.KEY}               # the record's settings without the rule: every run up to 2 January 2027
FEB, MARCH, APRIL = T("2027-01-29"), T("2027-02-26"), T("2027-03-31")           # the evenings February's, March's and April's books are struck on


@pytest.fixture(scope="module", autouse=True)
def covered():
    with pytest.MonkeyPatch.context() as m:
        m.setattr(nse_calendar, "covers", lambda year: True)
        yield


@pytest.fixture(scope="module")
def px():
    return walk(len(DAYS), 40, 21, index=DAYS, drift=0.0006, vol=0.022, width=2)


@pytest.fixture(scope="module")
def bench():
    return index_walk(DAYS, 12, drift=0.0003, vol=0.01, level=1000)


def after(px, stuck=(), since="2027-02", **more):
    """run_backtest's `_after_sale` by hand: `stuck` is (share, "L" or "H", first day, last day) ...; on every other day nobody stands at a limit."""
    days = {f"{d:%Y-%m-%d}": {} for d in px.index if d >= (pd.Period(since, "M") - 1).start_time}
    for s, side, a, b in stuck:
        for d in days:
            if T(a) <= T(d) <= T(b):
                days[d][s] = side
    return {"from": since, "closed": days, "worked_out": [], **more}


def run(px, bench, given=None, pins=None, months=6, **kw):
    settings = {**tr.run_backtest_kwargs(tr.RECORD_CONFIG), "top_n": N, "buffer_n": 12, "exit_buffer_n": 14, "sector_cap": 1.0, **kw}
    end = px.index[-1]
    return bt.run_backtest.__wrapped__(f"{end}{bas.digest(given)}", px, **settings, sector_map={}, _benchmark_close=bench.loc[:end], backtest_months=months,
                                       stateful_history=True, history_start=T("2026-10-01"), _actions=[], pinned_books=pins, _after_sale=given)


def rows(r, day, kind):
    tb = r["tradebook"]
    return list(tb.loc[(pd.to_datetime(tb["Period Start"]) == T(day)) & tb["Action"].str.contains(kind), "Symbol"])


def same(a, b, where="run", but=()):
    """Two things a run tells, to the last bit, an unknown number equal to an unknown one."""
    if isinstance(a, dict):
        assert list(k for k in a if k not in but) == list(k for k in b if k not in but), where
        for k in a:
            if k not in but:
                same(a[k], b[k], f"{where} > {k}", but)
    elif isinstance(a, (list, tuple)):
        assert len(a) == len(b), where
        for n, (x, y) in enumerate(zip(a, b, strict=True)):
            same(x, y, f"{where} > {n}", but)
    elif isinstance(a, (pd.DataFrame, pd.Series)):
        (pd.testing.assert_frame_equal if isinstance(a, pd.DataFrame) else pd.testing.assert_series_equal)(a, b, check_exact=True, obj=where)
    else:
        assert type(a) is type(b) and (a == b or (a != a and b != b)), f"{where}: {a!r} {b!r}"


@pytest.fixture(scope="module")
def plain(px, bench):
    return run(px, bench)


@pytest.fixture(scope="module")
def february(plain):
    """(what February's review sells, what it buys in rank order, with nothing locked)."""
    sold, bought = rows(plain, FEB, "SELL"), rows(plain, FEB, "BUY")
    assert len(sold) == len(bought) == 3, "the made-up market must give the review something to do"
    return sold, bought


# ---- the switch

def test_the_switch_is_on_from_february_2027_and_from_no_month_before_it():
    assert config.BUY_AFTER_SALE is True and config.BUY_AFTER_SALE_FROM == "2027-02", "the user's yes of 2 January 2027; to January every month is frozen or under way"
    assert tr.RECORD_CONFIG[bas.KEY] == "2027-02" and bas.for_run(OFF, pd.DataFrame(index=DAYS)) is None
    assert bas.digest(None) == "", "until the evening of 29 January the cache keys are the ones they were"
    for end in ("2026-12-31", "2027-01-28"):
        assert bas.for_run(tr.RECORD_CONFIG, pd.DataFrame(index=DAYS[:DAYS.get_loc(T(end)) + 1])) is None, "no book of it is struck yet"


def test_the_practice_books_do_not_take_it():
    for book in tr.SHADOWS.values():
        assert bas.KEY not in book.config and bas.for_run(book.config, pd.DataFrame(index=DAYS)) is None, book.key


def test_only_the_months_it_governs_carry_it_in_their_fingerprint():
    for m in pd.period_range("2026-01", "2027-06", freq="M"):
        a, b = (tr.config_fingerprint_for_month(c, m) for c in (OFF, tr.RECORD_CONFIG))
        assert (a == b) == (m < pd.Period("2027-02", "M")), m
    assert tr.run_backtest_kwargs(tr.RECORD_CONFIG) == tr.run_backtest_kwargs(OFF), "it is not a setting of the run: the engine is given the limits themselves"


@pytest.mark.parametrize("end", [f"{d:%Y-%m-%d}" for d in pd.Series(DAYS, DAYS)["2026-10":"2027-01"].resample("ME").last()] + ["2027-01-28", "2027-05-14"])
def test_no_month_to_january_2027_changes_whatever_the_switch_says(px, bench, end):
    """Every share is locked on every day, and still: the months, their books and their trades are the same to the last bit."""
    frame = px.loc[:end]
    off = run(frame, bench, months=8)
    given = bas.for_run(ON, frame, limits=Everyone(frame))
    on = run(frame, bench, given, months=8)
    if T(end) < FEB:
        assert given is None
        same(off, on)
    for k in ("equity_curve", "equity_gross", "benchmark"):
        pd.testing.assert_series_equal(off[k].loc[:"2027-01-31"], on[k].loc[:"2027-01-31"], check_exact=True)
    m = pd.period_range("2026-10", "2027-01", freq="M")
    a, b = (tr.calendar_month_returns(r["equity_curve"]) for r in (off, on))
    pd.testing.assert_series_equal(a[a.index.isin(m)], b[b.index.isin(m)], check_exact=True)
    for month in m.astype(str):
        x, y = (fb.month_book(r["tradebook"], month) for r in (off, on))
        assert [{k: v for k, v in q.items() if k != "Period"} for q in x] == [{k: v for k, v in q.items() if k != "Period"} for q in y]
    if T(end) == FEB:             # January has closed tonight and February's book is struck at the same close
        for k in ("strategy_mtd", "strategy_mtd_gross", "benchmark_mtd", "mtd_period", "mtd_cost", "mtd_basis"):
            assert off["live_meta"][k] == on["live_meta"][k], k
        pd.testing.assert_frame_equal(off["live_meta"]["closed_leg"], on["live_meta"]["closed_leg"], check_exact=True)
        assert on["waits"][0]["locked"], "and February's is another one"


class Everyone:
    """The exchange's lists on a day when every share stands at its lowest price allowed."""
    as_of, shares = None, {}

    def __init__(self, px):
        self.px = px

    def sides(self, symbols, since):
        return {f"{d:%Y-%m-%d}": dict.fromkeys(map(str, symbols), "L") for d in self.px.index if d >= since}


def test_with_nobody_at_a_limit_the_rule_changes_nothing(px, bench, plain):
    r = run(px, bench, after(px))
    same(plain, r, but=("waits", "review_fill"))
    assert [w["month"] for w in r["waits"]] == ["2027-02", "2027-03", "2027-04", "2027-05"] and not any(w["locked"] or w["waiting"] or w["deals"] for w in r["waits"])


# ---- the money, counted a second time

def counted(px, r, start=FEB):
    """The account in shares and cash from the February review on, from the trades the run names alone: {day: its value}."""
    px, half, fee, base, slots, line = px.ffill(), COST / 2, 0.0, 1.0, [], {}
    w0 = {w["fill"]: w for w in r["waits"]}
    deals = {d["day"]: (w, d) for w in r["waits"] for d in w["deals"]}
    before = r["tradebook"]
    before = before[(pd.to_datetime(before["Period Start"]) < start) & ~before["Action"].str.contains("SELL")]
    last = before[before["Period Start"] == before["Period Start"].max()]
    p0 = px.loc[last["Period Start"].iloc[0]]
    units = {s: w / 100 / p0[s] for s, w in zip(last["Symbol"], last["Weight %"])}
    cash, value = 1 - sum(last["Weight %"]) / 100, None
    for d in px.index[px.index >= start]:
        p = px.loc[d]
        if d in deals:
            w, deal = deals[d]
            full = max((w["plan"][s] for s in w["buys"]), default=0.0) * base
            for s in deal["sold"]:
                cash += units.pop(s) * p[s] * (1 - half)
                next(iter(b for b in slots if b["for"] == "sale"), {})["for"] = "free"
            for b in deal["bought"]:
                parts = sum(x["for"] != "sale" for x in slots)
                spend = min(w["plan"][b["planned"]] * base if b["share"] == b["planned"] else full, cash / parts)
                units[b["share"]], cash = spend * (1 - half) / p[b["share"]], cash - spend
                slots = [x for x in slots if x["share"] != b["planned"]]
        worth = cash + sum(u * p[s] for s, u in units.items())
        if value is not None:
            line[d] = worth / value - 1 - fee
        value, fee = worth, 0.0
        if d in w0:
            w, old = w0[d], {s: u * p[s] / worth for s, u in units.items()}
            fee = sum(abs(w["book"].get(s, 0) - old.get(s, 0)) for s in {*w["book"], *old}) / 2 * COST
            units, cash, base = {s: x * worth / p[s] for s, x in w["book"].items()}, worth * (1 - sum(w["book"].values())), worth
            slots = [dict(b) for b in w["waiting"]]
    return pd.Series(line)


def agrees(px, r):
    """The run's own daily returns are those of the account counted in shares and cash."""
    mine, theirs = counted(px, r), r["equity_curve"].pct_change().dropna()
    both = mine.index.intersection(theirs.index)
    assert len(both) > 20
    np.testing.assert_allclose(mine[both].to_numpy(), theirs[both].to_numpy(), rtol=0, atol=1e-12)


def test_one_sale_locked_two_bought_and_the_last_one_waits_for_it(px, bench, february):
    sold, bought = february
    s, last, open_ = sold[0], bought[-1], T("2027-02-10")
    r = run(px, bench, after(px, [(s, "L", FEB, "2027-02-09")]))
    w = r["waits"][0]
    assert w["buys"] == bought and w["sells"] == sold and list(w["locked"]) == [s] and w["waiting"] == [{"share": last, "for": "sale"}]
    assert rows(r, FEB, "BUY") == bought[:-1] and rows(r, FEB, "SELL") == sold[1:] and s in rows(r, FEB, "HOLD")
    assert w["deals"] == [{"day": open_, "sold": [s], "bought": [{"share": last, "planned": last, "why": "", "place": w["deals"][0]["bought"][0]["place"]}],
                           "cost": pytest.approx(w["deals"][0]["cost"])}]
    assert rows(r, open_, "SELL") == [s] and rows(r, open_, "BUY") == [last]
    # the locked money stayed in the share, at the weight it stood at, and earned the share's own return
    standing = w["locked"][s]
    day = T("2027-02-09")
    held = r["tradebook"].query("Symbol == @s and `Period Start` == @FEB").iloc[0]
    assert held["Weight %"] == pytest.approx(standing * 100) and "Sale waits" in held["Reason / Signal"]
    gross = r["equity_gross"]
    others = sum(x * px[q][day] / px[q][FEB] for q, x in w["book"].items())
    assert gross[day] / gross[FEB] == pytest.approx(others + 1 - sum(w["book"].values()), abs=1e-12)
    # one way, half the cost each side, on the day itself
    after_sale = standing * px[s][open_] / px[s][FEB]
    assert w["deals"][0]["cost"] == pytest.approx(COST / 2 * (after_sale + min(w["plan"][last], after_sale * (1 - COST / 2) + 1 - sum(w["book"].values())))
                                                  / (sum(x * px[q][open_] / px[q][FEB] for q, x in w["book"].items()) + 1 - sum(w["book"].values())), rel=1e-9)
    agrees(px, r)
    closed = r["closed_trades"].query("Symbol == @s and Status == 'Closed'").iloc[-1]
    assert closed["Exit Date"] == "10 Feb 2027" and closed["Exit Price"] == px[s][open_]


def test_every_sale_locked_buys_nothing_and_a_common_opening_buys_them_in_rank_order(px, bench, february):
    sold, bought = february
    r = run(px, bench, after(px, [(s, "L", FEB, "2027-02-04") for s in sold]))
    w = r["waits"][0]
    wait = bought[-len(sold):]
    assert [b["share"] for b in w["waiting"]] == wait and rows(r, FEB, "SELL") == [] and rows(r, FEB, "BUY") == bought[:-len(sold)]
    assert [(d["day"], d["sold"], [b["share"] for b in d["bought"]]) for d in w["deals"]] == [(T("2027-02-05"), sold, wait)]
    agrees(px, r)


def test_two_sales_that_finish_on_different_days_free_one_purchase_each_best_rank_first(px, bench, february):
    sold, bought = february
    r = run(px, bench, after(px, [(sold[0], "L", FEB, "2027-02-16"), (sold[1], "L", FEB, "2027-02-02")]))
    d = r["waits"][0]["deals"]
    assert [(x["day"], x["sold"], [b["planned"] for b in x["bought"]]) for x in d] == [
        (T("2027-02-03"), [sold[1]], [bought[-2]]), (T("2027-02-17"), [sold[0]], [bought[-1]])]


def test_a_purchase_at_its_upper_limit_waits_beside_and_takes_no_turn(px, bench, february):
    sold, bought = february
    first = bought[0]
    r = run(px, bench, after(px, [(first, "H", FEB, "2027-02-01")]))
    w = r["waits"][0]
    assert w["waiting"] == [{"share": first, "for": "limit"}] and rows(r, FEB, "BUY") == bought[1:] and not w["locked"]
    assert [(d["day"], d["sold"], [b["share"] for b in d["bought"]]) for d in w["deals"]] == [(T("2027-02-02"), [], [first])]
    assert sum(w["book"].values()) <= 1 - w["plan"][first] + 1e-12, "its money waited as cash"
    agrees(px, r)
    # with a sale locked as well, the sale frees the one that waits for it, not this one
    r = run(px, bench, after(px, [(first, "H", FEB, "2027-02-08"), (sold[0], "L", FEB, "2027-02-01")]))
    assert [(d["day"], [b["planned"] for b in d["bought"]]) for d in r["waits"][0]["deals"]] == [(T("2027-02-02"), [bought[-1]]), (T("2027-02-09"), [first])]


def test_a_share_still_locked_at_the_next_review_stays_and_the_review_judges_afresh(px, bench, february):
    """One is to be sold again and waits again; another has earned its place back by then and is simply kept. Neither purchase of February is owed any more."""
    sold, bought = february
    again = set()
    for s in sold:
        r = run(px, bench, after(px, [(s, "L", FEB, "2027-03-09")]))
        feb, mar = r["waits"][:2]
        assert feb["deals"] == [] and feb["still"] == {"locked": [s], "waiting": [{"share": bought[-1], "for": "sale"}]}
        assert s in mar["before"] and bought[-1] not in mar["before"] and bought[-1] not in rows(r, FEB, "BUY")
        if s in mar["sells"]:
            again.add(True)
            assert list(mar["locked"]) == [s] and [b["share"] for b in mar["waiting"]] == mar["buys"][-1:]
            assert mar["deals"][0]["day"] == DAYS[DAYS > "2027-03-09"][0] and mar["deals"][0]["sold"] == [s]
        else:
            again.add(False)
            assert not mar["locked"] and not mar["waiting"] and s in rows(r, MARCH, "HOLD")
        agrees(px, r)
    assert again == {True, False}


@pytest.mark.parametrize("why", ["rule", "limit"])
def test_a_planned_share_that_may_not_be_bought_that_evening_gives_way_to_the_next_of_the_ranking(px, bench, february, why):
    """R1, the counted reading: the share of the plan, unless the ranking of the evening before would sell it, or nobody sells it today."""
    sold, bought = february
    last, open_ = bought[-1], T("2027-02-10")
    frame, stuck = px.copy(), [(sold[0], "L", FEB, "2027-02-09")]
    if why == "rule":
        frame.loc["2027-02-09":, last] *= .5            # below its average of 200 days at the close the purchase is chosen on
    else:
        stuck.append((last, "H", open_, open_))
    r = run(frame, bench, after(px, stuck))
    w = r["waits"][0]
    got, = w["deals"][0]["bought"]
    assert got["planned"] == last and got["why"] == why and got["share"] not in {last, *w["before"], *w["book"]}
    assert w["still"] == {"locked": [], "waiting": []} and last not in r["tradebook"].query("`Period Start` < @MARCH and Action.str.contains('BUY')")["Symbol"].tolist()[-1:]
    agrees(frame, r)


def test_the_purchase_is_chosen_the_evening_before_and_from_that_days_own_list(px, bench, february):
    """What the planned share does on the day it is bought is not known when it is chosen; and it is bought only while it is a member of the index."""
    sold, bought = february
    last, given = bought[-1], after(px, [(sold[0], "L", FEB, "2027-02-09")])
    frame = px.copy()
    frame.loc["2027-02-10":, last] *= .5
    assert run(frame, bench, given)["waits"][0]["deals"][0]["bought"][0]["share"] == last
    index = {"baseline": {"date": "2025-01-01", "symbols": list(px.columns)}, "changes": [{"date": "2027-02-09", "added": [], "removed": [last]}]}
    for day, why in (("2027-02-09", "rule"), ("2027-02-10", "")):
        index["changes"][0]["date"] = day
        got, = run(px, bench, given, _membership=index)["waits"][0]["deals"][0]["bought"]
        assert got["why"] == why and (got["share"] == last) == (why == ""), day


def test_a_share_that_opens_on_the_evening_of_the_next_review_is_that_reviews_to_sell(px, bench, february):
    s = february[0][1]
    given = after(px, [(s, "L", FEB, "2027-02-25")])
    for frame in (px, px.loc[:MARCH]):
        r = run(frame, bench, given)
        assert r["waits"][0]["deals"] == [] and r["waits"][0]["still"]["locked"] == [s] and s in r["waits"][1]["sells"] and not r["waits"][1]["locked"]


def test_the_ranking_between_two_reviews_is_the_reviews_own(px, bench, monkeypatch):
    """Asked for the day of a review's own signal, it is the list the review chose from: the same shares in the same order, kept to the same place."""
    seen, asked = [], []
    chosen, month = bt._select_holdings, bas.Month
    monkeypatch.setattr(bt, "_select_holdings", lambda ranked, held, top, keep, **k: seen.append((list(ranked.index), list(held), keep)) or chosen(ranked, held, top, keep, **k))

    class Asks(month):
        def __init__(self, rule, *, signal, held, **k):
            score, buy, stay, keep, _sectors = rule.ranking(signal)
            may = (buy | (stay & score.index.isin(held))) & score.notna()
            asked.append((list(score[may].sort_values(ascending=False).index), list(held), keep))
            super().__init__(rule, signal=signal, held=held, **k)

    monkeypatch.setattr(bas, "Month", Asks)
    run(px, bench, after(px, since="2026-11"))
    assert len(asked) >= 5 and asked == seen[-len(asked):]


def test_a_share_that_is_not_traded_is_not_sold_and_one_gone_by_the_review_goes_at_its_last_price(px, bench, february):
    """A suspended share closes at no limit, and nobody can sell it. At the next review a sold share without a price is booked at its last one, as the record does."""
    s = february[0][0]
    hole = px.copy()
    hole.loc["2027-02-03":"2027-02-11", s] = np.nan
    r = run(hole, bench, after(px, [(s, "L", FEB, "2027-02-02")]))
    assert [(d["day"], d["sold"]) for d in r["waits"][0]["deals"]] == [(T("2027-02-12"), [s])]
    agrees(hole, r)
    gone = px.copy()
    gone.loc["2027-02-03":, s] = np.nan
    r = run(gone, bench, after(px, [(s, "L", FEB, "2027-02-02")]))
    assert r["waits"][0]["deals"] == [] and s in rows(r, MARCH, "SELL")
    sale = r["closed_trades"].query("Symbol == @s and Status == 'Closed'").iloc[-1]
    assert sale["Exit Price"] == px[s][T("2027-02-02")] and sale["Exit Date"] == "26 Feb 2027"


def test_on_a_demerger_day_the_exchanges_limit_decides_not_the_price_that_stands_still(px, bench, february):
    """The prices leave a demerger's fall out, so the share seems not to move on a day on which it closed at its lowest price allowed (S426)."""
    s = february[0][0]
    still = px.copy()
    still.loc["2027-02-04", s] = still.loc["2027-02-03", s]
    r = run(still, bench, after(px, [(s, "L", FEB, "2027-02-04")]))
    assert r["waits"][0]["deals"][0]["day"] == T("2027-02-05")


@pytest.mark.parametrize("seed", [3, 11, 29])
def test_never_more_shares_than_the_book_holds(bench, seed):
    frame = walk(len(DAYS), 40, seed, index=DAYS, drift=0.0006, vol=0.025, width=2)
    rng = np.random.default_rng(seed)
    given = after(frame)
    for d in given["closed"]:
        given["closed"][d] = {s: ("L" if rng.random() < .7 else "H") for s in frame.columns if rng.random() < .5}
    r = run(frame, bench, given)
    tb = r["tradebook"]
    held = tb[tb["Action"].str.contains("BUY|HOLD")].groupby("Period Start")
    assert held.size().max() <= N and held["Weight %"].sum().max() <= 100 + 1e-9 and tb["Weight %"].min() >= 0
    assert any(w["deals"] for w in r["waits"]) and len(r["live_book"]) <= N
    agrees(frame, r)


# ---- a day whose limits are not known, or worked out

def test_a_day_without_the_exchanges_list_finishes_nothing_and_no_month_is_frozen_on_it(px, bench, february):
    s = february[0][0]
    given = after(px, [(s, "L", FEB, "2027-02-08")])
    del given["closed"]["2027-02-09"]
    given["worked_out"] = ["2027-02-10"]
    r = run(px, bench, given)
    assert r["waits"][0]["deals"][0]["day"] == T("2027-02-10")
    assert bas.months_without_limits(r, ["2027-02"]) == {"2027-02": ["2027-02-09", "2027-02-10"]}
    assert bas.months_without_limits(r, ["2027-01", "2027-03"]) == {} == bas.months_without_limits({}, ["2027-02"])
    del given["closed"]["2027-01-29"]
    r = run(px, bench, given)
    assert r["waits"][0]["unknown"] == ["2027-01-29"] and not r["waits"][0]["locked"]


def test_the_last_session_is_worked_out_from_the_closes_until_its_list_is_here(monkeypatch):
    days = DAYS[(DAYS >= "2027-01-20") & (DAYS <= "2027-02-02")]
    frame = pd.DataFrame({"LOW": 100.0, "SPLIT": 10.0, "DEMERGED": 60.0, "FREE": 100.0, "NONE": 100.0}, index=days)
    frame.loc[days[-1]] = [95.0, 9.5, 60.0, 97.0, 80.0]
    printed = frame.assign(SPLIT=100.0, DEMERGED=80.0)
    printed.loc[days[-1], ["SPLIT", "DEMERGED"]] = [9.5, 64.0]       # 1 share into 10; 20% down from the close printed the day before

    class Lists:
        as_of, shares = days[-2], {"LOW": {"band": 5}, "SPLIT": {"band": 5}, "DEMERGED": {"band": 20}, "FREE": {"band": 5}, "NONE": {"band": None}}

        def sides(self, symbols, since):
            return {f"{d:%Y-%m-%d}": {} for d in days[:-1] if d >= since}

    from src.loaders import nse_prices
    monkeypatch.setattr(nse_prices, "load", lambda *a: {"closes": printed})
    got = bas.for_run(ON, frame, limits=Lists())
    assert got["worked_out"] == ["2027-02-02"] and list(got["closed"]) == ["2027-01-29", "2027-02-01", "2027-02-02"]
    assert got["closed"]["2027-02-02"] == {"LOW": "L", "SPLIT": "L", "DEMERGED": "L"}
    Lists.as_of = days[-3]                       # the evening's list of limits is not that of the day before: nothing is known of today
    assert "2027-02-02" not in bas.for_run(ON, frame, limits=Lists())["closed"]


def test_the_closes_at_a_limit_are_read_by_todays_codes(tmp_path):
    from src.loaders import price_limits as pl

    (tmp_path / "at.csv").write_text("date,symbol,series,side,all_day,by\n2027-01-28,OLD,EQ,L,0,x\n2027-01-29,OLD,EQ,L,1,x\n2027-02-01,NEW,EQ,H,0,x\n"
                                     "2027-02-01,ELSE,EQ,L,0,x\n")
    a = pl.AtLimit("2027-02-01", None, pd.DataFrame({"old": ["OLD"], "new": ["NEW"], "date": [T("2027-02-01")]}), recent=tmp_path / "at.csv",
                   history=tmp_path / "none.parquet", now=tmp_path / "none.json")
    assert a.sides(["NEW", "QUIET"], "2027-01-29") == {"2027-01-29": {"NEW": "L"}, "2027-02-01": {"NEW": "H"}}


# ---- the sector limit and two share lines of one company, on a rule of its own

def _month(sector, same=None, slots=2, cap=.5, plan=None):
    cols = pd.Index(list("ABCDEF"))
    flat = np.full((4, 6), 10.0)
    score = pd.Series([1.0, 2, 3, 6, 5, 4], index=cols)            # D first, then E, F, C, B, A
    yes = pd.Series(True, index=cols)
    rule = bas.Rule({"from": "2027-02", "closed": {"2027-01-29": {"A": "L"}, "2027-02-01": {}, "2027-02-02": {}}}, cols, DAYS[DAYS >= "2027-01-28"][:4], flat, flat,
                    lambda i: (score, yes & (cols != "D"), yes, 6, sector), slots, cap, COST, same or {})
    return rule, bas.Month(rule, signal=0, fill=1, plan=pd.Series(plan or {"B": .5, "D": .5}), standing=pd.Series({"A": .5, "B": .5}), held=["A", "B"], places=list("DEFCBA"))


def test_the_next_of_the_ranking_keeps_to_the_sector_limit_and_to_one_line_of_a_company():
    sectors = dict(zip("ABCDEF", ["x", "y", "z", "y", "y", "z"]))
    rule, m = _month(sectors, cap=.8)
    rule.given["closed"]["2027-02-01"] = {"D": "H"}                 # the planned share cannot be bought: E is next, and its sector has a place left ...
    got = m.deals(3)[0]
    assert [b["share"] for b in got.bought] == ["E"] and got.weights["E"] == pytest.approx(.3, abs=1e-3), "... and as much money as its limit leaves"
    rule, m = _month(sectors)
    rule.given["closed"]["2027-02-01"] = {"D": "H"}
    assert [b["share"] for b in m.deals(3)[0].bought] == ["F"], "none is left there"
    rule, m = _month(sectors, slots=1)
    rule.given["closed"]["2027-02-01"] = {"D": "H"}
    assert [b["share"] for b in m.deals(3)[0].bought] == ["F"]
    rule, m = _month({}, same={"B": "one", "E": "one"})
    rule.given["closed"]["2027-02-01"] = {"D": "H"}
    assert [b["share"] for b in m.deals(3)[0].bought] == ["F"]


def _quiet(plan, standing, closed, ranks="ABCDEF"):
    """A month in which no price moves: what is left is the rule's own arithmetic."""
    cols = pd.Index(list("ABCDEF"))
    flat = np.full((4, 6), 10.0)
    score = pd.Series({s: -n for n, s in enumerate(ranks)}, dtype=float).reindex(cols)
    yes = pd.Series(True, index=cols)
    rule = bas.Rule({"from": "2027-02", "closed": dict(zip(["2027-01-29", "2027-02-01", "2027-02-02"], closed))}, cols, DAYS[DAYS >= "2027-01-28"][:4], flat, flat,
                    lambda i: (score, yes, yes, 6, {}), 20, 1.0, 0.0)
    return bas.Month(rule, signal=0, fill=1, plan=pd.Series(plan), standing=pd.Series(standing), held=list(standing), places=list(ranks))


def test_money_that_is_short_is_shared_by_the_purchases_it_is_for():
    # B and C are locked with 10% each; D, E and F were to cost 30% each: D is bought out of what is there, E and F share what the two sales bring
    m = _quiet({"A": .1, "D": .3, "E": .3, "F": .3}, {"A": .1, "B": .1, "C": .1}, [{"B": "L", "C": "L"}, {}, {}], "ADEFBC")
    assert dict(m.weights) == {"A": .1, "D": .3, "B": .1, "C": .1}
    got, = m.deals(3)
    assert dict(got.weights.round(12)) == {"A": .1, "D": .3, "E": .3, "F": .3}, "the cash the book was not using is there too"
    # a full book: the locked money is not there to spend, and each purchase gives the same part of itself
    m = _quiet({"A": .4, "D": .3, "E": .2, "F": .1}, {"A": .4, "B": .4, "C": .2}, [{"B": "L"}, {}, {}], "ADEFBC")
    assert {s: round(x, 12) for s, x in m.weights.items()} == {"A": .4, "D": .12, "E": .08, "B": .4}
    m = _quiet({"A": .4, "D": .3, "E": .3}, {"A": .4, "B": .3, "C": .3}, [{"B": "L", "C": "L"}, {"C": "L"}, {}], "ADEBC")
    assert [dict(d.weights.round(12)) for d in m.deals(4)] == [{"A": .4, "C": .3, "D": .3}, {"A": .4, "D": .3, "E": .3}]
    m = _quiet({"A": .8, "D": .1, "E": .1}, {"A": .8, "B": .1, "C": .1}, [{"B": "L", "C": "L"}, {"D": "H", "E": "H"}, {"D": "H"}], "ADEBCF")
    assert [[(b["share"], b["planned"]) for b in d.bought] for d in m.deals(4)] == [[("F", "D")], [("E", "E")]], (
        "not a share the review has just sold, nor the one the other purchase is waiting for; that one's money waits for it")
    m = _quiet({"A": .8, "D": .1, "E": .1}, {"A": .8, "B": .1, "C": .1}, [{"B": "L", "C": "L"}, {"D": "H"}, {}], "ADEBCF")
    assert [[(b["share"], b["planned"]) for b in d.bought] for d in m.deals(4)] == [[("F", "D"), ("E", "E")]], "E is the other purchase's own, open or not"
    # A could not be cut back, so the two sales bring less than D and E were to cost: each gets half of it
    m = _quiet({"A": .4, "D": .3, "E": .3}, {"A": .8, "B": .1, "C": .1}, [{"A": "L", "B": "L", "C": "L"}, {}, {}], "ADEBCF")
    assert dict(m.weights) == {"A": .8, "B": .1, "C": .1} and [dict(d.weights.round(12)) for d in m.deals(4)] == [{"A": .8, "D": .1, "E": .1}]


def test_what_is_kept_is_not_cut_back_at_its_lowest_price_nor_added_to_at_its_highest():
    rule, m = _month({}, plan={"B": .3, "A": .6})
    assert dict(m.weights) == {"B": .3, "A": .5} or dict(m.weights) == {"B": .3, "A": .6}
    cols = pd.Index(list("AB"))
    flat = np.full((3, 2), 10.0)
    for side, plan, book in (("L", {"A": .2, "B": .5}, {"A": .5, "B": .5}), ("H", {"A": .6, "B": .4}, {"A": .5, "B": .4}), ("H", {"A": .2, "B": .5}, {"A": .2, "B": .5})):
        rule = bas.Rule({"from": "2027-02", "closed": {"2027-01-29": {"A": side}}}, cols, DAYS[DAYS >= "2027-01-28"][:3], flat, flat, None, 2, 1.0, COST)
        m = bas.Month(rule, signal=0, fill=1, plan=pd.Series(plan), standing=pd.Series({"A": .5, "B": .5}), held=["A", "B"], places=["A", "B"])
        assert dict(m.weights) == book and m.log["uncut"] == (["A"] if book["A"] == .5 else [])


# ---- the live month, and the month once it is frozen

@pytest.fixture(scope="module")
def waits_twice(px, february):
    """Limits under which February changes its book on two later evenings, the second in the month's second half, and April on one (its review puts every holding
    back to its size)."""
    sold, bought = february
    return after(px, [(sold[0], "L", FEB, "2027-02-16"), (sold[1], "L", FEB, "2027-02-02"), (bought[0], "H", FEB, "2027-02-01"), ("S03", "L", MARCH, "2027-03-02"),
                      *((s, "L", APRIL, "2027-04-05") for s in px.columns)])


@pytest.mark.parametrize("end", ["2027-02-01", "2027-02-03", "2027-02-12", "2027-02-17", "2027-02-25", "2027-02-26", "2027-03-01", "2027-04-06", "2027-04-30"])
def test_the_month_under_way_reads_what_it_will_be_frozen_as(px, bench, waits_twice, end):
    """Actions and Portfolio read the live run: its month so far, its trades and its book are those of the run that freezes the month."""
    live, later = run(px.loc[:end], bench, waits_twice), run(px, bench, waits_twice)
    meta, curve = live["live_meta"], later["equity_curve"]
    month = pd.Period(meta["mtd_period"], "M")
    start = curve.index[curve.index < month.start_time][-1]
    for k, name in (("strategy_mtd", "equity_curve"), ("strategy_mtd_gross", "equity_gross"), ("benchmark_mtd", "benchmark")):
        assert meta[k] == pytest.approx(later[name][T(end)] / later[name][start] - 1, abs=1e-12), k
    got, want = (mr.with_live_month(dict(r))["tradebook"] for r in (live, later))
    got, want = (x[pd.to_datetime(x["Period Start"]).between(FEB, T(end))].sort_values(["Period Start", "Action", "Symbol"]).reset_index(drop=True) for x in (got, want))
    for c in ("Period Start", "Action", "Symbol", "Review"):
        if c in got:
            assert got[c].fillna(T("1990-01-01")).tolist() == want[c].fillna(T("1990-01-01")).tolist(), c
    np.testing.assert_allclose(got["Weight %"], want["Weight %"], rtol=0, atol=1e-9)
    last = got[got["Period Start"] == got["Period Start"].max()]
    assert set(live["live_book"]["Symbol"]) == set(last.loc[~last["Action"].str.contains("SELL"), "Symbol"])
    assert meta["fill_date"] == last["Period Start"].iloc[0] and meta["review_fill"] == max(w["fill"] for w in later["waits"] if w["fill"] <= T(end))
    costs = {w["month"]: later["monthly"].set_index("Period Start")["Cost Drag %"].get(w["fill"], np.nan) / 100 for w in later["waits"]}
    deals = [d["day"] for w in later["waits"] for d in w["deals"] if d["day"] <= T(end) and w["month"] == str(month)]
    assert meta["mtd_cost"] == pytest.approx(sum(d["cost"] for w in later["waits"] for d in w["deals"] if d["day"] in deals)
                                             + costs[f"{month}"]
                                             - sum(d["cost"] for w in later["waits"] for d in w["deals"] if w["month"] == str(month)), abs=1e-12)


def test_the_months_table_counts_the_later_evenings_with_their_review(px, bench, waits_twice):
    r = run(px, bench, waits_twice)
    row = r["monthly"].set_index("Period Start").loc[FEB]
    tb = r["tradebook"]
    feb = tb[(tb["Period Start"] >= FEB) & (tb["Period Start"] < MARCH)]
    assert row["Buys"] == feb["Action"].str.contains("BUY").sum() and row["Sells"] == feb["Action"].str.contains("SELL").sum()
    assert row["Holdings"] == N and row["Turnover %"] * COST == pytest.approx(row["Cost Drag %"])
    assert row["Strategy Net"] == pytest.approx(r["equity_curve"][MARCH] / r["equity_curve"][FEB] - 1, abs=1e-12)
    starts = [p.split(" → ") for p in feb["Period"].unique()]
    assert [b for _, b in starts[:-1]] == [a for a, _ in starts[1:]] and starts[-1][1] == "26 Feb 2027", "each book is held to the next change"


def frozen(r, months=("2027-01", "2027-02")):
    """record_books.json's entries of some months, as the freeze writes and reads them."""
    return json.loads(json.dumps({m: {"book": fb.month_book(r["tradebook"], m)} for m in months}))


def test_a_frozen_month_is_held_as_it_was_stored_without_asking_the_limits_again(px, bench, waits_twice):
    r = run(px, bench, waits_twice)
    books = frozen(r)
    days = sorted({q["Period Start"] for q in books["2027-02"]["book"]})
    deals = [f"{d['day']:%Y-%m-%d}" for d in r["waits"][0]["deals"]]
    assert days == ["2027-01-29", *deals] and deals[-1] == "2027-02-17", "a later evening in the month's second half is February's, not March's"
    assert {q["Period Start"] for q in books["2027-01"]["book"]} == {"2026-12-31"}
    assert fb.later_evenings(books) == set(deals)
    pins = fb.pins(books)
    march = {d: v for d, v in waits_twice["closed"].items() if T(d) >= MARCH}
    again = run(px, bench, {**waits_twice, "closed": march}, pins=pins)
    st = again["stats"]
    assert st["pins_applied"] == sorted(pins) and not st["pins_unused"] and not st["pins_unmet"]
    np.testing.assert_allclose(again["equity_curve"], r["equity_curve"], rtol=1e-12)
    for m in ("2027-02", "2027-03"):
        a, b = (fb.month_book(x["tradebook"], m) for x in (r, again))
        assert fb.book_differences(a, b) == {} and [q["Action"] for q in a] == [q["Action"] for q in b]
    # with the rule off again, a stored later evening is a book the run cannot place: the freeze refuses (parity_audit.pins_refusal)
    assert run(px, bench, None, pins=pins)["stats"]["pins_unused"] == sorted(deals)


def test_the_months_evidence_holds_the_limits_it_read_and_replays_them(px, bench, waits_twice, monkeypatch):
    end = px.loc[:"2027-03-05"]
    monkeypatch.setattr(bt, "run_backtest", bt.run_backtest.__wrapped__)
    kw = {**tr.run_backtest_kwargs(tr.RECORD_CONFIG), "top_n": N, "buffer_n": 12, "exit_buffer_n": 14, "sector_cap": 1.0, "stateful_history": True,
          "history_start": T("2026-10-01")}

    def bundle(given):
        r = bt.run_backtest("x", end, **kw, sector_map={}, _benchmark_close=bench, backtest_months=6, _actions=[], _after_sale=given)
        m = tr.calendar_month_returns(r["equity_curve"])[pd.Period("2027-02", "M")]
        data = fb.build(system="750", month="2027-02", as_of=end.index[-1], frame=end, benchmark=bench, membership=None, screener_store=b"x", screener_source="t",
                        kwargs=kw, sector_map={}, actions=[], backtest_months=6, cfg=ON, fingerprint="f", results={"strategy": m},
                        book=fb.month_book(r["tradebook"], "2027-02"), code_sha="c", **({} if given is None else {"after_sale": given}))
        return r, m, fb.read(data)

    r, m, b = bundle(waits_twice)
    got = fb.replay(b)
    assert b["after_sale"] == waits_twice and b["meta"]["bundle_version"] == 5 and got["strategy"] == m and got["book"] == b["meta"]["book"]
    # the gate compares the books as their reviews struck them, whatever later evenings a run has reached
    assert got["books"]["2027-03"] == pytest.approx(r["waits"][1]["book"]) and got["books"]["2027-02"] == pytest.approx(r["waits"][0]["book"])
    _, plain_m, off = bundle(None)
    assert off["after_sale"] is None and off["meta"]["bundle_version"] == fb.BUNDLE_VERSION and "after_sale.json" not in off["meta"]["members"] and plain_m != m


def test_a_months_page_of_its_book_tells_the_sale_that_waited(px, bench, waits_twice, february):
    r = mr.with_live_month(run(px, bench, waits_twice))
    books = month_books(px, r["tradebook"])
    feb = books["2027-02"].set_index("Symbol")
    assert list(books)[-3:] == ["2027-03", "2027-04", "2027-05"] and len(feb) <= N
    # a page's run in the middle of a month names no book of a month that has none yet
    assert list(fb.held_books(mr.with_live_month(run(px.loc[:"2027-02-25"], bench, waits_twice))))[-2:] == ["2027-01", "2027-02"]
    for s in february[0][:2]:
        assert feb.loc[s, "Next rebalance"] == "Sold" and feb.loc[s, "Why"]


def test_the_tables_for_the_user_say_what_waited_for_whom_and_how_long(px, bench, waits_twice, february):
    from scripts.research.after_sale_tables import told

    sold, bought = february
    r = run(px, bench, waits_twice)
    assert told(r["waits"][0], px.index) == [f"{bought[0]} waited 2 sessions, at its upper limit", f"{bought[1]} waited 3 sessions, for {sold[1]}",
                                             f"{bought[2]} waited 13 sessions, for {sold[0]}"]
    still = run(px.loc[:"2027-02-01"], bench, waits_twice)["waits"][0]
    held = dict(r["waits"][0], deals=[dict(d, bought=[dict(b, planned=None, why="stored") for b in d["bought"]]) for d in r["waits"][0]["deals"]])
    assert told(held, px.index) == told(r["waits"][0], px.index), "a stored month keeps what was bought, not what was planned"
    assert told(still, px.index) == [*(f"{s} still waits" for s in bought), f"{sold[0]} still locked", f"{sold[1]} still locked"]
