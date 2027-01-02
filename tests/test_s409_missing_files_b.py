"""S409: the new pages Market, Indices, Sectors, Guide and Data with a file that is missing, a week old or empty. A page may say less, never something wrong,
and it never stops. Each test takes one file away from made-up data."""
from __future__ import annotations

import json
import re
import subprocess

import numpy as np
import pandas as pd
import pytest

pytestmark = pytest.mark.usefixtures("warnings_heard")           # tests/conftest.py
QUARTERS = "symbol,quarter_end,basis,sales_label,sales,operating_profit,pbt,net_profit,other_income,tax_pct,eps,fetched\n"


# ── the companies' results ────────────────────────────────────────────────────

@pytest.mark.parametrize("held", [None, "", QUARTERS])
def test_without_the_results_no_quarter_is_known_and_nothing_stops(tmp_path, held, caplog):
    from src.newlook.lib import profits
    path = tmp_path / "screener_quarters.csv"
    if held is not None:
        path.write_text(held)
    q = profits.read(path)
    assert len(q) == 0 and profits.quarter_of(q, pd.Timestamp("2026-12-31")) is None
    assert len(profits.growth(q, None)) == 0
    assert len(profits.without_other_income(q)) == 0
    assert q.pivot(index="quarter_end", columns="symbol", values="sales").rolling(4, min_periods=4).sum().empty


def test_results_that_are_here_are_read_as_before(tmp_path):
    from src.newlook.lib import profits
    path = tmp_path / "screener_quarters.csv"
    path.write_text(QUARTERS + "BBB,2026-09-30,c,Sales,10,2,2,1.5,0.1,25,1,2026-10-20\nAAA,2026-09-30,c,Sales,10,2,2,1.5,0.1,25,1,2026-10-20\n")
    assert list(profits.read(path)["symbol"]) == ["AAA", "BBB"]


# ── a small market of made-up prices ──────────────────────────────────────────

DAYS = pd.bdate_range("2008-01-01", "2026-12-31")
DAY, MARKET, BROAD = DAYS[-1], "nifty_total_market", "nifty_500"
SIZES = ("nifty_50", "nifty_next_50", "nifty_midcap_150", "nifty_smallcap_250", "nifty_microcap_250")
KEYS = (MARKET, BROAD, *SIZES, "nifty_100", "nifty_smallcap_100")


def walk(seed: int, n: int = 1, drift: float = .0004, size: float = .012, days=DAYS) -> np.ndarray:
    return 100 * np.exp(np.random.default_rng(seed).normal(drift, size, (len(days), n)).cumsum(axis=0))


@pytest.fixture
def world(tmp_path, monkeypatch):
    """What Market, Indices and Sectors are made from, all of it made up: 150 companies in every index, closes since 2008. A test takes one thing away."""
    from types import SimpleNamespace as NS

    from src.engine import index_universe, indices_page
    from src.loaders import benchmark_store, former_members, nse_classification, nse_long, other_prices, price_limits
    from src.newlook.lib import systems, version
    from src.ui import indices_data
    names = [f"C{i:03d}" for i in range(150)]
    px = pd.DataFrame(walk(1, 150, size=.02), index=DAYS, columns=names)
    close = pd.DataFrame({k: walk(i + 10)[:, 0] for i, k in enumerate(KEYS)}, index=DAYS)
    long = pd.bdate_range("1999-06-01", DAY)
    since_1999 = pd.Series(walk(9, days=long)[:, 0], index=long)
    close[BROAD] = since_1999[DAYS]
    pe = pd.DataFrame({k: 20 + walk(i + 40, drift=0, size=.003)[:, 0] / 50 for i, k in enumerate(KEYS)}, index=DAYS)
    w = NS(tmp=tmp_path, px=px, groups=dict.fromkeys(names, "Healthcare"), nifty500=since_1999, index=indices_page.Frames(close, pe, pe / 8, pe / 20, {k: k for k in KEYS}, dict.fromkeys(KEYS, "Broad market")),
           history={"baseline": {"date": "2021-10-29", "symbols": names}, "changes": []}, asked=[])
    ranking = pd.DataFrame({"Symbol": names, "Company Name": [f"{s} Limited" for s in names], "Rank": range(1, 151), "Rank (-1M)": range(1, 151), "Rank (-3M)": range(1, 151), "CMP": px.iloc[-1].to_numpy(),
                            **dict.fromkeys(["1M Return", "3M Return", "6M Return", "12M Return"], .1), "Max DD 3M": -5.0, "% High": -5.0, "% 50 EMA": 1.0, "Volume": "", "Above 50 EMA": True,
                            "Near 52W High": True, "Market Cap (Cr)": 1000.0, "Data Gap": "", "FFill %": 0})
    monkeypatch.setattr(systems, "all_of", lambda *_: {"total_market": NS(as_of=DAY, deep=w.px, volume=w.px * 0 + 1e6, ranking=ranking, book=pd.DataFrame({"Symbol": names[:20]}))})
    monkeypatch.setattr(indices_data, "frames", lambda: w.index)
    monkeypatch.setattr(benchmark_store, "read", lambda *_: pd.DataFrame({"nifty500": w.nifty500, "nifty50": w.nifty500}))
    monkeypatch.setattr(index_universe, "index_history", lambda key, *_: w.history)
    monkeypatch.setattr(former_members, "load", lambda *_: pd.DataFrame())
    monkeypatch.setattr(nse_long, "load_columns", lambda wanted, start=None: w.px[[c for c in w.px if c in wanted]][:DAYS[-2]])
    monkeypatch.setattr(nse_classification, "fetch_sector_map", lambda *_: w.groups)
    monkeypatch.setattr(other_prices, "series", lambda *_: pd.Series(dtype=float))
    monkeypatch.setattr(price_limits, "study", lambda *_: None)
    monkeypatch.setattr(version, "held", lambda name: tmp_path / name)
    monkeypatch.setattr(version, "long_file", lambda: str(tmp_path))
    breadth = pd.DataFrame({"above_200": 50.0, "above_50": 50.0}, index=DAYS)
    monkeypatch.setattr("src.engine.pit_breadth.load", lambda *_: breadth)
    ends = pd.date_range("2022-03-31", "2026-09-30", freq="QE")
    rows = pd.DataFrame([(s, d, 10.0 + i % 7 + k) for i, s in enumerate(names) for k, d in enumerate(ends)], columns=["symbol", "quarter_end", "pbt"])
    w.quarters = rows.assign(basis="c", sales_label="Sales", sales=100.0, operating_profit=20.0, net_profit=rows["pbt"] * .75, other_income=0.0, tax_pct=25.0, eps=1.0, fetched=DAY)
    monkeypatch.setattr("src.newlook.lib.profits.read", lambda *_: w.quarters)
    monkeypatch.setattr("src.newlook.figures.dashboard.calendar", lambda *_: {})
    monkeypatch.setattr("src.newlook.figures.sectors.cost", lambda *_: {})
    monkeypatch.setattr("src.newlook.figures.indices.middle_cost", lambda *_: None)
    monkeypatch.setattr("src.newlook.lib.index_counts.LISTS", 2000)
    return w


