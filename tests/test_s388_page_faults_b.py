"""S388: faults of Dashboard, Actions, Portfolio, Screener and Watchlist that show on other days than the one the pages were built on: a file that
is a day late, holds no row or is not here; the weeks of results; a month that follows a shorter one; a list of one or two shares. As in
test_s388_second_reader.py, the sentences are cut out of the pages' own scripts and run as they stand there."""
from __future__ import annotations

import json
from types import SimpleNamespace as NS

import pandas as pd

from src.loaders import benchmark_indices
from src.newlook.figures import dashboard, portfolio, screener, watchlist
from src.newlook.lib import changes
from tests.test_s388_second_reader import cut, said

T = pd.Timestamp
PUT = "const T_={},put=(k,t)=>{T_[k]=t};"
PLAIN = ".replace(/<[^>]*>/g,'').replace(/\\u00a0/g,' ').replace(/\\u2212/g,'-')"


# ── Dashboard: the file of averages and lows is a day late ────────────────────

DAY = {"of": 750, "above200": {"now": 35.8, "usual": 51, "lo": 20, "hi": 80, "as_low_on_pct_of_days": 27, "since": "2021-10"},
       "lows": {"now": 106, "usual": 13, "lo": 0, "hi": 120, "as_many_or_more": 90, "days": 1200, "since": "2021-10"}}


def strong_or_weak(breadth_to: str) -> list[str]:
    stubs = "const T={},put=(k,t)=>{T[k]=t},$=()=>BOX,BOX={},f1=(k,x)=>x,ico=()=>'',LATER='Not here yet: ';"
    dots = {"of": 750, "middle": -22.6, "usual_middle": -18, "lo": -30, "hi": -8, "as_far_on_pct_of_days": 30, "since": "2021-10"}
    D = dict(dots=dict(v=dots), above200=DAY["above200"], lows=DAY["lows"], fear=None, ways12=dict(middle_share_pct=None), breadth_to=breadth_to)
    return said(cut("dashboard", "const oneDay=", "\nfunction usual(v,on){") + cut("dashboard", "\nfunction usual(v,on){", "/* ---------- sizes:") + f";usual({{asOf:'2026-12-31'}},null);const out=[T.usualHead,T.usualOne,T.usualNo].map(t=>t{PLAIN}).concat(JSON.stringify([T,BOX]));",
                [dict(D=D)], stubs)[0]


def test_a_breadth_file_a_day_late_is_not_told_as_today():
    """breadth_history.csv: 106 new lows on 30 December 2026, 26 on the 31st."""
    head, lows, no, everything = strong_or_weak("2026-12-30")
    assert lows == "On 30 December 106 of the 750 shares were at a one-year low, against 13 on a usual day: that many or more came on about one day in 15."
    assert head == "Only a part of this is known today." and "the averages and the lows: 30 December" in no.replace("\u00a0", " ")
    head, lows, no, everything = strong_or_weak("2026-12-31")
    assert head == "Many shares are weak." and lows.startswith("Today 106 of the 750 shares are at a one-year low") and "30 Dec" not in everything


# ── Dashboard: growth nobody knows, and a list of one or two shares ───────────

PICTURE = PUT + """const $=()=>({}),sure=()=>{},D={ages:{}},G=null,POINT='Point at',quarter=()=>'July to September',HALO=()=>'',VL=()=>'',place=()=>'',drawn=[];
const T=(x,y,t)=>`<text>${t}</text>`,H=()=>'',ring=(s,x)=>{drawn.push([s,Math.round(x)]);return''};let PIC={};const frame=(box,o)=>{PIC=o;PIC.svg=o.draw(900,20).svg};"""


def _share(s: str, **more) -> dict:
    return {"s": s, "n": s, "z": s.title(), "pe": 40.0, "g": 20, "dr": "dot", "xq": 12, "xa": 10, "pq": 12, "pa": 10} | more


