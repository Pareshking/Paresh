"""S415: what the audits of 1 January 2027 found on Screener, Sectors, Indices, Market, Watchlist, Guide and Data, and what holds it right."""
from __future__ import annotations

from types import SimpleNamespace as NS

import pandas as pd
import pytest

from src.newlook import pages
from src.newlook.figures import screener
from tests.test_s388_second_reader import PAGES, cut, said

T = pd.Timestamp


def script(page: str, kind: str = "js") -> str:
    return (pages.STATIC / "pages" / page / f"page.{kind}").read_text(encoding="utf-8")


# ── Screener ──────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("last, day", [(101.0, "2027-01-01"), (110.0, "2027-01-01"), (99.0, "2026-12-31")])
def test_the_highest_close_ever_bears_the_newest_day_though_the_long_file_ends_a_day_before(monkeypatch, last, day):
    """Eternal: "₹418 on 31 December", the amount of 1 January with the day before it; Force Motors, up by more than 1%: "our records do not agree"."""
    from src.loaders import nse_long
    days = pd.bdate_range("2024-01-01", "2027-01-01")
    close = pd.DataFrame({"NEW": [50.0] * (len(days) - 2) + [100.0, last]}, index=days)
    monkeypatch.setattr(nse_long, "load_columns", lambda codes: close.iloc[:-1][list(codes)])
    sh = NS(nse={"first": pd.Series({"NEW": days[0]})})
    have = NS(ranking=pd.DataFrame({"Symbol": ["NEW"], "ATH": [max(100.0, last)], "ATH Date": [None], "% ATH": [0.0], "CMP": [last], "ATH Source": [None]}))
    got = screener.highest({"total_market": have}, close, sh, days[-1])["NEW"]
    assert (got["ev"], got["evd"]) == (max(100.0, last), day)


# ── Watchlist ─────────────────────────────────────────────────────────────────

def test_a_list_is_kept_at_once_and_a_share_added_in_another_tab_stays_on_it():
    """A share typed on the Watchlist waited for a button far below, one added on its own page was kept at once: one rule for both (S422, B89)."""
    before = """let HELD=Object.fromEntries(Object.entries(kept_).map(([k,v])=>[k,JSON.stringify(v)])),quiet=0,mine=new Set();const store={get:k=>HELD[k]??null,set(k,v){if(!full_)HELD[k]=v}},
      keyOf=c=>c,D={to:'2027-01-01'},all=()=>{},node={getBoundingClientRect:()=>({top:0})};"""
    piece = cut("watchlist", "const KEY='watch'", ",note='';") + ",note='';" + cut("watchlist", "const keepAll=", "const c2=") + """
      edit(node,()=>put1('ITC'));HELD.watch=JSON.stringify([...JSON.parse(HELD.watch||'[]'),...other_]);edit(node,()=>{put1('TCS',true);book.find(x=>x.c==='ITC').o=1});
      const codes=a=>a.map(x=>x.c).sort().join(),out=[codes(list),codes(JSON.parse(full_?'[]':HELD.watch)),[...mine].sort().join(),KEEPS,firstSave];"""
    row = lambda c, **k: {"c": c, "h": False, "d": "2027-01-01", **k}  # noqa: E731
    got = said(piece, [{"kept_": {}, "other_": [], "full_": 0}, {"kept_": {"watch": [row("CDSL")]}, "other_": [row("INFY", h=True)], "full_": 0}, {"kept_": {}, "other_": [], "full_": 1}], before)
    assert got == [["TCS", "TCS", "TCS", True, True], ["CDSL,INFY,TCS", "CDSL,INFY,TCS", "INFY,TCS", True, False], ["TCS", "", "TCS", False, True]]
    assert "Keep this list" not in script("watchlist", "html") + script("watchlist")


def test_the_spoken_line_counts_the_shares_after_they_are_added():
    """"0 added" was read aloud while the page said "Three shares added." """
    js = script("watchlist")
    assert "()=>cap(plural(n,'share'))+' added')" in js and "n+' added'" not in js


# ── Sectors ───────────────────────────────────────────────────────────────────

