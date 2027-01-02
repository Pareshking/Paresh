"""S436, S447 and S448 (2 January 2027) on Dashboard and Actions: every sentence is what the code does, one word stands for one thing ("the portfolio", never
"the list"), the numbers of the rule come from the code, and what four blind checkers found."""
import json
import re
from types import SimpleNamespace as NS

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
        "If its whole past lead goes on, it takes about 75 months, some 6 years, to tell skill from luck.",
        "If its whole past lead goes on, it takes about 75 months, some 6 years, to tell skill from luck. With a smaller lead it takes far longer."]
    fold = cut("dashboard", "$('#rec-long').hidden=", "\n").replace("$('#rec-long').hidden", "HID")
    assert said("let HID;const T_={},put=(k,t)=>{T_[k]=t};" + fold + "const out=[HID,T_];", [dict(ND=75, TELL=got), dict(ND=None, TELL=got)]) == [
        [False, {"recLongSum": "Why Backtest says about 65 years",
                 "recLong": "Backtest expects less than half of that lead, and asks to be surer that it is not luck. Both make the wait longer: about 65 years instead of 6."}], [True, {}]]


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
    sizes = "80% of the portfolio’s money is in the Smallcap 250 and the Microcap 250, which are 14% of the market. What each size added, in points: the Nifty 50 0.0, the Next 50 +1.9, the Midcap 150 +1.7, the Smallcap 250 +1.9 and the Microcap 250 −2.6. "
    """The parts are rounded, +2.9 together; what Portfolio counts is the exact sum, and names what the costs and later corrections took."""
    assert said(piece, [dict(R=R, Z={"all": dict(shares=2.8061, costs=-.3449, rest=-.2431)}), dict(R=R, Z={"all": dict(shares=2.8061, costs=-.3449, rest=.0083)}), dict(R=R, Z={})]) == [
        sizes + "Together +2.8; costs took 0.3, prices corrected later took 0.2; the portfolio made +2.2%, all rounded.",
        sizes + "Together +2.8; costs took 0.3; the portfolio made +2.2%, all rounded.",
        sizes + "Together that is +2.9 before costs; after them the portfolio made +2.2%."]


def test_what_the_shares_added_is_portfolios_own_count(monkeypatch):
    days = pd.to_datetime(["2026-09-30", "2027-01-01"])
    y = NS(as_of=days[1], series=NS(equity=pd.Series([100.0, 102.218], index=days)))
    monkeypatch.setattr(dashboard.bf, "live_start", lambda _: (days[0], "the record"))
    monkeypatch.setattr(dashboard.record, "frame", lambda _: None)
    monkeypatch.setattr(dashboard.record, "brought", lambda *_: (pd.DataFrame({"A": [0, 3.0], "B": [0, -.1939]}), .3449))
    assert dashboard.together(y) == {"shares": 2.8061, "costs": -.3449, "rest": -.2432}
    monkeypatch.setattr(dashboard.record, "brought", lambda *_: None)
    assert dashboard.together(y) is None


def test_who_lost_less_did_not_earn_more():
    head = cut("dashboard", "earned more${R.some(", "${B.cost_over_100_times")
    assert said(f"const out=`{head}`;", [dict(R=[dict(xq=-61, xa=-196)]), dict(R=[dict(xq=5, xa=4), dict(xq=-5, xa=4)])]) == ["earned more, or lost less, last quarter than a year ago.", "earned more last quarter than a year ago."]
    js = cut("dashboard", "function back(k,L){", "/* ---------- the leaders keep changing")
    assert "bold:ord2[i].pe>=100" in js and "Bold: over 100 times profit." in js and "Not drawn: ${notHere}" in js and "must:true" in js      # every dot has its name, the fifth too


def test_each_fall_says_by_which_rule_and_which_shares():
    js = text("dashboard")
    assert "run on past prices of its 750 companies, lost" in js and ", ${un(R.fell_pct,0)} since ${R.since.slice(0,4)} with the 750" in js
    assert "Portfolio shows this fall with the rules until December 2026, and Backtest with the shares of the Nifty\\u00a0500" in js
    assert "Those months were worked out afterwards, from past prices." in js           # why January to September 2026 do not count


