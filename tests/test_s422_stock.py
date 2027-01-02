"""S422, the stock page: what the reviews of 1 and 2 January 2027 found (docs/archive/S422_SKILLS, rows D6 to D8, W65 to W72, X11, X16, X25, C7, C11, C12),
and three finds of ours. Each is for all shares; the one it was seen on is named beside it."""
from __future__ import annotations

import json
import re
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np
import pandas as pd
import pytest

import tests.test_s404_stock_page as drawn
from src.newlook.figures import stock
from src.newlook.lib import stock_words
from tests.test_s388_stock import said
from tests.test_s404_stock_page import ENDS, page, quarter, share

NEW = Path(__file__).resolve().parents[1] / "static" / "newlook" / "pages" / "stock"
HTML, CSS, JS = ((NEW / f"page.{k}").read_text(encoding="utf-8") for k in ("html", "css", "js"))
T = pd.Timestamp
NB, RS = "\u00a0", "\u20b9"


@pytest.fixture(autouse=True)
def as_in_a_browser(monkeypatch):
    """A page's script is a module there: a name that was never declared stops it. In node it did not, and a broken page passed every test."""
    monkeypatch.setattr(drawn, "BROWSER", "'use strict';" + drawn.BROWSER)


# ── a lakh of crores (D7) ─────────────────────────────────────────────────────

@pytest.mark.parametrize(("v", "is_"), [(372543, "3.73 lakh"), (98000.4, "98,000"), (99999.7, "1.00 lakh"), (100000, "1.00 lakh"), (1799999, "18.0 lakh"), (47364, "47,364"), (8.25, "8.2"), (.05, None)])
def test_a_lakh_crore_is_written_as_on_every_page(v, is_):
    """ITC: "The whole company costs 3,72,543 Cr."; the other pages write 3.73 lakh Cr."""
    assert stock_words.crore(v).replace(NB, " ") == (f"{RS}{is_} Cr" if is_ else f"{RS}5 lakh")
    assert f"costs <b>{stock_words.crore(v)}.</b>" in said(d__cap=v)[0]["intro"]


def test_two_sums_side_by_side_are_written_one_way():
    """A figure in lakhs of crores beside one in crores, in one sentence: "from 99,000 to 1.02 lakh Cr" would be read as lakhs twice."""
    assert [stock_words.bare(*v).replace(NB, " ") for v in ((5000, 18464), (5000, 130000), (130000, 99000))] == ["5,000", f"{RS}5,000 Cr", f"{RS}1.30 lakh Cr"]
    got = page(share([quarter(ENDS[-1], 2.0)]), "return[98000,99999.6,130000,-130000,1234567].map(crs)")
    assert [t.replace(NB, " ") for t in got] == [f"{RS}98,000 Cr", f"{RS}1.00 lakh Cr", f"{RS}1.30 lakh Cr", f"\u2212{RS}1.30 lakh Cr", f"{RS}12.3 lakh Cr"]


# ── a day on which the market itself moved much (finds 17 and 20) ─────────────

def moved(monkeypatch, last: float, its_days=None) -> dict:
    """The figures of a share that fell 5% on a day on which the market moved by `last` per cent; on other days it moves by 0.5%."""
    days = pd.bdate_range("2023-06-01", "2024-06-04")
    p = pd.Series(100.0, index=days)
    p.iloc[1::2], p.iloc[-1] = 101.0, 95.0
    m = pd.Series(1000.0 * np.cumprod(1 + np.where(np.arange(len(days)) % 2, .005, -.005)), index=days)
    m.iloc[-1] = m.iloc[-2] * (1 + last / 100)
    none = pd.Series(float("nan"), index=days)
    monkeypatch.setattr(stock, "lines_of", lambda *_: (none, none))
    return stock.price(NS(all=NS(day=days[-1], index=m if its_days is None else m.drop(days[its_days])), rupees=pd.DataFrame(), highs={}), "AAA", p)


