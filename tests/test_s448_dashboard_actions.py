"""S436, S447 and S448 (2 January 2027) on Dashboard and Actions: every sentence is what the code does, one word stands for one thing ("the portfolio", never
"the list"), the numbers of the rule come from the code, and what four blind checkers found."""
import json
import re

import pandas as pd
import pytest

from src.newlook.figures import dashboard
from src.newlook.lib import past_prices
from tests.test_s388_second_reader import PAGES, cut, said

PLAIN = ".replace(/<[^>]*>/g,'').replace(/\\u00a0/g,' ')"
MINE = ("dashboard", "actions")


def text(page: str, end: str = "js") -> str:
    return (PAGES / page / f"page.{end}").read_text(encoding="utf-8")


# ── one word for one thing (S447) ─────────────────────────────────────────────

@pytest.mark.parametrize("page", MINE)
def test_what_is_held_is_the_portfolio(page):
    """Comments may say list, and addresses do; the disclaimer at the foot stays as it was approved."""
    js = re.sub(r"/\*.*?\*/|(?<![:'\"])//.*", "", text(page), flags=re.S)
    html = re.sub(r"<!--.*?-->|<p class=\"fine legal\">.*?</p>", "", text(page, "html"), flags=re.S)
    assert re.findall(r"(?i)(?:the|this|paper|new|old|market|1000|companies) list(?:’s|\\u2019s)?\b(?! of)|on the list|off the list", js + html) == []
    assert "The ranks, the lists, the model book" in text(page, "html")


@pytest.mark.parametrize("page", MINE)
def test_the_numbers_of_the_rule_are_not_typed(page):
    js = text(page)
    assert re.findall(r"(?:past|below|behind) 90th|more than 20%|50-day average|(?<!above its )(?<!above their )(?<!months above the )200-day average", re.sub(r"/\*.*?\*/", "", js, flags=re.S)) == []


def test_the_numbers_of_the_rule_are_those_of_the_code():
    from src.engine import track_record as tr
    from src.engine.exit_watch import BUY_EMA
    cfg, was = tr.live_config_at(pd.Timestamp("2027-01-28")), tr.TRACK_RECORD_CONFIG
    assert (BUY_EMA, cfg["buy_size"], cfg["sector_cap"], cfg["cost_bps"] / 200) == (50, .05, .40, .15)
    assert (was["buffer_n"], was["high_pct"], was["ema_period"]) == (40, .80, 50)
    py = (PAGES.parents[2] / "src" / "newlook" / "figures" / "actions.py").read_text(encoding="utf-8")
    assert all(k in py for k in ('"buy": BUY_EMA', 'cfg.get("buy_size")', 'cfg["sector_cap"]', 'cfg["cost_bps"]', 'before["buffer_n"]'))


# ── Dashboard ─────────────────────────────────────────────────────────────────

def _months(lead: list[float], first="2010-01") -> dict:
    when = pd.period_range(first, periods=len(lead), freq="M").astype(str)
    return {"months": [[m, 1 + v, None, 1.0] for m, v in zip(when, lead)]}


def test_backtest_and_dashboard_name_the_same_years():
    """75 months here and "about 65 years" there: both stand on the page now, and the second comes from Backtest's own months."""
    got = past_prices.years_to_tell()
    there = re.search(r"about (\d+) points a year before tax, takes about (\d+) years to stand clear of luck in 8 of 10 cases", text("backtest", "html"))
    assert got == {"lead": int(there[1]), "years": int(there[2])}
    say = "const out=`" + cut("dashboard", "${ND?`If its whole past lead", "`);") + "`;"
    assert said(say, [dict(ND=75, TELL=got), dict(ND=75, TELL=None)], "const WAY=null,LATER='';") == [
        "If its whole past lead goes on, about 75 months, some 6 years, tell skill from luck. Backtest expects less than half of that lead and asks to be surer: about 65 years.",
        "If its whole past lead goes on, about 75 months, some 6 years, tell skill from luck. With a smaller lead it takes far longer."]


