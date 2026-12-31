"""S388: Watchlist, Guide and Data of the new look: the counts no page of today had, the files a page fetches share by share, and what the three
pages have in common. Days, codes and prices are made up here; no share has code of its own."""
from __future__ import annotations

import gzip
import json
import re
import shutil
import subprocess
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np
import pandas as pd
import pytest

from src.newlook import pages
from src.newlook.figures import data, watchlist
from src.newlook.lib import changes, everybody, listed, packed, pieces

ROOT = Path(__file__).resolve().parents[1]
PAGES = ROOT / "static" / "newlook" / "pages"
SMALL = ("watchlist", "guide", "data")
NODE = shutil.which("node")
T = pd.Timestamp


# ── figures in files of their own ─────────────────────────────────────────────

@pytest.fixture
def made(monkeypatch, tmp_path):
    monkeypatch.setattr(pages, "STATIC", tmp_path)
    return tmp_path / "made"


def test_a_row_lies_in_the_piece_its_code_names(made):
    rows = {c: [i] for i, c in enumerate(("ITC", "M&M", "BAJAJ-AUTO", "20MICRONS", "TMPV"))} | {"TATAMOTORS": {"to": ["TMPV"]}}
    data = {"_each": pieces.each("t", rows), "_with": {"NAMES": pieces.table("names", {"n": [["ITC", "ITC"]]})}}
    folder = made / data["_each"]["at"].rsplit("/", 1)[1]
    for code, row in rows.items():
        assert json.loads(gzip.decompress((folder / f"{pieces.piece(code)}.bin").read_bytes()))[code] == row
    assert pieces.there(data) and pieces.each("t", rows) == data["_each"]           # the same rows, the same files
    (folder / "0.bin").unlink()
    assert not pieces.there(data)
    assert pieces.each("t", rows)["at"] == data["_each"]["at"] and pieces.there(data)


def test_without_a_place_to_write_the_rows_travel_with_the_figures(monkeypatch, tmp_path):
    (tmp_path / "made").write_text("a file where the folder should be")
    monkeypatch.setattr(pages, "STATIC", tmp_path)
    assert pieces.each("t", {"ITC": [1]}) == {"at": "", "of": pieces.PARTS, "rows": {"ITC": [1]}}
    assert pieces.table("names", {"a": 1}) == {"a": 1}


@pytest.mark.skipif(NODE is None, reason="node is not here")
def test_the_browser_finds_the_same_piece():
    js = re.search(r"^const piece = .*$", (ROOT / "static" / "newlook" / "frame.js").read_text(encoding="utf-8"), re.M)[0]
    codes = ["ITC", "M&M", "BAJAJ-AUTO", "3MINDIA", "GVT&D", "J&KBANK", "BOSCH-HCIL", "A" * 20]
    out = subprocess.run([NODE, "-e", f"{js}; console.log(JSON.stringify({json.dumps(codes)}.map(c => piece(c, {pieces.PARTS}))))"], capture_output=True, text=True, check=True).stdout
    assert json.loads(out) == [pieces.piece(c) for c in codes]


def test_a_year_of_closes_comes_back_from_its_letters():
    v = [101.25, np.nan, 99.4, 250.0, 180.33]
    lo, hi, text = packed.closes(v)
    back = [None if text[i] == " " else lo + (packed.SIGNS.index(text[i]) * 8100 + packed.SIGNS.index(text[i + 1]) * 90 + packed.SIGNS.index(text[i + 2])) / packed.TOP * (hi - lo)
            for i in range(0, len(text), 3)]
    assert (lo, hi) == (99.4, 250.0) and back[1] is None
    assert max(abs(a - b) for a, b in zip([x for x in v if x == x], [x for x in back if x is not None])) < .001
    assert packed.closes([np.nan]) == [0, 0, ""] and packed.closes([5.0, 5.0])[:2] == [5.0, 5.0]


def test_a_percentage_keeps_to_its_side_of_a_half():
    def back(t):
        return (packed.SIGNS.index(t[0]) * 90 + packed.SIGNS.index(t[1]) - 1000) / 10
    assert [back(packed.percent(x)) for x in (-7.3, 0, 12.44, 2.49, 2.51)] == [-7.3, 0, 12.4, 2.4, 2.6]
    assert packed.percent(float("nan")) == "  "


# ── splits, offers and split-offs ─────────────────────────────────────────────

def test_a_change_in_words():
    assert [changes.words(k, f) for k, f in (("split", .05), ("bonus", .75), ("bonus", 1 / 1.5), ("split", .4), ("consolidation", 10), ("rights", .9), ("split", None))] == \
        ["1 became 20", "3 became 4", "1 became 1.5", "1 became 2.5", "10 became 1", "", ""]
    assert changes.first({"bonus+split"}) == "split" and changes.first(["scheme"]) == "demerger"