def test_the_search_of_sectors_knows_former_names_as_the_screener_does(monkeypatch):
    """Typing "zomato": "No share of this name in the 750", though it is Eternal, 7th of them."""
    from src.newlook.figures import sectors
    from src.newlook.lib import listed
    hunters = [cut(p, "const plainN=", "\n\n/* ----------") for p in ("screener", "sectors")]
    assert hunters[0].strip() == hunters[1].strip()                         # one search, word for word
    monkeypatch.setattr(listed.Listed, "table", lambda self, gone: {"nick": [["SBI", "SBIN"]], "full": [], "on": [["Zomato", "ETERNAL"], ["Agro Tech", "SUNDROP"]],
                                                                    "oc": {"ZOMATO": "ETERNAL", "OLD": "NOTHERE"}, "two": [listed.TWO[0]], "nc": {"AAA": "BBB"}})
    got = sectors.also_known({"ETERNAL": "Eternal Limited", "SBIN": "State Bank of India", "TMPV": "x", "TMCV": "y", "AAA": "z"}, T("2027-01-01"))
    assert got == {"nick": [["SBI", "SBIN"]], "full": [], "on": [["Zomato", "ETERNAL"], ["Tata Motors", "TMPV"], ["Tata Motors", "TMCV"]],
                   "oc": [["ZOMATO", "ETERNAL"], ["TATAMOTORS", "TMPV"], ["TATAMOTORS", "TMCV"], ["BBB", "AAA"]]}
    find = hunters[1] + "const out=hunter([['ETERNAL','Eternal'],['SBIN','State Bank of India']],X)(typed).map(h=>[h.k,h.was?.o??null]);"
    assert said(find, [{"X": got, "typed": w} for w in ("zomato", "SBI", "eternal", "nothing")]) == [[["ETERNAL", "Zomato"]], [["SBIN", None]], [["ETERNAL", None]], []]
    assert "look1=hunter(" in script("sectors")


# ── Indices ───────────────────────────────────────────────────────────────────

def test_the_last_value_of_a_picture_is_the_one_of_the_table():
    """Quality 30: \u22127.0 in the table and \u22126.9 beside the picture, the same index and day."""
    from src.newlook.lib import index_counts as ic
    kept = ic.line([0.0, 5.123, -11.4, -6.950123])
    assert kept[3] == -6.950123 and ic.line([1.0, float("nan")])[3] is None and ic.line([float("nan")])[3] is None
    for page in ("indices", "sectors"):
        piece = "const AB=" + repr(ic.SIGNS) + ";" + cut(page, "const line=([lo,hi,s", "\n") + ";const out=line(kept).at(-1);"
        assert said(piece, [{"kept": kept}, {"kept": [*kept[:3], None]}])[0] == -6.950123


# ── Screener and Guide: one count of a usual week ─────────────────────────────

def test_a_usual_week_is_the_same_on_screener_and_guide(monkeypatch):
    """Guide: "a usual week changes five of the best 20"; Screener: "six". One counted every week, the other only the week after each month's end, here the wilder ones."""
    import numpy as np

    from src.engine import rank_history
    from src.newlook.lib import guide_counts, usual_counts
    days, codes = pd.bdate_range("2021-09-01", "2023-06-30"), [f"S{i}" for i in range(750)]
    x = pd.DataFrame(100.0, index=days, columns=codes)
    ends, weeks = guide_counts.days_of(days)
    at, wild = {d: i for i, d in enumerate(days)}, {days[i] for d in ends[1] for i in range(days.get_loc(d) + 1, min(days.get_loc(d) + 6, len(days)))}

    def snapshots(_x, asked, membership=None):
        out = []
        for d in asked:
            turn = sum(1 for e in days[:at[d] + 1] if e in wild)            # the order turns only in the week after a month's end
            score = np.roll(np.arange(750.0), turn)
            out.append(pd.DataFrame({"date": d, "symbol": codes, "score": score, "in_index": True, "qualifies": True, "pct_of_high": 1.0}))
        return pd.concat(out)
    monkeypatch.setattr(rank_history, "snapshots", snapshots)
    monkeypatch.setattr(usual_counts, "_new_ones", lambda *_: ([0], [0]))
    guide = guide_counts.place_moves(snapshots(x, weeks), weeks)["others"]
    assert usual_counts.count(x, {})["week"] == round(guide) < 5


# ── Guide ─────────────────────────────────────────────────────────────────────

def test_a_close_a_paisa_from_its_average_stands_level_with_it():
    """"ITC at \u20b9297.25: 0.0% over its 200-day average", beside a picture with the average at \u20b9297.26."""
    js = script("guide")
    a = js.index("the dark line is the close")
    piece = "const nm='ITC',RU={keep:200,buy:50},un=v=>Math.abs(v).toFixed(1)+'%',rs2=v=>v,I={close:1,gap200,gaph},out=`" + js[a:js.index("`,table", a)] + "`;"
    got = said(piece, [{"gap200": g, "gaph": h} for g, h in ((.004, -20.5), (-.04, 0), (1.2, -3), (-1.2, -3))])
    assert [g.rsplit(": ", 1)[1] for g in got] == ["level with its 200-day average, 20.5% below its one-year high.", "level with its 200-day average, at its one-year high.",
                                                   "1.2% over its 200-day average, 3.0% below its one-year high.", "1.2% under its 200-day average, 3.0% below its one-year high."]