def test_the_market_s_own_large_move_is_told_beside_the_share_s(monkeypatch):
    """4 June 2024: the market fell 6.8%, and 637 of 749 pages told a large move "for it" and not a word of the market."""
    d = moved(monkeypatch, -6.78)
    assert d["market"] == [-6.78, 100]
    w, _ = said(price__market=d["market"], price__move=-7.9, price__larger=98)
    assert w["h1"].endswith("<span>\u22127.9%, a very large move for it, larger than on 98 of 100 days of the last year. The market fell 6.8%.</span>")
    assert said(price__market=[3.96, 99], price__move=.2, price__larger=9)[0]["h1"].endswith("a calm day for it. The market rose 4.0%.</span>")
    stuck = {"traded": 1.0, "usual": 9.0, "since": "2026-12-24", "free": None}
    assert said(price__market=[-6.78, 100], price__move=-5.0, at_limit={"now": "L", "L": [], "H": [], "of": 10, "run": {"L": False, "H": False}}, stuck=stuck)[0]["h1"].endswith("at its lowest allowed price all day. The market fell 6.8%.</span>")


def test_an_ordinary_day_of_the_market_is_not_told(monkeypatch):
    assert moved(monkeypatch, .1)["market"][1] == 0
    for m in ([-.11, 13], [1.0, 79], None):
        assert "market" not in said(price__market=m)[0]["h1"].lower()
    assert "market" not in said()[0]["h1"].lower()                                             # figures made before this was counted


@pytest.mark.parametrize("gone", [-1, -2])
def test_the_market_s_move_is_of_the_same_session_or_not_told(monkeypatch, gone):
    """An index whose day, or the day before it, is missing has a move over other days than the share's own."""
    assert moved(monkeypatch, -6.78, gone)["market"] is None


# ── the first results of a company just listed (find 32) ──────────────────────

@pytest.mark.parametrize(("newest", "listed", "elsewhere", "due"), [
    ("2023-12-31", "2024-05-23", False, "2024-06-13"),          # Go Digit: told on 11 June; the page said it was due by 30 May
    ("2023-12-31", "2024-05-23", True, "2024-05-30"),           # traded on another exchange before: no public offer, the usual day
    ("2023-12-31", "2024-06-03", False, None),                  # the usual day had passed before it was listed
    ("2026-06-30", "2026-10-26", False, "2026-11-16"),          # two days after the 14th
    ("2026-06-30", "2026-10-20", False, "2026-11-14"),          # 21 days end before the usual day, which stays
    ("2026-06-30", "2026-11-05", None, None),                   # nobody knows whether it was traded before: the 14th or the 26th
    ("2026-06-30", "2026-10-20", None, "2026-11-14"),           # the same day either way
    ("2026-09-30", "2003-02-26", False, "2027-02-14"), ("2026-09-30", None, False, "2027-02-14"), (None, "2026-12-01", False, None)])
def test_a_company_just_listed_has_21_days_for_its_first_results(newest, listed, elsewhere, due):
    assert stock.next_due(newest and T(newest), listed and T(listed), elsewhere) == (due and T(due))


# ── the sentences (D6, W65 to W72, N3) ────────────────────────────────────────

def test_a_small_line_has_its_own_subject():
    """"351 Cr a day", an empty line, "is traded. No founder controls it."."""
    w, _ = said()
    assert w["k5"].endswith("a day") and w["l5"].startswith("Traded on a usual day. ")


def test_a_share_that_left_the_exchange_is_not_told_as_one_our_lists_leave_out():
    """JBCHEPHARM: "it buys only from its three lists, and JB Chemicals is on none of them"; it left the NSE, whoever lists it."""
    gone, other = (said(on=False, lists=[], who={"kind": k})[0]["rule"] for k in ("gone", "listed"))
    assert gone.endswith("cannot be bought:</b> it is no longer traded on the NSE.") and other.endswith("cannot be bought:</b> Sai Life is in none of our three groups of companies.")


def test_a_loss_has_no_profit_to_set_a_price_against():
    """"There are no times of profit" is no English."""
    w, _ = said(earn={"lender": False, "times": None, "timesx": None, "times_kind": "loss", "times_wo": None, "times_why": "loss", "loss_without_other": False})
    assert w["k3"] == "No profit to compare" and w["h8"] == "It made a loss, so there is no profit to set its price against."
    source = Path(stock_words.__file__).read_text(encoding="utf-8")
    assert not re.search(r"times of (?:a year|profit)|by our own measure|the most it may (?:fall|rise)|selling rules?\b", source)


