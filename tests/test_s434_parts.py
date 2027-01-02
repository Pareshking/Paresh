"""S434, items 5 to 9: what is counted of a run only when a reader opens its fold: by the engine's made-up prices, by planted figures, and on the bench."""
from __future__ import annotations

import json
import time

import numpy as np
import pandas as pd
import pytest

from src.engine.owntest import account as ac
from src.engine.owntest import parts, results
from src.engine.owntest import settings as st
from src.newlook import own_test
from tests.test_own_test_engine import FIRST, LAST, index, panel
from tests.test_s434_backtest_finds import page
from tests.test_s434_measures import BETTER, LIVE
from tests.test_s434_page import answer, heads


def made(**changes) -> st.Test:
    return st.make({"from": str(FIRST), "to": str(LAST + 1), "place": "30", **changes})


def words(want: str, got: dict, d: str = "{set:null,ch:{ever:'20'}}", run: dict | None = None) -> tuple[str, str]:
    """(the answer beside the question, the fold's text) of a part that came back."""
    whole = {**(run or answer(BETTER)), "text": "1~x", "more": {k: 2 for k in own_test.PARTS}}
    a, b = page("lateSay(K,solve(D1,G1))", f"const K={json.dumps(want)},D1={d},G1={json.dumps(whole)};LATE.set('1~x|'+K,{{got:{json.dumps(got)}}});")
    assert not any(w in a + b for w in ("NaN", "undefined", "null", "[object")), a + b
    return a, b


# ── what each trade costs ─────────────────────────────────────────────────────

def test_the_costs_are_real_runs_and_the_turnover_is_what_they_took():
    t, p = made(early="off"), panel()
    got = parts.costs(p, t, index())
    assert got["since"] is None and got["y"][0] > got["y"][1] > got["y"][2]
    a = ac.run(p, t.rules)
    years = (a.line.index[-1] - a.line.index[0]).days / 365.25
    assert got["y"][0] == pytest.approx(100 * (a.line.iloc[-1] ** (1 / years) - 1), abs=1e-3)
    # once more from the one run: its line freed of each deal's cost, then charged anew
    at = lambda c: 100 * ((a.line.iloc[-1] * np.prod([(1 - q["turnover"] * c) / (1 - q["cost"]) for q in a.reviews])) ** (1 / years) - 1)
    assert got["y"][1] == pytest.approx(at(.006), abs=.1) and got["y"][2] == pytest.approx(at(.010), abs=.2)
    assert got["moved"] == pytest.approx(sum(q["turnover"] for q in a.reviews) / years, rel=.06)


def test_what_the_reader_set_for_costs_is_put_aside():
    plain = parts.costs(panel(), made(early="off"), index())
    assert parts.costs(panel(), made(early="off", charges="f20"), index()) == plain == parts.costs(panel(), made(early="off", cost="1.0"), index())


@pytest.mark.parametrize(("gap", "said"), [((.02, .011, -.001), "ends"), ((-.004, -.001, .003), "starts"), ((.02, .019, .018), "ahead"), ((-.02, -.03, -.05), "behind"), ((0, 0, 0), "level")])
def test_the_cost_at_which_a_lead_changes_hands(gap, said):
    got = parts.ends([.2 + x for x in gap], [.2] * 3)
    assert got[0] == said and len(got) == (2 if said in ("ends", "starts") else 1)
    if said == "ends":
        assert .9 < got[1] < 1.0


def test_at_the_cost_named_a_real_run_makes_the_same():
    """The line through two runs, asked far outside of them."""
    from dataclasses import replace

    p, dear, calm = panel(), made(early="off", place="20"), made(early="off", place="40", keepavg="off", keephigh="off")
    g = [parts.costs(p, t, index())["g"][:-1] for t in (dear, calm)]
    gap = np.subtract(*g)
    assert gap[2] < gap[0] - 2e-4                                   # it trades more, so each per cent takes more of it
    lift = -gap[0] + (gap[0] - gap[2]) / .007 * .027                # the dearer one is given the lead that is gone at 3%
    c = parts.ends([x + lift for x in g[0]], g[1])
    grown = lambda t: 12 * float(parts.monthly(ac.run(p, replace(t.rules, cost=c[1] / 100)).line).mean())
    assert c == ["ends", pytest.approx(3, abs=.01)] and grown(dear) + lift == pytest.approx(grown(calm), abs=2e-3)