# ── Sectors: one source of prices ─────────────────────────────────────────────

def test_the_last_year_of_sectors_is_counted_from_the_closes_the_table_shows():
    """PTC India paid 11% of its price: the long file takes it out of the older closes, the site's own do not. The middle power company stood at \u221212.3%
    in twelve months, by the table's own figures at \u221216.5%."""
    from src.newlook.lib import past_prices
    days = pd.bdate_range("2024-01-01", "2026-12-31")
    paid, seam = days[-100], days[-300]
    own = pd.DataFrame({"PAID": [200.0 if d < paid else 130.0 for d in days], "SPLIT": 50.0, "GONE": [90.0 if d < days[-400] else None for d in days], "HOLE": 10.0}, index=days)
    own.loc[days[-50], "HOLE"] = None
    long = pd.DataFrame({"PAID": [177.0 if d < paid else 130.0 for d in days], "SPLIT": 100.0, "GONE": 45.0, "HOLE": 10.0, "LONG": 7.0}, index=days)[:days[-2]]
    got = past_prices.join(long, own, seam)
    assert got.index.equals(days) and list(got.loc[days[-200]][["PAID", "SPLIT", "GONE", "LONG"]]) == [200.0, 50.0, 90.0, 7.0]
    assert got["PAID"].iloc[0] == pytest.approx(200.0) and got["SPLIT"].eq(50.0).all() and got["HOLE"].notna().all() and got["PAID"].iloc[-1] == 130.0
    assert past_prices.join(long, own)["PAID"].iloc[0] == 177.0                                                    # the counts of the long file as before


# ── Market ────────────────────────────────────────────────────────────────────

def test_a_running_month_of_indian_money_says_that_it_counts_fewer_of_them():
    """December stood beside November as if both counted the same: its days are of banks, insurers and mutual funds, the months of all institutions."""
    piece = cut("market", "put('indianKind'", "\n") + ";"
    got = said(piece, [{"n": {"indian_to": "2026-12-29"}, "nm": "December", "same": False}, {"n": {"indian_to": None}, "nm": "December", "same": False}, {"n": {"indian_to": None}, "nm": "November", "same": True}],
               "let out;const put=(k,v)=>{out=v};")
    assert got[0].startswith("<b>In December the Indian figure counts banks, insurers and mutual funds only.</b>") and got[1:] == ["", ""]
    assert 'data-t="indianKind"' in script("market", "html") and "in part</small>" in script("market")


def test_a_share_without_a_close_today_names_the_day_of_its_own_last_one(monkeypatch):
    """EL CID Investments, traded on few days: "the last on 31 December", while its own page and the Screener said 30 December."""
    from src.newlook.figures import watchlist
    days = pd.bdate_range("2025-10-01", "2027-01-01")
    closes = pd.DataFrame({"RARE": [100.0 if i < len(days) - 2 and i % 3 == (len(days) - 3) % 3 else None for i in range(len(days))], "DAILY": 50.0}, index=days)
    monkeypatch.setattr(watchlist, "week_ago", lambda y, d: {})
    monkeypatch.setattr(watchlist, "among_passing", lambda y: {})
    have = NS(ranking=pd.DataFrame({"Symbol": ["RARE", "DAILY"], "CMP": [100.0, 50.0], "Rank": [1, 2]}))
    none = {"first": {}, "plan": {}, "limit": lambda s: 0, "delivery": {}, "coming": {}, "last_year": {}}
    got = watchlist.ranked_rows({"total_market": have}, closes, days, pd.Series(100.0, index=days), none)
    assert got["RARE"][1] is None and got["RARE"][21] == "2026-12-30" and got["DAILY"][21] == 0
    assert "z.last=a[21]||D.days[i]" in script("watchlist")


# ── a share that stands in two lists ──────────────────────────────────────────

