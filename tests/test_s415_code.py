"""S415, part 2: the code of the new pages read by someone who did not write it (2 January 2027)."""
from __future__ import annotations

import inspect
import shutil
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd

from src.newlook import frame
from src.newlook.figures import guide
from src.loaders import nse_long
from src.newlook.lib import book_figures, index_counts, index_past, kept, market_figures, paid, pieces, record, sector_counts, share_past, shares, studies, version
from tests.test_s388_second_reader import PAGES, cut, said


def test_only_a_symbol_of_the_exchange_is_taken_from_a_holdings_file():
    """A broker's file also has lines such as a total or a note: they were kept as shares, and written into the page as they stood."""
    sym = cut("actions", "const SYM=", "/* what can be a symbol")
    take = cut("actions", "function csv(text){", "\n\n/* ---------- 6.")
    files = ["Instrument,Qty.,Avg. cost\nTITAN-EQ,5,3500\nM&M,2,\nBAJAJ-AUTO,1,9000\nTotal (3 shares),8,\n<b>note</b>,1,1\n", "a,b\n1,2\n"]
    got = said("const all=csv(FILE),out=all&&[all.filter(m=>SYM.test(m.s)).map(m=>[m.s,m.q,m.price]),all.filter(m=>!SYM.test(m.s)).map(m=>m.s)];out",
               [{"FILE": f} for f in files], before=f"const F={{was:{{}}}},known=()=>false;{sym}{take};")
    assert got == [[[["TITAN", 5, 3500], ["M&M", 2, None], ["BAJAJ-AUTO", 1, 9000]], ["TOTAL (3 SHARES)", "<B>NOTE</B>"]], None]
    page = cut("actions", "function load(){", "function own(){") + cut("actions", "if(e.target.id!=='csv'", "'The file could not be read")
    assert page.count("SYM.test(m.s)") == 3 and "this line was left out" in page       # what the browser kept, the file, and the words for what was left out


def test_an_address_of_the_site_before_or_in_capitals_opens_the_list_it_names():
    """A kept link with ?sys=nano, as today's pages write it, opened the Total Market's plan and record without a word."""
    theme = (PAGES.parent / "theme.js").read_text(encoding="utf-8")
    asked = theme[theme.index("const listWord="):theme.index("/* the list a reader chose goes with him")]
    got = said("out", [{"Q": q} for q in ("?sys=nano", "?sys=1000", "?sys=750", "?list=SMALL", "?list=nosuch", "?list=small&sys=1000", "")],
               before=f"const location={{search:Q}};{asked};const out=listAsked();")
    assert got == ["small", "n1000", "tm", "small", None, "small", None]


def test_no_page_reads_the_part_of_an_address_unguarded():
    """A % that is no code after the # stopped eight pages: "could not be drawn just now"."""
    for page in PAGES.glob("*/page.js"):
        assert "decodeURIComponent(location.hash" not in page.read_text(encoding="utf-8"), page.parent.name
    assert "catch {return ''}})(), part" in (PAGES.parent / "frame.js").read_text(encoding="utf-8")


def test_a_choice_the_screener_does_not_have_is_told():
    page = (PAGES / "screener" / "page.js").read_text(encoding="utf-8")
    assert "||void st.lost.push(x.trim())" in page and "This link asks for ${and(" in page and "if(LOST.length){LOST=[];notices()}" in page


def test_an_industry_with_a_comma_in_its_name_stays_one_choice():
    """Two industries, one of them "Gems, Jewellery And Watches": the page's own address was split inside that name and the filter was lost."""
    known = ["gems, jewellery and watches", "private sector bank", "gems"]
    asked = ["Private Sector Bank,Gems, Jewellery And Watches", "gems, jewellery and watches", "Gems,Private Sector Bank", "Foo, Private Sector Bank", "20", ",,"]
    page = (PAGES / "screener" / "page.js").read_text(encoding="utf-8")
    got = said("const out=namesIn(ASKED,KNOWN)", [{"ASKED": a, "KNOWN": known} for a in asked], before=cut("screener", "function namesIn", "function read(q){"))
    assert got == [["Private Sector Bank", "Gems, Jewellery And Watches"], ["gems, jewellery and watches"], ["Gems", "Private Sector Bank"], ["Foo", "Private Sector Bank"], ["20"], ["", ""]]
    # the notice stands until the reader chooses: the address is kept while it does, and nothing is called missing before the list asked for has come
    assert "LATER||LOST.length?location.href" in page and "LOST=LATER?[]:st.lost" in page