COST = {"part": "costs", "yours": {"since": "2010-01", "ix": 10.5, "sales": 60.8, "y": [24.0, 22.0, 19.0], "moved": 3.1}, "live": {"since": "2010-01", "ix": 10.5, "sales": 48.5, "y": [23.2, 22.4, 21.3], "moved": 2.3},
        "end": {"live": ["ends", 0.52], "ix": ["ends", 3.9]}}


def test_the_words_of_the_costs():
    a, b = words("costs", COST)
    assert a == "At 1.0% together 19.0% a year; today’s rule 21.3%, the Nifty 500 10.5%"
    assert "<b>Its lead on today’s rule is gone when a sale and its purchase cost 0.5% together.</b>" in b and "the Nifty 500 is gone when a sale and its purchase cost 3.9% together" in b
    assert "since January 2010" in b and "310%" in b and "put aside" not in b
    _, b = words("costs", {**COST, "end": {"live": ["ahead"], "ix": ["ahead"]}}, "{set:null,ch:{ever:'20',cost:'1.0'}}")
    assert "No cost up to 5% ends its lead on today’s rule." in b and "put aside" in b
    a, b = words("costs", {"part": "costs", "live": COST["live"], "end": {"live": None, "ix": ["ahead"]}}, "{set:null,ch:{}}", answer(LIVE))
    assert a == "At 1.0% together 21.3% a year; the Nifty 500 10.5%" and "No cost up to 5% ends the lead on the Nifty 500." in b and "Yours" not in b
    a, b = words("costs", {"part": "costs", "yours": {"none": True}, "live": {"none": True}})
    assert a == "What you set for costs acts only from January 2010" and "too few" in b


# ── other buying days ─────────────────────────────────────────────────────────

def test_the_five_buying_days_are_five_real_runs():
    t, p = made(early="off"), panel()
    got = parts.days(p, t, index())
    assert list(parts.DAYS) == [0, 3, 6, 9, 12] and len(got["y"]) == len(got["fall"]) == 5 and len(set(got["y"])) > 3
    for k, back in ((0, 0), (3, 9)):
        line = ac.run(p, made(early="off", day=str(back)).rules).line
        years = (line.index[-1] - line.index[0]).days / 365.25
        top = np.maximum.accumulate(line.to_numpy())
        assert got["y"][k] == pytest.approx(100 * (line.iloc[-1] ** (1 / years) - 1), abs=1e-3) and got["fall"][k] == pytest.approx(100 * (line.to_numpy() / top - 1).min(), abs=1e-3)
    # the day a reader set is put aside, one before the month's end and one of the calendar; rules without a day of the month have none to move
    assert parts.days(p, made(early="off", day="6"), index()) == got == parts.days(p, made(early="off", day="c10"), index())
    assert parts.days(p, made(early="off", review="d5"), index()) == {"none": "day"}


FIVE = {"part": "days", "yours": {"y": [24.0, 23.0, 25.0, 24.0, 26.0], "fall": [-60.9, -58.2, -64.1, -65.7, -68.7], "ix": 13.1},
        "live": {"y": [27.0, 26.0, 26.0, 25.0, 28.0], "fall": [-66.0, -62.4, -64.7, -67.4, -70.3], "ix": 13.1}}