def test_growth_that_is_not_known_is_not_drawn_at_nought():
    """It stands in the grey strip at the right edge, with its name (S448: "Five cost over 100 times profit", and four dots stood above 100)."""
    held = [_share("AAA"), _share("BBB", g=-10), _share("LOSS", g=None, dr="no figure", xq=-5, xa=-9), _share("DARK", g=None, dr="no figure", xq=None, xa=None)]
    L = {"h": held, "of": 750, "from": 750, "no_results": 0, "dear": {"list_middle": None, "range_middle": 30}, "growers": None,
         "back": {"cost_less_than_middle_of_range": 0, "earned_more_of_20": 2, "cost_over_100_times": 0, "middle_growth_of_list_pct": None}}
    dots, notes, rows = said(cut("dashboard", "function back(k,L){", "/* ---------- the leaders keep changing") + ";back('total_market',L);const out=[drawn,T_.backNot,PIC.table.rows.map(r=>r.slice(0,3))];",
                             [dict(L=L)], PICTURE)[0]
    at = dict(map(tuple, dots))
    assert sorted(at) == ["AAA", "BBB", "DARK", "LOSS"] and min(at["DARK"], at["LOSS"]) > 800 > max(at["AAA"], at["BBB"])
    assert "Loss lost money in the quarter and in the same one a year ago, other income left out, so there is no growth to tell and it stands in the grey strip." in notes
    assert "Of Dark we do not have both quarters, so it stands in the grey strip." in notes
    assert [r[0] for r in rows] == ["BBB", "AAA", "LOSS", "DARK"] and [r[2] for r in rows] == ["40"] * 4 and [r[1] for r in rows[2:]] == ["after a loss", "one of the quarters is not here"]


def test_a_company_with_an_odd_tax_is_told_as_not_compared():
    """S415, A056: Greaves Cotton, drawn at \u221232% on the Dashboard, "not compared" on its own page."""
    held = [_share("AAA"), _share("BBB"), _share("GREAVES", g=None, dr="not compared", xq=-30, xa=6)]
    L = {"h": held, "of": 750, "from": 750, "no_results": 0, "dear": {"list_middle": None, "range_middle": 30}, "growers": None,
         "back": {"cost_less_than_middle_of_range": 0, "earned_more_of_20": 2, "cost_over_100_times": 0, "middle_growth_of_list_pct": None}}
    dots, notes, rows = said(cut("dashboard", "function back(k,L){", "/* ---------- the leaders keep changing") + ";back('total_market',L);const out=[drawn.map(d=>d[0]),T_.backNot,PIC.table.rows.map(r=>r.slice(0,2))];",
                             [dict(L=L)], PICTURE)[0]
    assert sorted(dots) == ["AAA", "BBB", "GREAVES"] and rows[2] == ["GREAVES", "not compared: an odd tax"]
    assert notes == "Greaves paid a tax under 0 or over 60 of 100 in the quarter or in the same one a year ago. Such profits are not compared, so it stands in the grey strip."


def test_a_share_without_a_per_cent_is_not_told_as_a_loss():
    """S399: Sigma Advanced Systems earned 44.56 crore in the quarter to September 2026 and nothing a year before; the page said it lost money in both."""
    dark = dict(g=None, dr="no figure")
    sigma, shukra, fredun = _share("SIGMA", xq=44.56, xa=0.0, **dark), _share("SHUKRA", xq=15.24, xa=.5, **dark), _share("FREDUN", xq=19, xa=10, **dark)
    after_loss, turned = _share("TRIVENI", xq=73.28, xa=-28.5, **dark), _share("TURNED", xq=-5, xa=12, **dark)

    def notes(*more: dict) -> str:
        held = [_share("AAA"), _share("BBB"), *more]
        L = {"h": held, "of": 750, "from": 750, "no_results": 0, "dear": {"list_middle": None, "range_middle": 30}, "growers": None,
             "back": {"cost_less_than_middle_of_range": 0, "earned_more_of_20": 2, "cost_over_100_times": 0, "middle_growth_of_list_pct": None}}
        return said(cut("dashboard", "function back(k,L){", "/* ---------- the leaders keep changing") + ";back('total_market',L);const out=T_.backNot;", [dict(L=L)], PICTURE)[0].replace("\u00a0", " ")

    assert notes(sigma) == "Sigma earned \u20b945 Cr against almost nothing a year ago, other income left out: from so little we count no per cent, so it stands in the grey strip."
    assert notes(shukra, fredun) == ("Shukra earned \u20b915 Cr against almost nothing and Fredun earned \u20b919 Cr against \u20b910 Cr a year ago, other income left out: "
                                     "from so little we count no per cent, so they stand in the grey strip.")
    assert notes(after_loss) == "Triveni earned \u20b973 Cr against a loss of \u20b929 Cr a year ago, other income left out: from a loss we count no per cent, so it stands in the grey strip."
    assert "from so little or a loss we count no per cent, so they stand in the grey strip." in notes(sigma, after_loss)
    assert notes(turned).startswith("Turned lost \u20b95 Cr after earning \u20b912 Cr a year ago, ")
    both = notes(sigma, _share("LOSS", xq=-5, xa=-9, **dark))
    assert "Sigma earned" in both and "Loss lost money in the quarter and in the same one a year ago" in both and "Sigma lost" not in both


