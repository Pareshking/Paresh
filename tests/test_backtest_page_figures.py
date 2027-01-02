"""S388: the counts of the Backtest page, each against a small case counted by hand or by other means, and the figures of one run."""
from __future__ import annotations

import json
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from scripts.build_backtest_page_figures import dealt_in_besides, lead_since, waited_in_the_fall
from src.engine.owntest import account as ac
from src.engine.owntest import counts as ct
from src.engine.owntest import results as rs
from src.engine.owntest import settings as st
from tests.test_own_test_engine import FIRST, LAST, index, panel


def weeks(n: int, start: str = "2010-01-01") -> list[str]:
    return [str(d.date()) for d in pd.date_range(start, periods=n, freq="W-FRI")]


# ── the counts ────────────────────────────────────────────────────────────────

def test_a_fall_runs_from_its_high_to_the_week_it_is_back():
    line, w = [100, 120, 90, 60, 100, 119, 121, 130, 100], weeks(9)
    depth = [round(100 * (v / max(line[:i + 1]) - 1), 1) for i, v in enumerate(line)]
    assert ct.falls(depth, line, w, w[-1]) == [[w[1], w[3], w[6], -50.0, 0], [w[7], w[8], None, -23.1, 0]]
    days = [{"low": w[3], "peak": "2010-01-06", "back": "2010-02-10"}]
    assert ct.falls(depth, line, w, w[-1], days)[0] == ["2010-01-06", w[3], "2010-02-10", -50.0, 1]


def test_a_wait_counts_only_when_it_is_longer_than_a_year():
    n = 140
    lead = [1.0] * n
    lead[10] = 2.0
    lead[11:70] = [1.5] * 59            # 59 weeks and one until it is passed: over a year
    lead[70:] = [2.1 + i / 100 for i in range(n - 70)]
    w = weeks(n)
    assert ct.waits(lead, w) == [[w[10], w[70], 14, -25.0, w[11], 0]]
    lead[90:] = [2.0] * (n - 90)        # and one that is still open, too short to count
    assert len(ct.waits(lead, w)) == 1


def test_giving_up_pays_for_every_change_of_mind():
    r, x = np.array([-.05] * 12 + [.10] * 12), np.array([.01] * 24)
    # after a year behind he holds the index until the last twelve months are ahead of it again: with six months of 10% against six of -5%
    got, v, holds = ct.gave_up(r, x), [], True
    for j in range(12, 24):
        now = np.log1p(r[j - 12:j]).sum() >= np.log1p(x[j - 12:j]).sum()
        v.append((1 + (r[j] if now else x[j])) * (1 - .003 * (now != holds)))
        holds = now
    assert got["gave_up"] == ct.four((np.prod(v) - 1) * 100) and got["stayed"] == ct.four((1.1 ** 12 - 1) * 100)


def test_the_months_until_a_sum_is_whole_again():
    v = np.array([100, 90, 101, 99, 102, 110])
    assert [ct.months_until_above(v, i) for i in range(5)] == [3, 0, 1, 0, 0]


def test_the_facts_of_one_set_of_rules():
    rng = np.random.default_rng(4)
    names = [str(m) for m in pd.period_range("1999-07", "2026-11", freq="M")]
    x = rng.normal(1, 6, len(names))
    r = 1.1 * x + rng.normal(.4, 3, len(names))
    w = weeks(1430, "1999-07-02")
    line, ix = (list(100 * np.exp(np.cumsum(rng.normal(.002, .02, 1430)))) for _ in range(2))
    depth = lambda s: [round(float(v), 1) for v in rs.below(pd.Series(s))]
    g = ct.facts(names, r, x, w, line, line, depth(line), ix, depth(ix), ct.index_record(x / 100)[1], [], w[-1])
    m = pd.DataFrame({"r": r / 100, "x": x / 100}, index=pd.PeriodIndex(names, freq="M"))
    year = lambda a, b=None: [ct.four(100 * ((1 + m.loc[a:b, k]).prod() ** (12 / len(m.loc[a:b])) - 1)) for k in ("r", "x")]
    assert g["pairs"] == [year("1999-07"), year("2000-01"), year("2023-12")] and g["b10"] == year("2000-01", "2009-12")
    assert g["ahead"] == [int((m.r > m.x).sum()), 329, int((m.r > m.x)[-36:].sum())]
    assert sum(c[1] for c in g["cal"]) == 329 and sum(c[2] for c in g["mk"]) == 329
    assert g["cal"][2][2] == ct.four(100 * m.r[m.index.month == 3].mean())
    assert g["loss"][0] == [int((m[k].add(1).rolling(12).apply(np.prod) < 1).sum()) for k in ("r", "x")] + [318]
    assert g["wait"][0] == ct.months_until_above(np.r_[1, np.cumprod(1 + r / 100)], 0) and g["st"]["known"] == "2023-11"
    assert g["near"][2] + g["near"][3] == 329
    json.dumps(g)