def test_a_line_of_names_under_lines_with_figures_loses_none():
    """"TCS 10 / INFY 5 / ITC, SBIN, RELIANCE" gave three shares and an empty box; a row of a statement is still one share."""
    page = (PAGES / "watchlist" / "page.js").read_text(encoding="utf-8")
    at = page.index("const W=J.map((x,i)=>({...x,i,r:what(x.t)}))")
    row = page[at:page.index("});\n  if(!add.length", at)]
    know = "const KNOWN={ITC:'ITC',SBIN:'SBIN',RELIANCE:'RELIANCE','Reliance Industries':'RELIANCE'},what=t=>KNOWN[t]?{c:KNOWN[t]}:null,isFig=w=>/^[\\d.,]+$/.test(w),isIsin=()=>false,plain=t=>t;"
    piece = "const out=[],take=t=>out.push(t);(()=>{const J=cells.filter(c=>!isFig(c)).map(t=>({t,n:0,star:false})),it=J;" + row + "})()"
    got = said(piece, [{"cells": c} for c in (["ITC", "SBIN", "RELIANCE"], ["ITC", "SBIN", "Nobody"], ["RELIANCE", "Reliance Industries", "5"], ["RELIANCE", "Nobody"])], before=know)
    assert got == [["ITC", "SBIN", "RELIANCE"], ["ITC", "SBIN", "Nobody"], ["RELIANCE"], ["RELIANCE", "Nobody"]]


def test_what_a_browser_kept_in_another_form_does_not_stop_a_page():
    theme = (PAGES.parent / "theme.js").read_text(encoding="utf-8")
    kept = theme[theme.index("const keptList="):theme.index("let mine=new Set(")]
    asked = [["mine", '["TCS",null,5]'], ["mine", "{}"], ["mine", "[1"], ["watch", '[null,{"c":"TCS"},{"d":1},5]'], ["watch", None]]
    got = said("const out=keptList(K)", [{"K": k, "V": v} for k, v in asked], before="const store={get:()=>V};" + kept)
    assert got == [["TCS"], None, None, [{"c": "TCS"}], None]
    for name in ("theme.js", "pages/stock/page.js"):
        assert "JSON.parse(store.get('mine')" not in (PAGES.parent / name).read_text(encoding="utf-8") and "JSON.parse(store.get('watch')" not in (PAGES.parent / name).read_text(encoding="utf-8")
    assert "typeof w.q!=='string'||!w.on" in (PAGES / "screener" / "page.js").read_text(encoding="utf-8")


# ── a record that begins at a month's last close, as each new one does from January 2027 ──────

DAYS = pd.DatetimeIndex(["2026-11-02", "2026-11-30", "2026-12-01", "2026-12-31", "2027-01-01"])


def _list(months: dict, closes: pd.DataFrame, held: list, equity: pd.Series) -> SimpleNamespace:
    book = pd.DataFrame(held, columns=["Period Start", "Symbol", "Action", "Weight %"])
    names = sorted(set(book["Symbol"]))
    return SimpleNamespace(system="x", as_of=closes.index[-1], ledger={"months": months}, deep=closes, record={"tradebook": book},
                           series=SimpleNamespace(equity=equity, marks=closes, table=pd.DataFrame({"Symbol": names, "Weight %": [100 / len(names)] * len(names), "Entry Date": ["2026-12-01"] * len(names)})))


def test_the_list_held_when_a_record_begins_is_counted_until_the_next_purchase():
    """With worked-out months before it, `sizes` had no list at all and stopped the whole Dashboard for about a month."""
    px = pd.DataFrame({"A": [10, 11, 12, 13, 14.], "B": [20, 21, 22, 23, 24.]}, index=DAYS)
    y = _list({"2026-12": {"origin": "backfill", "strategy": .01}, "2027-01": {"origin": "recorded"}}, px,
              [["2026-12-01", "A", "BUY", 50.], ["2026-12-01", "B", "BUY", 50.], ["2026-12-31", "A", "HOLD", 50.], ["2026-12-31", "B", "HOLD", 50.]], pd.Series([1, 1, 1, 1.1, 1.2], index=DAYS))
    flat = pd.DataFrame({k: [1.] * 5 for _, k in book_figures.SIZES}, index=DAYS)
    got = book_figures.sizes(y, flat, {"indices": {}}, None, {})
    assert got["since"] == "2026-12-31"
    smaller = next(r for r in got["rows"] if r["n"] == book_figures.SMALLER)
    assert smaller["p"] is None or abs(smaller["p"] - 50 * (14 / 13 + 24 / 23 - 2)) < .01