def market(w) -> dict:
    from src.newlook.figures import market as page
    return page.make(None)["data"]


def test_market_with_all_its_files(world):
    """What the tests below take away is there before."""
    d = market(world)
    assert d["index"] and d["wait"]["rows"] and d["profit"] and d["dear"] and d["mine"] and d["windows"]["12"]["beat_the_index_pct"] is not None and d["to"]["market"] == "2026-12-31"


def test_market_without_the_lists_of_members(world):
    world.history = None
    d = market(world)
    assert d["index"] and d["wait"]["rows"] and d["profit"] and d["breadth"]["to"] == "2026-12-31"
    assert all(d[k] is None for k in ("mine", "moved", "since_record", "come", "y2010", "flat", "gap", "earning", "beat_usual")) and d["windows"]["12"] is None
    assert d["small"]["fell"] is None and d["by_year"] == {"rows": [], "pairs": []} and d["sizes"]["above"] == [] and d["quick"]["most_fall"] is None


@pytest.mark.parametrize("held", ["nothing", "a few weeks"])
def test_market_tells_no_record_and_no_usual_day_from_a_few_weeks_of_the_index(world, held, caplog):
    """Without its long part the index file began on 8 December 2026: the page said the index was 2.8% below its record, which was the highest close of
    seventeen days, and that it cost no more than on its middle day."""
    i = world.index
    world.index = None if held == "nothing" else type(i)(i.close[-17:], i.pe[-17:], i.pb[-17:], i.dy[-17:], {}, {})
    d = market(world)
    assert d["index"] is None and d["profit"] is None and d["dear"] is None and d["to"]["market"] is None and d["weights"] is None and d["sizes"]["turns"] is None
    assert d["wait"]["others"] == {} and d["wait"]["rows"] and d["mine"] and d["windows"]["12"]["index_pct"] is None and d["windows"]["12"]["middle_share_pct"] is not None
    assert "index file" in caplog.text


def test_market_without_the_closes_since_1999(world):
    world.nifty500 = world.nifty500[:0]
    d = market(world)
    assert all(d[k] is None for k in ("wait", "year", "falls", "quick", "years_kept", "start", "saving", "loss", "base", "gap", "beside", "signs", "index500"))
    assert d["index"] and d["dear"] and d["mine"] and d["to"]["broad"] is None


def test_the_closes_of_the_nifty_500_go_on_where_their_own_file_stops(world):
    world.nifty500 = world.nifty500[:"2026-12-23"]
    d = market(world)
    assert d["to"]["broad"] == "2026-12-31" and d["index500"]["close"] == round(float(world.index.close[BROAD].iloc[-1]), 2)


def test_market_without_the_list_of_the_sectors_indices(world, monkeypatch):
    from src.engine import sectors_page
    from src.newlook.figures import market as page
    world.groups = dict.fromkeys(world.groups, "Power")

    def gone():
        raise FileNotFoundError("nse_sector_index_map.csv")
    monkeypatch.setattr(sectors_page, "sector_map", gone)
    d = market(world)
    assert d["leads"] is None and d["sectors"]["rows"][0][0] == page.names.sector("Power")


# ── what the pages say then ───────────────────────────────────────────────────

ANY = "const ANY=new Proxy(function(){},{get:(t,k)=>k===Symbol.toPrimitive?()=>'':k==='length'?0:ANY,apply:()=>ANY,set:()=>true}),document=ANY,location={search:'',hash:''},addEventListener=()=>{},history=ANY,matchMedia=()=>({matches:false});"
OWN = """const $=()=>ANY,$$=()=>[],el=()=>ANY,ico=()=>'',phone=matchMedia(),SEEN=[],QUEUE=ANY,seek=ANY,frame=ANY,HALO=()=>'',put=(k,t)=>{T_[k]=t},console={warn(){},error(w,e){throw e}};"""


def written(page: str, figures: dict, last: str, run: str, first: str = "const D=FIGURES.data", clock: str = "") -> dict[str, str]:
    """{place: what the page's own script writes there, without its marks}. `first`, `last`: where the part of the script with the words begins and ends;
    `run`: what starts them. `clock`: the hour it is there, else this machine's own."""
    from tests.test_s388_second_reader import NODE, WORDS, cut
    if NODE is None:
        pytest.skip("node is not installed")
    hour = f"Date.now=()=>Date.parse('{clock}');" if clock else ""
    script = f"{hour}const out=(FIGURES=>{{const T_={{}};{ANY}{WORDS};{{{OWN}{{{cut(page, first, last)};{run}}}}};return T_}})({json.dumps(figures)});process.stdout.write(JSON.stringify(out))"
    done = subprocess.run([NODE, "-"], input=script, capture_output=True, text=True)
    assert done.returncode == 0, done.stderr[-800:]
    told = {k: re.sub(r"<[^>]*>", "", str(v)).replace("\u00a0", " ") for k, v in json.loads(done.stdout).items()}
    assert not (bad := {k: v for k, v in told.items() if re.search(r"\bNaN\b|undefined|\bnull\b", v)}), bad
    return told


def words_of_market(data: dict, *ids: str) -> list[str]:
    told = written("market", {"data": data}, "/* ================= the reader's choices", "words()")
    return [told[k] for k in ids]


