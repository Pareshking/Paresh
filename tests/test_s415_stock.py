"""S415, the stock page: what the audit of 1 January 2027 found, each mended for all shares. The share it was seen on is named beside each."""
from __future__ import annotations

from types import SimpleNamespace as NS

import pandas as pd
import pytest

from src.loaders import price_limits
from src.newlook.figures import stock
from src.newlook.lib import stock_words
from tests.test_s388_stock import said

T = pd.Timestamp
DAY = T("2027-01-01")
DAYS = pd.DatetimeIndex([d for d in pd.bdate_range("2026-12-01", "2027-01-01") if d != T("2026-12-25")])


# ── a close at a price limit (B34, A064, A081) ────────────────────────────────

@pytest.mark.parametrize(("before", "close", "band", "side"), [
    (216.80, 205.96, 5, "L"), (49.48, 50.46, 2, "H"), (403.05, 322.45, 20, "L"), (1028.4, 1079.8, 5, "H"),      # Ratnaveer, Reliance Infrastructure, Aonesteels, ESDS
    (216.80, 206.50, 5, ""), (216.80, 205.96, None, ""), (.5, .53, 5, "")])
def test_a_close_at_its_limit_is_known_from_the_limit_named_the_evening_before(before, close, band, side):
    assert price_limits.by_close(before, close, band) == side


def limits(events: list[tuple], as_of: str, known: bool = False, band: int | None = 5) -> NS:
    e = pd.DataFrame(events, columns=["date", "side", "all_day"]).assign(date=lambda x: pd.to_datetime(x["date"]))
    on = lambda code, d: next(((r.side, bool(r.all_day)) for r in e.itertuples() if r.date == d), None)  # noqa: E731
    return NS(known=known, as_of=T(as_of), shares={"AAA": {"band": band}}, of=lambda code: e, on=on)


def at(events, close: float, **k) -> dict:
    p = pd.Series(100.0, index=DAYS)
    p.iloc[-1] = close
    return stock._at_limit(NS(limits=limits(events, k.pop("as_of", "2026-12-31"), **k), all=NS(day=DAY, sessions=DAYS)), "AAA", p)


FALL = [("2026-12-01", "L", 1), *((d, "L", int(d > "2026-12-22")) for d in ("2026-12-22", "2026-12-23", "2026-12-24", "2026-12-28", "2026-12-29", "2026-12-30", "2026-12-31"))]


def test_the_days_at_a_limit_of_the_last_ten_sessions():
    x = at(FALL, 95.0)
    assert [d for d, _ in x["L"]] == ["2026-12-22", "2026-12-23", "2026-12-24", "2026-12-28", "2026-12-29", "2026-12-30", "2026-12-31", "2027-01-01"] and x["now"] == "L" and x["run"]["L"] and x["of"] == 10
    assert at(FALL, 97.0)["now"] == "" and len(at(FALL, 97.0)["L"]) == 7
    assert at(FALL, 95.0, as_of="2026-12-29")["now"] is None                     # the limits of another evening say nothing of the day
    assert at([("2027-01-01", "H", 1)], 105.0, known=True, as_of="2027-01-01") == {"L": [], "H": [["2027-01-01", 1]], "of": 10, "run": {"L": False, "H": False}, "now": "H"}


def test_a_share_at_its_lowest_allowed_price_is_not_told_as_one_that_can_be_sold():
    """Ratnaveer: "It can be sold: 52 Cr is traded on a usual day", after eight days at its lowest allowed price."""
    w, _ = said(d__use=[52.0, 28.0], day="2027-01-01", price__last="2027-01-01", price__move=-5.0, at_limit=at(FALL, 95.0), no_limits=True)
    assert w["h1"].endswith("<span>\u22125.0%, the most it may fall in a day.</span>")
    assert w["h12"] == "Not on every day: \u20b952\u00a0Cr is traded on a usual day, a year ago 28." and "On 8 of its last 10 trading days it closed at its lowest allowed price." in w["l5"]
    assert "<b>On each of its 8 trading days from 22 December to 1 January it closed at its lowest allowed price, on six of them at one price all day.</b> Who wanted to sell may have found no buyer." in w["s12"]
    assert "Not here yet" not in w["s12"]


def test_nothing_is_promised_while_the_limits_of_the_day_are_not_known():
    w, _ = said(d__use=[52.0, 28.0], at_limit=at([], 100.0, as_of="2026-12-24"), no_limits=True)
    assert w["h12"] == "\u20b952\u00a0Cr is traded on a usual day, a year ago 28." and "Not here yet" in w["s12"]
    w, _ = said(d__use=[52.0, 28.0], at_limit=at([], 100.0), no_limits=True)
    assert w["h12"].startswith("It can be sold: ") and "Not here yet" not in w["s12"]


def test_at_the_highest_allowed_price_the_buyer_is_warned():
    w, _ = said(at_limit=at([("2026-12-18", "H", 0), ("2026-12-30", "H", 0)], 105.0), price__move=5.0)
    assert "the most it may rise in a day" in w["h1"] and "<b>On 18 and 30 December and 1 January it closed at its highest allowed price.</b> Who wanted to buy may have found no seller." in w["s12"]
    assert stock_words._at_limit({"H": [["2026-12-17", 1], ["2026-12-18", 1], ["2026-12-21", 1]], "run": {"H": True}}, "H").startswith(" <b>On each of its 3 trading days from 17 to 21 December it closed at its highest allowed price, at one price all day.</b>")