def test_a_change_is_judged_by_more_than_luck():
    months = [str(m) for m in pd.period_range("1999-07", "2026-11", freq="M")]
    rng = np.random.default_rng(0)
    live = {(d, t): dict(zip(months, rng.normal(.01, .05, len(months)))) for d in (0, 3, 6, 9, 12) for t in (1.0, 2.0)}
    judge = ct.Verdicts(live, (0, 3, 6, 9, 12), many=400)
    noise = {k: rng.normal(0, .02, len(months)) for k in live}
    shift = lambda by, only=None: {k: {m: v + noise[k][i] + (by if only is None or m >= only else 0) for i, (m, v) in enumerate(x.items())} for k, x in live.items()}
    assert judge.judge(shift(.01))["verdict"] == "passes" and judge.judge(shift(-.01))["verdict"] == "worse"
    late = judge.judge(shift(.02, "2010-01"))
    assert late["verdict"] == "cannot tell" and late["ahead_since"] == 100
    assert late["lead_since"] == pytest.approx(1200 * (.02 + np.mean([noise[d, 1.0][126:].mean() for d in (0, 3, 6, 9, 12)])), abs=.06)
    dear = shift(.01) | {(d, 2.0): {m: v - .001 for m, v in live[d, 2.0].items()} for d in (0, 3, 6, 9, 12)}
    assert judge.judge(dear)["verdict"] == "cannot tell"            # gone at twice the cost


def test_the_best_of_a_group_does_not_make_its_average():
    rows = [{"result": float(v), "points": .5, "k": "a"} for v in (*range(-15, 16), 900)] + [{"result": 1.0, "points": 0, "k": "b"}] * 29
    assert ct.group(rows, lambda x: x["k"]) == [["a", 32, 50, ct.four(.5), 0.0, 16.0]]


def test_the_error_after_a_sale_counts_months():
    rows = [("2010-01", 1.0, 3.0, 0.0)] * 10 + [("2010-02", 1.0, -1.0, 0.0)] * 10
    sold, instead, ix, gap, error = ct.gap_by_month(rows)
    assert (sold, instead, ix, gap) == (1.0, 1.0, 0.0, 0.0)
    assert error == ct.four(1.96 * np.sqrt(2 * 20 ** 2 * 2) / 20)        # two months, not twenty sales


def test_the_worst_row_of_sales_is_found_in_whole_months():
    sales = [(f"20{y:02d}-06-30", y == 13) for y in range(10, 20) for _ in range(10)]
    bad, many, first, last, usual = ct.worst_row_of_sales(sales, many=10, tries=50)
    assert (bad, many, last) == (10, 10, "2013-06") and usual < 10


def test_random_runs_are_counted_by_half_percents():
    x = ct.random_runs([4.2, 4.6, 10.0, 28.0], 27.1)
    assert (x["tries"], x["worst"], x["best"], x["middle"], x["ahead_of_the_rules"], sum(x["counts"]), x["counts"][:2]) == (4, 4.2, 28.0, 7.3, 1, 4, [1, 1])