def test_a_record_has_no_row_for_the_month_it_was_only_bought_in():
    px = pd.DataFrame({"A": [11, 12, 13.]}, index=DAYS[[1, 3, 4]])
    index = pd.Series([100, 101, 102.], index=px.index)
    y = _list({}, px[1:], [["2026-12-31", "A", "BUY", 100.]], pd.Series([1, 1.01], index=px.index[1:]))
    assert [r["m"] for r in record.months(y, index, index, index)] == ["2027-01"]
    y.as_of = px.index[1]                       # on the evening it is bought that row is all there is
    assert [r["m"] for r in record.months(y, index, index, index)] == ["2026-12"]


# ── what is kept, and under which name ────────────────────────────────────────

def test_a_long_count_that_found_nothing_is_asked_again(tmp_path, monkeypatch):
    """The long file was named and its bytes did not come: the Guide, the Screener and the stock page stood without their studies for a week."""
    monkeypatch.setenv("APP_DISK_MEMO_DIR", str(tmp_path))
    answers, asked = [{}, {"back": 1}, {"back": 2}], []

    def count() -> dict:
        asked.append(1)
        return answers[len(asked) - 1]
    assert [version.counted("newlook_try", "k", count, "try") for _ in range(4)] == [{}, {"back": 1}, {"back": 1}, {"back": 1}] and len(asked) == 2


def test_figures_of_last_evening_are_not_kept_under_tonights_name(tmp_path, monkeypatch):
    """New data came in the seconds between app.py's prices and the page's figures: every later reader had last evening's as the newest."""
    monkeypatch.setenv("APP_DISK_MEMO_DIR", str(tmp_path))
    monkeypatch.setattr(kept.night, "take", lambda *a, **k: None)
    monkeypatch.setattr(kept.night, "last", lambda *a, **k: None)
    data = {"name": "A", "close": 1}
    k = kept.Kept("try_s415", lambda: data["name"])
    k.ready()                                           # a run begins, and app.py reads the prices of A
    close, data["name"], data["close"] = data["close"], "B", 2
    assert k.figures(lambda: {"close": close}) == {"close": 1} and k.ready() is None
    assert k.figures(lambda: {"close": data["close"]}) == {"close": 2} and k.ready() == ({"close": 2}, True)

    def turned() -> dict:                               # and when it comes while they are made
        data["name"] = "D"
        return {"close": 3}
    data["name"] = "C"
    k.ready()
    assert k.figures(turned) == {"close": 3} and k.ready() == ({"close": 2}, False)


def test_the_names_turn_in_the_morning_of_the_first_not_at_midnight(monkeypatch):
    from src.core import market_time
    at = lambda *t: monkeypatch.setattr(market_time, "ist_now", lambda: datetime(*t))  # noqa: E731
    said_ = []
    for t in ((2027, 1, 31, 23, 59), (2027, 2, 1, 0, 1), (2027, 2, 1, 7, 59), (2027, 2, 1, 8, 1), (2027, 2, 28, 20, 0)):
        at(*t)
        said_.append(version.month())
    assert said_ == ["2027-01", "2027-01", "2027-01", "2027-02", "2027-02"]


def test_without_the_sector_indices_one_sentence_is_left_out():
    assert studies.led_again(pd.DataFrame({"nifty_500": [1., 2.]}, index=DAYS[:2])) is None


def test_rows_that_cannot_be_written_travel_with_the_figures_and_leave_nothing_behind(tmp_path, monkeypatch):
    """A full disk: four pages showed no row, each visit counted the page again, and each try left a folder that nobody swept."""
    monkeypatch.setenv("APP_DISK_MEMO_DIR", str(tmp_path / "memo"))
    monkeypatch.setattr(kept.night, "take", lambda *a, **k: None)
    monkeypatch.setattr(kept.night, "last", lambda *a, **k: None)
    monkeypatch.setattr(kept.night, "files", lambda *a, **k: None)
    monkeypatch.setattr(pieces, "_made", lambda: tmp_path / "made")
    k, made = kept.Kept("try_rows", lambda: "A"), []
    make = lambda: made.append(1) or {"as_of": "2027-01-01", "_each": pieces.each("try", {"TCS": [1]})}  # noqa: E731
    assert pieces.figures(k, make)["_each"]["at"] and len(made) == 1
    shutil.rmtree(tmp_path / "made")
    monkeypatch.setattr(Path, "rename", lambda *a: (_ for _ in ()).throw(OSError("no space left")))
    for _ in range(3):
        assert pieces.figures(k, make)["_each"]["rows"] == {"TCS": [1]}
    assert len(made) == 2 and list((tmp_path / "made").iterdir()) == []