def test_the_words_of_the_buying_days():
    a, b = words("days", FIVE)
    assert a == "The day alone moves it by 3.0 points a year" and "<b>From 23.0% to 26.0% a year, with nothing changed but the day.</b>" in b
    assert "ahead of today’s rule not once in five; on average it was 2.0 points a year behind. That is less than the day alone moves it, so it may be luck." in b and "better" not in a + b
    assert "58% to 69%" in b and "24.4%" in b and "one past, not five" in b and "put aside" not in b
    far = {**FIVE, "yours": {**FIVE["yours"], "y": [31.0, 30.0, 31.0, 30.0, 32.0]}}
    a, b = words("days", far, "{set:null,ch:{ever:'20',day:'6'}}")
    assert "ahead of today’s rule all five times; on average it was 4.4 points a year ahead. That is more than the day alone moves it." in b and "better" not in a + b and "put aside" in b
    _, b = words("days", {**FIVE, "yours": FIVE["live"]})
    assert "On each day it is the same as today’s rule." in b
    a, b = words("days", {"part": "days", "live": FIVE["live"]}, "{set:null,ch:{}}", answer(LIVE))
    assert a == "The day alone moves it by 3.0 points a year" and "nobody knew the best of them before" in b and "Yours" not in b
    assert words("days", {"part": "days", "yours": {"none": "day"}, "live": FIVE["live"]})[0] == "These rules have no day of the month"
    assert words("days", {"part": "days", "live": {"none": "short"}})[0] == "Too short to say"


# ── every trade ───────────────────────────────────────────────────────────────

def test_the_list_of_trades_gives_what_the_single_sales_gave():
    """The list and the part "What did single sales make?" are two ways through the same run: their sums are one."""
    p, t = panel(), made(early="off")
    got, own = parts.trades(p, t), results.own_run(p, t, index())
    one, sold, held = own["single"], [r for r in got["rows"] if r[2]], [r for r in got["rows"] if not r[2]]
    up, down = [r for r in sold if r[3] > 0], [r for r in sold if r[3] < 0]
    assert (len(sold), len(held)) == (own["sold"], own["bought"] - own["sold"]) and len(held) > 5 and len(sold) > 50
    assert np.mean([r[3] for r in up]) == pytest.approx(one["up"], abs=.01) and np.mean([r[3] for r in down]) == pytest.approx(one["down"], abs=.01)
    assert sum(r[3] * r[7] for r in up) / -sum(r[3] * r[7] for r in down) == pytest.approx(one["per_lost"], abs=.01)
    assert {got["why"][k]: sum(r[5] == k for r in sold) for k in {r[5] for r in sold}} == own["why"]
    assert [r[1] for r in got["rows"]] == sorted((r[1] for r in got["rows"]), reverse=True)


def test_each_row_by_the_prices_themselves():
    p, t = panel(), made(early="off")
    got, prices = parts.trades(p, t), p.frame
    rows = {(r[0], r[1], r[2]): r for r in results.trade_rows(p, ac.run(p, t.rules), p.lag(t.rules))}
    day = lambda n: str((parts.DAY_0 + pd.Timedelta(days=n)).date()) if n else None
    for r in got["rows"]:
        code, was = got["codes"][r[0]], rows[got["codes"][r[0]], day(r[1]), day(r[2])]
        assert r[8] == pytest.approx(prices.at[day(r[1]), code], rel=1e-5) and (r[4], r[6] or None, r[10], r[11]) == (was[4], was[7], was[8], was[9])
        if r[2]:
            assert r[9] == pytest.approx(prices.at[day(r[2]), code], rel=1e-5) and r[3] == pytest.approx(100 * (r[9] / r[8] - 1), abs=.01) and got["why"][r[5]] == was[6]


def test_the_trades_of_the_last_test_are_at_hand_and_others_are_run(monkeypatch):
    ran, held = [], {"list": "nifty_500", "panel": panel(), "at_hand": ("1~shares_30", "2023-08-31", {"trades": {"codes": ["A"], "rows": []}})}
    monkeypatch.setattr(parts, "trades", lambda p, t, *a: ran.append(t.text) or {"codes": ["B"], "rows": []})
    monkeypatch.setattr("src.engine.owntest.files.level", lambda *_: index())
    monkeypatch.setattr(own_test, "called", lambda codes: [c + "!" for c in codes])
    ask = lambda text, last="2023-08-31": own_test.part_of("trades", text, last, lambda *_: None, held)
    assert ask("1~shares_30") == {"part": "trades", "codes": ["A"], "rows": [], "names": ["A!"]} and ran == []
    assert ask("1~shares_25")["names"] == ["B!"] and ask("1~shares_30", "2023-09-29")["names"] == ["B!"] and ran == ["1~shares_25", "1~shares_30"]
    assert own_test.later(st.read("1~review_d1").rules) == {"costs": None, "trades": 1, "sectors": 1, "days": None}