def test_a_figure_is_rounded_once():
    """Rounded to two decimals on its way and to one on the page, one figure in twenty reads 0.1 wrong: -32.1465 as -32.2."""
    shown, two = ct.r1, lambda v: round(v, 2)
    assert shown(ct.four(-32.1465)) == -32.1 != shown(two(-32.1465)) == -32.2
    v = np.random.default_rng(4).uniform(-90, 90, 4000)
    assert sum(shown(two(x)) != shown(x) for x in v) > 150 and sum(shown(ct.four(x)) != shown(x) for x in v) <= 4
    assert [ct.four(x) for x in (11.65003, 11.64997, -32.15001, 12.3455, 7)] == [11.650001, 11.649999, -32.150001, 12.3455, 7]        # one on the border is sent to its own side
    a, got = ac.run(panel(), st.make({"from": str(FIRST), "to": str(LAST + 1)}).rules), run()
    told = [r[3] for r in got["trades"]]
    assert sorted(map(shown, told)) == sorted(shown(100 * t.result) for t in a.trades)
    sent = [*told, *(r[-1] for r in got["trades"]), *(y[2] for y in got["years"]), got["a_year"], got["after_tax"], got["index_a_year"], got["fall"]["pct"], got["cash"]]
    assert np.mean([abs(100 * x - round(100 * x)) > 1e-6 for x in sent if x is not None]) > .8


# ── one run ───────────────────────────────────────────────────────────────────

def run(**changes) -> dict:
    return rs.own_run(panel(), st.make({"from": str(FIRST), "to": str(LAST + 1), **changes}), index())


def test_a_run_tells_what_its_line_says():
    p, t = panel(), st.make({"from": str(FIRST), "to": str(LAST + 1)})
    a, got = ac.run(p, t.rules), run()
    years = (a.line.index[-1] - a.line.index[0]).days / 365.25
    assert got["a_year"] == round(100 * ((a.line.iloc[-1] / a.line.iloc[0]) ** (1 / years) - 1), 4)
    assert got["after_tax"] < got["a_year"] and got["lakh"] == pytest.approx(float(a.line.iloc[-1]), abs=1e-4)
    low = min(float(v) / max(a.line.iloc[:i + 1]) - 1 for i, v in enumerate(a.line))
    assert got["fall"]["pct"] == round(100 * low, 4)
    assert got["month_ends"][-1] == pytest.approx(float(a.line.iloc[-1]), abs=1e-3) and len(got["month_ends"]) == got["months"] + 1 == len(got["index_month_ends"])
    assert sum(y[1] for y in got["years"]) == got["months"] and got["years_ahead"][1] == sum(y[1] == 12 for y in got["years"])
    assert sum(got["why"].values()) == got["sold"] == sum(r[2] is not None for r in got["trades"]) and got["bought"] == len(got["trades"])
    assert got["waits"]["known"] and got["waits"]["sales"] > 0 and run(locked="any")["waits"]["sales"] == 0
    json.dumps(got, allow_nan=False)


def test_what_came_after_a_sale_is_read_from_the_prices():
    p, t = panel(), st.make({"from": str(FIRST), "to": str(LAST + 1)})
    a = ac.run(p, t.rules)
    after = {(x["share"], x["sold"]): x for x in rs.after_sales(p, a, index())}
    sold = [x for x in a.trades if x.sold is not None]
    assert len(after) == len(sold)
    x = next(x for x in sold if x.instead and x.sold + 63 < len(p.dates))
    got, close = after[p.cols[x.share], rs.day(p.dates[x.sold])], p.frame.ffill()
    move = lambda c, h: 100 * (close[c].iloc[x.sold + h] / close[c].iloc[x.sold] - 1)
    assert got["after"] == [round(move(p.cols[x.share], h), 4) for h in (21, 42, 63)]
    assert got["instead"][2] == round(float(np.mean([move(p.cols[j], 63) for j in x.instead])), 4)
    assert got["index"][0] == round(100 * float(index().iloc[x.sold + 21] / index().iloc[x.sold] - 1), 4)
    assert all(v["after"][2] is None for v in after.values() if p.dates.get_loc(pd.Timestamp(v["sold"])) + 63 > p.dates.searchsorted(a.line.index[-1]))
    table = rs.by_rule(list(after.values()))
    assert table[0][0] == "all" and sum(r[1] for r in table[1:]) == len(sold)


