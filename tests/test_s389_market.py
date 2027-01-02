"""S389: gold, bonds and cash beside the Nifty 500 on Market, and the words that stay when their files are missing or old."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.newlook.lib import beside_shares as b

T = pd.Timestamp
DAYS = pd.bdate_range("2008-01-01", "2026-12-30")
NONE = pd.Series(dtype="float64", index=pd.DatetimeIndex([]))
PAGE = Path(__file__).resolve().parents[1] / "static" / "newlook" / "pages" / "market"


def line(a, z):
    return pd.Series(np.linspace(a, z, len(DAYS)), index=DAYS)


def test_one_sum_monthly_sums_and_one_payment_a_year():
    broad, gold = line(100, 400), line(100, 500)
    f = b.figures(broad, None, T("2024-09-26"), DAYS[-1], gold, NONE, NONE, months=[DAYS[-1], T("2009-06-01"), T("2008-06-02")])
    assert f["record"]["gold"] == pytest.approx((500 / gold["2024-09-26"] - 1) * 100, abs=.06) and f["record"]["bonds"] is None and f["monthly"]["cash"] is None
    assert f["years"][0][:2] == [2008, 19] and f["years"][-1][:2] == [2026, 1] and f["years"][-1][3] == pytest.approx(500 / gold["2026-01-01"], abs=.06)
    assert f["years"][0][3] == pytest.approx(sum(500 / gold[f"{y}"].iloc[0] for y in range(2008, 2027)), abs=.06)
    assert f["under"] == [0, "2026-12-30"] and f["twelve"][1] is not None and f["twelve"][2] is None and f["with_dividends"] is None
    # 2% of dividends a year on a level price for 19 years
    level = pd.Series(100., index=DAYS)
    whole = b.with_dividends(level, pd.Series([2.], index=[T("2012-02-21")]))
    assert whole.iloc[-1] == pytest.approx(1.02 ** 19, rel=.01)


def test_the_index_with_dividends_is_the_exchanges_own():
    """The estimate from the yield said 79.9 lakh on 1 January 2027, the exchange's own level 78.2: with it gold is about level, and the page said it was not (S461)."""
    level, gold, dy = pd.Series(100., index=DAYS), line(100, 500), pd.Series([2.], index=[T("2012-02-21")])
    own = pd.Series(1.01 ** ((DAYS - DAYS[0]).days / 365), index=DAYS)
    ask = lambda own: (f := b.figures(level, dy, None, DAYS[-1], gold, NONE, NONE, own=own)) and (f["with_dividends"], f["estimated"])  # noqa: E731
    paid = pytest.approx(sum(own.iloc[-1] / own[f"{y}"].iloc[0] for y in range(2008, 2027)), abs=.06)
    assert ask(own) == (paid, False) and ask(own[:-5])[0] == pytest.approx(ask(own)[0], abs=.06) and ask(own[:-5])[1] is False
    assert ask(None)[1] is True and ask(None)[0] > ask(own)[0] + 1 and ask(own["2012":]) == ask(None)
    js = (PAGE / "page.js").read_text(encoding="utf-8")
    assert "Once dividends are counted${GB.estimated?' (an estimate)':''} the Nifty 500" in js


def test_missing_and_old_prices():
    broad = line(100, 400)
    assert b.figures(broad, None, None, DAYS[-1], NONE, NONE, NONE) is None and b.figures(broad, None, None, DAYS[-1], line(1, 2)[:"2026-12-10"], NONE, NONE) is None
    f = b.figures(broad, None, T("2024-09-26"), DAYS[-1], line(1, 2), line(1, 2)[:"2026-11-10"], NONE)
    assert f["record"]["bonds"] is None and f["monthly"]["bonds"] is None and f["record"]["gold"] is not None


def test_the_page_still_says_what_is_not_here():
    js = (PAGE / "page.js").read_text(encoding="utf-8")
    for words in ("the prices of gold and of bonds.", "how often it is free the next day.", "how many could not be sold on the worst day.", "We do not know how many closed at their lowest allowed price."):
        assert words in js
    node = shutil.which("node")
    assert node is None or subprocess.run([node, "--check", str(PAGE / "page.js")], capture_output=True).returncode == 0
