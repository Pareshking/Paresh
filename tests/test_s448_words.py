"""S447 and S448: one word for one thing on the six pages of the new look that are read first, the selling rule in short, its numbers from the code,
and one way of counting one company's profit."""
from __future__ import annotations

import re
from pathlib import Path

import pandas as pd
import pytest

from src.newlook.lib import profits, rule_numbers

ROOT = Path(__file__).resolve().parents[1]
PAGES = ("screener", "stock", "guide", "watchlist")
# "the list" in its plain sense: what the exchange or a file holds, what a reader pastes. A new one is added here with its reason, or written anew.
PLAIN = ("exchange’s list", "exchange’s main list", "list of splits", "list of holidays", "list of companies", "main list")


def text(page: str) -> str:
    """What of a page's script and frame can be read on the screen: the notes of the programmers and the attributes that nobody sees are gone. The
    disclaimer at the foot stays as the user approved it."""
    folder = ROOT / "static/newlook/pages" / page
    js = re.sub(r"/\*.*?\*/|^\s*//.*$|\s//\s.*$", " ", (folder / "page.js").read_text(encoding="utf-8"), flags=re.S | re.M)
    frame = re.sub(r"<!--.*?-->", " ", (folder / "page.html").read_text(encoding="utf-8"), flags=re.S)
    frame = re.sub(r"(?s)Not investment advice.*?</p>", " ", frame)
    out = js + frame
    for plain in PLAIN:
        out = out.replace(plain, " ")
    return out


@pytest.mark.parametrize("page", PAGES)
def test_the_twenty_shares_are_a_portfolio(page):
    found = re.findall(r".{0,60}\b(?:[Oo]n|off|[Ii]n) (?:the|this|its|that) lists?\b(?![-=.(\[]).{0,40}|.{0,60}\b(?:[Tt]he|[Tt]his|[Ii]ts|paper|our|three) lists?\b(?![-=.(\[]).{0,40}", text(page))
    assert not found, found


@pytest.mark.parametrize("page", PAGES)
def test_the_selling_rule_is_told_in_short(page):
    found = re.findall(r".{0,80}(?:unless it is above|not above its (?:50|\$)|lower of its (?:two )?averages).{0,60}", text(page))
    assert not found, found


@pytest.mark.parametrize("page", PAGES)
def test_the_averages_of_the_rule_are_not_typed(page):
    found = re.findall(r".{0,60}\b(?:50|200)[- ]days?\b.{0,40}", text(page))
    assert not found, found


def test_the_numbers_are_those_of_the_record():
    from src.engine.track_record import live_config_at
    now, cfg = rule_numbers.rule_figures(pd.Timestamp("2027-01-01")), live_config_at(pd.Timestamp("2027-01-28"))
    assert (now["n"], now["line"], now["buy"], now["keep"]) == (cfg["top_n"], cfg["buffer_n"], cfg["ema_period"], cfg["exit_ema_period"])
    assert (now["each"], now["sector"], now["back"], now["side"]) == (round(cfg["buy_size"] * 100), round(cfg["sector_cap"] * 100), list(cfg["weight_reset_months"]), cfg["cost_bps"] / 200)


def test_an_insurer_and_a_holding_company_count_as_filed():
    """HDFC Life on one row of the Screener: profit +0.3%, profit a share +15.4%. The first left its other income out, the second did not."""
    q = profits.read()
    assert profits.as_reported(q[q["symbol"].isin(["HDFCLIFE", "GICRE", "LICI", "BAJAJHLDNG", "HDFCBANK"])]).all()
    assert not profits.as_reported(q[q["symbol"].isin(["TCS", "RELIANCE", "BSE", "JMFINANCIL"])]).any()
    g = profits.growth(q, pd.Timestamp("2026-09-30"))
    assert g.at["HDFCLIFE", "growth"] == pytest.approx(16.5, abs=.1)
    # a frame that does not come from the file is told by the heading of its sales, as before
    assert profits.as_reported(pd.DataFrame({"sales_label": ["Revenue", "Sales"]})).tolist() == [True, False]


@pytest.mark.parametrize("page", ("screener", "guide", "watchlist", "dashboard", "actions", "portfolio"))
def test_a_share_is_past_its_selling_limit(page):
    """One thing had three names: "past its selling limit", "meets a selling rule", "past a selling line". A line is what a picture draws (the Stock page's)."""
    found = re.findall(r".{0,60}(?:selling lines?|meets? a selling rule)\b.{0,40}", text(page))
    assert not found, found