def test_what_market_cannot_know_is_said_where_it_would_stand(world):
    head, deep = words_of_market(market(world), "headline", "deepSay")
    assert head.startswith("The Nifty 500") and deep.startswith(("Less", "Deeper", "A usual"))
    world.nifty500 = world.nifty500[:0]
    head, deep, kept, low, above = words_of_market(market(world), "headline", "deepSay", "keptHead", "tenHead", "above")
    assert head == "Not here yet: how old the last record of the Nifty 500 is." and deep.startswith("Not here yet") and kept.startswith("Not here yet") and low.startswith("Not here yet")
    assert above == "Of the 750, 50 in 100 are above their 200-day average; 50 is usual since October 2021."


def test_market_says_the_day_of_an_index_file_that_is_late(world):
    """On the evening of 31 December with the index file of 7 December the weights were "of 31 December" and the twelve months "the last 12"."""
    i = world.index
    world.index = type(i)(i.close[:"2026-12-07"], i.pe[:"2026-12-07"], i.pb, i.dy, {}, {})
    small, dear, day = words_of_market(market(world), "smallSay", "dearAnswer", "dayline")
    assert small.startswith("Over the 12 months to 7 December the Smallcap 250 did") and dear.startswith("On 7 December ")
    assert day.endswith("The index’s own close has not arrived.")


def test_market_says_who_was_in_the_index_is_not_known(world):
    world.history = None
    mine, back, sizes, day = words_of_market(market(world), "mineSay", "backAnswer", "usualAnswer", "dayline")
    assert mine == "Not here yet: the shares’ changes over twelve months." and back == "Not here yet: how many fallen shares came back." and sizes == "Not here yet: who was in the index a year ago."
    assert day.startswith("On 31 December the Nifty Total Market ")


def test_market_says_the_day_of_a_count_of_shares_that_is_late(world, monkeypatch):
    """With the breadth file of 24 December the count "has not been back at 55 since: 54 trading days so far", and was "now lower than on 75 of 100 days"."""
    counted = pd.DataFrame({"above_200": 60.0, "above_50": 50.0}, index=DAYS[:DAYS.get_loc("2026-12-24") + 1])
    counted.loc["2024-01-02":"2024-02-01", "above_200"] = counted.loc["2026-10-08":, "above_200"] = 35.0
    monkeypatch.setattr("src.engine.pit_breadth.load", lambda *_: counted)
    monkeypatch.setattr("src.newlook.lib.share_past.to_day", lambda file, *_: file)          # nor can the day be counted from its prices (S415)
    spell, signs = words_of_market(market(world), "breadthSpell", "sevenSigns")
    assert "has not been back at 55 since: 56 trading days to 24 December. In" in spell and "so far" not in spell
    assert "now" in signs and signs.count("on 24 December ") == 2, signs


def test_market_without_the_file_of_the_strongest_still_tells_the_deep_falls(world):
    answer, deep = words_of_market(market(world), "strongAnswer", "smallHead")
    assert answer == "Not here yet: the monthly file of the strongest shares." and deep.startswith("Small companies have fallen ")


def test_market_tells_no_sector_while_that_of_many_companies_is_not_known(world):
    """Without nse_classification.csv 62 of the 750 of a year ago have no sector: "healthcare 19% (64 companies a year ago)" where there were 73."""
    world.groups = {s: g for s, g in world.groups.items() if s >= "C010"}
    d = market(world)
    assert d["sectors"]["rows"] == [] and d["leads"] is None
    assert words_of_market(d, "sectorAnswer") == ["Not here yet: the sectors."]


def test_market_tells_no_first_day_of_results_from_an_old_calendar(monkeypatch):
    """The calendar of 23 December told 11 January 2027 where 6 January had been announced since."""
    from src.engine import results_calendar
    from src.newlook.figures import market as page
    monkeypatch.setattr(results_calendar, "load", lambda *_: pd.DataFrame({"symbol": ["AAA"], "date": [pd.Timestamp("2027-01-11")], "results": [1], "detail": ["quarter ended December 31, 2026"]}))
    for asked_on, told in (("2026-12-30", "2027-01-11"), ("2026-12-23", None)):
        monkeypatch.setattr(results_calendar, "fetched_on", lambda *_, on=asked_on: pd.Timestamp(on))
        assert page.results_ahead(DAY, pd.Timestamp("2026-09-30")) == told


def test_market_leaves_out_how_long_a_share_was_stuck_when_the_study_has_it_not(world, monkeypatch):
    from src.loaders import price_limits
    monkeypatch.setattr(price_limits, "study", lambda *_: {"one_price": 27, "moved": 61, "to": "2026-12-25", "from": "2016-04-01", "n": 3720, "spells": {}, "worst_day": {}})
    assert words_of_market(market(world), "stuckLasted") == [""]


# ── the list of the indices' names and groups ─────────────────────────────────

def test_without_the_list_of_groups_the_closes_of_the_indices_stand(monkeypatch, tmp_path, caplog):
    """nse_index_groups.csv is read by every page that shows an index: each of them stopped."""
    from src.loaders import nse_indices
    from src.ui import indices_data
    store = pd.DataFrame({"date": DAYS[:3], "key": "nifty_50", "close": [1.0, 2, 3], "pe": 20.0, "pb": 3.0, "div_yield": 1.0})
    monkeypatch.setattr(nse_indices, "read_compact", lambda *_: store)
    monkeypatch.setattr(nse_indices, "GROUPS", tmp_path / "nse_index_groups.csv")
    indices_data._frames.clear()
    held = indices_data.frames()
    indices_data._frames.clear()
    assert list(held.close["nifty_50"]) == [1.0, 2, 3] and held.groups == {} and held.names == {} and "no names and no groups" in caplog.text


# ── Indices ───────────────────────────────────────────────────────────────────

def indices(w) -> dict:
    from src.newlook.figures import indices as page
    return page.make(None)["data"]


def test_indices_with_all_its_files(world):
    d = indices(world)
    assert len(d["list"]) == len(KEYS) and d["mid"] and d["fall"]["since_2000"] and d["ten"] and d["records"]["rows"] and d["hab"]["small"] and d["blind"]