def test_the_exchange_s_word_for_free_shares_stands_once(monkeypatch):
    monkeypatch.setattr(stock, "changed", lambda *_: [["2024-03-01", "bonus", .5, "ok"], ["2025-03-03", "split", .2, "ok"], ["2026-03-02", "bonus", .5, "ok"]])
    p = pd.Series(100.0, index=pd.bdate_range("2023-06-01", "2026-12-31"))
    told = [n[2] for n in stock.notes_of(NS(), "AAA", {"was": None, "code": "AAA"}, p, False)]
    assert [t.split(":")[0] for t in told] == ["Free shares (a bonus issue)", "A split", "Free shares"]


def test_the_middle_share_is_of_the_750_and_not_of_the_list():
    """"The list" is the 20 held on paper; the middle one is of the 750, or of the shares of the list it has its place in."""
    f = share([quarter(ENDS[-1], 2.0)])
    names = [page(f | {"META": f["META"] | {"main": k}}, "return GROUP()") for k in ("tm", "n1000", "small")]
    assert names == ["the 750", "the Nifty 1000", "the smaller companies"] and "on the list when these months" not in JS and "that were on the list" not in JS


# ── the price picture (C7) ────────────────────────────────────────────────────

def line(held: bool, n: int = 250, top: int = 20) -> dict:
    """A share that falls from its high, under its average all year: ITC in 2026."""
    px = [[i, 364 - .3 * abs(i - top), 410 - .45 * i, 380 - .3 * i, None, 5, *([280 + .02 * i if i > 40 else None] if held else [])] for i in range(n)]
    on = str((T("2026-04-26") + pd.Timedelta(days=top)).date())
    f = share([quarter(ENDS[-1], 2.0)], px=px, d0="2026-04-26", ath=[480, "2024-09-26"], hi=[364, on], first="2026-12-25")
    f["W"]["AAA"]["on"] = held
    return f


def test_the_ground_under_a_price_that_does_not_begin_at_nought_is_not_filled():
    """ITC: a fall of 18% looked like one of two thirds."""
    got = page(line(False), "span='365';over='none';life();return seen('c-life',1280)")
    assert "url(#lit)" not in got["svg"] and 'class="line' in got["svg"]


def test_a_held_share_is_filled_down_to_its_selling_line_and_no_further():
    got = page(line(True), "span='365';over='none';life();return seen('c-life',1280)")
    assert "url(#lit)" in got["svg"]
    fill = re.search(r'<path class="bnd full_" d="([^"]+)" style="fill:url\(#lit\)"', got["svg"])[1]
    xs = [float(x) for x, _ in re.findall(r"(-?[\d.]+)[ ,](-?[\d.]+)", fill)]
    assert min(xs) > 1063 * 40 / 250 - 8                          # none where the line is not counted yet
    words = [t["t"].replace(NB, " ") for t in got["texts"]]
    assert "its selling line" in words and "Selling line" in got["table"]["head"] and not any("rule sells" in t for t in words)


@pytest.mark.parametrize("w", [1280, 390])
@pytest.mark.parametrize("top", [0, 20, 60, 120])
def test_no_line_runs_through_the_words_at_the_high(w, top):
    """"363.85, highest close" lay on the line of its average."""
    got = page(line(False, top=top), f"span='365';over='none';life();return seen('c-life',{w})")
    words = [t for t in got["texts"] if "highest close" in t["t"] or "of these 12 months" in t["t"] or "all-time" in t["t"]]
    d = re.findall(r'<path class="[^"]*(?:avg|line|ema)[^"]*" d="([^"]+)"', got["svg"])
    assert len(words) >= 2 and len(d) >= 2, re.findall(r'<path class="([^"]*)"', got["svg"])
    for t in words:
        wide = len(t["t"]) * 6.2
        a = t["x"] - {"end": wide, "middle": wide / 2}.get(t.get("text-anchor"), 0)
        for one in d:
            at = [(float(x), float(y)) for x, y in re.findall(r"(-?[\d.]+)[ ,](-?[\d.]+)", one)]
            assert not [q for q in at if a < q[0] < a + wide and t["y"] - 11 < q[1] < t["y"] + 2], t