def _steps(*moves: float) -> dict:
    at, rows = 0.0, []
    for s, v in zip(["AAA", "BBB", "CCC", "DDD", "EEE"][:len(moves)] + ["COSTS"], [*moves, -0.1]):
        rows.append([s, v, at, at + v])
        at += v
    of = lambda a: round(sum(a), 4)  # noqa: E731
    return dict(L=dict(by={s: dict(n=s, z=s.title()) for s in ("AAA", "BBB", "CCC", "DDD", "EEE")}, stepnames={}, steps=rows, soldn=0, stepon=None, stepv=dict(
        total=at, best_one=moves[0], best_three=of(moves[:3]), worst_three=of(moves[-3:]), the_rest=at - of(moves[:3]), without_best_one=at - moves[0], without_worst_three=at - of(moves[-3:]))))


def test_a_list_of_one_or_two_shares_has_its_steps():
    piece = cut("dashboard", "const leaves=", "\n") + "\n" + cut("dashboard", "function steps(v,k,L){", "/* ---------- the 20 as beads") + \
        f";steps({{M:'December',Mo:'December'}},'total_market',L);const out=[T_.stepHead,T_.stepOne{PLAIN},PIC.rest.h,(PIC.svg.match(/<text>[A-E][a-z]{{2}} /g)||[]).map(t=>t.slice(6,-1))];"
    one, two, three, five = said(piece, [_steps(1.07), _steps(1.07, 0.68), _steps(1.07, 0.68, 0.2), _steps(1.07, 0.68, 0.2, -0.1, -0.4)], PICTURE.replace("D={ages:{}}", "D={asked:{}}") + "const WAY=null,LATER='Not here yet: ',DAYS=21;")
    assert one == ["One share added more than the month\u2019s whole gain.", "AAA added 1.1 points; the portfolio gained 1.0.", "December, in one share", ["Aaa"]]
    assert two == ["Two shares added more than the month\u2019s whole gain.", "AAA and BBB added 1.8 points; the portfolio gained 1.6.", "December, in two shares", ["Aaa", "Bbb"]]
    assert three[2:] == ["December, in three shares", ["Aaa", "Bbb", "Ccc"]]                                     # each name once
    assert sorted(five[3]) == ["Aaa", "Bbb", "Ccc", "Ddd", "Eee"]


# ── Screener: the weeks of results, and a kept share that left every list ─────

QUARTERS = dict(quarter="2026-09-30", tq=[["2026-09-30", 690], ["2026-12-31", 11]])


def test_the_quarters_behind_a_price_in_years_of_profit():
    """In January a company that has reported is counted to December; the others, and every other column, to September."""
    piece = (cut("screener", "/* the quarter of the newest results in words */", "/* what an opened row") + "const C={" + cut("screener", "times:{h:", "\n  traded:{") + "},D=(a,b,c)=>c,NA='-',tms=v=>v,low=s=>s,PART=false;const rows=["
             + cut("screener", "['Price to profit, what it keeps',", ",['Dividends'") + "];const out=[C.times.x(),rows[0][1],..." + "R.map(r=>[" + cut("screener", "D('Price to profit", ")].join('')") + "[0])];")
    shares_ = [dict(tf=14.8, tq="2026-12-31", other=4, timesx=15.4), dict(tf=17.7, tq="2026-09-30", other=4, timesx=18.4)]
    mixed, plain = said(piece, [dict(M=QUARTERS, R=shares_), dict(M=dict(quarter="2026-09-30", tq=[["2026-09-30", 701]]), R=shares_[1:])], "const R$='\u20b9',nk=v=>String(v);")
    mixed, plain = [[t.replace("\u00a0", " ") for t in g] for g in (mixed, plain)]
    assert "in four quarters, to 30 September 2026 for 690 companies and to 31 December 2026 for 11, as filed" in mixed[0]
    assert mixed[1] == "Four quarters, to 30 September 2026 for 690 companies and to 31 December 2026 for 11; what it keeps, to 30 September 2026 for all"
    assert mixed[2].endswith("as on its own page. Its four quarters end on 31 December 2026") and "quarters end" not in mixed[3]
    assert "in four quarters to 30 September 2026, as filed" in plain[0] and plain[1] == "Four quarters to 30 September 2026"


