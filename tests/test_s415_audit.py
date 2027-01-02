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

def listed(address: str, kept: str | None, state: dict | None = None, kept_after: bool = False) -> list | str:
    """[the list a page starts with, its address after]. `state`: what this entry of the browser's history was seen with."""
    a = THEME.index("const listWord=")
    words = THEME[a:THEME.index("\n", THEME.index("const listFirst=", a))]
    stubs = "let A='',NOW;const location={get search(){return new URL(A).search},get hash(){return new URL(A).hash},get href(){return A}},history={state:STATE,replaceState:(s,t,u)=>{history.state=s;A=String(u)}},localStorage={getItem:()=>NOW??KEPT,setItem:(k,v)=>{NOW=v}};"
    got = said("A=U;" + words + ";const out=[listFirst(),A,NOW??KEPT];", [dict(U=address, KEPT=kept, STATE=state)], stubs)[0]
    return got[2] if kept_after else got[:2]


def test_a_page_opened_from_the_menu_shows_the_list_chosen_last_and_says_so_in_its_address():
    assert listed("https://x.in/actions", "small") == ["small", "https://x.in/actions?list=small"]
    assert listed("https://x.in/actions", None) == ["tm", "https://x.in/actions"]
    assert listed("https://x.in/actions?list=nifty1000", "small") == ["n1000", "https://x.in/actions?list=nifty1000"]
    assert listed("https://x.in/portfolio#months", "small") == ["tm", "https://x.in/portfolio#months"]       # a link to a part means the Total Market
    assert listed("https://x.in/screener#find", "small") == ["small", "https://x.in/screener?list=small#find"]      # "Find a share" of the menu means none (D1)


def test_the_list_of_a_link_goes_along_from_there():
    """Opened by a link with ?list=small, the page showed Smaller companies and every page of its menu Total Market (D7)."""
    assert listed("https://x.in/?list=small", None, None, kept_after=True) == "small"
    assert listed("https://x.in/", "small", {"list": "tm"}, kept_after=True) == "tm"                          # after Back: what stands on the screen
    assert listed("https://x.in/portfolio#months", "small", None, kept_after=True) == "small"                 # a link to a part is no choice


def test_back_shows_the_list_this_page_was_seen_with_and_a_link_names_it():
    """Actions with the Total Market, then Portfolio with Smaller companies, then Back: Actions showed Smaller companies, because its address named no list (S422)."""
    assert listed("https://x.in/actions", "small", {"y": 300, "list": "tm"}) == ["tm", "https://x.in/actions"]
    assert listed("https://x.in/actions", "total", None) == ["tm", "https://x.in/actions?list=total"]          # chosen by hand: a link sent to somebody says it
    keep = THEME[THEME.index("const listKeep="):THEME.index("const listFirst=")]
    assert "delete('list')" not in keep and "{...history.state,list:k}" in keep
    screener = (pages.STATIC / "pages/screener/page.js").read_text(encoding="utf-8")
    assert "shown:S.shown,list:S.list}" in screener and "a.searchParams.set('list',listWord(S.list))" in screener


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
    assert young == ["One is past a selling limit: A, 100th of those that pass both filters, past 90th place."]


# ── Dashboard ─────────────────────────────────────────────────────────────────

DASH = (pages.STATIC / "pages/dashboard/page.js").read_text(encoding="utf-8")


def test_the_first_screen_names_the_deepest_fall_the_site_knows():
    """37% stood there alone; the Backtest page opens with 66% (S415, both audits)."""
    said_ = DASH[DASH.index("sure('sure1'"):DASH.index("put('next'", DASH.index("sure('sure1'"))]
    assert "E9.pct" in said_ and said_.index("E9.pct,0)} at worst since") < said_.index("R.fell_pct,0)} since") and said_.index("This portfolio was never tested on past prices") < said_.rindex("E9.pct")
    ours = said_[said_.index("k==='nifty_500'&&E9?"):said_.index("This portfolio was never tested")]            # the Nifty 500's rule was tested, with these very shares (S446)
    assert "with shares of the Nifty" in ours and "E9.pct,0)} at worst since" in ours and "R.fell_pct" not in ours
    assert "lost:Math.round(DP*p/100)" in DASH          # the savings are counted with the same fall


def test_a_month_of_one_day_is_called_a_day():
    piece = cut("dashboard", "const [DAYS,MONTHDAYS]=", "\n") + "\nconst out=[DAYS,MONTHDAYS];"
    step = "const dt=s=>new Date(s+'T00:00Z'),iso=d=>d.toISOString().slice(0,10),HOL=new Set(['2027-01-26']),trades=s=>{const w=dt(s).getUTCDay();return w>0&&w<6&&!HOL.has(s)},step=(s,n)=>{const d=dt(s);d.setUTCDate(d.getUTCDate()+n);return iso(d)};"
    assert said(piece, [dict(D=dict(as_of="2027-01-01")), dict(D=dict(as_of="2027-01-29"))], step) == [[1, 20], [20, 20]]


def test_another_tabs_ticks_are_not_wiped():
    at = THEME.index("const keptList=")
    heard = THEME[at:THEME.index("\n", THEME.index("addEventListener('storage'", at))]
    got = said("let hear;const KEPT={mine:'[\"ITC\"]'},store={get:k=>KEPT[k]??null},addEventListener=(t,f)=>hear=f;document.querySelectorAll=()=>[];" + heard + ";KEPT.mine='[\"ITC\",\"TCS\"]';hear({key:'mine'});mine.add('SIGMAADV');const out=[...mine];", [dict(x=0)], "")
    assert got == [["ITC", "TCS", "SIGMAADV"]]


# ── names ─────────────────────────────────────────────────────────────────────

def test_the_smaller_companies_have_their_whole_names():
    """The day's file of prices cuts a name after 25 letters; NSE's list of companies has it whole."""
    from src.newlook.lib import names
    small = pd.read_csv("data/indices/ind_nanocap_list.csv")
    said_ = {s: names.full(s, n) for s, n in zip(small["Symbol"], small["Company Name"])}
    assert said_["KOVAI"] == "Kovai Medical Center & Hospital"
    assert not [n for n in said_.values() if n.endswith((" L", " IND", " ENG", " INS", " LT", " HO")) or "(I)" in n]
    assert names.full("RELIANCE", "Reliance Industries Ltd.") == "Reliance Industries"


def test_a_day_the_file_does_not_hold_yet_is_counted_by_the_files_own_rule():
    from src.newlook.lib import share_past as sp
    days = pd.bdate_range("2024-06-03", periods=640)
    px = pd.DataFrame({f"S{i}": [100 + (i - 5) * k * .02 for k in range(640)] for i in range(11)}, index=days)
    members = pd.DataFrame(True, index=days, columns=px.columns)
    file = pd.DataFrame({"above_200": 50.0, "above_50": 50.0, "hl252_highs": 5.0, "hl252_lows": 5.0, "hl252_total": 11.0, "beat_share": 1.0}, index=days[:-2])
    out = sp.to_day(file, px, members, days[-1])
    assert list(out.index) == list(days) and out.iloc[:-2].equals(file)
    assert out["hl252_highs"].iloc[-1] == 6 and out["hl252_lows"].iloc[-1] == 6          # the level share is at both
    assert round(out["above_200"].iloc[-1], 1) == round(5 / 11 * 100, 1)
    assert sp.to_day(out, px, members, days[-1]) is out                  # nothing missing: the file as it is