def test_without_backtests_file_no_years_are_named(tmp_path):
    assert past_prices.years_to_tell(tmp_path / "none.json") is None
    (tmp_path / "odd.json").write_text(json.dumps({"months": "x"}), encoding="utf-8")
    assert past_prices.years_to_tell(tmp_path / "odd.json") is None and past_prices.rule_by_weather(pd.Series(dtype=float), "2021-12", tmp_path / "odd.json") is None


def test_the_rules_lead_after_strong_and_weak_months_is_counted(tmp_path):
    """Two sentences about it stood in the page typed by hand; the count since 2010 does not bear the first of them out."""
    days = pd.bdate_range("2008-01-01", "2026-12-31")
    index = pd.Series(100.0 + 10 * pd.Series(days.year % 2, index=days), index=days)          # odd years over the average, even ones under it
    above = (index > index.ewm(span=200, min_periods=160).mean()).groupby(index.index.to_period("M")).last()
    when = pd.period_range("2010-01", "2026-12", freq="M")
    (tmp_path / "b.json").write_text(json.dumps(_months([2.0 if above[m - 1] else -1.0 for m in when])), encoding="utf-8")
    got = past_prices.rule_by_weather(index, "2021-12", tmp_path / "b.json")
    assert got == {"long": [2.0, -1.0], "near": [2.0, -1.0], "near_from": "2021-12"}
    assert "too small to tell" not in text("dashboard") and "does not show" not in text("dashboard")


def test_the_portfolios_four_days_have_their_own_mark():
    piece = ("const MKT='Nifty Total Market',LISTS={x:{ix:{}}},host={innerHTML:''},r1=v=>+v.toFixed(1),f1=(k,t)=>t;" + cut("dashboard", "function ruler(v,k,fw){", "function liveChart").replace("$('#four')", "host")
             + "ruler({listFour:A,four_:B,asOf:'2027-01-01'},'x',{rank:0,say:'x.'});const h=host.innerHTML,out=[(h.match(/class=\"at [a-z]+\" style=\"left:clamp\\(.7rem,[\\d.]+/g)||[]).map(s=>s.replace(/^class=\"at |\" style=.*,/g,' ').trim()),(h.match(/<b>([\\u2212+][\\d.]+%)<\\/b>/g)||[]).map(s=>s.slice(3,-4))];")
    apart, near, up = said(piece, [dict(A=-3.4, B=-.5), dict(A=-.6, B=-.5), dict(A=1.2, B=-.5)])
    assert apart == [["mk 5.6", "yo 37.8"], ["−3.4%", "−0.5%"]]
    assert near[0] == ["mk 5.6", "yo 11.1"] and up[0] == ["mk 5.6"]           # side by side, not one on the other; a rise has no mark on a scale of falls


def test_the_first_day_of_a_month_is_one_row():
    row = cut("dashboard", "${/* on the first trading day of a month", "</tbody></table>`" if False else "</tbody></table>")
    stub = "const day=s=>'Fri 1 Jan',small=(l,a,b)=>l.replace(/<[^>]*>/g,' ')+'|',cell=()=>'',out=`"
    assert said(stub + row + "`;", [dict(DAYS=1, v=dict(noMonth=False, Mo="January so far")), dict(DAYS=2, v=dict(noMonth=False, Mo="January so far"))]) == ["January so far one day, Fri 1 Jan |", "January so far|On Fri 1 Jan alone|"]