def test_indices_without_the_lists_of_members(world):
    world.history = None
    d = indices(world)
    assert len(d["list"]) == len(KEYS) and d["use"] and d["ten"] and d["mid"] == {} and d["left"] is None and not d["hab"] and d["blind"] == {} and d["season"] is None


def test_indices_without_the_closes_since_1999(world):
    world.nifty500 = world.nifty500[:0]
    d = indices(world)
    assert len(d["list"]) == len(KEYS) and d["mid"] and d["fall"]["since_2000"] is None and d["ten"] is None and d["records"] == {"base": None, "rows": {}} and d["yp"] == [None, None]


def test_indices_without_names_and_groups_is_about_the_sizes_alone(world):
    from src.newlook.figures import indices as page
    world.index.groups.clear()
    world.index.names.clear()
    d = indices(world)
    assert {r[1] for r in d["list"]} <= {page.ic.plain_name(n) for n in page.KNOWN.values()} and len(d["list"]) == len(set(KEYS) & set(page.KNOWN)) and d["six"]["Nifty 50"]["now"][0] is not None


# ── Sectors ───────────────────────────────────────────────────────────────────

def sectors(w) -> dict:
    from src.newlook.figures import sectors as page
    return page.make(None)["data"]


FILES = {"reference/nse_classification.csv": ["Symbol,Industry", *(f"C{i:03d},Hospitals" for i in range(150))], "nse_market_caps.csv": ["Symbol,MarketCap", *(f"C{i:03d},1e10" for i in range(150))],
         "reference/nse_sector_index_map.csv": ["sector,index_key,role", "Healthcare,nifty_100,headline"], "reference/nse_finer_index_stocks.csv": ["level,index_key,labels", "NSE_Industry,nifty_100,Hospitals"],
         "reference/nse/equity_l.csv": ["SYMBOL,NAME OF COMPANY", *(f"C{i:03d},C{i:03d} Limited" for i in range(150))]}


@pytest.fixture
def files(world):
    """The small files of Sectors, in the folder of the made-up market."""
    for name, rows in FILES.items():
        (world.tmp / name).parent.mkdir(parents=True, exist_ok=True)
        (world.tmp / name).write_text("\n".join(rows) + "\n")
    return world


def test_sectors_with_all_its_files(files):
    d = sectors(files)
    assert d["g"]["sector"]["Healthcare"]["n"] == 150 and d["g"]["industry"]["Hospitals"]["sp"]["6"] and d["ix"]["nifty_100"][10] and d["equal"] and d["falls"] and d["to"] == "2026-12-31"


@pytest.mark.parametrize("how", ["missing", "empty"])
@pytest.mark.parametrize("name", FILES)
def test_sectors_without_one_of_its_small_files(files, name, how, caplog):
    path = files.tmp / name
    path.unlink() if how == "missing" else path.write_text(FILES[name][0] + "\n")
    d = sectors(files)
    assert d["g"]["sector"]["Healthcare"]["sp"]["6"] and path.name in caplog.text
    assert (d["ix"] == {}) == (name == "reference/nse_sector_index_map.csv") and (d["g"]["industry"] == {}) == (name == "reference/nse_classification.csv")


def test_sectors_without_the_lists_of_members_tells_todays_companies_alone(files):
    files.history = None
    d = sectors(files)
    one = d["g"]["sector"]["Healthcare"]
    assert one["n"] == 150 and one["sp"] == {"1": None, "3": None, "6": None, "12": None} and one["yr"] == [] and d["equal"] is None and d["lift"] is None and d["tells"] is None and d["all"]["mid"]["6"] is None


@pytest.mark.parametrize("held", ["nothing", "a few weeks"])
def test_sectors_without_the_long_part_of_the_index_file(files, held):
    i = files.index
    files.index = None if held == "nothing" else type(i)(i.close[-17:], i.pe[-17:], i.pb[-17:], i.dy[-17:], {}, {})
    d = sectors(files)
    assert d["g"]["sector"]["Healthcare"]["sp"]["6"] and d["to"] is None and d["ix"] == {} and d["falls"] == {} and d["equal"] is None and d["lift"] is None


def test_sectors_without_the_closes_since_1999(files):
    files.nifty500 = files.nifty500[:0]
    d = sectors(files)
    assert d["g"]["sector"]["Healthcare"]["sp"]["6"] and d["record"] is None and d["pf"] == {}


# ── Data ──────────────────────────────────────────────────────────────────────

def data_page(**other) -> dict[str, str]:
    """What the Data page's folds and its table of ages say, of made-up figures with `other` in their place."""
    names = {"n": [["AAA", "Alpha"], ["BBB", "Beta"]], "l": [], **dict.fromkeys(("two", "gone", "full", "nick", "on"), []), **dict.fromkeys(("oc", "nc", "now"), {})}
    d = {"to": "2026-12-31", "sizes": [2, 0, 0], "in": 2, "missing": [], "hol": [], "part": 0, "of": [2, 0, 0], "last10": ["2026-12-30", "2026-12-31"], "co": [["AAA", 1, 0, 10.0], ["BBB", 2, 0, 20.0]],
         "same": {"held": 2, "not": [], "to": "2026-12-31"}, "ch": [], "share_days": 1000, "rows": [], "checked": "2026-12-31", "events": [["2026-09-11", "AAA", -50.1, 1, 0]], "rule_now": 0, "since97": 0,
         "examples": [["AAA", ""]], "faults": {"div": [], "high": [], "tally": [[0, 0, 2, 2], [0, 0, 0, 0], [0, 0, 0, 0]], "two": [], "apart": None}, "held": [], "shown": {}, "left_in": [],
         "files": [["NSE index closes", "daily", "Each evening", 0, "2026-12-31", "Market"]], "lists": {"n": 2, "at": "2027-01-01T03:01", "failed": None, "out": []},
         "pay": {"n": 1, "over3": 0, "to": "2026-12-31", "one": ["AAA", 14.5, -22.9, -26.5]}, "ages": {"looked": "2026-12-31", "quarter": "2026-09-30", "results": 2, "base": "2026-09-30"},
         "history": {"first": "2008-01-01", "gone": 180, "failed": 94, "bought": [], "in_2010": 790, "in_2010_on": "2010-01-04", "of_today_in_2010": 263, "members": 500, "lines": {"d": [], "m": [], "t": [], "rates": [10, 15, 12]}},
         "elsewhere": [0, []], "halves": [], "again": None, "codes": 0, "stuck": [], "began": {"later": 1, "year": 0, "n500": "1999-06-07", "market": "2021-10-14", "m750": "2021-10-29", "m1000": None, "m500": "2009-12-31"}, **other}
    # the figures end on 31 December: by the real clock the page says, rightly, that later prices have not come
    return written("data", {"D": d, "NAMES": names}, "const TWO2=", "folds1();age();known()", "const D=FIGURES.D", "2026-12-31T21:00:00+05:30")


