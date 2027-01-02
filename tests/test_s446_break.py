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
