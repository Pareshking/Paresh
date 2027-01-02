"""S388: the Data page of the new look: how each check of a price is counted, on small files whose answer is known by hand."""
from __future__ import annotations

import re
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np
import pandas as pd
import pytest

from src.newlook.figures import data
from src.newlook.lib import data_checks as checks
from src.newlook.lib import paid

PAGE = Path(__file__).resolve().parents[1] / "static" / "newlook" / "pages" / "data"
T = pd.Timestamp
DAYS = pd.bdate_range("2026-12-01", "2026-12-24")


def _changes(*rows) -> pd.DataFrame:
    return pd.DataFrame([{"code": c, "date": T(d), "kind": k, "factor": f, "printed": p, "ours": o, "before": None, "after": None, "status": s} for c, d, k, f, p, o, s in rows],
                        columns=["code", "date", "kind", "factor", "printed", "ours", "before", "after", "status"])


# ── held against the exchange's file ──────────────────────────────────────────

def test_a_close_is_the_exchanges_only_where_its_file_has_that_day():
    ex = pd.DataFrame({"A": [1., 10.], "B": [1., 20.], "C": [1., np.nan]}, index=DAYS[-2:])
    ours = pd.Series({"A": 10., "B": 20.5, "C": 3., "D": 4.})
    assert checks.equal_closes(ours, ex, DAYS[-1]) == {"held": 2, "not": ["B"], "to": "2026-12-24"}
    assert checks.equal_closes(ours, ex.iloc[:1], DAYS[-1]) == {"held": 0, "not": [], "to": "2026-12-23"}
    assert checks.equal_closes(ours, ex.iloc[:0], DAYS[-1])["to"] is None


def test_a_high_is_too_low_when_a_close_is_higher_and_too_high_when_its_own_day_is_lower():
    ex = pd.DataFrame({"LOW": [100., 90.], "HIGH": [80., 70.], "FINE": [50., 40.], "OTHER": [50., 40.]}, index=DAYS[:2])
    r = pd.DataFrame({"Symbol": ["LOW", "HIGH", "FINE", "OTHER", "NOFILE"], "ATH": [60., 90., 50.2, 90., 9.], "ATH Date": [DAYS[1], DAYS[0], DAYS[0], T("1999-01-01"), DAYS[0]]})
    found, low, high, can = checks.high_faults(r, ex)
    assert (low, high, can) == (1, 1, 4) and found == {"LOW": [60., 100., "2026-12-01"], "HIGH": [90., 80., "2026-12-01"]}


def test_two_files_part_by_over_one_in_a_hundred():
    day = T("2026-12-24")
    at = pd.DatetimeIndex([T("2025-12-23"), day])
    a, b = pd.DataFrame({"X": [100., 1.], "Y": [100., 1.]}, index=at), pd.DataFrame({"X": [98., 1.], "Y": [99.5, 1.]}, index=at)
    assert checks.two_files(b, a, day) == {"X": [100., 98.]}


def test_a_step_that_still_stands_was_real_and_one_step_under_two_codes_is_one():
    ex = pd.DataFrame({"YES": [100., 44.], "PGIL": [100., 100.]}, index=DAYS[:2])
    ev = [{"symbol": "YES", "date": "2026-12-02", "move": -.56, "kind": "demerger"}, {"symbol": "PGIL", "date": "2026-12-02", "move": -.5, "kind": "split/bonus"},
          {"symbol": "OLDPG", "date": "2026-12-02", "move": -.5, "kind": "split/bonus"}]
    assert checks.steps_taken_out(ev, ex, {"OLDPG": "PGIL"}) == [["2026-12-02", "YES", -56.0, 0, 1], ["2026-12-02", "PGIL", -50.0, 1, 0]]


def test_a_company_that_is_gone_failed_below_a_tenth_of_its_high():
    at = pd.bdate_range("2026-01-01", "2026-12-24")
    c = pd.DataFrame({s: np.full(len(at), 100.) for s in ("FAILED", "BOUGHT", "LISTED", "HERE")}, index=at)
    c.loc[at[50]:, "FAILED"] = 5.
    c.loc[at[100]:, ["FAILED", "BOUGHT", "LISTED"]] = np.nan
    assert checks.stopped(c, {"LISTED", "HERE"}).round(2).to_dict() == {"FAILED": .05, "BOUGHT": 1.0} and checks.failures(c, {"LISTED", "HERE"}) == {"FAILED"}