def test_a_test_leaves_its_trades_with_the_prices(monkeypatch):
    monkeypatch.setattr("src.engine.owntest.files.level", lambda *_: index())
    held, text = {"list": "nifty_500", "panel": panel()}, st.make({"from": str(FIRST), "to": str(LAST + 1), "place": "30"}).text
    got = own_test.run_one(text, "2023-08-31", lambda *_: None, held)
    assert held["at_hand"][:2] == (text, "2023-08-31") and len([r for r in held["at_hand"][2]["trades"]["rows"] if r[2]]) == got["yours"]["one"]["n"]
    assert got["more"]["trades"] == 1 and "rows" not in json.dumps(got)
    monkeypatch.setattr(parts, "sectors", lambda *_: pytest.fail("the two runs were at hand"))
    told = own_test.part_of("sectors", text, "2023-08-31", lambda *_: None, held)
    assert told["yours"]["cash"][0] == pytest.approx(got["yours"]["cash"], abs=.06) and told["live"]["cash"][0] == pytest.approx(got["live"]["cash"], abs=.06)
    assert set(told["live"]) == {"cash", "all", "years"} and len(told["live"]["cash"]) == 3


TRADES = {"part": "trades", "codes": ["AAA", "BBB"], "names": ["Alpha, \"A\"", "Beta <b>"], "why": ["both", "place"], "rule": {"place": 90, "far": 20.0, "average": 200},
          "rows": [[1, 13150, 0, 4.0, 3, 0, 0, 5.0, 100.0, None, 0, 0], *[[0, 12000 - 30 * i, 12100 - 30 * i, 50.0 if i % 2 else -10.0, 7, i % 2, 120, 5.0, 10.0, 15.0, 0, 2] for i in range(60)]]}


def test_the_words_of_the_trades():
    a, b = words("trades", TRADES)
    assert a == "60 sales and one still held, with a name to look for and a file".replace("one", "1")
    assert "All 61 as a file" in b and "All sales together: 50 of 100 with a gain, +50.0% on average; −10.0% for those with a loss." in b and "before costs and tax" in b


def test_the_list_is_short_grows_and_finds_a_name():
    shown, more, label, grown, found, none, file = page(
        "[A1,M1,M2,A2,A3,A4,tradeFile(O,'T')]", f"""const O={json.dumps(TRADES)},H1={{}},f=$('#o-tf'),m=$('#o-tmore'),rows=()=>H1.innerHTML.split('<tr>').length-2;f.value='';
        LATER.trades.p({{}},O)(H1);const A1=H1.innerHTML,M1=m.hidden,M2=m.textContent;m.onclick();const A2=rows();f.value='BET';f.oninput();const A3=H1.innerHTML;f.value='zz';f.oninput();const A4=H1.innerHTML;""")
    assert shown.count("<tr>") == 11 and shown.index("Beta &lt;b&gt;") < shown.index("Alpha") and "<td>held</td>" in shown and "Still held" not in shown and "20% below its high and below its 200-day average" in shown and "Past place 90" in shown
    assert more is False and label == "Show 40 more of 51" and grown == 50
    assert found.count("<tr>") == 2 and "1 found" in found and "No share of this test by that name." in none
    assert file[0] == ["T"] and len(file) == 63 and len(file[1]) == len(file[2]) == 13 and file[2][6] == "held" and file[2][9] == ""
    assert file[3][:3] == ['Alpha, "A"', "AAA", "2022-11-09"] and file[3][6:8] == ["2023-02-17", "20% below its high and below its 200-day average"]