# ── Actions ───────────────────────────────────────────────────────────────────

EARLY = "const evs=n=>`${num(n)} evening${n===1?'':'s'}`,rowAt=R=>R[R.length-1],nn=n=>n?num(n):'none',TM=true;"


def test_an_early_plan_is_told_by_its_names_and_by_one_count():
    PC = dict(early=[dict(before=10, checks=62, whole=0, out=[159, 202, 79], unseen=50, **{"in": [95, 202, 47]})], room=[dict(before=10, room=[[19, 43, 44], [38, 125, 30], [104, 870, 12]])])
    got = said(EARLY + cut("actions", "const planHeld=", "const pastLine=") + f"const out=[planHeld(),little()].map(t=>t{PLAIN});", [dict(PC=PC)])[0]
    assert got[0] == "How often does an early plan hold? Ten evenings before a check, of 100 shares shown leaving 79 did leave, and of 100 shown coming in 47 did come in. Not once in 62 past checks was every name right. Evening by evening"
    assert got[1] == ("What little room has meant. Of 100 shares with so much room ten evenings before a check, so many did leave at it. Worked out afterwards."
                      "Under 5% to fall, only 43 cases44 of 1005 to 10% to fall30 of 100More to fall12 of 100")       # three rows of a table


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


# ── what was left of the blind check (2 January 2027, S436): the words that came then ────────────────────────────────

def test_the_five_momentum_indices_have_their_names():
    """The fold said "five of NSE's momentum indices" and named one. The names stand in the order of the keys the strip is drawn from."""
    from src.newlook.lib.book_figures import MOMENTUM
    named = re.findall(r"'([^']+)'", re.search(r"^const FIVE=\[(.*)\];$", text("dashboard"), re.M)[1])
    short = [re.sub(r"[^a-z0-9]", "", n.lower().replace("momentum quality", "mq").replace("momentum", "mom").replace("nifty total", "total").replace("nifty midcap", "midcap")
                    .replace("nifty smallcap", "smallcap")) for n in named]
    assert short == [k.replace("_", "") for k in MOMENTUM]
    assert "the dark tick is the Nifty 500 Momentum 50" in text("dashboard")


@pytest.mark.parametrize("total,costs", [(-.45, -.04), (3.8, -.15), (-13.1, -.2)])
def test_the_month_has_a_step_of_its_own_at_the_height_of_the_last_one(total, costs):
    """"the month", "−0.5%" and "costs" stood round two small dashes, and the month's stood a little under the last step: it was drawn from the rounded figure."""
    R = [[f"S{i}", (total - costs) / 20, (total - costs) / 20 * i, (total - costs) / 20 * (i + 1)] for i in range(20)] + [["COSTS", costs, total - costs, total]]
    drawn = cut("dashboard", "draw(w,g){const sm=w<560,h=sm?336:404", "}});\n}\n\n/* ---------- the 20 as beads")
    say = ("const T=(x,y,t)=>`[${t}|${x.toFixed(1)}|${y.toFixed(1)}]`,H=()=>'',HALO=()=>'',ring=()=>'',co=s=>({z:s}),pp=q=>q.toFixed(2),n=R.length,N=20,tot=+R.at(-1)[3].toFixed(1),"
           "best=R.slice(0,3),O={" + drawn + "}};const out=[320,390,677].map(w=>O.draw(w,w<560?16:0).svg);")
    for svg in said(say, [dict(R=R)])[0]:
        words = {t: (float(x), float(y)) for t, x, y in re.findall(r"\[([^|\[\]]*)\|([-\d.]+)\|([-\d.]+)\]", svg)}
        figure = next(v for k, v in words.items() if k.endswith("%"))
        x1, x2, y = map(float, re.search(r'<line x1="([\d.]+)" x2="([\d.]+)" y1="([\d.]+)" y2="[\d.]+" style="stroke:var\(--yours\)', svg).groups())
        bars = re.findall(r'<rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)"', svg)
        costs_x, costs_foot = max((float(a) + float(c), float(b) + float(d)) for a, b, c, d in bars)
        assert costs_x <= x1 < x2 and abs(costs_foot - y) < 3                  # the month's line begins where the costs end, at their foot
        assert words["the month"][1] < figure[1] < words["costs"][1]            # over the figure; the costs under their own step, left of both
        assert words["costs"][0] < x1 < figure[0]