def test_a_share_in_two_lists_is_told_so_that_the_sums_come_out():
    """750, 469 and 251 are 1,470, and the Guide said 1,469; Data said 468: one new member of the 750 was still among the smaller companies."""
    piece = cut("screener", "  const inTm=k=>", "\n") + "const out=[twoIn('n1000',L.n1000.length),inTm('small')];"
    got = said(piece, [{"L": {"tm": ["A", "B", "C"], "n1000": ["A", "B", "X"], "small": ["C", "Y"]}}, {"L": {"tm": ["A"], "n1000": ["A", "X"], "small": ["Y"]}}],
               "const nk=String,listOf=k=>({N:L[k].length,rows:L[k].map(s=>({s})),by:new Set(L[k])});")
    assert got == [["2 of them and 1 smaller ones", 1], ["the same and 1 smaller ones", 0]]
    js = script("guide")
    a = js.index("${inr(D.three.ranked)} shares are ranked")
    told = said("const inr=String,out=`" + js[a:js.index("`:`How many shares are ranked", a)] + "`;", [{"D": {"three": {"ranked": 1469, "only": 251, "both": b}}} for b in (0, 1, 2)])
    assert told == ["1469 shares are ranked: 251 of the Nifty 1000 stand in neither other group.",
                    "1469 shares are ranked: 251 of the Nifty 1000 stand in neither other group, and one of the smaller companies stands in the Nifty Total Market too, so it is counted once.",
                    "1469 shares are ranked: 251 of the Nifty 1000 stand in neither other group, and two of the smaller companies stand in the Nifty Total Market too, so they are counted once."]
    js = script("data")
    a = js.index("${(b=>b>0?")
    assert said("const out=`" + js[a:js.index("`);", a)] + "`;", [{"D": {"of": [750, n, 1000], "sizes": [750, 468, 251]}} for n in (468, 469)]) == [
        "", " One more of the smaller ones stands in the Nifty Total Market as well and is counted there."]


def test_enter_on_a_word_the_guide_does_not_know_stays_and_a_name_of_two_companies_asks():
    """"zzqqx" and Enter opened "The sum, for those who check it"; "tata motors" and Enter opened one of the two, another one on another page."""
    piece = cut("guide", "const bare=t=>", "FQ=FOLD").rstrip(",") + ";" + cut("guide", "const BOTH=v=>", "\n") + "const out=[BOTH(bare(w)),bare(w)];"
    two = {"two": [{"name": "Tata Motors", "typed": "TATAMOTORS", "into": ["TMPV", "TMCV"]}]}
    assert said(piece, [{"NAMES": two, "w": w} for w in ("Tata Motors", "tatamotors", "ITC")]) == [[["TMPV", "TMCV"], "tata motors"], [["TMPV", "TMCV"], "tatamotors"], [[], "itc"]]
    js = script("guide")
    assert "UNSURE=none||other||r.some(o=>o.ask)" in js and js.index("!UNSURE||") < js.index("seek($('#ask')") and "“${safe(raw)}” is not in the Guide" in js


def test_the_guide_says_what_its_sentences_rest_on():
    """Money traded: of the shares held, not of the whole list; sold within a year: the record's shares, not every one the rule ever sold."""
    js = script("guide")
    assert "the middle one of the shares held in the first portfolio changes hands" in js and "Every share the record has sold since ${mY(D.sold.from)} was sold within a year" in js
    assert "Every share the rule has sold" not in js and "On equal days" not in js


def test_enter_opens_neither_of_two_companies_of_one_name_and_an_industry_of_that_name_stands_first() -> None:
    """S415, B57, B104: on the Screener `tata motors` + Enter opened the lorries, and `banks` all of finance."""
    page = script("screener")
    both = page[page.index("const both=NM.two"):].split("?.into||[];ASK=")[0].removeprefix("const both=")
    ask = page[page.index("ASK=both.length>1"):].split(";\n")[0].removeprefix("ASK=")
    own = page[page.index("const own=ind"):].split(";\n")[0]
    plain = "const plain=s=>s.toLowerCase().trim();const plainN=plain,bareN=plain;"
    two = "NM={two:[{name:'Tata Motors',typed:'TATAMOTORS',into:['TMCV','TMPV']}]}"
    got = said(f"const both=({both}?.into||[]);const out=({ask});", [{"t": "tata motors", "all": [{"k": "TMCV"}, {"k": "TMPV"}]}, {"t": "TMCV", "all": [{"k": "TMCV"}]}], f"{plain}const {two};")
    assert got == [True, False]
    got = said(f"{own};const out=sorts.map(h=>h.h);", [{"q": "banks"}, {"q": "finance"}], f"{plain}const L={{secs:[['Finance',117]]}},sec=[{{h:'Finance'}}],ind=[{{h:'Housing finance'}},{{h:'Banks'}}];")
    assert got == [["Banks", "Finance", "Housing finance"], ["Finance", "Housing finance", "Banks"]]