# ── where the money was ───────────────────────────────────────────────────────

@pytest.mark.parametrize("changes", [{}, {"stop": "15"}, {"place": "20", "filter": "all"}, {"sector": "s2", "shares": "10"}])
def test_every_day_s_money_is_in_cash_or_in_a_sector(changes):
    """Once more by the trades alone: what a share is worth of the account is its part when the book was made, moved by its own price over the move of the whole."""
    p, t = panel(), made(early="off", **changes)
    a = ac.run(p, t.rules, books=True)
    got, day, px = parts.lay(p, a), {}, p.frame.ffill()
    for k, (r, units, cash, *_) in enumerate(a.books):
        for d in px.index[r:a.books[k + 1][0] if k + 1 < len(a.books) else p.dates.searchsorted(a.line.index[-1]) + 1]:
            worth = {j: u * px.iat[px.index.get_loc(d), j] for j, u in units.items()}
            whole, by = cash + sum(worth.values()), {"": cash}
            for j, w in worth.items():
                s = p.sector_map(p.dates[r])[str(p.cols[j])]
                by[s] = by.get(s, 0) + w
            day[d] = {s: 100 * w / whole for s, w in by.items()}
    all_ = pd.DataFrame(day).T.fillna(0)
    assert list(all_.index) == list(a.line.index) and np.allclose(all_[""], 100 * a.cash, atol=1e-6)
    month = all_[all_.index.strftime("%Y-%m") >= got["first"]]
    month = month.groupby(month.index.strftime("%Y-%m")).mean()
    assert got["cash"][0] == pytest.approx(all_[""].mean(), abs=.06) and np.allclose(got["cash"][3], month[""], atol=.51)
    for s, avg, most, when, *months in (*got["rows"], *got["more"]):
        assert avg == pytest.approx(all_[s].mean(), abs=.06) and most == pytest.approx(month[s].max(), abs=.51) and month[s][when] == pytest.approx(month[s].max())
        assert not months or np.allclose(months[0], month[s], atol=.51)
    assert len(got["cash"][3]) == len(results.monthly(a.line)) == len(got["rest"]) and got["cash"][0] + sum(r[1] for r in (*got["rows"], *got["more"])) == pytest.approx(100, abs=1)
    assert [y[0] for y in got["years"]] == sorted({int(m[:4]) for m in month.index}) and all(y[3] >= 0 for y in got["years"])


def test_the_cash_is_that_of_an_average_day_not_of_the_reviews():
    """A stop sells between two reviews: no review sees what then lies in cash, and the page would pass it off as the rules' own work."""
    p, t = panel(), made(early="off", stop="8")
    a = ac.run(p, t.rules)
    own, seen = results.own_run(p, t, index()), 100 * np.mean([q["cash"] for q in a.reviews])
    assert own["cash"] == pytest.approx(100 * a.cash.mean(), abs=1e-3) and own["cash"] > seen + .5 and own["fewest_held"] == a.many.min() < 20
    assert ((a.cash >= 0) & (a.cash <= 1)).all() and len(a.cash) == len(a.line) == len(a.many)


def test_shares_without_a_sector_stand_together():
    p = panel()
    p.sectors, p._before = {c: f"Unlabelled · {c}" for c in p.cols}, []
    got = parts.sectors(p, made(early="off"))
    assert [r[0] for r in got["rows"]] == ["Unlabelled"] and got["more"] == [] and set(got["rest"]) == {0}


M12, FIN, CAP_ = [0] * 11 + [60], "Financial Services", "Capital Goods"
LAY = {"first": "2009-01", "cash": [15.2, 60.0, "2009-12", M12], "rows": [[FIN, 30.0, 41.0, "2009-03", [40] * 12], [CAP_, 24.0, 35.0, "2009-02", [30] * 12]], "more": [["Unlabelled", 1.0, 4.0, "2009-05"], ["Power", 29.8, 30.0, "2009-06"]],
       "rest": [30] * 12, "years": [[2009, 15.2, FIN, 30.0]]}
