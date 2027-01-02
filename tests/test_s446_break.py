"""S446: what is missing or broken of the Nifty 500 costs the Nifty 500 alone, and what a page says of it then is true."""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

import pandas as pd
import pytest

from src.engine.extra_universe import SYSTEM_500, SYSTEM_1000
from src.newlook.figures import dashboard
from src.newlook.lib import systems

ROOT = Path(__file__).resolve().parents[1]
PAGES = ROOT / "static" / "newlook" / "pages"


def test_a_portfolio_that_could_not_be_read_does_not_stop_the_dashboard():
    """Without NSE's list of the Nifty 500 its portfolio is None: the whole page stopped there, for every list."""
    assert dashboard.held_in({"total_market": {"h": [{"s": "B"}, {"s": "A"}]}, "nifty_1000": {"h": [{"s": "A"}]}, "nifty_500": None, "smaller_companies": {"reading": True}}) == ["A", "B"]


@pytest.fixture
def a_list(monkeypatch, tmp_path):
    """A list whose record's file holds the given text, None for no file; everything else it needs is here."""
    from src.engine import systems as engine
    monkeypatch.setattr(systems, "without_nse", lambda: False)
    monkeypatch.setattr(systems, "_has_rows", lambda path: True)
    monkeypatch.setattr(engine, "membership_for", lambda system: {"baseline": {}})

    def make(system: str, text: str | None) -> systems.System:
        path = tmp_path / f"track_record_{system}.json"
        if text is not None:
            path.write_text(text)
        monkeypatch.setattr(engine, "ledger_path", lambda s: path)
        days = pd.DatetimeIndex(["2027-02-01", "2027-02-02"])
        return systems.System(system, pd.DataFrame(), pd.DataFrame({"A": [1.0, 2.0]}, index=days), None, None)
    return make


@pytest.mark.parametrize("system", [SYSTEM_500, SYSTEM_1000])
@pytest.mark.parametrize("text", ["", '{"months": {"2026-01": {"stra', "{}", "[]"])
def test_a_record_that_cannot_be_read_is_that_lists_fault_alone(a_list, system, text):
    """`unread` is what a page asks first. It raised, and with it went every list of the page."""
    y = a_list(system, text)
    assert y.unread == f"track_record_{system}.json" and not len(y.book) and y.record == {}


def test_a_record_without_a_month_is_counted_as_one_that_is_not_here(a_list, monkeypatch):
    """A file with no month in it gave the Nifty 500 a first figure from October 2026 measured on what was put in in January."""
    counted = {"months": {"2026-09": {"origin": "backfill"}}}
    monkeypatch.setattr(systems.System, "_counted", lambda y, began: counted)
    for text in (None, '{"months": {}}', '{"months": null}'):
        y = a_list(SYSTEM_500, text)
        assert y.unread is None and y.ledger is counted
    kept = {"months": {"2026-01": {"strategy": .01, "origin": "backfill"}}}
    assert a_list(SYSTEM_500, json.dumps(kept)).ledger == kept


@pytest.mark.parametrize("today", ["2027-01-05", "2027-02-02"])
def test_a_month_nobody_recorded_is_not_called_recorded(a_list, today):
    """Without the first write (a person starts it, S446) January 2027 read "Final since 1 February", on 2 February "since 2 February"."""
    days = pd.bdate_range("2025-12-31", today)
    y = a_list(SYSTEM_500, None)
    y.deep.index = days[-2:]
    y.__dict__["_book"] = (pd.DataFrame(), {"equity_curve": pd.Series(range(100, 100 + len(days)), index=days, dtype=float), "benchmark": pd.Series(100.0, index=days)})
    months = y.ledger["months"]
    assert list(months) == [f"2026-{m:02d}" for m in range(1, 13)] and {m["origin"] for m in months.values()} == {"backfill"}