def test_an_empty_list_of_actions_does_not_reach_to_today(tmp_path, monkeypatch):
    (tmp_path / "recent.json").write_text("[]", encoding="utf-8")
    monkeypatch.setattr(version, "held", lambda name: tmp_path / "recent.json")
    from src.loaders import nse_prices
    monkeypatch.setattr(nse_prices, "load", lambda: {"actions": pd.DataFrame({"kind": ["dividend"], "symbol": ["ITC"], "ex_date": ["2026-11-30"], "purpose": ["Dividend - Rs 2 Per Share"]})})
    assert paid.payments(pd.Timestamp("2027-01-01"), lambda s: s)[1] == pd.Timestamp("2026-11-30")


def test_a_starting_month_is_told_as_usual_when_it_is_five_years_old():
    """Twelve starts of four years came in on the first session of a year."""
    days = pd.bdate_range("2012-01-02", "2027-01-01")
    close = pd.Series(range(100, 100 + len(days)), index=days, dtype=float)
    assert index_past.by_start(close)["usual"]["to"] == "2021-12-31"


def test_a_first_part_is_not_kept_as_the_last_good_figures():
    assert 'if busy != "part" and not page.asks' in inspect.getsource(frame.mount)


def test_one_question_to_the_store_that_fails_names_no_page_anew(tmp_path, monkeypatch):
    """The release names the same closes another way: after one failed question every kept page had another name for ten minutes, and was made again."""
    clock, r2 = [0.0], ["r2:aa"]
    monkeypatch.setattr(nse_long, "_PUBLISHED", {})
    monkeypatch.setattr(nse_long, "time", SimpleNamespace(monotonic=lambda: clock[0]))
    monkeypatch.setattr(nse_long, "_named_on_r2", lambda name: r2[0])
    monkeypatch.setattr(nse_long, "_named_by_release", lambda base, name: "release:xx")

    def at(seconds, says):
        clock[0], r2[0] = float(seconds), says
        return nse_long.published(cache=tmp_path)
    assert at(0, "r2:aa") == "r2:aa" and at(700, None) == "r2:aa"
    assert at(730, "r2:bb") == "r2:aa" and at(770, "r2:bb") == "r2:bb"          # asked again after a minute, not after ten
    assert at(770 + nse_long.R2_SILENT_S + 601, None) == "release:xx"           # silent for six hours: what the site then reads names it
    monkeypatch.setattr(nse_long, "_PUBLISHED", {})
    assert at(0, None) == "release:xx"
    # Another page has read the release meanwhile: its copy is what the site draws from, so it gives the name at once (S422).
    monkeypatch.setattr(nse_long, "_PUBLISHED", {})
    assert at(0, "r2:aa") == "r2:aa"
    monkeypatch.setattr(nse_long, "_held_revision", lambda path: "release:xx")
    assert at(700, None) == "release:xx"


def test_foreign_money_of_days_we_have_no_closes_for_waits():
    """With our closes two sessions behind, what was traded on 1 January was counted into December."""
    nsdl = pd.DataFrame({"date": ["2026-12-31", "2027-01-01", "2027-01-04"], "equity_net": [1, 2, 4], "primary_net": 0, "exchange_net": 0})
    got = market_figures.by_trading_day(nsdl, pd.DatetimeIndex(["2026-12-29", "2026-12-30", "2026-12-31"]))
    assert list(zip(got["day"].dt.day, got["equity_net"], strict=True)) == [(31, 2)]


def test_a_month_that_ends_before_a_weekend_is_over():
    """October 2026 ended on Friday the 30th and stood on Indices only from Monday on; both counts ask NSE's calendar now."""
    days = pd.bdate_range("2022-01-03", "2026-10-30")
    s = pd.Series(np.linspace(100, 200, len(days)), days)
    assert index_counts.ten_months(s)["rows"][-1]["month_end"][:7] == "2026-10" and index_counts.ten_months(s[:-1])["rows"][-1]["month_end"][:7] == "2026-09"
    assert "if ends and not closes_month(moves.days[-1])" in inspect.getsource(sector_counts.lead_lasts)


def test_what_is_traded_on_a_usual_day_is_counted_one_way():
    """While the volumes are a day behind the closes, Market took nineteen days and the other pages twenty."""
    days = pd.bdate_range("2026-11-02", periods=30)
    close = pd.DataFrame({s: 1e7 for s in "ABC"}, index=days)
    volume = pd.DataFrame({s: np.arange(30.) ** 2 + k for k, s in enumerate("ABC")}, index=days)[:-1]
    each = shares.usual_day(shares.rupees_traded(close, volume))
    got = book_figures.traded_a_day(list("ABCD"), close, volume)
    assert got["D"] is None and all(abs(got[s] - each[s]) < 1e-3 for s in "ABC")
    assert share_past.traded(close, volume, list("ABC")) == round(each["B"])
    assert each["A"] == np.median(np.arange(9., 29) ** 2)
    volume.loc[days[12]:, "A"] = np.nan                 # halted for a month: no usual day, asked for alone as among others
    assert book_figures.traded_a_day(["A"], close, volume) == {"A": None} and book_figures.traded_a_day(["A", "B"], close, volume)["A"] is None