def test_october_of_the_smaller_companies_says_what_was_left_out():
    """F110: STL Networks had no prices in our files on 3 November 2026. The record is not changed."""
    O = dict(month="October", printed_pct=-5.7, own_shares_pct=-6.6)
    known, other, none = said(cut("dashboard", "const oddMonth=", "/* what is particular") + f";const out=oddMonth(L){PLAIN};", [dict(L=dict(odd_month=dict(O, why=dict(share="STL Networks", fell_pct=21)))), dict(L=dict(odd_month=O)), dict(L={})])
    assert known == "When October was recorded, one of its 20 shares, STL Networks, had no prices here and was left out; it fell 21% that month. With it October gives −6.6% before costs; the −5.7% recorded stays."
    assert other == "October (−5.7%) is about 1 point better than its own shares give now; the recorded figure stays." and none == ""
    assert list(dashboard.WHY_RESTATED) == [("nano", "2026-10")] and "we do not know why" not in text("dashboard")
    assert "${oddMonth(L)}`;" in cut("dashboard", "$('#res').innerHTML=", "const U=L.use")          # under the table of months, not in a fold


def test_what_each_size_added_makes_the_whole():
    R = [dict(n="Nifty 50", m=54, now=4.8, pts=0.0), dict(n="next 50", m=12, now=6, pts=1.9), dict(n="150 middle-sized", m=19, now=8.5, pts=1.7), dict(n="250 small", m=10.5, now=55, pts=1.9), dict(n="250 micro", m=4, now=25, pts=-2.6)]
    piece = (cut("dashboard", "const SIZE=", "\n") + "const T_={},put=(k,t)=>{T_[k]=t},few=R.slice(3),sum=80,of=14,sc=false,n1=false,V={now_:2.2};" + cut("dashboard", "const parts=R.filter", "const YS=") + f";const out=T_.liftOwn{PLAIN};")
    assert said(piece, [dict(R=R)]) == ["80% of the portfolio’s money is in small and micro companies, which are 14% of the market. What each size added, in points: the Nifty 50 0.0, the next 50 +1.9, the 150 middle-sized +1.7, "
                                        "the 250 small +1.9 and the 250 micro −2.6. Together that is +2.9 before costs; after them the portfolio made +2.2%."]


def test_who_lost_less_did_not_earn_more():
    head = cut("dashboard", "earned more${R.some(", "${B.cost_over_100_times")
    assert said(f"const out=`{head}`;", [dict(R=[dict(xq=-61, xa=-196)]), dict(R=[dict(xq=5, xa=4), dict(xq=-5, xa=4)])]) == ["earned more, or lost less, last quarter than a year ago.", "earned more last quarter than a year ago."]
    js = cut("dashboard", "function back(k,L){", "/* ---------- the leaders keep changing")
    assert "bold:ord2[i].pe>=100" in js and "Bold: over 100 times profit." in js and "Not drawn: ${notHere}" in js and "must:true" in js      # every dot has its name, the fifth too


def test_each_fall_says_by_which_rule_and_which_shares():
    js = text("dashboard")
    assert "run on past prices of its 750 companies, lost" in js and "with the shares of the Nifty\\u00a0500, ${un(R.fell_pct,0)} since ${R.since.slice(0,4)} with the 750" in js
    assert "Portfolio shows this fall with the rules until December 2026, and Backtest with the shares of the Nifty\\u00a0500" in js
    assert "Those months were worked out afterwards, from past prices." in js           # why January to September 2026 do not count


# ── Actions ───────────────────────────────────────────────────────────────────

EARLY = "const evs=n=>`${num(n)} evening${n===1?'':'s'}`,rowAt=R=>R[R.length-1],nn=n=>n?num(n):'none',TM=true;"


def test_an_early_plan_is_told_by_its_names_and_by_one_count():
    PC = dict(early=[dict(before=10, checks=62, whole=0, out=[159, 202, 79], unseen=50, **{"in": [95, 202, 47]})], room=[dict(before=10, room=[[19, 43, 44], [38, 125, 30], [104, 870, 12]])])
    got = said(EARLY + cut("actions", "const planHeld=", "const pastLine=") + f"const out=[planHeld(),little()].map(t=>t{PLAIN});", [dict(PC=PC)])[0]
    assert got[0] == "How often does an early plan hold? Ten evenings before a check, of 100 shares shown leaving 79 did leave, and of 100 shown coming in 47 did come in. Every name was right at none of 62 past checks. Evening by evening"
    assert got[1] == "What little room has meant: of 100 shares with under 5% to fall ten evenings before a check, about 44 did leave at it (from only 43 cases); with 5 to 10%, 30; with more, 12. Worked out afterwards."


