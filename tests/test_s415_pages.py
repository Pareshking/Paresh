"""S415: what the audits of 1 January 2027 found on Screener, Sectors, Indices, Market, Watchlist, Guide and Data, and what holds it right."""
from __future__ import annotations

from types import SimpleNamespace as NS

import pandas as pd
import pytest

from src.newlook import pages
from src.newlook.figures import screener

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