def test_actions_values_the_shares_by_the_months_the_other_pages_count(a_list, monkeypatch):
    """Actions read the record's file itself. The Nifty 500 has none yet, so its value there was 20% short of Portfolio's and every count of shares with it."""
    from src.newlook.figures import actions
    from src.ui import book_series, model_plan
    from src.ui.views import actions_page
    counted, asked = {"months": {"2026-12": {"origin": "backfill"}}}, []
    monkeypatch.setattr(systems.System, "_counted", lambda y, began: counted)
    monkeypatch.setattr(book_series, "book_series", lambda book, record, ledger, *a: asked.append(ledger))
    y = a_list(SYSTEM_500, None)
    actions_page_gather = actions_page.gather
    monkeypatch.setattr(actions_page, "gather", lambda *a, ledger=None, **k: asked.append(ledger))
    assert actions.one_list(y, pd.Series(dtype=float), {}) == {"none": True}
    book_series.book_equity(y.book, y.record, y.ranking, y.deep, None, SYSTEM_500, y.ledger)
    monkeypatch.setattr(model_plan, "model_plan", lambda *a: asked.append(a[-1]))
    y.__dict__["emptied"] = None
    assert y.plan is None and asked == [counted] * 3
    assert "ledger" in actions_page_gather.__code__.co_varnames[:actions_page_gather.__code__.co_argcount]


def read(page: str, name: str = "page.js") -> str:
    return (PAGES / page / name).read_text(encoding="utf-8")


def test_no_page_counts_three_portfolios_or_groups():
    for page, name in (("watchlist", "page.js"), ("watchlist", "page.html"), ("stock", "page.js"), ("stock", "page.html"), ("screener", "page.js"), ("screener", "page.html"), ("guide", "page.js")):
        assert not re.search(r"\b[Tt]hree (paper )?(portfolios|groups)\b", read(page, name)), (page, name)


def test_the_guide_tells_the_other_lists_usual_day_without_the_nifty_500():
    """Of four figures one was missing, and all four were "not here yet"."""
    said = re.search(r"`Smaller shares are harder to sell: .*?`hands on a usual day|`Smaller shares are harder to sell: .*?on a usual day \$\{LATER\}\.`\}`", read("guide"), re.S)[0]
    for usual, told in (([85, 58, 5, None], "for the Nifty 1000, and"), ([85, 58, 5, 165], "₹165 Cr for the Nifty 500, and"), ([None, 58, 5, 165], "not here yet")):
        out = subprocess.run(["node", "-e", f"const D={{usual3:{json.dumps(usual)}}},R='₹',LATER='is not here yet';console.log({said})"], capture_output=True, text=True, check=True).stdout
        assert told in out and "null" not in out


def test_a_portfolio_that_could_not_be_read_has_no_day_in_the_sheet_of_ages():
    script = read("portfolio")
    said = script[script.index("const agesOf="):script.index("const kindsOf=")]
    head = ("const OUTK='worked out',END='2027-01-15',monthsOf=a=>a[0]+' to '+a.at(-1),onDay=s=>s,YR4=s=>s.slice(0,4),REC=()=>[],longDay=s=>s,inYears=()=>'',"
            "L={n500:{old:{},months:[['2026-01',OUTK],['2026-12',OUTK],['2027-01','running']]},small:{months:[['2027-01','running']]}},Y=k=>L[k];")
    out = subprocess.run(["node", "-e", head + said + ";console.log(JSON.stringify(['n500','small','n1000'].map(agesOf)))"], capture_output=True, text=True, check=True).stdout
    n500, small, lost = json.loads(out)
    assert n500[0][0] == small[0][0] == "Prices, holdings, result" and n500[1][0] == "2026-01 to 2026-12" and len(small) == 2 and lost == [["This portfolio", "Could not be read just now"]]


