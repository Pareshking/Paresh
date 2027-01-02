"""S372: the list bought from the Nifty 1000 stands beside NSE's own Nifty 1000 from 1 January 2027, and beside the Nifty Total Market until then.

The closes to 31 December 2026 are NSE's own (data/); the evenings of January and March 2027 are played with made-up closes, in which the Total Market
rises by half a per cent a session and the Nifty 1000 falls by 0.7, so that a figure measured on the wrong one shows. The list is made up too.
The sentences are cut out of the pages' own scripts and run as they stand there."""
from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace as NS

import re
import numpy as np
import pandas as pd
import pytest

from src.engine import nifty1000_backfill
from src.newlook.figures import actions, dashboard, portfolio
from src.newlook.lib import book_figures as bf
from src.newlook.lib import record, yardstick
from tests.test_s388_second_reader import cut, said

T = pd.Timestamp
ROOT = Path(__file__).resolve().parents[1]
END, NEW = T("2026-12-31"), pd.DatetimeIndex([d for d in pd.bdate_range("2027-01-01", "2027-03-16") if d != T("2027-01-26")])
FIRST_WEEK, CHECK, MARCH = T("2027-01-06"), T("2027-01-28"), T("2027-03-16")
DAILY = {"nifty_total_market": 1.005, "nifty_1000": .993, "nifty_microcap_250": 1.002}
MOM = dict.fromkeys(bf.MOMENTUM, pd.Series([1.0, 1.0], index=pd.DatetimeIndex(["2026-01-01", "2027-12-31"])))       # the five momentum indices stand still
LINE = "To 31\u00a0December against the Nifty Total Market, since then against the Nifty 1000."


@pytest.fixture(scope="module")
def nse() -> pd.DataFrame:
    """NSE's closes to 31 December 2026, and the made-up ones after it."""
    from src.loaders import nse_indices
    store = nse_indices.read_compact()
    real = store[store["key"].isin(DAILY) & (store["date"] <= END)].pivot(index="date", columns="key", values="close").sort_index()
    return pd.concat([real, pd.DataFrame({k: [real[k][END] * v ** i for i in range(1, len(NEW) + 1)] for k, v in DAILY.items()}, index=NEW)])


def a_list(day: pd.Timestamp, began: str = "2026-11-02"):
    """A list live since 2 November that falls a little every day, November recorded, as the Nifty 1000 list is."""
    days = pd.DatetimeIndex([*[d for d in pd.bdate_range("2026-10-26", END) if d not in (T("2026-11-10"), T("2026-11-24"), T("2026-12-25"))], *NEW])
    days = days[days <= day]
    eq = pd.Series(np.linspace(100, 90, len(days)), index=days)[began:]
    return NS(as_of=day, deep=pd.DataFrame({"A": 1.0}, index=days), series=NS(equity=eq), emptied=None,
              ledger={"months": {began[:7]: {"strategy": .05, "benchmark": .09, "origin": "recorded", "finalized_on": "2026-12-01"}}})


def by_hand(s: pd.Series, a, b) -> float:
    return (s[T(b)] / s[T(a)] - 1) * 100


# ── the yardstick itself ──────────────────────────────────────────────────────

@pytest.mark.parametrize("day", ["2026-11-20", "2026-12-30", "2026-12-31"])
def test_to_31_december_nothing_changes(nse, day):
    of = yardstick.of("nifty_1000", nse[:day], T(day))
    assert of.levels.equals(nse["nifty_total_market"].dropna()[:day]) and of.words(T("2026-11-02")) == {"index": "Nifty Total Market"}


def test_31_december_is_what_the_page_said_that_evening(nse):
    """Since 2 November +6.0%, in December -3.1%: the site's own figures of 31 December 2026, and NSE's closes by hand (12,554.75 and 13,313.80)."""
    of = yardstick.of("nifty_1000", nse[:END], END)
    rows = bf.results(a_list(END), of.levels, MOM)
    assert [r["b"] for r in rows if r["k"] == "since" or r["l"] == "December"] == [6.0, -3.1]
    assert round((13313.80 / 12554.75 - 1) * 100, 1) == 6.0