def test_data_with_all_its_files():
    told = data_page()
    assert told["steps"].startswith("No price needs such a correction now. 1 looked like a split") and "1 of the 2 paid in 12 months" in told["div"] and "begins on 14 October 2021." in told["begin"]
    assert told["failedw"] == "Counted with today’s members the past looks better than it was, mostly because they are in it for having grown. Leaving out the failed ones adds about 2 points a year." and "Only 263 of today’s 500 traded then." in told["failedn"]


def test_data_says_what_it_cannot_know():
    told = data_page(events=None, pay={"n": 0, "over3": 0, "to": None, "one": None}, ages={"looked": None, "quarter": None, "results": 0, "base": "2026-09-30"},
                     began={"later": 1, "year": 0, "n500": None, "market": None, "m750": None, "m1000": None, "m500": None},
                     history={"first": "2008-01-01", "gone": 180, "failed": 94, "bought": [], "in_2010": 790, "in_2010_on": "2010-01-04", "of_today_in_2010": 0, "members": 0, "lines": None})
    assert told["steps"] == "The steps it took out are not here yet." and told["div"].endswith("What each share paid is not here yet.") and "0 of" not in told["div"]
    assert told["begink"] == "Single shares from 1 January 2008."
    assert told["begin"].startswith("When the Nifty Total Market, the market on every page, begins is not here yet. Who was in the index in earlier years is not here yet.")
    assert told["failedw"] == "" and "0 of" not in told["failedn"]


def test_data_stands_without_the_list_of_steps(tmp_path, caplog):
    from src.newlook.figures import data
    assert data.steps_marked(str(tmp_path / "corporate_actions_log.json")) is None and "not read" in caplog.text
    (tmp_path / "log.json").write_text('{"events": {"a": {"symbol": "AAA"}}}')
    assert data.steps_marked(str(tmp_path / "log.json")) == [{"symbol": "AAA"}]


# ── Guide ─────────────────────────────────────────────────────────────────────

def past_of_the_guide(monkeypatch, tmp_path, history: dict, h500: dict) -> dict:
    """guide_counts.asked() over 30 made-up shares since 2007, its counting of places replaced by one that notes what it is asked."""
    from src.core import disk_memo
    from src.newlook.lib import guide_counts, past_prices, version
    days = pd.bdate_range("2007-01-01", "2026-12-31")
    own = pd.DataFrame(walk(3, 30, days=days), index=days, columns=[f"C{i:02d}" for i in range(30)])
    monkeypatch.setattr(disk_memo, "get", lambda name, key, build, **_: build())
    monkeypatch.setattr(version, "held", lambda name: tmp_path / name)
    monkeypatch.setattr(version, "long_file", lambda: "1")
    monkeypatch.setattr(past_prices, "daily", lambda *_, **__: (own, days[-1]))
    return guide_counts.asked(own, history, h500)


@pytest.mark.filterwarnings("ignore:All-NaN slice")          # thirty made-up shares have no middle of the list
def test_the_guide_counts_nothing_of_past_months_without_the_lists_of_members(monkeypatch, tmp_path, caplog):
    """Without membership_history.json every share held would have been a member at any time."""
    every = {"baseline": {"date": "2007-01-01", "symbols": [f"C{i:02d}" for i in range(30)]}, "changes": []}
    assert past_of_the_guide(monkeypatch, tmp_path, {}, {}) == {} and "membership_history.json" in caplog.text
    past = past_of_the_guide(monkeypatch, tmp_path, every, {})
    assert past["next_month"][0]["months"] == 61 and past["hard"] == []
    assert [m for m, _ in past_of_the_guide(monkeypatch, tmp_path, every, every)["hard"]] == ["2008-10", "2020-03"]


def test_the_guide_sets_no_two_indices_side_by_side_when_one_is_not_here():
    from src.newlook.figures import guide
    days = pd.bdate_range("2021-10-14", "2026-12-31")
    market = pd.Series(np.linspace(100, 200, len(days)), index=days)
    assert guide.two_indices(market, market)["from"] == 2022
    assert guide.two_indices(market, market[:0]) is None and guide.two_indices(market[:0], market) is None and guide.two_indices(market, market["2023-01-01":]) is None


# ── the files of prices that are fetched each night ───────────────────────────

def without_the_long_file(monkeypatch) -> None:
    from src.loaders import nse_long
    monkeypatch.setattr(nse_long, "load_columns", lambda *_, **__: None)


def test_market_without_the_exchanges_long_file_counts_no_former_member(world, monkeypatch):
    """A company that left the list has no price then: the page told "of 578 in the Nifty Total Market on 26 September 2024" and a middle fall of 15% for 21%."""
    full = market(world)
    without_the_long_file(monkeypatch)
    d = market(world)
    assert full["since_record"] and d["since_record"] is None and d["earning"]["rows"] and d["earning"]["fifths"] is None and d["index"] == full["index"] and d["mine"]


def test_market_keeps_every_trading_day_when_its_own_prices_are_of_week_ends():
    from src.newlook.figures import market as page
    days = pd.bdate_range("2026-01-01", "2026-12-31")
    weekly = days[(days.day_of_week == 4) | (days >= "2026-11-02")]
    assert list(page.trading_days(weekly, days, None)) == list(days) and list(page.trading_days(weekly, days, days[-1])) == list(weekly)
    assert page.trading_days(weekly, days[:-3], None)[-1] == days[-1]


