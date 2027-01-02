"""S259: one rule each for "the last close on or before a day" and for the closes an average asks before it counts. Joined on 2 January 2027
where no figure moved; the places that still have a count of their own stand here by name, so that a new one is seen."""
from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.engine import calendar_momentum as cm
from src.engine import indices_page, peer_index
from src.newlook.lib import index_counts, past_prices, share_past

ROOT = Path(__file__).resolve().parents[1]
# Two years of sessions with the holes a real calendar has: weekends, a holiday a month, a week without trading, a Sunday session.
DAYS = pd.bdate_range("2024-10-01", "2026-12-31")
DAYS = DAYS[(DAYS.day != 15) & ~((DAYS >= "2026-03-09") & (DAYS <= "2026-03-13"))].union([pd.Timestamp("2026-11-08")])


@pytest.mark.parametrize("months", [1, 2, 3, 6, 9, 12])
def test_every_on_or_before_gives_the_same_session(months):
    starts = cm.calendar_start_positions(DAYS, months)
    years = cm.year_window_starts(DAYS, months)
    close = pd.Series(np.arange(len(DAYS), dtype=float), index=DAYS)
    for i in range(0, len(DAYS), 7):
        when = DAYS[i] - pd.DateOffset(months=months)
        row = peer_index.row_on_or_before(DAYS, when)
        day = peer_index.on_or_before(DAYS, when)
        by_hand = [d for d in DAYS if d <= when]
        assert row == len(by_hand) - 1 and day == (by_hand[-1] if by_hand else None)
        assert indices_page.on_or_before(close, when) == day
        assert max(row, 0) == starts[i] == years[i] == cm.year_window_start(DAYS, i, months)      # before the prices: their first row
        assert cm.rank_history_position(DAYS[:i + 1], months) == row
        if i:
            opens, covered = cm.window_at(DAYS[:i + 1], i, months)
            assert opens == max(row, 0) and covered == (row >= 0)
        if day is not None:
            assert close.asof(when) == close[day]
            if months == 12:
                assert index_counts.past_year(close, DAYS[i]).index[0] == day


def test_a_close_missing_on_the_day_is_the_one_before_it():
    s = pd.Series([1., np.nan, 3.], index=pd.to_datetime(["2026-12-29", "2026-12-30", "2026-12-31"]))
    day = pd.Timestamp("2026-12-30")
    assert indices_page.on_or_before(s, day) == pd.Timestamp("2026-12-29") and s.asof(day) == 1.   # a share's or an index's own closes
    assert peer_index.on_or_before(s.index, day) == day                                            # the calendar all of them share


# The same rule for a whole index at once, and a reader's own test, which another stream holds.
OWN_HAND = {"src/engine/calendar_momentum.py", "src/engine/peer_index.py", "src/engine/owntest/panel.py"}


def test_no_place_in_the_engine_finds_that_row_by_hand():
    found = {str(p.relative_to(ROOT)) for d in ("src/engine", "src/loaders", "src/newlook/lib", "src/ui") for p in (ROOT / d).rglob("*.py")
             if re.search(r"searchsorted\([^\n]*side=\"right\"\)+ - 1", p.read_text(encoding="utf-8"))}
    assert found == OWN_HAND


def test_the_averages_ask_one_number_of_closes():
    from src.engine.breadth import ema_warmup, ma_warmup
    assert ema_warmup(50) == 30 and ema_warmup(200) == ma_warmup(200) == past_prices.DRAWN == 160
    days = pd.bdate_range("2026-01-01", periods=200)
    price = pd.DataFrame({"S": np.linspace(100, 200, 200)}, index=days)
    for span, first in ((50, 30), (200, 160)):
        _, can = share_past.above_average(price, span)
        assert can["S"].idxmax() == days[first - 1]                          # it asked 40 for the average of 50 days
    code = lambda p: "\n".join(x.split("#")[0] for x in p.read_text(encoding="utf-8").splitlines())  # noqa: E731
    typed = {str(p.relative_to(ROOT)) for d in ("src/engine", "src/loaders", "src/newlook/lib", "src/ui") for p in (ROOT / d).rglob("*.py")
             if re.search(r"ewm\(span=[^\n]*min_periods=(\d|int\()", code(p))}
    assert typed == {"src/ui/stock_chart.py"}                                # there `int(min_prints)`, the number of the rule above its caller hands it


# A one-year high: the ranking, the record, the Backtest, the breadth table and the new pages ask 126 closes. These ask another number; each moves figures
# of a page (never a place), so the choice is the user's (docs/archive/S458_LEFT/ENGINE.md, the table of S259 (a)).
OTHER_MINIMUM = {"src/engine/market_questions.py": ["rolling_year(prices, 20)", "min_sessions: int = 200"],
                 "src/newlook/lib/studies.py": ["rolling(YEAR, min_periods=200).max()", "rolling(YEAR, min_periods=120).max()"],
                 "src/newlook/lib/share_past.py": ["rolling(YEAR, min_periods=126).max()"]}


def test_the_other_counts_for_a_one_year_high_stand_by_name():
    for path, said in OTHER_MINIMUM.items():
        text = (ROOT / path).read_text(encoding="utf-8")
        for s in said:
            assert s in text, f"{path}: {s} is joined; take it out of this list and of the report"
    rolling = re.compile(r"(rolling_year\([^\n]*?, \d+\)|rolling\((?:YEAR|25\d), min_periods=\d+\))\.max\(\)|year = rolling_year\([^\n]*?, \d+\)")
    found = {str(p.relative_to(ROOT)) for d in ("src/engine", "src/newlook/lib") for p in (ROOT / d).rglob("*.py") if rolling.search(p.read_text(encoding="utf-8"))}
    assert found <= set(OTHER_MINIMUM) | {"src/newlook/lib/market_figures.py"}   # there `rolling_year(own, 1)`: an index, which has every day