# ── the changed days ──────────────────────────────────────────────────────────

def _bosch():
    """1 became 20 on 23 December; ours is already divided before it."""
    raw = np.r_[np.full(len(DAYS) - 2, 50000.), 3000., 2900.]
    ours = np.r_[np.full(len(DAYS) - 2, 2500.), 3000., 2900.]
    return pd.DataFrame({"B": ours, "Q": np.linspace(100., 117., len(DAYS))}, index=DAYS), pd.DataFrame({"B": raw}, index=DAYS), _changes(("B", "2026-12-23", "split", .05, -.94, .2, "ok"))


def test_the_exchanges_closes_come_from_its_file_or_are_put_back_from_ours():
    ours, raw, ch = _bosch()
    for file in (raw, raw.iloc[:0], raw.iloc[:5]):
        assert data.as_printed(ours, ch, file, {}, pd.Series(dtype="datetime64[ns]"))["B"].tolist() == pytest.approx(raw["B"].tolist())
    hole = raw.copy()
    hole.iloc[3] = np.nan
    assert np.isnan(data.as_printed(ours, ch, hole, {}, pd.Series(dtype="datetime64[ns]"))["B"].iloc[3])
    other = data.as_printed(ours, ch, raw, {}, pd.Series({"Q": DAYS[4]}))["Q"]          # before it was listed here, the closes are the other exchange's
    assert other.isna().sum() == 4 and other.iloc[4:].notna().all()


def test_a_changed_day_has_both_figures_and_what_an_old_price_is_multiplied_by():
    ours, raw, ch = _bosch()
    theirs = data.as_printed(ours, ch, raw, {}, pd.Series(dtype="datetime64[ns]"))
    days, beside = data.changed_days(ch, ours, theirs, {"B": 0, "Q": 1})
    assert [r[:2] + r[3:] for r in days] == [["2026-12-23", "B", -94.0, 20.0, 50000.0, 3000.0, .05, "split", 0]] and beside == {}
    assert data.changed_days(ch, ours, theirs, {"Q": 1}) == ([], {})        # not ranked: no row


def test_an_offer_that_moved_less_than_half_a_point_is_no_changed_day_but_is_told():
    ours = pd.DataFrame({"R": np.r_[np.full(17, 100.), 101.]}, index=DAYS)
    theirs = ours.copy()
    theirs.iloc[:17] = 100.3
    days, beside = data.changed_days(_changes(("R", "2026-12-24", "rights", .997, None, None, "ok")), ours, theirs, {"R": 0})
    assert days == [] and beside == {"R": ["2026-12-24", "rights", 0.0]}


def test_lately_says_checked_only_with_both_figures():
    ours, raw, ch = _bosch()
    ch = pd.concat([ch, _changes(("H", "2026-12-11", "demerger", None, None, None, "waiting"), ("B", "2027-01-08", "split", .2, None, None, "due"), ("Z", "2026-12-15", "split", .5, None, None, "ok"),
                                 ("OLD", "2026-10-01", "split", .5, -.5, 0., "ok"))])
    rows = data.lately(ch, [], ours, raw, DAYS[-1], {"B": 0}, {})
    assert [(r[1], r[3], r[4], r[5], r[7]) for r in rows] == [("B", -94.0, 20.0, "ok", 0), ("H", None, None, "waiting", -1), ("B", None, None, "due", 0), ("Z", None, None, "waiting", -1)]
    # H has had no price since the day before: nothing is waited for, and the page says since when (S444)
    assert [r[5:] for r in data.lately(ch, [], ours, raw, DAYS[-1], {"B": 0}, {"H": "2026-12-10"}) if r[1] == "H"] == [["none", None, -1, "2026-12-10"]]