def test_the_quarters_are_counted_over_the_shares_that_have_the_figure():
    row = {"A": {"times": 20.1, "tq": "2026-09-30"}, "B": {"times": 14.8, "tq": "2026-12-31"}, "C": {"times": None, "tq": "2026-12-31"}, "D": {"times": 9.0, "tq": "2026-09-30"}}
    assert screener.quarters_of(row) == [["2026-09-30", 2], ["2026-12-31", 1]]


def test_the_gone_of_a_kept_choice_may_be_on_no_list_any_more():
    piece = cut("screener", "/* a kept wish opens in the order it was kept in */", "const inOrder=") + "let shown='',asked=[];const d={do:'kgone'},t=0,pop=(a,html)=>{shown=html},want=(c,then)=>{asked=c;NM=LATE_NM;then()},theNames=()=>{};let NM=null;if(0){}\n" + \
        cut("screener", "else if(d.do==='kgone')", "\n") + f"\nconst out=[shown.replace(/<li>/g,'|'){PLAIN},asked];"
    before = """const BASE=new Map([['INFY',{n:'Infosys'}],['KABRA',{n:'Kabra Extrusion'}],['TCIEXG',{n:'TCI Express'}]]),place=new Map([['INFY',{place:335}]]),listOf=()=>({by:place});
const ROWS={'~names':{two:[{typed:'HEG',name:'HEG',into:['HEGAM','HEGRAPHITE']}],oc:{TCIEXP:'TCIEXG'}}},LATE_NM={NO:new Map([['JBCHEPHARM',{n:'JB Chemicals',gone:'2026-07-16'}],['FREDUN',{n:'Fredun'}]])};"""
    kept = lambda *g: dict(KEPT=dict(on="2026-07-01", st=dict(list="tm"), gone=list(g)))  # noqa: E731
    here, left = said(piece, [kept("INFY"), kept("INFY", "KABRA", "JBCHEPHARM", "FREDUN", "TCIEXP", "HEG", "ZZZ")], before)
    assert here == ["Gone since 1 July|Infosys: now 335th", []]                                                   # opens at once, as before
    assert left == ["Gone since 1 July|Infosys: now 335th|Kabra Extrusion: no longer among these companies|JB Chemicals: not traded now|Fredun: now in none of our three groups"
                    "|TCI Express: now traded as TCIEXG|HEG: now traded as HEGAM and HEGRAPHITE|ZZZ: now in none of our three groups", ["~names"]]


# ── Portfolio: a hair past the line, and no sector that can be counted ────────

def test_a_share_a_hair_past_the_line_is_told_by_that_line():
    F = {"rules": {"place": 90, "price": 20}}
    flat = "const flat=v=>Math.abs(v).toFixed(1);"
    got = said(cut("portfolio", "const crossed=", ";\n") + ";const out=crossed(h);",
               [dict(F=F, h=dict(st="sell", hi=hi, o=[1, 2, 8], rule="price")) for hi in (-20.04, -20.0004, -23.4, -22.0)], flat)
    assert got == ["20.04% below its one-year high", "20.0004% below its one-year high", "23.4% below its one-year high", "22.0% below its one-year high"]
    young = said(cut("portfolio", "const crossed=", ";\n") + ";" + cut("portfolio", "const overLine=", "\n") + "\nconst out=overLine({line:20,shares:S.map(([s,hi])=>({s,hi}))});",
                 [dict(F=F, S=[["A", -20.04], ["B", -3]]), dict(F=F, S=[["A", -20.04], ["B", -22.8]]), dict(F=F, S=[["A", -20.0]])], flat + "const brief=s=>s,list3=and;")
    assert young == ["One is past a selling limit of the rules from January 2027: A, 20.04% below its one-year high.",
                     "Two are past a selling limit of the rules from January 2027: B, 22.8% below its one-year high; A, 20.04% below its one-year high.", "None is past a selling limit of the rules from January 2027."]