def test_the_nightly_check_carries_on_where_the_printed_closes_end():
    rows = [{"symbol": "AAA", "ex_date": "2026-12-10", "session": "2026-12-10", "kinds": ["split"], "factor": .2, "printed": -.79, "ours": .05, "status": "ok"},
            {"symbol": "BBB", "ex_date": "2026-12-11", "kinds": ["demerger"], "factor": None, "status": "waiting"},
            {"symbol": "CCC", "ex_date": "2026-11-20", "session": "2026-11-20", "kinds": ["bonus"], "factor": .5, "printed": -.5, "ours": 0, "status": "ok"}]
    got = changes.announced(rows, T("2026-12-04"))
    assert list(got["code"]) == ["AAA", "BBB"] and list(got["status"]) == ["ok", "waiting"]
    # a share the monthly file of closes leaves out comes from the nightly check, however old; one it has is not told twice
    known = pd.DataFrame({"code": ["CCC"], "date": [T("2026-11-18")]})
    assert list(changes.announced(rows, T("2026-12-04"), known)["code"]) == ["AAA", "BBB"]
    assert list(changes.announced(rows, T("2026-12-04"), known.assign(code="DDD"))["code"]) == ["AAA", "BBB", "CCC"]


def test_the_changes_of_two_years_are_the_sites_own_and_none_is_counted_twice():
    table, raw = changes.table(T("2026-12-24"))
    if raw.empty:
        pytest.skip("NSE's printed closes are not on this machine")
    done = table[table["status"] == "ok"]
    assert not done.duplicated(["code", "date"]).any() and (done["date"] <= T("2026-12-24")).all()
    whole = done[done["kind"].isin(["split", "bonus", "consolidation"]) & done["printed"].notna()]
    assert ((1 + whole["printed"]) / (1 + whole["ours"]) / whole["factor"] - 1).abs().max() < .01
    assert (whole["ours"].abs() < .25).all()            # with the split taken out a day is an ordinary day


# ── names ─────────────────────────────────────────────────────────────────────

@pytest.fixture(scope="module")
def shares():
    return listed.Listed(pd.Series({"TMPV": "Tata Motors Passenger Vehicles Ltd.", "ITC": "ITC Ltd.", "TMCV": "TATA MOTORS LIMITED", "ETERNAL": "Eternal Ltd."}), T("2026-12-30"))


def test_every_share_is_found_under_what_it_was_called(shares):
    t = shares.table([])
    assert t["oc"]["ZOMATO"] == "ETERNAL" and "TATAMOTORS" not in t["oc"] and [x["typed"] for x in t["two"]] == ["TATAMOTORS", "HEG"]
    known = [c for c, _ in t["n"]] + [c for c, _ in t["l"]]
    assert len(known) == len(set(known)) and set(t["oc"].values()) <= set(known) and not set(t["oc"]) & set(known)
    names = dict(t["n"] + t["l"])
    assert names["TMPV"] != names["TMCV"] and all(names.values())
    assert set(b for _, b in t["on"]) <= set(known) and shares.today("NOSUCHCODE") is None


def test_a_share_that_is_gone_is_known_for_a_year(shares):
    last = {"GONEONE": (T("2026-12-10"), 196.54), "LONGGONE": (T("2024-12-10"), 5.0), "STILLTRADES": (T("2026-12-30"), 7.0), "ITC": (T("2026-12-29"), 300.0), "ZOMATO": (T("2025-04-08"), 210.0)}
    assert shares.gone(last) == [["GONEONE", "GONEONE", "2026-12-10", 196.54]]


# ── the Watchlist's counts ────────────────────────────────────────────────────

def test_a_year_of_weeks_and_the_last_days_one_by_one():
    s = pd.bdate_range("2025-01-01", "2026-12-30")
    days, weeks = watchlist.days_kept(s)
    assert days[0] == T("2025-12-30") and days[-1] == T("2026-12-30") and days[-watchlist.LATELY:] == list(s[-watchlist.LATELY:])
    assert [days[i] for i in weeks][0] == days[0] and [days[i] for i in weeks][-1] == days[-1] and all(days[i].weekday() == 4 for i in weeks[1:-1])


def test_usual_is_eight_in_ten_of_its_own_changes():
    rng, s = np.random.default_rng(3), pd.bdate_range(end="2026-12-30", periods=800)
    p = pd.DataFrame({"OLD": 100 * np.cumprod(1 + rng.normal(0, .02, 800)), "NEW": np.nan}, index=s)
    p.loc[s[-60:], "NEW"] = 50.0
    got = watchlist.usual(p, s)
    n = list(watchlist.SPANS).index(5)
    lo, hi = ((packed.SIGNS.index(got["OLD"][n * 4 + k]) * 90 + packed.SIGNS.index(got["OLD"][n * 4 + k + 1]) - 1000) / 10 for k in (0, 2))
    end = len(s) - 6
    a = int((s <= s[end] - pd.DateOffset(years=2)).sum()) - 1
    own = (p["OLD"].iloc[a:end + 1].to_numpy() / p["OLD"].iloc[a - 5:end - 4].to_numpy() - 1) * 100
    assert abs(lo - np.quantile(own, .1)) < .11 and abs(hi - np.quantile(own, .9)) < .11
    assert got["NEW"].strip() == ""             # sixty days are too few to call anything usual