LAY_LIVE = {"cash": [1.8, 89.0, "2008-11"], "all": {FIN: 20.0, CAP_: 29.0, "Power": 45.0, "Realty": 4.2}, "years": [[2009, 1.4]]}


def test_the_words_of_the_sectors():
    run = answer(BETTER, cash=15.0)
    a, b = words("sectors", {"part": "sectors", "yours": LAY, "live": LAY_LIVE}, run=run)
    assert a == "Most in Finance and Capital goods; 15% in cash on an average day"
    assert "<b>On an average day 15% of yours lay in cash, of today’s rule 2%.</b>" in b and "60% in December\u00a02009." in b
    cash = run["beside"]["cash"]
    assert f"Today’s rule with as much in cash all the time made {cash['y']:.1f}% a year" in b and "better" not in b
    assert "more in Finance (30%, not 20%) and less in Power (30%, not 45%)" in b and "Smaller ones together" in b and "<th scope=\"row\">2009</th><td>15%</td><td>1%</td><td>Finance 30%</td>" in b
    # the sectors only today's rule had stand with the small ones
    assert "<td>1%</td><td>4%</td><td>–</td>" in b.split("Smaller ones together")[1]


def test_the_sectors_of_today_s_rule_alone_and_of_nothing_but_cash():
    a, b = words("sectors", {"part": "sectors", "live": LAY}, "{set:null,ch:{}}", answer(LIVE))
    assert "15% of the money lay in cash.</b>" in b and "ours" not in a + b and "Beside" not in b and "<h3 class=\"h4\">Month by month</h3>" in b
    empty = {"first": "2009-01", "cash": [100.0, 100.0, "2009-01", [100] * 12], "rows": [], "more": [], "rest": [0] * 12, "years": [[2009, 100.0, None, 0.0]]}
    a, b = words("sectors", {"part": "sectors", "yours": empty, "live": LAY_LIVE})
    assert a == "100% in cash on an average day" and "less in Power (0%, not 45%)" in b and "it had more in" not in b
    same = {"cash": LAY["cash"][:3], "all": {r[0]: r[1] for r in (*LAY["rows"], *LAY["more"])}, "years": [[2009, 15.2]]}
    assert "By sector it was all but the same as today’s rule." in words("sectors", {"part": "sectors", "yours": LAY, "live": same})[1]


def test_the_picture_of_the_money_has_a_strip_for_each():
    o, tip, svg = page("[DREW.s.label,DREW.s.tip(11),DREW.s.draw(350,0).svg]", f"""const D1={{set:null,ch:{{ever:'20'}}}},G1={json.dumps({**answer(BETTER), "text": "1~x", "more": {"sectors": 1}})};
        LATER.sectors.p(solve(D1,G1),{json.dumps({"yours": LAY, "live": LAY_LIVE})})({{id:'s'}});""")
    assert "In cash 15% on average, Finance 30% on average, Capital goods 24% on average, The two others together 31% on average" in o
    assert tip["h"] == "Dec\u00a02009" and [r[1:3] for r in tip["r"]] == [["60%", "in cash"], ["40%", "Finance"], ["30%", "Capital goods"]]
    assert svg.count('class="st"') == svg.count('class="base"') == 4 and "30%, today’s rule 20%" in svg and "31%, today’s rule 49%" in svg and "NaN" not in svg
    # one bar a month that has any: the cash only in the last
    assert svg.split("<path")[1].split('"')[1].count("M") == 1 and svg.split("<path")[2].split('"')[1].count("M") == 12


# ── on the bench, and the way there and back ──────────────────────────────────

def waited(b, *ask):
    for _ in range(400):
        if (told := b.ask(*ask))["state"] not in ("wait", "run"):
            return told
        time.sleep(.01)
    raise AssertionError(told)