def test_what_a_trade_at_the_limit_cost_is_told_for_each_portfolio():
    """S436: Ratnaveer and Gretex were sold at the lowest price allowed on 31 December; until they can be sold freely their cost is not known."""
    piece = "const nm=c=>c,NOW='2027-01-01';" + cut("actions", "const costOf=", "/* the trading days after a") + f";const out=costOf(V){PLAIN};"
    row = lambda s, v: [s, "2026-12-31", "sell", 1, 1.0, None if v is None else 2.0, v]  # noqa: E731
    small, tm, none, level = said(piece, [dict(V=dict(at=[row("Morepen", -.2), row("Ratnaveer", None), row("Gretex", None)], later=-.589)), dict(V=dict(at=[row("A", -.3), row("B", -.13)], later=-.433)), dict(V=dict(at=[], later=0)), dict(V=dict(at=[row("A", .01)], later=.01))])
    assert small == "Dealt on the next day with free trading, one of them would have cost the portfolio about 0.6 points. What Ratnaveer and Gretex would have cost cannot be counted yet: to 1 January no such day has come."
    assert tm == "Dealt on the next day with free trading, those two trades would have cost the portfolio about 0.4 points." and none == ""
    assert level == "Dealt on the next day with free trading, that trade would have changed the result by less than 0.1 points."


def test_key_and_picture_of_the_room_say_the_same():
    """Orange is in the portfolio, also as the ring a share that leaves would have outside; blue is not in it."""
    draw, css = cut("actions", "function room(){", "/* ---------- 3. the orders"), text("actions", "css")
    assert re.findall(r"O\((?:R\+34,yy|X,Y),'var\(--(\w+)\)'", draw) == ["yours", "yours"] and re.findall(r"O\((?:G\+25,y2|gx\+i\*17,yb-18),'var\(--(\w+)\)'", draw) == ["mkt", "mkt"]
    assert ".way.in{stroke:var(--mkt)" in css and ".way.out{stroke:var(--yours)" in css and "Open ring: where a share would go." in draw


def test_both_counts_of_a_place_stand_where_the_place_is_explained():
    piece = "const nth=n=>n+'th',nm=c=>c;" + cut("actions", "const twoPlaces=", "\nconst movesPart") + ";const out=twoPlaces();"
    case = lambda **k: dict(dict(TM=True, PLAN=dict(ins=[dict(c="FIRST", p=1), dict(c="Gland", p=36)]), A=[["FIRST", dict(r=1)], ["Gland", dict(r=38)]]), **k)  # noqa: E731
    assert said("const ALL=new Map(A);" + piece, [case(), case(TM=False), case(A=[])]) == [": Gland is 36th here and 38th there", "", ""]


def test_a_share_without_a_price_is_told_as_the_rule_has_it():
    """The page said "its last close counts"; at a check it is sold (exit_watch.assess)."""
    from src.engine.exit_watch import assess, rules_at
    from src.engine.momentum import CARRIED_MARK
    row = {"Close": 100.0, "% High": -1.0, "Near 52W High": "✅", "Rank": 1, "Above 50 EMA": "✅", "Above 200 EMA": "✅", "% 50 EMA": 3, "% 200 EMA": 4}
    table = pd.DataFrame([{"Symbol": "QUIET", **row, "Data Gap": CARRIED_MARK}, {"Symbol": "B", **row, "Data Gap": ""}])
    got = assess(table, ["QUIET", "B"], rules_at(pd.Timestamp("2027-01-28")), day=pd.Timestamp("2027-01-01")).set_index("Symbol")["status"]
    assert "its last close counts" not in text("actions") and "if it has none on the day of the check either, it is sold." in text("actions")
    assert got["B"] != "sell" and got["QUIET"] == "sell"