def test_the_page_is_sent_the_depth_the_rule_compares(monkeypatch):
    """-20.04 was sent as -20.0, which is not past 20."""
    days = pd.bdate_range("2026-12-01", "2026-12-31")
    px = pd.DataFrame({"A": [100.0] * (len(days) - 1) + [79.96]}, index=days)
    assert portfolio.high_of(px, "A", days[-1]) == -20.04
    monkeypatch.setattr(portfolio.dashboard, "places", lambda y: ([], {}))
    monkeypatch.setattr(portfolio, "size_groups", lambda *a: {"A": "x"})
    monkeypatch.setattr(portfolio.bf, "nearest", lambda a, rules: ("price", -0.05))
    monkeypatch.setattr(portfolio.record, "begun", lambda y: days[0])
    row = {"Symbol": "A", "Entry Date": days[3], "Entry Price": 90.0, "Current Price": 79.96, "Return since Entry %": -11.2, "Weight %": 5.0, "Day P&L %": -1.0, "Shares": 10, "Current Value (\u20b9)": 799.6,
           "P&L since Rebalance (\u20b9)": -100.0, "Sector / Industry": "Healthcare"}
    y = NS(series=NS(table=pd.DataFrame([row]), marks=None), deep=px, as_of=days[-1], rules=None, plan=NS(off_list=None), record={"live_meta": {"fill_date": str(days[3].date())}},
           assessed=pd.DataFrame([{"Symbol": "A", "vs 52W high %": -20.04, "EMA %": 1.0, "status": "sell", "Industry": "Healthcare"}]))
    assert portfolio.holdings(y, px, days[1], days, {})[0][0]["hi"] == -20.04


def test_no_sector_that_can_be_counted_does_not_stop_the_page():
    piece = cut("portfolio", "const sectorsLine=", "\n") + "\nconst out=sectorsLine();"
    before = "const NAMED=s=>s.toLowerCase(),howFar=v=>v>=8?'far ahead':v>=1?'ahead':v<=-1?'behind':'level',didDo=v=>v>=1?'gained':v<=-1?'lost':'held its place';"
    got = said(piece, [dict(HAVE=[]), dict(HAVE=[["Healthcare", 26, 19.8, 6.9]])], before)
    assert got == ["None of its sectors can be counted now.", "Healthcare is far ahead over six months, and gained more in the last month."]
    answer = "const out=" + cut("portfolio", "NONE9.length>1?", ",slimp(NOTHELD") + ";"
    assert said(answer, [dict(NONE9=[], SW9=[]), dict(NONE9=[], SW9=[["Healthcare", 26]])]) == ["No sector can be counted now.", "It holds a share in nearly every sector."]


# ── Watchlist: a month after a shorter one, and a price that is not here ──────

def test_a_month_begins_on_the_same_day_or_the_last_one_of_that_month():
    """From 1 December ITC fell 3.9%; over the month, from the close of 30 November, 4.6%."""
    asked = [("2026-12-31", dict(m=1)), ("2027-03-31", dict(m=1)), ("2028-03-30", dict(m=1)), ("2026-12-15", dict(m=1)), ("2028-02-29", dict(y=1)), ("2027-01-31", dict(m=2)), ("2026-12-31", dict(d=7)), ("2026-12-31", dict(y=1))]
    got = said(cut("watchlist", "const back=", "\n") + "\nconst out=back(s,o);", [dict(s=d, o=o) for d, o in asked])
    assert got == ["2026-11-30", "2027-02-28", "2028-02-29", "2026-11-15", "2027-02-28", "2026-11-30", "2026-12-24", "2025-12-31"]