@pytest.mark.parametrize("day", [T("2027-01-01"), FIRST_WEEK, CHECK, MARCH])
def test_each_span_reads_its_own_index(nse, day):
    of, market, own = yardstick.of("nifty_1000", nse[:day], day), nse["nifty_total_market"], nse["nifty_1000"]
    got = lambda a, b: record.grown(of.levels, T(a), T(b))  # noqa: E731
    assert got("2026-11-02", END) == pytest.approx(by_hand(market, "2026-11-02", END))              # a span that ends by 31 December: the old one
    assert got(END, day) == pytest.approx(by_hand(own, END, day)) and got(END, day) < 0             # one that begins there: the Nifty 1000 alone
    last = [d for d in (END, *NEW) if d < day][-1]
    assert got(last, day) == pytest.approx(-.7)                                                      # a day's change in January
    joined = (1 + by_hand(market, "2026-11-02", END) / 100) * (1 + by_hand(own, END, day) / 100) * 100 - 100
    assert got("2026-11-02", day) == pytest.approx(joined)                                           # both, linked at the close of 31 December
    assert of.words(T("2026-11-02")) == {"index": "Nifty 1000", "joined": ["2026-12-31", "Nifty Total Market", LINE]}
    assert of.words(END) == of.words(NEW[0]) == {"index": "Nifty 1000"}


def test_the_other_two_lists_keep_their_index(nse):
    for k, code, title in (("total_market", "nifty_total_market", "Nifty Total Market"), ("smaller_companies", "nifty_microcap_250", "Nifty Microcap 250")):
        of = yardstick.of(k, nse[:CHECK], CHECK)
        assert of.levels.equals(nse[code].dropna()[:CHECK]) and of.words(T("2026-10-01")) == {"index": title}


def test_a_year_later_the_line_names_the_year(nse):
    line = lambda day: yardstick.Yardstick(nse["nifty_1000"], "Nifty 1000", T(day), True).words(T("2026-11-02"))["joined"][2]  # noqa: E731
    assert line("2027-10-29") == LINE and line("2027-12-31") == LINE.replace("December", "December 2026")


# ── what the pages make of it ─────────────────────────────────────────────────

def test_the_dashboards_table_and_line_on_the_evening_of_the_check(nse):
    of, y = yardstick.of("nifty_1000", nse[:CHECK], CHECK), a_list(CHECK)
    rows = {r["l"] or "since": r["b"] for r in bf.results(y, of.levels, MOM)}
    n = len(NEW[NEW <= CHECK])
    assert rows == {"since": round((13313.80 / 12554.75 * .993 ** n - 1) * 100, 1), "January so far": round((.993 ** n - 1) * 100, 1), "December": -3.1, "November": 9.4}
    line = bf.line(y, of.levels, nse["nifty_total_market"][:CHECK])
    at = {r[0]: r for r in line}
    assert at["2026-12-31"][2] == at["2026-12-31"][3] and at["2027-01-01"][2] < at["2026-12-31"][2] < at["2027-01-01"][3]       # the third is the market


def test_in_march_the_months_of_the_year_are_measured_on_the_nifty_1000_alone(nse):
    y, market = a_list(MARCH), nse["nifty_total_market"]
    y.record = {"tradebook": pd.DataFrame([{"Period Start": T("2026-11-02"), "Symbol": "A", "Action": "BUY", "Weight %": 100.0}])}
    months = {r["m"]: r["b"] for r in record.months(y, yardstick.of("nifty_1000", nse[:MARCH], MARCH).levels, market, market)}
    jan, feb = ([d for d in NEW if d.month == m][-1] for m in (1, 2))
    assert months["2026-12"] == pytest.approx(by_hand(market, "2026-11-30", END))
    assert [months[m] for m in ("2027-01", "2027-02", "2027-03")] == [pytest.approx(by_hand(nse["nifty_1000"], a, b)) for a, b in ((END, jan), (jan, feb), (feb, MARCH))]


