"""S415: what the two blind audits of 1 January 2027 found wrong on the new pages, and what holds it right."""
from __future__ import annotations

from types import SimpleNamespace as NS

import pandas as pd
import pytest
import streamlit.runtime.scriptrunner as runner

from src.newlook import pages
from src.newlook.figures import data
from src.newlook.lib import fear, index_counts, index_past
from tests.test_s388_second_reader import cut, said

T = pd.Timestamp
THEME = (pages.STATIC / "theme.js").read_text(encoding="utf-8")
FRAME = (pages.STATIC / "frame.js").read_text(encoding="utf-8")


# ── an address that is no page ────────────────────────────────────────────────

@pytest.mark.parametrize("asked, told, run", [("screner", ("screner", ""), ("", "")), ("Screener", ("Screener", "screener"), ("", "screener")), ("screener", None, None), ("home", None, None), ("", None, None)])
def test_an_address_that_is_no_page_opens_the_new_dashboard_and_is_told(monkeypatch, asked, told, run):
    sent = []
    manager = NS(intended_page_script_hash="", intended_page_name=asked, set_script_intent=lambda *a: sent.append(a))
    monkeypatch.setattr(runner, "get_script_run_ctx", lambda: NS(pages_manager=manager))
    assert pages.lost() == told and sent == ([run] if run is not None else [])


def test_the_frame_tells_a_wrong_address_and_keeps_the_line():
    assert "There is no page" in FRAME and "S.lost = null" in FRAME


# ── the chosen list goes with the reader ──────────────────────────────────────

def listed(address: str, kept: str | None) -> list:
    """[the list a page starts with, its address after]."""
    a = THEME.index("const listWord=")
    words = THEME[a:THEME.index("\n", THEME.index("const listFirst=", a))]
    stubs = "let A='';const location={get search(){return new URL(A).search},get hash(){return new URL(A).hash},get href(){return A}},history={state:null,replaceState:(s,t,u)=>{A=String(u)}},localStorage={getItem:()=>KEPT,setItem:(k,v)=>{KEPT=v}};"
    return said("A=U;" + words + ";const out=[listFirst(),A];", [dict(U=address, KEPT=kept)], stubs)[0]


def test_a_page_opened_from_the_menu_shows_the_list_chosen_last_and_says_so_in_its_address():
    assert listed("https://x.in/actions", "small") == ["small", "https://x.in/actions?list=small"]
    assert listed("https://x.in/actions", None) == ["tm", "https://x.in/actions"]
    assert listed("https://x.in/actions?list=nifty1000", "small") == ["n1000", "https://x.in/actions?list=nifty1000"]
    assert listed("https://x.in/portfolio#months", "small") == ["tm", "https://x.in/portfolio#months"]       # a link to a part means the Total Market


def test_every_page_with_three_lists_starts_with_it_and_keeps_it():
    for p in ("dashboard", "actions", "portfolio", "screener"):
        page = (pages.STATIC / f"pages/{p}/page.js").read_text(encoding="utf-8")
        assert "listFirst()" in page and "listKeep(" in page, p


# ── figures ───────────────────────────────────────────────────────────────────

def test_a_late_file_touches_the_page_that_shows_it():
    assert data.read_by("nse_dii.csv", "Dashboard") == "Market"
    assert data.read_by("nse_all_time_highs.csv", "Every page, at start") == "Every page, at start"
    assert data.read_by("fii_dii_flows.csv", "Dashboard") == ""          # today's Dashboard alone reads it
    assert all(r[5] or r[0] for r in data.file_rows())


def test_an_index_stands_no_nearer_to_its_high_than_to_the_day_its_year_is_counted_from():
    """FMCG on 1 January 2027: 12 months \u221211.8%, from its one-year high \u221211.5%: the high left out 1 January 2026, its highest close."""
    days = pd.bdate_range("2025-12-15", "2027-01-01")
    s = pd.Series(100.0, index=days)
    s[T("2026-01-01")], s.iloc[-1] = 120.0, 90.0
    y = index_counts.past_year(s, days[-1])
    assert y.index[0] == T("2026-01-01") and y.max() == 120.0
    assert index_counts.past_year(s.drop(T("2026-01-01")), days[-1]).index[0] == T("2025-12-31")       # a holiday a year back: the last session before it
    assert index_counts.past_year(s.iloc[-5:], days[-1]).index[0] == days[-5] and index_counts.past_year(s.iloc[:0], days[-1]).empty


def test_the_fear_index_carries_its_own_day():
    days = pd.bdate_range("2024-01-01", "2027-01-01")
    v, c = pd.Series(13.0, index=days[:-1]), pd.Series(range(len(days)), index=days, dtype=float) + 100
    assert fear.figures(v, c, days[-1])["to"] == "2026-12-31"


def test_the_indices_count_months_as_market_does():
    got = said("const dt=s=>new Date(s+'T00:00Z');" + cut("indices", "n=B0?", "/* whole months").replace("n=", "const n=") + ":0;const out=n;", [dict(NOW="2027-01-01", B0="2024-09-26")], "")
    assert got == [27] == [round(index_past.months_between(T("2024-09-26"), T("2027-01-01")))]


def test_a_younger_list_names_a_share_past_the_last_place():
    young = said(cut("portfolio", "const crossed=", ";\n") + ";" + cut("portfolio", "const overLine=", "\n") + "\nconst out=overLine({line:20,buffer:90,shares:S});",
                 [dict(F={"rules": {"place": 90, "price": 20}}, S=[dict(s="A", hi=-4.0, st="sell", rule="place", pl=100), dict(s="B", hi=-3.0, st="hold", rule="place", pl=8)])], "const brief=s=>s,list3=and;")
    assert young == ["One is past a selling line of the rules from January 2027: A, 100th, below 90th place."]