# ── pictures of bars have a scale (C11, C12) ──────────────────────────────────

BARS = [["1 month", "2026-11-30", -2.7, 1.9, .4], ["3 months", "2026-09-30", 5.0, 12.0, 1.0], ["6 months", "2026-06-30", -11.0, 2.0, 1.0], ["12 months", "2025-12-31", -18.3, 22.0, 9.0]]


@pytest.mark.parametrize(("lo", "hi", "is_"), [(-18.3, 22, [-10, 10, 20]), (0, 18464, [10000]), (0, 23000, [10000, 20000]), (0, 0, []), (-.7, .4, [-.5]), (0, 142, [50, 100])])
def test_the_lines_of_a_scale_stand_at_round_figures(lo, hi, is_):
    got = page(share([quarter(ENDS[-1], 2.0)]), f"return levels({lo},{hi})")
    assert 0 not in got and all(lo <= k <= hi for k in got) and (len(got) >= 2 or not (lo or hi)) and len(got) <= 5
    assert set(is_) <= set(got) or len(is_) < 2


@pytest.mark.parametrize("w", [1280, 390, 320])
def test_the_periods_and_the_years_of_cash_are_drawn_against_a_scale(w):
    """Twelve bars with four figures, and twelve years of rupees with none."""
    cash = [[f"year Mar {n}", 9000 + 800 * i, 2000 + 100 * i, -5000] for i, n in enumerate(range(2016, 2027))] + [["half Sep 2026", 9000, 1200, -3000]]
    f = share([quarter(ENDS[-1], 2.0)], bars=BARS, cash=cash)
    for name, draw, at in (("c-three", "three()", ["+20%", "20%"]), ("c-cash", "cash()", ["5,000", "10,000"])):
        got = page(f, f"{draw};return seen('{name}',{w},{0 if w == 1280 else 16})")
        edge = max(b["x"] + b["w"] for b in got["bars"])
        scale = [t for t in got["texts"] if t["x"] > edge and re.fullmatch(r"[+\u2212]?[\d.,]+%?", t["t"])]
        assert len(scale) >= 2 and {t["t"] for t in scale} & set(at), (name, [t["t"] for t in got["texts"]])
        assert all(t["x"] + len(t["t"]) * 7.6 <= w + 1 for t in scale)


# ── read and heard (X11, X16, X25, D8) ────────────────────────────────────────

def test_the_words_on_the_pillar_are_ink():
    """By night 3.78 to 1 in the grey of the small words, the one place of all pages under 4.5; in ink 6.15."""
    assert "'of each \\u20B9100 it sells','n')" in JS


def test_a_choice_is_read_out_once_as_it_is_seen():
    """"The picture now shows Against the marketMarket": the long word and the short one, of which one is hidden."""
    said_ = re.findall(r"now shows '\+r\.nextElementSibling\.(\w+)", JS)
    assert len(said_) == 2 and set(said_) == {"innerText"}


def test_each_way_on_has_its_own_name():
    names = re.findall(r'<nav[^>]*aria-label="([^"]+)"', HTML)
    assert len(names) == len(set(names)) and len([n for n in names if n.startswith("On from ")]) == 5


def test_a_paragraph_over_the_whole_page_is_no_wider_than_it_can_be_read():
    assert re.search(r"\.across>\.say\{max-inline-size:48rem\}", CSS) and json.dumps(HTML).count("On the list") == 0


def test_a_name_that_ends_with_a_full_stop_gets_no_second_one():
    """"Today that is its parent company, John Cockerill S.A.." stood on two pages."""
    source = Path(stock_words.__file__).read_text(encoding="utf-8")
    assert """{whom[:1].lower() + whom[1:]}".removesuffix(".") + ".\"""" in source


def test_a_tab_names_its_page_first():
    pages = Path(stock_words.__file__).parents[3] / "static/newlook/pages"
    for name, title in (("screener", "document.title='Screener: '+"), ("stock", "document.title=w.full+': Stock'")):
        assert title in (pages / name / "page.js").read_text(encoding="utf-8")