def test_the_order_by_places_gained_shows_the_gain() -> None:
    """S415, B105: the column "A month ago" stood by places gained and showed only the places: 621, 667, 543."""
    page = script("screener")
    cell = page[page.index("  before:r=>(r.before"):].split(",p1:")[0].strip().removeprefix("before:")
    got = said(f"const out=({cell})(r);", [{"r": {"before": 621, "gain": 408}, "S": {"sort": "before"}}, {"r": {"before": 621, "gain": -3}, "S": {"sort": "before"}}, {"r": {"before": 621, "gain": 408}, "S": {"sort": "place"}}], "const NA='-',nk=String;")
    assert got == ['621<small class="then">up 408</small>', '621<small class="then">down 3</small>', "621"]


# ── Watchlist, weight 2 and 3 ─────────────────────────────────────────────────

def test_a_listed_share_too_young_for_a_place_has_its_close_on_watchlist_and_data() -> None:
    """S415, A054: Gujarat Victory Forgings "is listed; its prices are not here yet", while its own page told its close of the same day."""
    from src.newlook.lib import everybody
    days = pd.bdate_range("2026-12-14", "2027-01-01")
    of = NS(others={"YOUNG": "Young", "ELSE": "Elsewhere"}, nse=pd.DataFrame({"first": [days[0], days[0]], "series": ["EQ", "EQ"]}, index=["YOUNG", "ELSE"]))
    ranked = pd.DataFrame({"OLD": 5.0, "YOUNG": [100.0] * (len(days) - 1) + [110.0]}, index=days)
    all_ = NS(shares=of, ranked=ranked, beside=pd.DataFrame({"ELSE": 7.0}, index=days), day=days[-1])
    rows = everybody.beside_rows(of, everybody.unranked(all_), days, {})
    assert rows == {"YOUNG": {"close": 110.0, "w": 10.0}, "ELSE": {"close": 7.0, "w": 0.0}}


def test_how_many_did_better_is_said_as_one_says_it() -> None:
    """S415, A112: "1 of your 1 did better than the market", "None of your 2 moved"."""
    from tests.test_s388_second_reader import cut
    piece = cut("watchlist", "const didBetter=", "function words()")
    cases = [(1, 1, True), (0, 1, True), (1, 1, False), (2, 2, True), (0, 2, True), (5, 5, True), (0, 5, False), (3, 5, True)]
    got = said(piece + "const out=didBetter(b,n,all);", [{"b": b, "n": n, "all": a} for b, n, a in cases], "const num=n=>({2:'two',5:'five'}[n]||n);")
    assert [g.removesuffix(" than the market") for g in got] == [
        "Your share did better", "Your share did not do better", "The one that can be compared did better", "Both did better", "Neither of your two did better",
        "All five did better", "None of the five did better", "3 of your 5 did better"]


def test_a_number_of_the_other_exchange_is_named_and_an_exact_code_in_small_letters_is_taken() -> None:
    """S415, A092, B90: of "NOSUCHCO, TCS, 500325" only TCS was told; `itc` was "two companies"."""
    from tests.test_s388_second_reader import cut
    piece = cut("watchlist", "const isFig=", "/* one name: {c} a share") + cut("watchlist", "const ends=ws=>", "const NOTK=")
    before = """const wordsOf=t=>t.toLowerCase().trim(),plain=t=>t.toLowerCase().replace(/[^a-z0-9]/g,''),HEADS=new Set(['qty']),SKIP=new Set(['nse']),CODES=new Map([['tcs',{k:'TCS'}],['infy',{k:'INFY'}]]);
const what=t=>CODES.has(plain(t))?{c:CODES.get(plain(t)).k}:null;"""
    got = said(piece + "const r=read(v);const out=[r.add.map(a=>a.c),r.bad];", [{"v": v} for v in ("NOSUCHCO, TCS, 500325", "TCS\n500209", "TCS, 10, 1500.5", "TCS, 532540, 10\nINFY, 500209, 5")], before)
    assert got == [[["TCS"], ["500325", "NOSUCHCO"]], [["TCS"], ["500209"]], [["TCS"], []], [["TCS", "INFY"], []]]
    own = cut("watchlist", "function what(t)", "/* the shares half a name may mean")
    more = before.split("\nconst what")[0].replace("[['tcs',{k:'TCS'}]", "[['itc',{k:'ITC'}],['tcs',{k:'TCS'}]") + """const tidy1=s=>({s,ltd:false}),canon=plain,heads=()=>false,askOf=()=>['ITC','ITCHOTELS'],T2={},NAMES={nick:[]},
WHOLE=new Map([['itc',{k:['ITC']}]]),IDX=[['ITC','itc','itc','itc']],NAMEOF=[['ITC','itc','itc','itc'],['ITCHOTELS','itchotels','itchotels','itc hotels']];"""
    assert said(own + "const out=what(t);", [{"t": "itc"}, {"t": "ITC"}, {"t": "Itc"}], more) == [{"c": "ITC"}, {"c": "ITC"}, {"ask": ["ITC", "ITCHOTELS"]}]