def test_sectors_sets_no_price_beside_the_profit_without_the_exchanges_long_file(files, monkeypatch):
    full = sectors(files)
    without_the_long_file(monkeypatch)
    d = sectors(files)
    assert full["pf"] and d["pf"] == {} and d["back"] == {} and d["record"] == full["record"] and d["g"]["sector"]["Healthcare"]["sp"]["6"]


def test_sectors_says_price_and_profit_are_not_here():
    """It said "prices rose in none"."""
    from tests.test_s388_second_reader import cut, said
    of = cut("sectors", "{const F=HELD.pf,R=Object.keys(F),less", ",\n /* the past */")
    before = "const T_={},put=(k,t)=>{T_[k]=String(t).replace(/<[^>]*>/g,'').replace(/\\u00a0/g,' ')},mthOf=s=>MON[+s.slice(5,7)-1]+' '+s.slice(0,4),full=s=>longDay(s)+' '+s.slice(0,4);"
    told = said(f"(()=>{of})();const out=T_", [{"HELD": {"pf": {}, "record": "2024-09-26", "dear": None, "quarters": None}}, {"HELD": {"pf": {}, "record": None}}], before)
    assert told[0]["profh2"] == "Price and profit since September 2024: not here yet" and told[0]["record"] == "26 September 2024." and told[0]["fourq"] and told[1]["record"].endswith("not here yet.")
    assert "put('rosein','');put('rosewho','');throw" in cut("sectors", "part('c-prof'", "const rose=")


def test_the_guide_counts_no_young_share_without_the_exchanges_long_file(monkeypatch):
    from src.loaders import nse_long
    from src.newlook.figures import guide
    days = pd.bdate_range("2024-01-01", "2026-12-31")
    held = pd.DataFrame({"OLD": 1.0, "NEW": 1.0}, index=days)
    monkeypatch.setattr(nse_long, "load_columns", lambda *_, **__: held.assign(NEW=held["NEW"].where(held.index >= "2026-04-20")))
    assert guide.young(held, days[-1]) == 1
    without_the_long_file(monkeypatch)
    assert guide.young(held, days[-1]) is None


@pytest.mark.parametrize("sure", [True, False])
def test_the_guide_counts_no_sale_of_other_trades(sure):
    """The trades are worked out on the exchange's own closes, the lists of members and the kept months. Without the closes 27 of 64 had risen, not 24; without the
    lists 29 of 67; without the kept months "live, 37 of 88"."""
    from types import SimpleNamespace as NS

    from src.newlook.figures import guide
    closed = pd.DataFrame({"Status": "Closed", "Entry Date": ["01 Jul 2026", "01 Oct 2026"], "Exit Date": ["31 Jul 2026", "30 Nov 2026"], "Return %": [5.0, -2.0]})
    book = pd.DataFrame({"Action": "BUY", "Period Start": ["2026-06-01", "2026-07-01", "2026-08-01", "2026-09-01"]})
    y = NS(ledger={"months": {"2026-07": {"origin": "recounted"}}}, record={"closed_trades": closed, "tradebook": book}, series=NS(table=pd.DataFrame({"Return since Entry %": [1.0, -1.0]})))
    s = guide.sold(y, sure)
    assert [s[k] for k in ("w", "live", "mixed")] == ([[1, 1], [0, 1], [0, 0]] if sure else [None] * 3) and bool(s["check"]) == sure and s["up"] == 1 and s["within_a_year"]


def test_data_asks_the_exchanges_file_which_steps_were_real():
    from src.newlook.lib import data_checks
    marked, held = [{"date": "2026-12-30", "symbol": "AAA", "move": -.5, "kind": "split/bonus"}], pd.DataFrame({"AAA": [100.0, 50.0]}, index=pd.to_datetime(["2026-12-29", "2026-12-30"]))
    assert data_checks.steps_taken_out(marked, held, {})[0][4] == 1 and data_checks.steps_taken_out(marked, held[:0], {})[0][4] is None


def test_data_finds_no_fault_only_where_it_could_look():
    """Without the exchange's own daily file the page said "No fault is known" over three faults that touch 195 shares."""
    blind = {"div": [], "high": [], "tally": [[0, 0, 0, 0]] * 3, "two": [], "apart": None}
    looked = {**blind, "tally": [[0, 0, 2, 2], [0, 0, 0, 0], [0, 0, 0, 0]]}
    told = [data_page(same={"held": 0, "not": [], "to": None}, faults=f)["h1"] for f in (looked, blind)]
    assert told[0].endswith("No fault is known in today’s figures.") and told[1].endswith("Faults could not be looked for.")


def test_data_says_what_it_cannot_know_without_the_exchanges_file():
    row = ["2026-11-20", "AAA", "", 0, 0, 0, 0, 0, "split", 0]
    told = data_page(ch=[row], events=[["2026-09-11", "AAA", -50.1, 1, None]], began={"later": None, "year": None, "n500": "1999-06-07", "market": "2021-10-14", "m750": "2021-10-29", "m1000": None, "m500": "2009-12-31"})
    assert told["allk"] == "Since November 2026; the older ones are not here yet." and "how many were real is not here yet" in told["stepk"] and "corrected" not in told["steps"]
    assert "began after 2021" not in told["begin"] and "began after 2021" in data_page()["begin"]


def test_the_script_of_sectors_stands_without_the_falls_of_its_indices():
    """Its eighth line asked for the first day of the Nifty 500: without the index file nothing of the page was written."""
    from tests.test_s388_second_reader import cut, said
    first = cut("sectors", "OLDEST=", ",nextDay=")
    assert said(f"const {first},out=OLDEST===undefined?'':OLDEST", [{"HELD": {"falls": {}}}, {"HELD": {"falls": {"Nifty 500": {"start": "2012-02-01"}}}}]) == ["", "2012-02-01"]


def test_the_guide_tells_no_live_record_without_the_kept_months(monkeypatch, caplog):
    """It counted "live since 1 December" and 2.6% lost, for 30 September and 2.7% gained."""
    from types import SimpleNamespace as NS

    from src.newlook.figures import guide
    monkeypatch.setattr(guide.bf, "line", lambda *_: [["2026-09-30", 100, 100, 100]])
    assert guide.live_line(NS(ledger={"months": {"2026-09": {"origin": "recounted"}, "2026-10": {"origin": "recorded"}}}), None) and not caplog.text
    assert guide.live_line(NS(ledger={}), None) == [] and "kept months" in caplog.text