@pytest.mark.parametrize("day,change,ix,joined", [(END, "2026-12-01", "Nifty Total Market", False), (T("2027-01-01"), "2026-12-01", "Nifty 1000", True),
                                                  (FIRST_WEEK, "2026-12-31", "Nifty 1000", False), (MARCH, "2027-02-26", "Nifty 1000", False)])
def test_actions_since_the_last_change(nse, monkeypatch, day, change, ix, joined):
    """Through the page's own make(): on 1 January the change shown is still that of 1 December (the one of 31 December has one day)."""
    got = _actions(monkeypatch, nse[:day], day, change)
    a, old, new = T(change), nse["nifty_total_market"], nse["nifty_1000"]
    want = by_hand(old, a, day) if day == END else by_hand(new, a, day) if a >= END else ((1 + by_hand(old, a, END) / 100) * (1 + by_hand(new, END, day) / 100) - 1) * 100
    assert got["nifty_1000"]["ix"] == ix and got["nifty_1000"]["since"]["days"][-1][3] == pytest.approx(want, abs=1e-3)
    assert got["nifty_1000"].get("joined", [None] * 3)[2] == (LINE if joined else None)
    assert got["total_market"]["ix"] == "Nifty Total Market" and got["total_market"]["since"]["days"][-1][3] == pytest.approx(by_hand(old, a, day), abs=1e-3)
    assert got["smaller_companies"]["ix"] == "Nifty Microcap 250"


def _actions(monkeypatch, closes, day, change):
    from src.loaders import price_limits
    from src.newlook.lib import everybody, systems
    px = pd.DataFrame({"A": 1.0, "B": 2.0}, index=closes.index[closes.index >= T("2026-11-02")])
    y = NS(as_of=day, book=pd.DataFrame({"Symbol": ["A"]}), ranking=pd.DataFrame({"Symbol": ["A"], "Company Name": ["A Ltd"]}), deep=px, emptied=None, unread=False,
           rules=NS(buffer_n=90, high_pct=.8, exit_ema=200), series=NS(equity=pd.Series(1.0, index=px.index)))
    monkeypatch.setattr(systems, "all_of", lambda site: dict.fromkeys(systems.LISTS, y))
    monkeypatch.setattr(everybody, "indices", lambda d: NS(close=closes[:d]))
    monkeypatch.setattr(price_limits, "AtLimit", lambda *a: None)
    monkeypatch.setattr(actions, "one_list", lambda y, index, read: {"state": "early", "since": actions.since({"day": change, "left": [["A"]], "came": [["B"]]}, px, index, day),
                                                               **{k: [] for k in ("stay", "out", "come", "wait", "climbed", "fell", "able", "evenings")}, "last": None})
    monkeypatch.setattr(actions.bf, "live_start", lambda y: (T("2026-11-02"), 1.0))
    monkeypatch.setattr(actions.record, "trades", lambda *a: [])
    for name, what in (("count", None), ("limited", {})):
        monkeypatch.setattr(actions.limit_trades, name, lambda *a, what=what: what)
    for name in ("everyone", "past_checks"):
        monkeypatch.setattr(actions, name, lambda *a: [])
    monkeypatch.setattr(dashboard, "calendar", lambda d: {})
    return actions.make(None)["F"]["lists"]


def test_a_list_wholly_in_cash_says_both(nse):
    y = a_list(CHECK)
    y.emptied = {"day": "2027-01-20", "sold": 3}
    got = bf.emptied(y, yardstick.of("nifty_1000", nse[:CHECK], CHECK))["empty"]
    assert got["b"] == round((13313.80 / 12554.75 * .993 ** len(NEW[NEW <= CHECK]) - 1) * 100, 1) and got["joined"][2] == LINE
    words = said("const out=INCASH(e);", [dict(e=got), dict(e=got | {"b": None})])
    assert words[0].endswith(f"; its index lost {abs(got['b'])}%. {LINE}") and "index" not in words[1]


