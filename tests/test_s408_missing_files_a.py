"""S408: Dashboard, Actions, Screener, the stock page, Portfolio and Watchlist with a file that is missing, a week old or without a row. A page may say
less, never something wrong, and it never stops. Made-up shares and days; what stood on the real pages is named beside each."""
from __future__ import annotations

import json
from types import SimpleNamespace as NS

import pandas as pd
import pytest

from src.loaders import price_limits
from src.newlook.figures import dashboard, watchlist
from src.newlook.lib import changes, everybody, limit_trades, price_to_profit, stock_words
from tests.test_s388_page_faults_b import PLAIN, PUT
from tests.test_s388_second_reader import cut, said

T = pd.Timestamp
DAY = T("2026-12-31")
DAYS = pd.bdate_range("2026-10-01", DAY)


@pytest.fixture
def log(monkeypatch) -> list[str]:
    """The lines of the log: every part that goes without its file says so once."""
    told: list[str] = []
    monkeypatch.setattr(price_to_profit.logger, "warning", lambda text, *a, **k: told.append(text % a if a else text))
    return told


# ── at_limit.csv: the closes at a price limit ─────────────────────────────────

def limits(tmp_path, closes: list[tuple], as_of="2026-12-31", calendar=DAYS, day=DAY) -> price_limits.AtLimit:
    pd.DataFrame([(d, s, "EQ", side, a, "x") for d, s, side, a in closes], columns=price_limits.COLUMNS).to_csv(tmp_path / "at.csv", index=False)
    (tmp_path / "now.json").write_text(json.dumps({"as_of": as_of, "shares": {"AAA": ["BE", 5, 10, "2026-12-20"]}}), encoding="utf-8")
    return price_limits.AtLimit(day, calendar, pd.DataFrame({"old": [], "new": [], "date": pd.to_datetime([])}), recent=tmp_path / "at.csv", history=tmp_path / "none.parquet", now=tmp_path / "now.json")


EACH = [(f"{d:%Y-%m-%d}", "ZZZ", "H", 0) for d in DAYS]


def test_limits_without_their_closes_are_not_none_of_them(tmp_path, log):
    """With price_limits.json here and at_limit.csv not, the Screener said "None of the 750 is stuck at its lowest allowed price on 31 December"."""
    assert limits(tmp_path, EACH).known and not log
    for closes in ([], EACH[:-6], EACH[-3:]):           # no file; a week old; the older part is not here, and days running are counted back
        assert not limits(tmp_path, closes).known
    assert len(log) == 3 and "at.csv" in log[0]
    assert limits(tmp_path, EACH[-3:], calendar=None).known         # asked for the day alone, the day is enough


def test_who_must_deliver_is_not_read_from_an_old_list(tmp_path, log):
    assert limits(tmp_path, EACH).shares and limits(tmp_path, EACH, as_of="2026-12-28").shares
    assert limits(tmp_path, EACH, as_of="2026-12-23").shares == {}


def test_trades_at_a_limit_are_counted_when_every_day_of_them_is_here(tmp_path, monkeypatch, log):
    """at_limit.csv alone missing: Actions said "at 4 of 48 live trades", it is five."""
    trades = [["AAA", "2026-10-30", "2026-11-30"], ["BBB", "2026-11-30", None]]
    monkeypatch.setattr(limit_trades, "periods", lambda y: [])
    y, px = NS(series=NS(equity=pd.Series(1.0, index=DAYS))), pd.DataFrame({"AAA": 1.0, "BBB": 1.0}, index=DAYS)
    made = lambda a: limit_trades.count(y, trades, DAYS[0], a, px)  # noqa: E731
    assert made(limits(tmp_path, EACH, calendar=None))["trades"] == 3
    assert made(limits(tmp_path, [e for e in EACH if e[0] > "2026-11-10"], calendar=None)) is None and len(log) == 1


# ── holidays.csv ──────────────────────────────────────────────────────────────

def test_the_calendar_stands_without_the_list_of_holidays(tmp_path, monkeypatch, log):
    """holidays.csv missing stopped Dashboard, Actions and every page that shows when the next check is."""
    whole = dashboard.calendar(DAY)
    monkeypatch.setattr(dashboard, "ROOT", tmp_path)
    got = dashboard.calendar(DAY)
    assert got["dates"] == whole["dates"] and [d for d, _ in got["shut"]] == [d for d, _ in whole["shut"]] and all(name for _, name in got["shut"])
    assert len(log) == 1 and "holidays.csv" in log[0]