def test_the_guide_counts_the_listed_shares_only_with_the_exchanges_list():
    """Without it the 1,467 ranked ones were "every share"."""
    from src.newlook.figures import guide
    ranked = {"a": {"X"}, "b": {"X", "Y"}, "c": {"Z"}}
    assert guide.every_listed([["V", "Vee"]], ranked) == 4 and guide.every_listed([], ranked) is None and guide.every_listed([["V", "Vee"]], {"a": {"X"}}) is None


def test_nothing_is_counted_of_trades_worked_out_without_the_closes_or_the_lists_of_members(monkeypatch):
    """Data told October "worked out again" as -3.84% without the lists of members and -3.99% without the closes, for -4.02%."""
    from src.loaders import nse_prices
    from src.newlook.lib import past_prices
    monkeypatch.setattr(nse_prices, "load", lambda *_: {"closes": 1})
    assert past_prices.trades_as_recorded({"baseline": {}}) and not past_prices.trades_as_recorded(None)
    monkeypatch.setattr(nse_prices, "load", lambda *_: None)
    assert not past_prices.trades_as_recorded({"baseline": {}})


# ── what Indices says then ────────────────────────────────────────────────────

PUT = "const T_={},put=(k,t)=>{T_[k]=String(t).replace(/<[^>]*>/g,'').replace(/\\u00a0/g,' ')},mthOf=s=>MON[+s.slice(5,7)-1]+' '+s.slice(0,4),full=s=>longDay(s)+' '+s.slice(0,4);"


def test_indices_tells_no_fall_and_no_rule_since_2000_without_the_closes_since_1999():
    """"Since 2000, crashes included, it is about 0% for the Nifty 500" stood there, for 15%."""
    from tests.test_s388_second_reader import cut, said
    fall = cut("indices", "{const F=HELD.fall,z=", ",\n ()=>{const T=HELD.ten")
    ten = cut("indices", "{const T=HELD.ten;", ",\n ()=>{put('agesline'")
    held = {"last_whole": 2026, "yrs": {"Nifty 500": {}}, "fall": {"same": {"Nifty 50": -11, "Smallcap 250": -15, "Microcap 250": -17}, "since_2000": None}, "ten": None}
    told = said(f"(()=>{fall})();(()=>{ten})();const out=T_", [{"HELD": held}, {"HELD": {**held, "fall": {**held["fall"], "since_2000": -15.2}}}], PUT)
    assert told[0]["usual"].endswith("17.0% for the Microcap 250.") and told[1]["usual"].endswith("Since 2000, crashes included, it was about 15% for the Nifty 500.")
    assert told[0]["tenline"] == "what the average of ten months gave is not here yet."


def test_indices_names_market_only_beside_what_it_tells_of_a_years_profit():
    """"One quarter, our count. (Market)." stood there."""
    from tests.test_s388_second_reader import PAGES, cut, said
    piece = cut("indices", "{const GR={'-1':", "\n")
    before = PUT + "const E=[{}],document={querySelectorAll:()=>E},YEAR='2026',NOW='2026-12-31',side=v=>Math.sign(v),ofOne=(w,v)=>w[side(v)];"
    told = said(f"{piece};const out=E[0].innerHTML", [{"HELD": {"yp": [None, None], "records": {"base": None}}}, {"HELD": {"yp": [10.0, 22.0], "records": {"base": "2024-09-26"}}}], before)
    assert told[0] == "" and told[1].endswith('in the 27 months since September 2024 (<a href="market#profit">Market</a>).')
    assert (PAGES / "indices" / "page.html").read_text(encoding="utf-8").count('One quarter, our count. <span class="yp"></span></p>') == 2


@pytest.mark.parametrize("counted, told", [(120, True), (110, False)])
def test_indices_tells_what_the_middle_company_costs_only_when_nearly_all_are_counted(monkeypatch, caplog, counted, told):
    """Without the companies' trades 76 of 750 were left out, most of them dear or at a loss: 36 times for 38."""
    from types import SimpleNamespace as NS

    from src.newlook.figures import indices as page
    names = [f"C{i:03d}" for i in range(120)]
    cost = pd.Series(np.linspace(10, 60, 120), index=names).where(np.arange(120) < counted)
    rows = pd.DataFrame({"business_a_share": 100 / cost, "price": 100.0, "why_without": ""}, index=names)
    monkeypatch.setattr(page, "last_close", lambda *_: pd.Series(100.0, index=names))
    monkeypatch.setattr(page.price_to_profit, "site_inputs", lambda *_: NS(shares_now=pd.Series(1e6, index=names), price=pd.Series(100.0, index=names)))
    monkeypatch.setattr(page.price_to_profit, "table", lambda *_: rows)
    monkeypatch.setattr(page.price_to_profit, "first_count", lambda *_: cost)
    monkeypatch.setattr(page.price_to_profit, "middle", lambda *_: 35.0)
    got = page.middle_cost(NS(deep=pd.DataFrame(1.0, index=DAYS[-2:], columns=names)), set(names), DAY)
    assert (got is not None) == told and ("not told" in caplog.text) == (not told) and (not told or got["n"] == 120)


# ── Sectors: the companies that left ──────────────────────────────────────────

def test_sectors_tells_no_year_while_the_sector_of_those_that_left_is_not_known(files, caplog):
    """Without nse_classification.csv healthcare had risen 9.3% in six months, for 10.8%, over 690 companies for 749."""
    for s in list(files.groups)[:10]:
        del files.groups[s]
    d = sectors(files)
    assert d["g"]["sector"]["Healthcare"]["sp"]["6"] is None and d["tells"] is None and d["pf"] == {} and d["g"]["sector"]["Healthcare"]["up"][0][1] == 140
    assert "the sector of 10 of 150" in caplog.text