def test_no_page_has_an_index_table_of_its_own():
    for page in ("dashboard", "portfolio", "actions"):
        text = (ROOT / "src" / "newlook" / "figures" / f"{page}.py").read_text(encoding="utf-8")
        assert "yardstick.of(" in text and '"nifty_1000": (' not in text and not re.search(r"\bINDEX\[", text), page          # SIZE_INDEX, the index of each size, is no yardstick
    assert portfolio.YOUNG == ("smaller_companies", "nifty_1000", "nifty_500")


# ── a close that has not come ─────────────────────────────────────────────────

def test_without_the_days_close_nothing_is_compared_and_no_day_is_mixed(nse):
    late = nse[:FIRST_WEEK].copy()
    late.loc[FIRST_WEEK, "nifty_1000"] = np.nan
    of, y = yardstick.of("nifty_1000", late, FIRST_WEEK), a_list(FIRST_WEEK)
    assert of.levels.index[-1] == T("2027-01-05") and of.words(T("2026-11-02"))["index"] == "Nifty 1000"
    rows = {r["l"] or "since": r["b"] for r in bf.results(y, of.levels, MOM)}
    assert rows == {"since": None, "January so far": None, "December": -3.1, "November": 9.4}                    # what is over stays
    line = bf.line(y, of.levels, nse["nifty_total_market"])
    assert line[-1][2] is None and line[-1][3] is not None and line[-2][2] is not None
    assert bf.standing(line, of.levels)["index_same_days_pct"] is None                                             # its deepest day is this one
    assert actions.since({"day": "2026-12-31", "left": [["A"]], "came": [["A"]]}, y.deep, of.levels, FIRST_WEEK) is None


def test_without_the_index_the_list_is_not_held_against_another(nse):
    for closes in (nse[["nifty_total_market", "nifty_microcap_250"]], nse.assign(nifty_1000=nse["nifty_1000"].where(nse.index != END))):    # not there; not on the day of the link
        of = yardstick.of("nifty_1000", closes[:FIRST_WEEK], FIRST_WEEK)
        assert of.levels.equals(nse["nifty_total_market"].dropna()[:END]) and of.name == "Nifty 1000"
        assert [r["b"] for r in bf.results(a_list(FIRST_WEEK), of.levels, MOM)] == [None, None, -3.1, 9.4]


# ── the sentences ─────────────────────────────────────────────────────────────

JOINED = ["2026-12-31", "Nifty Total Market", LINE]
OLD = dict(index="Nifty Total Market")
ON = dict(index="Nifty 1000", joined=JOINED)
MICRO = dict(index="Nifty Microcap 250")
IX = "const MKT='Nifty Total Market';for(const L of [Q]){" + cut("dashboard", "  const n=L.index", "\nconst KEYS=")


def test_the_dashboard_says_which_index():
    got = said(IX + cut("dashboard", "  const what=", "  /* two figures of ten or more").replace("const what=", "const L=Q;const what=") + "const out=[L.ix.w,L.ix.h,L.ix.s,what[0],what[1]];",
               [dict(Q=dict(ON), k="nifty_1000"), dict(Q=dict(OLD), k="nifty_1000"), dict(Q=dict(MICRO), k="smaller_companies"), dict(Q=dict(OLD), k="total_market")])
    assert got[0] == ["its index", "Its index", "Nifty 1000", LINE, LINE]                # the month and the day stand beside the Nifty 1000 by name
    assert got[1][:3] == ["the market", "The market", "The market"] and "until the Nifty 1000 has a history of its own (January 2027)" in got[1][4]
    assert got[2][:3] == ["its index", "Microcap 250", "Microcap 250"] and "nearest index there is" in got[2][3]
    assert got[3][3].startswith("The market is the Nifty Total Market, 750 Indian companies")