def test_a_part_is_counted_when_asked_kept_packed_and_told_open():
    ran = []
    b = own_test.Bench(lambda text, *_: {"text": text}, lambda want, text, *_: ran.append((want, text)) or {"part": want, "rows": [1, 2]})
    assert waited(b, "a", "1~shares_30")["result"] == {"text": "1~shares_30"}
    assert waited(b, "b", "1~shares_30", "costs")["result"] == {"part": "costs", "rows": [1, 2]} == b.ask("c", "1~shares_30", "costs")["result"]
    assert ran == [("costs", "1~shares_30")] and [type(v) for v in b.kept.values()] == [dict, bytes]


def test_a_fold_of_many_runs_is_not_counted_for_rules_that_look_every_evening():
    b = own_test.Bench(lambda *_: {}, lambda *_: {})
    told = b.ask("a", "1~review_d1", "costs")
    assert told["state"] == "cannot" and "most evenings" in told["words"] and b.ask("b", "1~review_d1")["state"] in ("wait", "run", "done")
    assert own_test.later(st.read("1~review_d1").rules)["costs"] is own_test.later(st.read("1~review_d1").rules)["days"] is None and own_test.later(st.read("1").rules)["costs"] > 0


def test_a_message_names_a_part_or_gets_nothing(monkeypatch):
    b = own_test.Bench(lambda *_: {"a": 1}, lambda want, *_: {"part": want})
    monkeypatch.setattr(own_test, "bench", lambda: b)
    ask = {"do": "run", "id": "x", "test": "1~shares_30"}
    assert own_test.answer({**ask, "want": "all"}, "s") == {} == own_test.answer({**ask, "want": ["costs"]}, "s")
    assert own_test.answer({**ask, "want": "costs"}, "s")["state"] in ("wait", "run", "done")


def test_a_bench_of_before_makes_room_for_one_that_counts_folds(monkeypatch):
    held = {"newlook_bench": {"bench": object()}}
    monkeypatch.setattr(own_test.code_reload, "PERSISTENT", held)
    assert isinstance(own_test.bench(), own_test.Bench) and own_test.bench() is own_test.bench()


def test_the_page_asks_for_one_fold_at_a_time_and_never_beside_a_test():
    run = {**answer(BETTER), "text": "1~ever_20", "more": {"costs": 3}}
    got = page("SENT", f"""const SENT=[];dispatchEvent=e=>SENT.push([e.detail.do,e.detail.want||'',e.detail.off?1:0]);save=()=>{{}};openLine=()=>{{}};SH.open=true;
      const D1={{set:null,ch:{{ever:'20'}}}},G1={json.dumps(run)};ST.done={{d:D1,R:solve(D1,G1),nth:1}};
      late('costs');late('costs');lateStep();start({{set:null,ch:{{ever:'10'}}}});lateStep();ST.run=null;lateStep();lateEnd({{got:{json.dumps(COST)}}});late('costs');""")
    # asked once, then how far it is; a test takes its place; when that is over it is asked for again, and what came back is not asked for twice
    assert got == [["run", "costs", 0], ["look", "costs", 0], ["run", "", 1], ["run", "costs", 0]]


def test_an_older_answer_has_no_such_fold():
    heads_ = lambda run: [q for q, _ in heads(page("more(solve(D1,G1),1)[0]", f"const D1={{set:null,ch:{{ever:'20'}}}},G1={json.dumps(run)};"))]
    old = answer(BETTER)
    assert "What if a sale and its purchase cost more?" not in heads_(old) and heads_({**old, "text": "1~x", "more": {"costs": 3, "later still": 2}})[-1] == "What if a sale and its purchase cost more?"


def test_what_is_kept_of_today_s_rule_is_counted_once(monkeypatch):
    ran, held = [], {"list": "nifty_500", "panel": panel()}
    monkeypatch.setattr(parts, "costs", lambda p, t, *a: ran.append(t.text) or {"g": [.2, .2, .2, .1]})
    monkeypatch.setattr("src.engine.owntest.files.level", lambda *_: index())
    for t in ("1~shares_30", "1~shares_25"):
        got = own_test.part_of("costs", t, "2023-08-31", lambda *_: None, held)
        assert set(got) == {"part", "yours", "live", "end"}
    assert ran.count("1") == 1 and len(ran) == 3