def _unpack(p):
    ab = [c for c in map(chr, range(33, 127)) if c not in '"\\<&'][:90]
    lo, hi, s = p
    return [None if s[i] == " " else lo + (ab.index(s[i]) * 8100 + ab.index(s[i + 1]) * 90 + ab.index(s[i + 2])) / 728999 * ((hi - lo) or 1) for i in range(0, len(s), 3)]


def test_a_picture_holds_the_change_and_is_packed_as_one_old_share():
    ours, raw, ch = _bosch()
    days, _ = data.changed_days(ch, ours, raw.assign(Q=ours["Q"]), {"B": 0, "Q": 0})
    out = data.strips(ours, raw.assign(Q=ours["Q"]), days, ours.index)
    v = _unpack(out["B"][1:4])
    assert out["B"][0] == max(0, len(DAYS) - data.STRIP) and out["B"][4] == 0 and out["Q"][4] == -1
    assert v[-2] * .05 == pytest.approx(3000, abs=.005) and v[-1] * .05 == pytest.approx(2900, abs=.005) and v[0] == pytest.approx(50000, abs=.05)


def test_the_page_opens_with_the_newest_split_the_largest_company_and_one_that_became_two():
    days = [["2026-12-23", "B", "", 0, 0, 0, 0, .05, "split", 0], ["2026-12-20", "S", "", 0, 0, 0, 0, .5, "split", 1], ["2025-08-26", "HB", "", 0, 0, 0, 0, .5, "bonus", 0], ["2023-01-02", "OLD", "", 0, 0, 0, 0, .5, "bonus", 0]]
    r = pd.DataFrame({"Symbol": ["B", "HB", "OLD", "CARS", "TRUCKS"], "Market Cap (Cr)": [1., 50., 99., 9., 9.]})
    two = [{"typed": "TATA", "into": ["CARS", "TRUCKS"]}, {"typed": "HEG", "into": ["HB", "GONE"]}]
    assert data.examples(days, r, two, DAYS[-1]) == [["B", ""], ["HB", ""], ["CARS", "TATA"]]
    assert data.examples([], r, [], DAYS[-1]) == [["B", ""]]


def test_a_share_new_here_with_older_closes_has_them_from_the_other_exchange():
    at = pd.bdate_range("2026-01-01", "2026-12-24")
    c = pd.DataFrame({s: np.arange(len(at)) + 1. for s in ("BOTH", "NEW", "LONG")}, index=at)
    c.loc[:"2026-08-13", "NEW"] = np.nan
    first = pd.Series({"BOTH": T("2026-08-14"), "NEW": T("2026-08-14"), "LONG": T("2001-01-01")})
    assert data.earlier_elsewhere(c, first, pd.Index(["LONG", "NEW", "BOTH"]), at[-1]) == ["BOTH"]


def test_the_recorded_month_furthest_from_todays_own_count_is_told():
    ends = pd.to_datetime(["2026-08-31", "2026-09-30", "2026-10-30", "2026-11-30"])
    y = NS(record={"equity_curve": pd.Series([100., 110., 99., 99.99], index=ends)}, as_of=T("2026-12-24"),
           ledger={"months": {"2026-09": {"origin": "recorded", "strategy": .1002}, "2026-10": {"origin": "recorded", "strategy": -.105}, "2026-11": {"origin": "rebuilt", "strategy": .5}}})
    assert data.recounted(y) == {"month": "2026-10", "recorded": -10.5, "again": -10.0}
    y.ledger["months"].pop("2026-10")
    assert data.recounted(y) is None        # within a twentieth of a point: nothing to tell
    assert data.recounted(NS(record={})) is None       # no record could be counted: the page is drawn all the same (S423)


# ── what a share paid ─────────────────────────────────────────────────────────

def test_rupees_are_read_in_both_spellings():
    assert paid.rupees("Interim Dividend - Rs 5 Per Share") == 5 and paid.rupees("INTDIV-1.50/SPLDIV-1.50") == 3 and paid.rupees("Dividend Re 0.50") == .5
    assert paid.one_amount(["Dividend - Rs 5", "DIV-5"], [5, 5]) == 5 and paid.one_amount(["Dividend - Rs 5", "DIV-6"], [5, 6]) is None