def test_the_places_are_weighed_as_the_rule_weighs_them():
    """Sigma Advanced: "can fall 1.9%" and "nearest to the 90th place", without a word why 6 places are less than that."""
    from src.engine.exit_watch import RANK_SCALE
    from src.engine.track_record import live_config_at
    cfg = live_config_at(pd.Timestamp("2027-01-28"))
    assert pytest.approx(1 - cfg["high_pct"]) == RANK_SCALE                       # all the places are weighed as the whole fall to the price line
    line = cut("actions", "const nearest=", "\nconst lookPart=") + "\nconst out=nearest()" + PLAIN + ";"
    before = "const say=t=>t,un=v=>v.toFixed(1)+'%',least=un,nm=c=>c,RULE={place:90,price:20};"
    assert said(line, [dict(NEAR=[dict(c="A", p=84, n="place", room=1.94)]), dict(NEAR=[dict(c="B", p=89, n="place", room=5.0)]), dict(NEAR=[dict(c="C", p=4, n="price", room=3.0)])], before) == [
        "Nearest to: 90 places are weighed like a fall of 20%. So the 6 places A has left count as 1.3%, less than the 1.9% it can fall.",
        "Nearest to: 90 places are weighed like a fall of 20%. So the 1 place B has left count as 0.2%, less than the 5.0% it can fall.",
        "Nearest to: 90 places are weighed like a fall of 20%."]


def test_delivery_only_says_what_it_is_and_only_where_a_share_is_named_so():
    line = cut("actions", "const limited=", "\nconst planHeld=") + "\nconst out=limited()" + PLAIN + ";"
    before = "const nm=c=>c,lim=c=>/^L/.test(c),PLAN={out:[]};"
    assert said(line, [dict(NEAR=[dict(c="L1"), dict(c="A")], LOW=dict(c="L1")), dict(NEAR=[dict(c="A"), dict(c="B"), dict(c="L9")], LOW=None)], before) == [
        "Delivery only: L1 can be bought and sold, but what is bought must be taken, and not sold again on the same day. Delivery only, in the Guide", ""]
    assert "['delivery'" in text("guide")


# ── what the other account's two checkers found (S448, 2 January 2027) ────────

def test_a_rise_of_four_hundredths_is_a_rise_in_the_count_the_dots_and_the_table():
    """Gland +0.04% and PVR Inox +0.006%: "10 of the 20 are up", and eight filled dots."""
    table = pd.DataFrame({"Symbol": ["GLAND", "DIVISLAB", "SAILIFE", "STILL", "HALT"], "MTD %": [.000385, .0013, -.0318, 0.0, None]})
    held = [{"s": s, "c": c} for s, c in (("GLAND", 0.0), ("DIVISLAB", .1), ("SAILIFE", -3.2), ("STILL", 0.0), ("HALT", None))]
    assert dashboard.up_and_down(table, [h["s"] for h in held]) == {"up": 2, "down": 1}
    assert dashboard.hardly_moved(table, held) == {"GLAND": 1}
    page = cut("dashboard", "const mon=h=>", "\n") + "const big=" + cut("dashboard", "did?h=>(h.cw||h.c)>0", ",order=") + ";const out=H.map(h=>[mon(h),big(h)]);"
    assert said(page, [dict(did=True, H=[dict(c=0, cw=1), dict(c=0, cw=-1), dict(c=0), dict(c=.1), dict(c=-3.2)])])[0] == [
        ["+0.0%", True], ["−0.0%", False], ["0.0%", False], ["+0.1%", True], ["−3.2%", False]]