def test_a_stock_page_does_not_say_that_no_portfolio_holds_a_share_while_one_could_not_be_read():
    """Bosch is held by the Nifty 500 alone. Without that list, or with its record cut short, its page said "Not in the paper portfolio"."""
    from tests.test_s388_stock import said
    tm = {"k": "tm", "of": 750, "place": 63, "among": 61, "pass": 217, "held": False, "known": True, "since": None, "buffer": 90, "plan": None, "at": {"high": 1800.48, "averages": 1489.87, "e50": 1898.99, "e200": 1489.87}}
    lost = tm | {"k": "n500", "known": False}
    for k in ({"lists": [tm], "amiss": ["n500"]}, {"lists": [tm, lost], "amiss": []}):
        w = said(decided=False, on=False, **k)[0]
        assert w["rule"].startswith("<b>Not in the paper portfolio of the Total Market.</b>") and w["rule"].endswith("Whether the Nifty 500 portfolio holds it is not known just now: it could not be read.")
        assert "not held" not in w["nobook"]
    w = said(decided=False, lists=[tm | {"held": True, "since": "2026-11-02", "bought": [1542.0, 44.6]}], amiss=["n1000", "n500"])[0]
    assert w["rule"].startswith("<b>In the paper portfolio since") and w["rule"].endswith("Whether the Nifty 1000 portfolio or the Nifty 500 portfolio holds it too is not known just now: they could not be read.")
    small = tm | {"k": "small"}
    for k in ({"lists": [tm], "amiss": []}, {"lists": [tm, lost | {"known": True}], "amiss": ["small"]}, {"lists": [small], "amiss": ["n500"]}):         # nothing is missing, or what is cannot hold it
        w = said(decided=False, on=False, **k)[0]
        assert "not known" not in w["rule"] and "It is not held" in w["nobook"]


def test_the_guide_counts_no_shares_in_common_with_a_portfolio_that_could_not_be_read():
    from types import SimpleNamespace as NS

    from src.newlook.figures import guide
    book = lambda *s, **k: NS(**{"unread": None, "book": pd.DataFrame({"Symbol": s}), **k})  # noqa: E731
    assert guide.in_both(book("A", "B"), book("B", "C")) == 1
    assert guide.in_both(book("A", "B"), book(unread="track_record_500.json")) is None and guide.in_both(book("A"), None) is None


def test_a_portfolio_whose_figures_cannot_be_made_does_not_stop_the_page_of_the_others(monkeypatch):
    """With half of NSE's list of the Nifty 500 the portfolio held shares without a price: KeyError, and Portfolio was down for every list."""
    from types import SimpleNamespace as NS

    from src.newlook.figures import portfolio
    day = pd.Timestamp("2027-01-01")
    y = NS(as_of=day, unread=None, book=["A"], emptied=None, record={"live_meta": {"fill_date": "2026-12-31"}})
    levels = pd.DataFrame({k: [1.0, 1.0] for k in ("nifty_total_market", "nifty_500", "nifty_microcap_250", "nifty_1000")}, index=[day - pd.Timedelta(days=1), day])

    def young(y_, beside, *a):
        if beside.name == "Nifty 500":
            raise KeyError("PNB")
        return {"months": []}
    monkeypatch.setattr(portfolio, "young", young)
    read = {"total_market": y, **dict.fromkeys(portfolio.YOUNG, y)}
    assert portfolio.young_lists(read, day, NS(close=levels), lambda k: None) == {k: None if k == "nifty_500" else {"months": []} for k in portfolio.YOUNG}
    monkeypatch.setattr(portfolio, "young", lambda *a: {"months": []})
    assert portfolio.young_lists(read, day, NS(close=levels.drop(columns="nifty_500")), lambda k: None) == {k: None if k == "nifty_500" else {"months": []} for k in portfolio.YOUNG}


def test_a_list_without_its_index_is_left_out_of_the_dashboard():
    """The file of NSE's index closes without the Nifty 500: KeyError, and the Dashboard was down for every list."""
    lists = {"total_market": 1, "nifty_1000": 2, "nifty_500": 3, "smaller_companies": 4}
    closes = pd.DataFrame(columns=["nifty_total_market", "nifty_microcap_250", "nifty_500"])
    assert dashboard.with_index(lists, closes) == lists and dashboard.with_index(lists, closes.drop(columns="nifty_500")) == {k: v for k, v in lists.items() if k != "nifty_500"}