def test_an_amount_is_counted_in_whole_shares_and_its_tax_leaves_less_to_buy_with():
    got = run(amount="50000")
    assert got["amount"]["start"] == 50000 and got["amount"]["end"] == round(50000 * got["lakh"], 0) or abs(got["amount"]["end"] - 50000 * got["lakh"]) < 6
    assert got["amount"]["end_after_tax"] < got["amount"]["end"] and got["amount"]["too_dear"] >= 0
    assert "amount" not in run()


def test_a_run_can_be_stopped():
    class Stop(Exception):
        pass

    def beat(part):
        assert 0 <= part <= 1
        if part > .4:
            raise Stop

    with pytest.raises(Stop):
        rs.own_run(panel(), st.make({"from": str(FIRST), "to": str(LAST + 1)}), index(), beat=beat)


def test_a_run_can_be_stopped_while_it_scores():
    """A review every trading day scores 6,900 reviews first: for 97 seconds "Stop" was not heard, and the next reader waited."""
    class Stop(Exception):
        pass
    calls = []

    def beat(part):
        calls.append(part)
        if len(calls) > 2:
            raise Stop
    p = panel()
    kept = dict(p._kept)
    p._kept.clear()
    try:
        with pytest.raises(Stop):
            rs.own_run(p, st.make({"from": str(FIRST), "to": str(LAST + 1)}), index(), beat=beat)
        assert calls == [0.0, 0.0, 0.0] and p.beat is None and not any(k[0] == "z" for k in p._kept)
    finally:
        p._kept.clear()
        p._kept.update(kept)


def test_the_sales_that_waited_in_the_deepest_fall_are_told():
    """The review inside the fall whose waiting sales cost most, not the one with most sales; a wait outside the fall is none of its reasons."""
    days = pd.bdate_range("2000-03-01", periods=12)
    p = SimpleNamespace(dates=days, lag=lambda r: 1)
    line = pd.Series([1, 1.2, 1.1, 1.0, .9, .8, .7, .6, .7, .9, 1.1, 1.3], index=days)
    wait = lambda asked, t, move, part, kind="sale": (kind, 0, asked, t, move, part)
    a = SimpleNamespace(line=line, waits=[wait(0, 1, -.5, .5), wait(2, 4, -.02, .05), wait(2, 4, -.03, .05), wait(2, 4, .01, .05), wait(4, 6, -.08, .04), wait(4, 8, -.28, .05),
                                          wait(5, 6, -.9, .5, "purchase"), wait(9, 11, -.9, .5)])
    assert waited_in_the_fall(p, None, a) == {"due": str(days[5].date()), "last": str(days[8].date()), "n": 2, "less": [8.0, 28.0]}
    a.waits = a.waits[:1]
    assert waited_in_the_fall(p, None, a) is None


def test_the_first_day_of_a_wait_tells_whether_the_share_was_dealt_in_besides():
    """Closed at its limit (1) or stood there all day (2); only orders that were made count."""
    lock = np.zeros((9, 2), np.int8)
    lock[1, 0], lock[3, 1], lock[5, 0] = -1, 2, 1
    a = SimpleNamespace(waits=[("sale", 0, 0, 2, 0, 0), ("purchase", 1, 2, 4, 0, 0), ("purchase", 0, 4, 6, 0, 0), ("money", 0, 4, 6, 0, 0), ("sale not made", 0, 0, 8, 0, 0)])
    assert dealt_in_besides(SimpleNamespace(lock=lock, lag=lambda r: 1), None, a) == [2, 3]


def test_the_lead_since_two_days_is_a_difference_of_yearly_returns():
    days = pd.bdate_range("2021-12-31", "2026-12-31")
    t = np.asarray((days - days[0]).days / 365.25)
    got = lead_since(pd.Series(1.2 ** t, index=days), pd.Series(50 * 1.1 ** t, index=days))
    assert got["2022"] == pytest.approx(10, abs=.05) and got["2024-07"] == pytest.approx(10, abs=.05)