# ── Sectors, weight 2 and 3 ───────────────────────────────────────────────────

def test_what_the_middle_company_costs_is_said_in_whole_sentences() -> None:
    """S415, A040: "weak: 47 to 66" and "unsure its middle company: somewhere from 50 to 231 times"."""
    from tests.test_s388_second_reader import cut
    piece = cut("sectors", "const priced=(o,k)=>", "function openRow(")
    got = said(piece + "const out=priced({pe});", [{"pe": [53.2, 47.1, 65.8]}, {"pe": [90, 50, 231]}, {"pe": [90, 50, None]}])
    end = " Sectors always differ: a low figure alone does not mean cheap."
    assert got == [
        ["Price to profit", "about 53 times", "for its middle company, without other income. With other companies of the kind it would be at 47 to 66 times, nine times in ten." + end],
        ["Price to profit", "not sure", "With other companies of the kind its middle company would be at 50 to 231 times, nine times in ten, without other income." + end],
        ["Price to profit", "not sure", "With other companies of the kind its middle company would be at 50 times or more, nine times in ten, without other income." + end]]


# ── Indices, weight 2 and 3 ───────────────────────────────────────────────────

def test_the_index_that_is_the_word_stands_first() -> None:
    """S415, B109: `IT` showed 32 indices, Capital Markets first and the IT index as the 27th."""
    from tests.test_s388_second_reader import cut
    piece = cut("indices", "const nameOfRow=", "const go=()=>{const v=a=>cols[s][1](a._r),F=")
    names = ["Capital Markets", "Healthcare", "MidSmall IT and Telecom", "IT", "Nifty 500 Value 50", "Nifty 50", "Nifty 50 Equal Parts"]
    got = said(piece + "const word=plain(w),typed=parts(w),F=names.map(n=>[fits({_r:n}),n]);const out=F.filter(x=>x[0]<9).sort((a,b)=>a[0]-b[0]).map(x=>x[1]);",
               [{"w": w, "names": names} for w in ("IT", "nifty 50", "capital", "pital", "")], "const plain=t=>t.toLowerCase().replace(/[^a-z0-9]/g,''),o={},cols=[['',n=>n]];")
    assert got == [["IT", "MidSmall IT and Telecom"], ["Nifty 50", "Nifty 50 Equal Parts", "Nifty 500 Value 50"], ["Capital Markets"], ["Capital Markets"], names]


def test_the_best_five_bear_the_names_of_the_table() -> None:
    """S415, A104: "Nifty India Corporate Group Index - Mahindra Group" where the table of all indices says Mahindra Group."""
    from src.newlook.lib import index_counts as ic
    days = pd.to_datetime([f"{y}-12-31" for y in range(2019, 2023)])
    close = pd.DataFrame({k: [100.0, 110 + i, 120 + i, 130 + i] for i, k in enumerate("abcdef")}, index=days)
    got = ic.best_then_next(close, {"f": "Nifty India Corporate Group Index - Mahindra Group"}, list("abcdef"), "a", 3)
    assert got and "Mahindra Group" in got[0]["five"]


# ── Market, weight 2 and 3 ────────────────────────────────────────────────────

def test_the_money_of_a_usual_day_is_the_middle_day_as_on_every_other_page() -> None:
    """S415, A072: Market told the average of the days (₹52 Cr) where the Screener tells the middle one (₹31 Cr) of the same shares."""
    from src.newlook.lib import book_figures, share_past
    days = pd.bdate_range("2026-11-02", periods=30)
    close = pd.DataFrame({"A": 100.0, "B": 100.0, "C": 100.0}, index=days)
    volume = pd.DataFrame({"A": 1e6, "B": 2e6, "C": 9e6}, index=days)
    volume.iloc[-3:] *= 50                       # three large days must not weigh in it
    got = share_past.traded(close, volume, ["A", "B", "C"])
    assert got == 20 and book_figures.traded_a_day(["B"], close, volume)["B"] == 20


def test_an_open_ended_step_is_written_with_its_percent_sign_in_place() -> None:
    """S415, A127: "70 or more% below"."""
    from tests.test_s388_second_reader import cut
    assert said(cut("market", "const pct1=", "function lines(id,o){") + "const out=pct1(t);", [{"t": "70 or more"}, {"t": "20 to 30"}]) == ["70% or more", "20 to 30%"]


# ── Data, weight 2 and 3 ──────────────────────────────────────────────────────