def test_a_share_without_a_price_is_not_told_as_nan():
    two = dict(HEG=dict(typed="HEG", name="HEG", into=["HEGAM", "HEGRAPHITE"], lab=["Advanced Materials", "graphite"], date="2026-09-07"),
               TATAMOTORS=dict(typed="TATAMOTORS", name="Tata Motors", into=["TMPV", "TMCV"], lab=["cars", "trucks"], date="2025-10-14", ask="cars or trucks?", before=660.0, day="2025-10-13"))
    before = f"""const isTA=()=>true,TWO1=c=>TWO[c],sh=k=>S[k],safe=s=>s,full=longDay,rs2=v=>'\\u20b9'+(v==null?NaN:v).toFixed(2),chg=()=>null,p1=v=>v,span='week',WEEK=true,noPrice=k=>'its prices are not here yet',host={{}},D={{to:'2026-12-31'}};
const TWO={json.dumps(two)};"""
    price = lambda k, n, c: {"k": k, "name": n, "close": c} if c else {"k": k, "name": n, "none": True}  # noqa: E731
    line = cut("watchlist", "  if(isTA(c)){const t=TWO1(c)", "\n").replace(";return}", "}")
    heg = lambda c: dict(c="HEG", S=dict(HEGAM=price("HEGAM", "HEG Advanced Materials", 331.45), HEGRAPHITE=price("HEGRAPHITE", "HEG (graphite)", c)))  # noqa: E731
    tata = lambda c: dict(c="TATAMOTORS", S=dict(TMPV=price("TMPV", "Tata Motors cars", 350.0), TMCV=price("TMCV", "Tata Motors trucks", c)))  # noqa: E731
    gone, here, cars, both = said(line + f";const out=host.innerHTML{PLAIN};", [heg(None), heg(500.0), tata(None), tata(310.0)], before)
    assert "HEG Advanced Materials \u20b9331.45 on 31 December. HEG (graphite): its prices are not here yet." in gone
    assert "HEG Advanced Materials \u20b9331.45, HEG (graphite) \u20b9500.00 on 31 December." in here
    assert "Tata Motors cars \u20b9350.00 on 31 December. Tata Motors trucks: its prices are not here yet." in cars and "One of each now: cars \u20b9350.00 + trucks \u20b9310.00 = \u20b9660.00" in both
    assert not any("NaN" in t for t in (gone, here, cars, both))


# ── a nightly file that holds its heading and no row ──────────────────────────

def test_a_nightly_file_without_a_row_is_as_one_that_is_not_here(tmp_path, monkeypatch):
    """momentum_health.csv and nsdl_fpi_daily.csv stopped the Dashboard."""
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "momentum_health.csv").write_text("date,pct_strong\n")
    (tmp_path / "data" / "nsdl_fpi_daily.csv").write_text("date,net\n2026-12-31,-1200\n")
    monkeypatch.setattr(dashboard, "ROOT", tmp_path)
    assert dashboard._read("momentum_health.csv") is None and dashboard._read("absent.csv") is None
    assert len(dashboard._read("nsdl_fpi_daily.csv")) == 1


def test_an_index_without_a_close_can_still_be_cut_by_days():
    """benchmark_indices.csv without a row stopped Dashboard and Actions: an empty series numbered from nought cannot be cut at a day."""
    none = benchmark_indices.series("nifty_500", frame=pd.DataFrame({"date": pd.to_datetime([]), "index": [], "close": []}))
    assert none[:T("2026-12-31")].empty and none[T("2026-01-01"):].empty and none.name == "nifty_500"


def test_no_list_of_changes_is_no_stop_and_not_none_of_yours_changed(tmp_path, monkeypatch):
    """nse_prices/actions.parquet without a row stopped the Watchlist; and "none of yours changed" cannot be said without it."""
    empty = pd.DataFrame({"code": [], "date": pd.to_datetime([])})
    row = {"symbol": "ABC", "ex_date": "2026-12-10", "kinds": ["split"], "factor": 0.5, "status": "confirmed"}
    assert len(changes.announced([row], T("2026-12-31"), empty)) == 1
    from src.loaders import nse_prices
    monkeypatch.setattr(nse_prices, "DIR", tmp_path)
    known = [changes.listed()]
    for rows in ([], ["ABC"]):
        pd.DataFrame({"symbol": pd.Series(rows, dtype=str)}).to_parquet(tmp_path / "actions.parquet")
        known.append(changes.listed())
    assert known == [False, False, True] and "listed()" in open(watchlist.__file__, encoding="utf-8").read()
    got = said(cut("watchlist", "function splitWords(){", "\n") + f"\nsplitWords();const out=T_.split{PLAIN};", [dict(D=dict(changed=[], acts=a)) for a in (0, 1)],
               PUT + "const has=()=>['ABC'],parts=c=>[c],ROWS={ABC:[1]},sh=()=>({name:'Abc'}),list=['ABC'];")
    assert got == [" We do not know today which of yours changed their number of shares in twelve months.",
                   "In twelve months none of yours changed its number of shares."]