def test_quiet_weeks_are_a_chance_not_a_draw():
    s = pd.bdate_range(end="2026-12-30", periods=900)
    calm = pd.DataFrame(100.0, index=s, columns=[f"S{i}" for i in range(200)])
    assert watchlist.quiet(calm)["now"] == 100
    wild = calm.mul(pd.Series(np.where((s.to_period("W-FRI").astype("int64") % 2) == 0, 1.0, 1.2), index=s), axis=0)
    assert watchlist.quiet(wild)["now"] == 0 and watchlist.quiet(wild)["half"] > 15


def _list(rows, sells, off=(), n=90, exit_ema=200):
    rank = pd.DataFrame(rows)
    seen = rank[["Symbol"]].assign(**{"status": "clear", "EMA ok": rank["ok"], "Qualified rank": rank["q"]})
    return NS(rules=NS(buffer_n=n, high_pct=.8, exit_ema=exit_ema), ranking=rank, assessed=seen, plan=NS(sells=list(sells), off_list=dict(off)))


def test_the_plan_of_a_paper_list_says_why_and_at_which_price():
    row = {"CMP": 100.0, "52W High": 110.0, "% 50 EMA": 5.0, "% 200 EMA": 25.0, "ok": True, "q": 7.0}
    y = _list([{**row, "Symbol": "STAYS"}, {**row, "Symbol": "FELL", "52W High": 160.0}, {**row, "Symbol": "FAR", "q": 95.0}, {**row, "Symbol": "MOVED"}],
              ["FELL", "FAR", "MOVED"], {"MOVED": "in the Nifty 1000, so off the list"})
    got, rules = watchlist.plans({"smaller_companies": y})
    assert rules == {"place": 90, "below_high": 20, "averages": 2}
    assert got["STAYS"] == [[2, 0, [], 88.0, 7]]            # 20% under the high; both averages lie lower
    assert got["FELL"][0][1:3] == [1, [["high", 37.5]]] and got["FAR"][0][2] == [["place", 95]] and got["MOVED"][0][2] == [["off", "nifty_1000"]]
    old = watchlist.plans({"total_market": _list([{**row, "Symbol": "STAYS"}], [], n=40, exit_ema=50)})
    assert old[1]["averages"] == 1 and old[0]["STAYS"][0][3] == round(100 / 1.05, 2)        # by the rules before the check of 30 December the 50-day average counts alone


def test_the_lists_were_bought_at_the_last_fill():
    assert watchlist.last_bought(T("2026-12-24")) == T("2026-12-01") == watchlist.last_bought(T("2026-12-30"))
    assert watchlist.last_bought(T("2026-12-31")) == T("2026-12-31") == watchlist.last_bought(T("2027-01-05"))


def test_a_share_no_list_ranks_has_its_close_and_a_week_or_says_neither():
    s = pd.bdate_range("2026-12-01", "2026-12-30")
    p = pd.DataFrame({"FINE": np.linspace(100, 110, len(s)), "STOPPED": 50.0, "SPLIT": 90.0}, index=s)
    p.loc[s[-3:], "STOPPED"] = np.nan
    p.loc[s[-2:], "SPLIT"] = 45.0
    of = NS(others=dict.fromkeys(("FINE", "STOPPED", "SPLIT", "NONE")), nse=pd.DataFrame({"first": [T("2010-01-01")] * 3 + [T("2026-12-29")], "series": ["EQ", "BE", "EQ", "EQ"]},
                                                                                       index=["FINE", "STOPPED", "SPLIT", "NONE"]))
    got = everybody.beside_rows(of, p, s, {"STOPPED": ["demerger", "2026-12-28"]})
    assert got["FINE"]["w"] == round((110 / p["FINE"][T("2026-12-23")] - 1) * 100, 1) and "last" not in got["FINE"]
    assert got["STOPPED"] == {"close": 50.0, "last": "2026-12-25", "why": ["demerger", "2026-12-28"], "dl": 1}
    assert got["SPLIT"] == {"close": 45.0} and got["NONE"] == {"first": "2026-12-29"}          # a halved price nobody checked is no change of a week


def test_what_the_site_does_not_hold_has_a_name_a_size_and_a_writer():
    for page in (watchlist, data):
        assert page.NOT_HELD and all(re.search(r"\d+ KB", v) and "nightly" in v for v in page.NOT_HELD.values())


# ── what the three pages have in common ───────────────────────────────────────

def _shared(name: str) -> str:
    js = (PAGES / name / "page.js").read_text(encoding="utf-8")
    a = js.index("/* ---------- what Watchlist, Data and Guide share")
    return js[a:js.index("\n", js.index("const wordW="))]


def test_the_shared_part_of_the_three_scripts_is_one_text():
    assert _shared("watchlist") == _shared("guide") == _shared("data")


def test_no_page_has_a_state_for_show():
    for name in SMALL:
        js, html = ((PAGES / name / f"page.{k}").read_text(encoding="utf-8") for k in ("js", "html"))
        assert not re.search(r"get\('(state|visit|owner)'\)|\bSTATE\b", js.replace("store.get('visit')", "")), name
        assert "preview" not in html.lower(), name