@pytest.mark.parametrize("factor, told", [(25 / 42, "25 became 42"), (.6, "3 became 5"), (20 / 21, "20 became 21"), (.05, "1 became 20"), (1 / 1.5, "1 became 1.5"), (10.0, "10 became 1"), (2 / 7, "1 became 3.5"), (.9731, "")])
def test_free_shares_are_told_in_their_own_terms(factor, told):
    """S415, B67: Ujaas Energy gave 17 free shares for 25; Data said "3 became 5", which would have been a day of +4.2%, not +5.0%."""
    from src.newlook.lib import changes
    got = changes.words("bonus", factor)
    assert got == told


def test_the_screener_does_not_compare_a_quarter_with_an_odd_tax():
    """A056: Greaves Cotton paid a tax of 87 of 100 and a year before of 77: the stock page says "not compared", the Screener said 71.8% less."""
    import pandas as pd

    from src.newlook.figures import screener
    now, was = pd.Timestamp("2026-09-30"), pd.Timestamp("2025-09-30")
    rows = [(s, d, n, t, k) for s, k, a, b in (("ODD", "Sales", (-30., 87), (6., 24)), ("WAS", "Sales", (40., 25), (20., -11)), ("EVEN", "Sales", (40., 60), (20., 0)), ("BANK", "Revenue", (40., 87), (20., 77)),
                                                ("LOSS", "Sales", (-9., -4), (20., 25)), ("WITHOUT", "Sales", (9., 70), (20., 25))) for d, (n, t) in ((now, a), (was, b))]
    q = pd.DataFrame(rows, columns=["symbol", "quarter_end", "net_profit", "tax_pct", "sales_label"])
    whole = {"profit": 50.0, "profit_why": None, "share": 40.0, "share_why": None, "bore": None, "np1": None, "np0": None, "exact": {"sales": 1.0, "profit": 50.0}}
    money = {s: dict(whole) for s in ("ODD", "WAS", "EVEN", "BANK")} | {"LOSS": whole | {"profit": None, "profit_why": "loss now"}, "WITHOUT": whole | {"profit": None, "profit_why": "loss now", "np1": 9, "np0": 20}}
    screener.not_compared(money, q, now)
    assert {s: m["profit_why"] for s, m in money.items()} == {"ODD": "not compared", "WAS": "not compared", "EVEN": None, "BANK": None, "LOSS": "loss now", "WITHOUT": "not compared"}
    assert money["ODD"] == whole | {"profit": None, "profit_why": "not compared", "share": None, "share_why": "not compared", "np1": -30, "np0": 6, "exact": {"sales": 1.0, "profit": None}}
    assert money["EVEN"] == whole
    screener.not_compared(money, q, None)


def test_a_share_little_traded_is_told_in_lakh():
    """A052: three lakh rupees a day stood as 0.0, which says that nothing is traded."""
    from src.newlook.figures import screener
    assert [screener.a_day(v) for v in (None, 0, .0304, .004, .096, .1, 2.34, 80.2)] == [None, 0, .0304, .004, .096, .1, 2.3, 80.2]
    piece = cut("screener", "inLakh=v=>", "price=v=>").rstrip().rstrip(",")
    assert said("const " + piece + ";const out=[.0304,.004,.1,2.3,0].map(crores);", [{}], "const R$='Rs ',NA='-',amt=v=>v.toFixed(1);") == [["Rs 3\u00a0lakh", "Rs 1\u00a0lakh", "Rs 0.1 Cr", "Rs 2.3 Cr", "Rs 0.0 Cr"]]


def test_a_share_that_missed_a_day_is_set_against_the_market_of_its_own_days():
    """B100: Industrial & Prudential did not trade on the first day of the month counted: the Screener had it 0.4 ahead, its own page 1.0."""
    import pandas as pd

    from src.newlook.figures import screener
    days = pd.bdate_range("2026-11-02", "2026-12-31")
    index = pd.Series(range(100, 100 + len(days)), days, dtype=float)
    px = pd.DataFrame({"ALL": 10.0, "GAP": 10.0, "LATE": 10.0, "NEW": 10.0}, days)
    px.loc["2026-11-27":"2026-11-30", "GAP"] = None
    px.loc["2026-12-31", "LATE"] = None
    px.loc[:"2026-12-10", "NEW"] = None
    day = days[-1]
    got = screener.own_days(px, index, day, (1,))
    assert sorted(got) == ["GAP", "LATE", "NEW"]
    assert got["GAP"][1] == (index[day] / index["2026-11-26"] - 1) * 100
    assert got["LATE"][1] == (index["2026-12-30"] / index["2026-11-30"] - 1) * 100
    assert got["NEW"][1] != got["NEW"][1]
    assert screener.own_days(px[["ALL"]], index, day, (1, 3)) == {}