@pytest.mark.parametrize("held", [True, False])
def test_sectors_tells_no_change_by_value_while_the_value_of_those_that_left_is_not_known(files, monkeypatch, held):
    """Without nse_market_caps.csv 15 of 18 sectors had done better by value than their middle company, for 13."""
    from src.newlook.lib import systems
    tm = systems.all_of()["total_market"]
    tm.ranking = tm.ranking[10:]
    monkeypatch.setattr(systems, "all_of", lambda *_: {"total_market": tm})
    if not held:
        (files.tmp / "nse_market_caps.csv").unlink()
    big = sectors(files)["g"]["sector"]["Healthcare"]["big"]
    assert big[1] is not None and (big[2] is not None) == held and (big[4] is not None) == held


def test_the_script_of_sectors_stands_when_nobody_knows_who_was_in_a_sector():
    """Its list of sectors was sorted by a lead that is not known without membership_history.json: the page stopped at its head."""
    from tests.test_s388_second_reader import cut, said
    piece = cut("sectors", "const ranked=l=>", "/* whole points") + cut("sectors", "const K=ranked", "/* without the lists") + cut("sectors", "const LEADS=", "if(!LEADS)")
    one = lambda lead: {"sector": {k: {"n": 20, "sp": {"6": None if lead is None else [v, v]}} for k, v in (("A", 1), ("B", lead))}, "industry": {}}  # noqa: E731
    assert said(piece + "const out=[K,LEADS]", [{"G": one(None)}, {"G": one(5)}]) == [[["A", "B"], False], [["B", "A"], True]]


def test_sectors_tells_nothing_of_indices_it_does_not_have():
    """Without the long part of the index file: "The exchange's sector indices since –", "None began later", "0 of the exchange's 0 sector indices"."""
    from tests.test_s388_second_reader import cut, said
    of = cut("sectors", "{const M=HELD.months,m=MON[+M.at(-1)", ",\n ()=>{put('agesline'")
    before = PUT + "const MONTHEND=true,P={textContent:''},$=()=>({closest:()=>P});"
    held = {"months": ["2025-12-31", "2026-12-31"], "falls": {}}
    assert said(f"(()=>{of})();const out=[P.textContent,T_.later4]", [{"HELD": held}, {"HELD": {**held, "falls": {"Media": {"start": "2013-01-01"}}}}], before) == [["Not here yet.", "None"], ["", "One"]]
    young = cut("sectors", "const nI=", "\n")
    assert said(f"{young};const out=T_.young", [{"Y": [], "HELD": {"ix": {}}}, {"Y": [1], "HELD": {"ix": {"a": 1, "b": 2}}}], PUT) == [
        "The exchange’s sector indices are not here yet. What “lead”, “breadth” and “place” mean here.", "1 of the exchange’s 2 sector indices are younger than twelve months. What “lead”, “breadth” and “place” mean here."]


def test_an_index_without_its_name_is_read_by_its_key():
    """Without nse_index_groups.csv a list of Sectors named "nifty_capital_goods"."""
    from src.newlook.lib.index_counts import plain_name
    assert [plain_name(k) for k in ("nifty_capital_goods", "nifty_it", "nifty500_healthcare", "nifty_healthcare_index", "nifty_financial_services_25_50")] == [
        "Capital Goods", "IT", "Nifty 500 Healthcare", "Healthcare", "Financial Services 25 50"]
    assert plain_name("Nifty 50") == "Nifty 50" and plain_name("NIFTY500 Value 50") == "Nifty 500 Value 50"


def test_sectors_says_the_exchange_keeps_no_index_only_when_it_has_its_list():
    """Without nse_sector_index_map.csv, or the finer list for the industries, each opened row said "The exchange keeps no index of just these companies"."""
    from tests.test_s388_second_reader import cut, said
    piece = cut("sectors", "const ixWords=", "const a=ix[5]") + "};const out=['sector','industry'].map(l=>ixWords({},null,0,l).includes('keeps no index'))"
    row = ["Bank", "2012-02-21", 1, 1, 1, 1, 1, 1, True, "Financial Services"]
    assert said(piece, [{"HELD": {"ix": {}}}, {"HELD": {"ix": {"nifty_bank": [*row, None]}}}, {"HELD": {"ix": {"nifty_bank": [*row, "Banks"]}}}]) == [[False, False], [True, False], [True, True]]


def test_indices_counts_no_record_without_the_day_of_the_markets_top():
    from tests.test_s388_second_reader import cut, said
    of = cut("indices", "{const k=REC.filter(", "},\n") + "}"
    rest = {"REC": [{"k": "m", "rec": "2024-09-27", "c": 1.0}], "BY": {}, "MKT": "m"}
    told = said(f"(()=>{of})();const out=T_.records", [{"B0": None, **rest}, {"B0": "2024-09-26", **rest}], PUT)
    assert told[0] == "Which indices have set a record since the market’s top is not here yet." and told[1].startswith("All of 1 indices have set a record since the market’s top of 26 September 2024")


def test_sectors_stands_when_the_list_cannot_be_made(files, monkeypatch, caplog):
    """Without nse_tv_classification.csv the list's own sectors are not known, and the page stopped for a mark beside twenty shares."""
    from types import SimpleNamespace as NS

    from src.newlook.figures import sectors as page
    from src.newlook.lib import systems
    assert len(sectors(files)["twenty"]) == 20

    class NoList(NS):
        @property
        def book(self):
            raise FileNotFoundError("nse_tv_classification.csv")
    tm = systems.all_of(None, "total_market")["total_market"]
    monkeypatch.setattr(systems, "all_of", lambda *_: {"total_market": NoList(**{k: v for k, v in vars(tm).items() if k != "book"})})
    assert sectors(files)["twenty"] is None and "the list could not be made" in caplog.text
    assert page.on_the_list(tm) == [f"C{i:03d}" for i in range(20)]
    from tests.test_s388_second_reader import cut, said
    row = "const out=" + cut("sectors", "!HELD.twenty?", "]])}<p class")
    assert said(row, [{"HELD": {"twenty": t}, "TW": {}, "x": "A"} for t in (None,)]) == ["the portfolio is not here yet"]
    assert said("const TW=new Set(HELD.twenty);" + row, [{"HELD": {"twenty": t}, "x": "A"} for t in (["A"], ["B"])]) == ["it is in the portfolio", ""]
