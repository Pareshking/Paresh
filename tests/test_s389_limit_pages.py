"""S389: what the pages say of a share at its price limit: the trades of a list, the days running, and the words that stay when the evening's file is not there."""
from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace as NS

import pandas as pd
import pytest

from src.loaders import price_limits as pl
from src.newlook.figures import actions, data, portfolio, screener, stock, watchlist
from src.newlook.lib import limit_trades

T = pd.Timestamp
PAGES = Path(__file__).resolve().parents[1] / "static" / "newlook" / "pages"
CAL = pd.to_datetime(["2026-12-28", "2026-12-29", "2026-12-30", "2026-12-31"])
NO_CHANGES = pd.DataFrame({"old": [], "new": [], "date": pd.to_datetime([])})


@pytest.fixture
def limits(tmp_path):
    (tmp_path / "at.csv").write_text("date,symbol,series,side,all_day,by\n2026-12-28,AAA,EQ,H,1,x\n2026-12-29,BBB,EQ,L,0,x\n2026-12-30,BBB,EQ,L,1,x\n2026-12-31,BBB,EQ,L,1,x\n2026-12-29,CCC,EQ,H,0,x\n")
    (tmp_path / "now.json").write_text(
        '{"as_of": "2026-12-31", "fields": ["series", "band", "shares", "delivery_since"], "shares": {"BBB": ["BE", 5, 100, "2026-05-14"], "AAA": ["EQ", 20, 100, null]}}')
    return pl.AtLimit("2026-12-31", CAL, NO_CHANGES, recent=tmp_path / "at.csv", history=tmp_path / "none.parquet", now=tmp_path / "now.json")


def test_days_running(limits):
    assert limits.known
    assert watchlist.at_lowest(limits, "BBB") == [3, 2, 2] and watchlist.at_lowest(limits, "AAA") is None and watchlist.at_lowest(limits, "LISTEDTODAY") is None
    assert limit_trades.limited(limits, ["AAA", "BBB", "NEW"]) == {"BBB": "2026-05-14"}


def test_a_list_that_dealt_at_a_limit(limits, monkeypatch):
    closes = pd.DataFrame({"AAA": [100., 110, 110, 121], "BBB": [100., 95, 90, 85.5], "CCC": [50., 50, 50, 50]}, index=CAL)
    y = NS(series=NS(equity=pd.Series(1000., index=CAL)))
    monkeypatch.setattr(limit_trades, "periods", lambda y: [(T("2026-12-28"), pd.Series({"AAA": .05, "BBB": .05})), (T("2026-12-29"), pd.Series({"CCC": .05}))])
    trades = [["AAA", "2026-12-28", None], ["BBB", "2026-12-28", "2026-12-29"], ["CCC", "2026-12-29", None], ["OLD", "2026-01-05", "2026-02-05"]]
    f = limit_trades.count(y, trades, T("2026-12-28"), limits, closes)
    assert f["trades"] == 4 and [(a[0], a[2], a[3]) for a in f["at"]] == [("AAA", "buy", 1), ("CCC", "buy", 0), ("BBB", "sell", 0)]
    assert f["at"][0][6] == pytest.approx(.05 * (121 / 110 - 121 / 100) * 100, abs=.002)      # bought a day later at 110, worth 121 now
    assert f["at"][2][5] is None and f["at"][2][6] is None                       # it was stuck every day since: no price at which it could be sold
    assert limit_trades.count(y, trades, T("2026-12-28"), NS(known=False), closes) is None


def test_the_pages_no_longer_name_limits_among_what_they_lack_and_watch_the_files():
    for page in (actions, data, portfolio, screener, stock, watchlist):
        assert not {"limit", "limits", "stuck"} & set(page.NOT_HELD), page.__name__
        assert {"price_limits.json", "at_limit.csv"} <= set(page.FILES), page.__name__


@pytest.mark.parametrize("page,words", [
    ("actions", "which shares stood at their price limit on the day they were traded"), ("portfolio", "That needs the limits of each day."),
    ("screener", "We do not know which shares stood at their lowest allowed price all day"), ("data", "Which shares closed at their lowest allowed price, and for how many days at one price, is ${YET}."),
    ("watchlist", "We do not know which shares closed that day at their lowest allowed price")])
def test_the_words_for_a_missing_file_stay(page, words):
    assert words in (PAGES / page / "page.js").read_text(encoding="utf-8")