def test_an_early_plan_has_one_count_on_both_pages(monkeypatch):
    """75 of 100 on the Dashboard, 82 on Actions: two counts of one question."""
    kept = {"early": [{"before": 1, "checks": 62, "out": [284, 322, 88], "unseen": 11}, {"before": 3, "checks": 62, "out": [242, 295, 82], "unseen": 24}]}
    monkeypatch.setattr(past_prices, "counted", lambda *_: kept)
    assert dashboard.early_plan(pd.Timestamp("2027-01-01")) == {"days": 3, "checks": 62, "left": 82, "unseen": 24}
    monkeypatch.setattr(past_prices, "counted", lambda *_: None)
    assert dashboard.early_plan(pd.Timestamp("2027-01-01")) is None
    assert "early_look" not in text("dashboard") and "E=D.early," in text("dashboard")


def test_a_row_names_both_limits_where_one_day_reaches_the_second():
    """Sigma: six places to the 90th, and 1.9% to the 20% line, which half of its days move. The nearer one in ordinary days stands first."""
    piece = ("const out=(()=>{const out=false,off=false;" + cut("dashboard", "const fall=h.hi==null", "\n") + "return "
             + cut("dashboard", "(a=>also?oneDay?[toLine", "}${flag?`<span class=\"brief\"") + PLAIN + "})();")
    row = dict(Q=dict(price=20, place=90), TO=dict(price="to the 20% line", place="places to 90th", average="to the average line"))
    share = dict(rule="place", room=6, hi=-18.5, hx=-18.4548, p=[1, 9, 84])
    assert said(piece, [dict(row, h=dict(share, **more)) for more in (dict(od=3.6), dict(od=1.1), dict(hx=-6.5, hi=-6.5, od=1.4), dict(rule="price", room=1.9, od=3.6))]) == [
        "1.9% to the 20% line; 84th, 6 places to 90th", "84th, 6 places to 90th, 1.9% to the 20% line", "84th, 6 places to 90th", "1.9% to the 20% line"]


def test_where_fewer_than_ninety_pass_the_place_sells_none():
    """Smaller companies: 85 pass both filters, so nobody can be past the 90th place."""
    dash = "const out=`" + cut("dashboard", "${L.counted!=null&&L.counted<=Q.place", "${off?` ${cap(num(off))}") + "`;"
    acts = "const out=`" + cut("actions", "${(L.counted??L.ables)<=RULE.place", "</p>`;") + "`;"
    say = " Only 85 pass both filters, so the place sells none now."
    assert said(dash, [dict(Q=dict(place=90), L=dict(able=85, counted=c)) for c in (85, 90, 91)]) == [say, say, ""]
    assert said(acts, [dict(RULE=dict(place=90), L=dict(ables=85, counted=85)), dict(RULE=dict(place=90), L=dict(ables=217, counted=219))]) == [say, ""]


def test_a_gap_of_five_points_says_whose_months_were_counted():
    piece = "const out=" + cut("dashboard", "`On past prices a gap of 5 points", ":`${LATER}how often a month") + ";"
    assert said(piece, [dict(k=k, WAY=dict(gaps=[15, 61])) for k in ("total_market", "nifty_1000")]) == [
        "On past prices a gap of 5 points or more, up or down, came in 15 of 61 months.", "On past prices a gap of 5 points or more, up or down, came in 15 of 61 months, by the Total Market portfolio’s rule."]


def test_the_strip_of_days_says_traded_and_keeps_day_and_count_apart():
    """"31: all stay" on the day two were sold, and "1 / 1 out?" read as one figure."""
    js = text("actions")
    piece = cut("actions", "goes=n=>", ";").replace("goes=n=>", "const goes=n=>", 1) + ";const out=[goes(1),E.map(e=>!!dealt(e))];"
    day = dict(day="2026-12-31", left=[["SHREEJI"]], came=[["GLENMARK"]])
    E = [dict(d="2026-12-31"), dict(d="2026-12-30")]
    assert said(piece, [dict(L=dict(last=day), E=E), dict(L=dict(last=dict(day, left=[], came=[])), E=E), dict(L=dict(last=None), E=E)]) == [
        [["would", "leave: 1"], [True, False]], [["would", "leave: 1"], [False, False]], [["would", "leave: 1"], [False, False]]]
    assert "w:'traded'" in js and "b.n+' more'" in js and "' out?'" not in js and "'+'+b.n" not in js