def test_four_days_over_the_new_year_name_no_single_index():
    days = [str(d.date()) for d in (*pd.bdate_range("2026-12-28", END), *NEW)]
    piece = ("const LISTS={x:{ix:IX0}},host={innerHTML:''},r1=v=>+v.toFixed(1),f1=(k,t)=>t,MKT='Nifty Total Market';" + cut("dashboard", "function ruler(v,k,fw){", "function liveChart")
             .replace("$('#four')", "host") + "ruler({listFour:1.2,four_:2,idxFour:-2.8,asOf:DAYS.at(-1),line:DAYS.map(d=>[d])},'x',{rank:-1,say:''});const out=host.innerHTML.split('<p class=\"say\">')[1];")
    ix = dict(n="Nifty 1000", own=1, on=JOINED)
    upto = lambda d: [x for x in days if x <= d]  # noqa: E731
    over, after = said(piece, [dict(IX0=ix, DAYS=upto("2027-01-05")), dict(IX0=ix, DAYS=upto("2027-01-06"))])
    assert "Its index fell 2.8%." in over and "Nifty 1000" not in over                  # from the close of 30 December
    assert "Its index, the Nifty 1000, fell 2.8%." in after                             # from the close of 31 December: the one index


def test_actions_says_which_index_since_the_change():
    days = [["2026-12-01", 0, 0, 0]] * 12 + [["2027-01-01", 7.0, -3.8, -3.2]]
    piece = (cut("actions", "const OWNIX=", "\n") + "const T_={},put=(k,t)=>{T_[k]=t};" + cut("actions", "function since(){", "/* ---------- 9.") + ";since();const out=T_.since2;")
    L = dict(last=None, since=dict(days=days, left=[0] * 9, came=[0] * 9))
    both, one = said(piece, [dict(L=L | dict(ix="Nifty 1000", joined=JOINED)), dict(L=L | dict(ix="Nifty 1000"))])
    assert both.endswith(f"the index 3.2%. A few weeks say nothing about the next. {LINE}")
    assert one.endswith("the Nifty 1000 3.2%. A few weeks say nothing about the next.")          # NSE's own index is not "the nearest there is"


def test_portfolio_says_which_index():
    RU = dict(n1000=["2026-11-12", nifty1000_backfill.FIRST_PUBLISHED])
    dates = "const F={as_of:'2027-01-01'};" + cut("portfolio", "const B=F.before", ",MYR=") + ";" + cut("portfolio", "const TWOIX=", "\n")
    piece = ("const IX='Nifty Total Market';" + dates + cut("portfolio", "const IXY=", "\n") + "const ixw=" + cut("portfolio", "INDEXED(id,y)?'its index'", "\n") + "const line=`"
             + cut("portfolio", "${id==='small'?'That index is the nearest", "</p>") + "`;" + "const Y=()=>y;" + cut("portfolio", "const OWN=", "\n")
             + "const out=[IXY(y),ixw,line,OWN.n1000('2026-12'),OWN.n1000('2027-01')];")
    new, old = said(piece, [dict(y=dict(ON), id="n1000", RU=RU), dict(y=dict(OLD), id="n1000", RU=RU)])
    assert new == ["Its index", "its index", LINE + " NSE announced that index only on 12\u00a0November 2026; its daily file has it since 16\u00a0November.", "Nifty Total Market", "Nifty 1000"]
    late = said("const END='2027-01-06';const out=`" + cut("portfolio", "${y.b==null?` The ${y.index}", "</p>") + "`;", [dict(y=ON | dict(b=b)) for b in (None, 3.1)])
    assert late == [" The Nifty 1000\u2019s close of 6\u00a0January has not come.", ""]
    assert old == ["Nifty Total Market", "the market", "NSE announced its own Nifty 1000 index only on 12\u00a0November 2026; its daily file has it since 16\u00a0November.", "Nifty Total Market", "Nifty Total Market"]