# ── from the lists of the keyboard and of the charts (docs/archive/S422_SKILLS) ────────────────

def test_who_stands_on_a_row_stays_on_it_when_the_rows_are_drawn_anew():
    """After a search the figures of the opened share came later, all rows were drawn again, and the next Tab went to the first row, 16,000 px above."""
    page = (PAGES / "screener" / "page.js").read_text(encoding="utf-8")
    table = page[page.index("function table(){"):page.index("after(n,show);")]
    assert table.index("document.activeElement") < table.index("$('#bd').innerHTML") < table.index("roving(on);refocus(")


def test_the_guides_year_begins_where_the_high_is_counted_and_shows_its_day():
    """The close began at 400.60 on 30 December, far above the line "one-year high 363.85", and the day of the high, every third being drawn, was left out."""
    from src.engine.calendar_momentum import year_window_start
    source = inspect.getsource(guide)
    assert "year = days[max(0, year_window_start(days, len(days) - 1)):]" in source and ".union([p[year].idxmax()])" in source
    days = pd.bdate_range("2025-11-03", "2027-01-01")
    assert days[year_window_start(days, len(days) - 1)] == pd.Timestamp("2026-01-01")


def test_a_list_that_could_not_be_read_has_no_shares_no_record_and_no_plan():
    """The sectors file taken away on 2 January 2027: Guide and Data, which ask for the shares without asking `unread`, could not be drawn."""
    from src.newlook.figures import guide
    from src.newlook.lib import systems
    y = systems.System.__new__(systems.System)
    y.__dict__.update(unread="nse_tv_classification.csv", ledger={"months": {"2026-12": {"origin": "recorded"}}}, system="750")
    assert len(y.book) == 0 and "Symbol" in y.book and y.record == {} and y.emptied is None
    assert list(y.plan.buys) == [] and guide.holdings(y) == ([], []) and guide.live_line(y, None) == []
    script = (Path(guide.__file__).parents[3] / "static/newlook/pages/guide/page.js").read_text(encoding="utf-8")
    assert "D.unread?'Which shares the portfolio holds could not be read just now.'" in script and "...D.unread?[]:[['on'" in script


def test_a_change_whose_size_is_not_named_leaves_the_others_countable(monkeypatch):
    """Three of 36 past days: an offer of new shares without a factor, checked and right, and the whole Data page could not be drawn (S423)."""
    from src.loaders import nse_prices
    from src.newlook.lib import changes, paid
    day = pd.Timestamp("2026-09-24")
    row = {"symbol": "ABC", "ex_date": "2026-09-22", "session": "2026-09-22", "kinds": ["rights"], "factor": None, "status": "ok"}
    monkeypatch.setattr(nse_prices, "load", lambda: None)
    monkeypatch.setattr(changes, "printed", lambda held: (pd.DataFrame(columns=changes.COLS), pd.DataFrame()))
    monkeypatch.setattr(changes, "rows_of", lambda _day: [row])
    got = changes.table(day)[0]
    assert got["status"].tolist() == ["ok"] and got["factor"].isna().all() and got["factor"].dtype == float
    days = pd.bdate_range("2025-09-01", day)
    given = pd.DataFrame({"date": [pd.Timestamp("2026-08-03")], "rupees": [2.0], "odd": [False]})
    paid.year("ABC", given, pd.Series(100.0, index=days), got, pd.Series(100.0, index=days), day, False)


def test_the_money_of_today_is_counted_under_every_size_name_a_share_can_have():
    """The names of the sizes changed in one place, and Portfolio said 0% in small and micro companies where the Dashboard said 80% (S423)."""
    from src.newlook.figures import portfolio
    ex = pd.DataFrame([[kind, pd.Timestamp("2026-12-31"), name, 100.0] for kind, name in (("size", "Small"), ("industry", "Finance"))], columns=["kind", "date", "name", "weight"])
    held = [{"x": name, "w": w, "i": "Finance"} for (name, _), w in zip(portfolio.GROUPS, (5, 5, 10, 50, 20))] + [{"x": "Nifty 1000", "w": 10, "i": "Finance"}]
    assert portfolio.made_of(None, ex, held, {})["size"][-1] == [10, 10, 50, 20]