def test_every_limit_a_share_is_past_is_named():
    piece = cut("actions", "const LINES0=", "/* one share alone") + "const out=P.map(past=>[answer({past}),answer({past},1)]);"
    got = said("const RULE={place:90,price:20,average:200},besides=()=>'',NOW='2027-01-01';" + piece, [dict(P=[[0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1], [1, 1, 0], [0, 1, 1], [1, 1, 1]])])[0]
    assert got == [["inside", "inside"], ["past 90th place", "past 90th place"], ["past the 20% line", "past 20% line"], ["below its 200-day average", "below its average"],
                   ["past 90th place and past the 20% line", "past 90th and 20%"], ["past the 20% line and below its 200-day average", "past 20%, below average"],
                   ["past 90th place, past the 20% line and below its 200-day average", "past all three limits"]]


@pytest.mark.parametrize("page", (*MINE, "screener"))
def test_a_size_has_the_exchanges_name(page):
    """Settled for all pages: "Midcap 150", never "150 middle-sized" alone; a plain word may stand before it, in brackets."""
    js = re.sub(r"/\*.*?\*/", "", text(page), flags=re.S)
    words = re.sub(r"'(?:150 middle-sized|250 small|250 micro|next 50)':|at\('250 (?:small|micro)'\)|'(?:middle 150|small 250|micro 250)':", "", js)      # keys of the data and of old addresses
    assert re.findall(r"150 middle-sized|250 small|250 micro|Middle-sized(?! \(| ?'|')", words) == []


def test_what_one_typed_stands_beside_the_share():
    """"Titan 5 @ 3500": the price was kept and nowhere seen."""
    piece = "const " + cut("actions", "mineOf=r=>", ",many=R.some") + ";const out=R.map(mineOf);"
    rows = [dict(q=5, price=3500), dict(q=1, price=210.5), dict(q=10), dict(price=3500), {}]
    assert said(piece.replace("sm1=phone.matches", "sm1=PH"), [dict(R=rows, PH=False), dict(R=rows, PH=True)]) == [
        ["5 shares, bought at ₹3,500", "1 share, bought at ₹210.50", "10 shares", "bought at ₹3,500", ""], ["5 shares at ₹3,500", "1 share at ₹210.50", "10 shares", "bought at ₹3,500", ""]]


@pytest.mark.parametrize("page", (*MINE, "screener"))
def test_a_share_leaves_past_a_place_never_below_it(page):
    """"Below 90th place" was read as 1st to 89th."""
    js = re.sub(r"/\*.*?\*/", "", text(page), flags=re.S)
    assert re.findall(r"(?:below|behind|under) (?:<b>)?\$\{(?:Q\.place|RULE\.place|RULE\.old\.place|RULE\.keep|P90)\}", js) == []


def test_the_month_of_the_largest_figure_has_its_head_on_the_phone():
    """23 in April 2026, and the 23 stood between "Mar" and "May"."""
    piece = cut("dashboard", "const peak=", ",head=(d,i)") + ";const out=[...Array(14).keys()].map(kind);"
    row = [3, 5, 10, 10, 23, 21, 19, 10, 12, 13, 11, 7, 4, 4]
    assert said(piece, [dict(z=13, max=23, R=[["Capital goods", row]])])[0] == ["first", "alt", "alt", "alt", "", "alt", "alt", "", "alt", "", "alt", "", "alt", "now"]
    low = [9] + [1] * 13
    assert said(piece, [dict(z=13, max=9, R=[["Finance", low]])])[0] == ["first", "alt", "alt", "", "alt", "", "alt", "", "alt", "", "alt", "", "alt", "now"]