def test_words_at_the_edge_of_a_picture_stay_inside():
    """S423, a phone on 7 April 2025 and 4 June 2024: the year 2000 lost its first figure, "0: as on 18 Oct 2021" its first half, and two percentages met."""
    got = said("const VL=()=>'',T=(x,y,t)=>{O.push([t,x]);return''},O=[];" + cut("market", "const years=(", "/* ---------- a chart with dates") + "years(Date.UTC(1999,9,1),Date.UTC(2025,3,7),t=>390*(t-Date.UTC(1999,9,1))/(Date.UTC(2025,3,7)-Date.UTC(1999,9,1)),300,390);const out=O;", [{}])[0]
    assert got[0][0] == 2000 and got[0][1] == 18 and all(b[1] - a[1] >= 46 for a, b in zip(got, got[1:]))
    pick = cut("indices", "[(s?'0: as on ':'0%: as on ')", ",'n',lf?'start':'end')")
    got = said("const B0='2021-10-18',day=()=>'18 Oct 2021',x=()=>at,w=390;const out=" + pick + ";", [dict(s=True, lf=False, at=at) for at in (200, 120, 50)])
    assert got == ["0: as on 18 Oct 2021", "0: 18 Oct 2021", "0"]
    ticks = cut("indices", "M.forEach((t,i)=>{const end=", "}const P=O.map(")
    got = said("let v='';const y=0,R=342,O=[],x=t=>50+t*gap,p0=t=>t+'%',T=(x,y,t,c,a)=>{O.push([t,a]);return''};" + ticks + ";const out=O.slice(-2);", [dict(M=[0, 50, 100, 150, 200, 250], gap=g) for g in (1.08, 1.45)])
    assert got == [[["150%", "middle"], ["200%", "middle"]], [["200%", "middle"], ["250%", "end"]]]


def test_the_words_of_the_sector_map_make_room_for_its_names():
    """3 June 2024 at 390 px: "Finance" and "Textiles" stood on "75 of 100 above their average", and "Construction" went out of the picture (S423)."""
    piece = cut("sectors", "const y75=y(75)", "names.forEach(q=>v+=T(q.at.X2")
    asked = [dict(s=s, L=not s, names=[{"at": {"b": b}}]) for s in (True, False) for b in ([20, 90, 70, 105], [200, 90, 260, 105])]
    before = "let v='';const L0=0,y=()=>100,HALO=()=>'',O=[],T=(x,y,t)=>{O.push(t);return''},hit=(a,b)=>a[0]<b[2]&&a[2]>b[0]&&a[1]<b[3]&&a[3]>b[1];"
    assert said(before + piece + ";const out=O;", asked) == [
        ["75 of 100"], ["their average", "75 of 100 above"], ["75 of 100"], ["75 of 100"]]
    assert "(b[0]<L0-2||b[2]>R0+2?400:0)" in cut("sectors", "function drawMap()", "const over=")       # no crowd is worth a name cut off


def test_a_table_that_opens_later_has_a_name():
    """frame.js names a page's tables once, when it is drawn; those of Data come with a press."""
    script = (PAGES / "data" / "page.js").read_text(encoding="utf-8")
    assert "const K=(h,rows,name)=>`<table aria-label=\"${name}\">" in script and script.count("'All days on which our change is not the exchange’s')") == 1
    assert all(t in script for t in ("'Large moves our rule marked as possible splits')", "'Shares at their lowest allowed price')", "'Our lists as they lie here now')", 'aria-label="The files, one by one"'))


# ── Market ────────────────────────────────────────────────────────

@pytest.mark.parametrize("average, index, say", [
    (0.0, 0.0, "their lead is at its best now, against the average share and against the Nifty 500."),
    (0.0, -2.5, "against the average share their lead is at its best now, against the Nifty 500 2.5% below its best."),
    (-4.0, -2.5, "against the average share their lead is 4.0% below its best, against the Nifty 500 2.5% below its best.")])
def test_the_lead_of_the_strongest_is_not_told_twice(average, index, say):
    """3 June 2024: "against the average share their lead is at its best now, against the Nifty 500 at its best now" (S423)."""
    line = cut("market", "put('strongAnswer',G.part?", "\n").replace("put('strongAnswer',", "const out=(", 1)
    at = cut("market", "at=v=>v>-.05?G.part", ",wa=")
    case = {"G": {"part": True}, "lm": "May", "z": ["d", average, index]}
    assert said(f"const un=v=>Math.abs(v).toFixed(1)+'%',{at};{line}", [case]) == ["Worked out, before costs: " + say]