def test_a_payment_before_a_split_counts_in_shares_of_today():
    day, at = T("2026-12-24"), pd.bdate_range("2025-11-03", "2026-12-24")
    closes, printed = pd.Series(100., index=at), pd.Series(np.where(at < T("2026-12-23"), 2000., 100.), index=at)
    pays = pd.DataFrame([["B", T("2026-07-01"), 270., False]], columns=["code", "date", "rupees", "odd"])
    ch = _changes(("B", "2026-12-23", "split", .05, None, None, "ok"))
    rupees, up, without, why, lump = paid.year("B", pays, closes, ch, printed, day, False)
    assert (rupees, without, why, lump) == (13.5, 0.0, "", 270.0) and up == pytest.approx(13.5, abs=1e-5)
    assert paid.year("B", pays, closes, ch, printed, day, True)[3] == paid.TWO and paid.year("B", pays, closes["2026-03-01":], ch, printed, day, False)[3] == paid.YOUNG
    assert paid.year("B", pays, closes, _changes(("B", "2026-12-23", "demerger", .5, None, None, "ok")), printed, day, False)[3] == paid.OFF


# ── the page ──────────────────────────────────────────────────────────────────

def test_the_owners_part_goes_to_the_owner_alone(monkeypatch):
    from src.ui.views import config_view
    monkeypatch.setattr(data.pieces, "figures", lambda kept, make, *rest: {"as_of": "2026-12-24", "D": {"to": "2026-12-24"}})
    monkeypatch.setattr(config_view, "owner_mode", lambda: False)
    assert "own" not in data.figures(NS())["D"]
    monkeypatch.setattr(config_view, "owner_mode", lambda: True)
    out = data.figures(NS())
    assert out["_own"] and len(out["D"]["own"]["server"]) == 3 and len(out["D"]["own"]["why"]) == len(data.file_rows()) == 27


def test_the_files_and_their_rules_are_those_of_todays_page():
    from src.ui.views import config_view
    assert sorted(r[0] for r in data.file_rows()) == sorted(r[0] for r in config_view.FILE_RULES)


def test_no_figure_is_typed_into_the_page():
    js, html = ((PAGE / f"page.{k}").read_text(encoding="utf-8") for k in ("js", "html"))
    own = js[js.index("\n", js.index("const wordW=")):]
    for typed in ("1,155", "1,464", "750", "405", "BOSCH", "TATAMOTORS", "HDFCBANK", "PTC", "SUZLON", "WIPRO", "1,307", "765", "−4.25", "D.tata", "D.ranked750"):
        assert not re.search(rf"(?<![\w.,]){re.escape(typed)}(?!\w)", own + html), typed
    text = re.sub(r"<svg.*?</svg>|<[^>]+>", " ", html[:html.index("<footer")], flags=re.S)
    assert not re.search(r"\d{2,}", text), re.findall(r".{20}\d{2,}.{20}", text)


def test_every_part_another_page_links_to_is_there():
    html = (PAGE / "page.html").read_text(encoding="utf-8")
    parts = "first split lately known age all half steps dividends still lists failed begin mistakes name nothere ages"
    for a in parts.split():
        assert f'id="{a}"' in html, a


def test_a_place_is_counted_though_the_exchanges_file_has_not_the_day_yet():
    """31 December 2026, 23:41: the site's prices were of the evening, NSE's long file of the day before, and the page could not be made."""
    days = pd.bdate_range("2025-01-01", periods=420)
    rng = np.random.default_rng(3)
    prices = pd.DataFrame(100 * np.cumprod(1 + rng.normal(.0008, .01, (420, 6)), axis=0), index=days, columns=list("ABCDEF"))
    whole = checks.place_with(prices, ["A", "D"], prices, days[-1])
    late = checks.place_with(prices, ["A", "D"], prices.iloc[:-1], days[-1])
    assert late == whole and set(whole) == {"A", "D"}
    assert checks.place_with(prices, ["A"], prices * np.nan, days[-1]) == {}
