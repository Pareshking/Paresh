"""S331, S426: actions the live long file missed (user, 26 Dec 2026: "yes, correct the 35 errors"; "i don't want any gaps"), and the nightly line that names the next one."""
import csv
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.loaders import nse_adjusted as na
from src.loaders.nse_bundle import classify_purpose

ROOT = Path(__file__).resolve().parents[1]


def frame(prices, name="AAA"):
    return pd.DataFrame({name: [float(p) for p in prices]}, index=pd.bdate_range("2026-01-05", periods=len(prices)))


def acts(close, *rows):
    return pd.DataFrame([{"symbol": "AAA", "ex_date": close.index[i], "purpose": p, **classify_purpose(p)} for i, p in rows])


@pytest.mark.parametrize("text,kind", [
    ("Sheme Of Arrangement", "scheme"), ("Scheme Of Arrangement", "scheme"), ("Rhgt 35:100@Prem Rs.34.50", "rights"),
    ("RGHTS 2:7 @PRM RS 3496/-", "rights"), ("RGTS 277:630PRM RS 11.50", "rights"), ("RIGHTS1:11 @PRM RS107.10", "rights"),
    ("Rght 2:3@Prem Rs.4 Per Sh", "rights"),
    ("Rhts Eq 2:5", "rights"), ("De-Merger", "demerger"), ("Sch Of Agmt- Bonus Deb1:1", "bonus_preference"), ("Annual General Meeting", "other")])
def test_nses_misspellings_are_read(text, kind):
    assert classify_purpose(text)["kind"] == kind


def test_a_misspelt_rights_issue_keeps_its_terms():
    r = classify_purpose("Rhgt 35:100@Prem Rs.34.50")
    assert (r["ratio_new"], r["ratio_held"], r["amount"]) == (35, 100, 34.5)


def test_days_locked_at_the_limit_after_a_demerger_are_taken_out_when_it_falls():
    # GFLLIMITED 2019 in short: the fall, three days at the lower limit, then free trading
    close = frame([880, 880, 96, 91.2, 86.65, 82.3, 84])
    up = frame([300, 300, 100, 105, 110.25, 111])       # user, 26 Dec 2026: falls only
    f, _ = na.action_factors(up, acts(up, (2, "Demerger")))
    assert na.adjust(up, f)["AAA"].iloc[4] / na.adjust(up, f)["AAA"].iloc[2] == pytest.approx(1.1025)
    f, v = na.action_factors(close, acts(close, (2, "Demerger")))
    adj = na.adjust(close, f)["AAA"]
    assert v["verdict"].tolist() == ["demerger"]
    assert adj.iloc[:6].to_numpy() == pytest.approx(np.full(6, 82.3))
    assert adj.iloc[6] / adj.iloc[5] == pytest.approx(84 / 82.3)


def test_one_day_at_the_limit_does_not_count():
    # GREENPLY, 12 to 18 Jul 2019: the demerger, four days of -5%, then +2.1%
    close = frame([192, 190.5, 137.85, 131, 124.45, 118.25, 112.35, 114.7])
    assert [round(m, 3) for _, m in na.locked_moves(close["AAA"], close.index[2])] == [0.95, 0.95, 0.95, 0.95]
    once = frame([300, 300, 100, 95, 97])
    assert na.locked_moves(once["AAA"], once.index[2]) == []


def test_a_run_at_the_limit_with_no_demerger_stays_a_return():
    close = frame([100, 100, 95, 90.25, 85.75])
    f, _ = na.action_factors(close, acts(close, (2, "Interim Dividend - Rs 1 Per Share")))
    assert (f == 1).all().all()


def test_a_bonus_in_preference_shares_is_a_payout_from_a_tenth_of_the_price():
    # SIYSIL, 21 Aug 2026: 4 + 3 preference shares of Rs 10 on 647.55; each row twice, as the two lists give it
    close = frame([640, 647.55, 606.35, 588.45])
    rows = acts(close, (2, "Scheme Of Arrangement - Bonus Ncrps 4:1"), (2, "Scheme Of Arrangement - Bonus Ncrps 3:1"), (2, "SCH AGMT-BONUS NCRPS 4:1"))
    f, v = na.action_factors(close, rows)
    assert v["verdict"].tolist() == ["large dividend"]
    assert f["AAA"].iloc[2] == pytest.approx(606.35 / (606.35 + 70))
    small = frame([3290, 3294.6, 3284, 3280])
    assert (na.action_factors(small, acts(small, (2, "Scheme Of Arrangement - Bonus Ncrps 4:1")))[0] == 1).all().all()


def test_a_known_demerger_is_priced_whatever_its_fall():
    from scripts.build_nse_long_prices import with_known_demergers

    close = frame([440, 440, 386, 390], "WIPRO")
    close.index = pd.DatetimeIndex(["2013-04-05", "2013-04-08", "2013-04-09", "2013-04-10"])
    scheme = pd.DataFrame([{"symbol": "WIPRO", "ex_date": pd.Timestamp("2013-04-09"), "purpose": "Scheme Of Arrangement", **classify_purpose("Scheme Of Arrangement")}])
    assert (na.action_factors(close, scheme)[0] == 1).all().all()
    known, n = with_known_demergers(scheme)
    assert n == len(known) - 1
    f, _ = na.action_factors(close, known)
    assert f["WIPRO"].tolist() == pytest.approx([1, 1, 386 / 440, 1])


def test_every_listed_fault_has_its_fix():
    """Each row of live_price_corrections.csv is in known_demergers.csv, in notes.json, or read by a rule."""
    with open(ROOT / "nse_index_rebuild" / "live_price_corrections.csv", encoding="utf-8", newline="") as f:
        faults = {(r["company"], r["ex_date"]) for r in csv.DictReader(f)}
    with open(ROOT / "data" / "reference" / "known_demergers.csv", encoding="utf-8", newline="") as f:
        known = list(csv.DictReader(f))
    assert all(r["source"] for r in known)
    notes = json.loads((ROOT / "data" / "nse_prices" / "notes.json").read_text(encoding="utf-8"))["corrections"]
    fixed = {(r["symbol"], r["ex_date"]) for r in known} | {("TATAMOTORS" if c["symbol"] == "TMPV" else c["symbol"], c["before"]) for c in notes}
    by_rule = {("THOMASCOOK", "2008-12-19"), ("SIYSIL", "2026-08-21"), ("SMLMAH", "2026-11-20")}
    assert faults - fixed == by_rule


def _rows(symbol, days, closes, first_prev=float("nan")):
    return pd.DataFrame({"date": days, "series": "EQ", "symbol": symbol, "close": closes, "prev_close": [first_prev, *closes[:-1]]})


def _named(prices, actions, factors, renames=None):
    from scripts.build_nse_long_prices import first_rows, missed_demergers
    from src.loaders import nse_prices as npx

    raw = prices.pivot(index="date", columns="symbol", values="close")
    return missed_demergers(first_rows(prices), raw, npx.on_trading_symbol(actions, raw, renames), factors)


def test_a_demerger_the_price_did_not_show_is_named():
    """NSE gives a demerged company its parent's last close as its first previous close (ZEEMEDIA 2017, WELCORP 2014)."""
    days = pd.bdate_range("2024-01-01", periods=80)
    parent = [100.0 + i / 10 for i in range(80)]
    ex, listed = days[40], days[60]
    prices = pd.concat([_rows("OLD", days, parent), _rows("NEW", days[60:], [20.0] * 20, first_prev=parent[39]),
                        _rows("IPO", days[50:], [30.0] * 30, first_prev=55.55)])
    actions = pd.DataFrame({"symbol": ["OLD"], "kind": ["scheme"], "ex_date": [ex], "purpose": ["Scheme Of Arrangement"]})
    flat = pd.DataFrame({"OLD": 1.0}, index=days)
    assert _named(prices, actions, flat) == [f"OLD {ex.date()}: NEW listed on {listed.date()}"]
    taken = flat.copy()
    taken.loc[taken.index < ex, "OLD"] = 0.9
    assert _named(prices, actions, taken) == []
    alone = prices[prices["symbol"] != "NEW"]                     # a scheme with no new share is a merger for all we know
    assert _named(alone, actions, flat) == []


def test_a_demerger_into_a_listed_company_is_named_and_a_swapped_date_is_not():
    """GENUSPOWER: NSE lists "DEMERGER" on 6 Feb 2026 and, day and month exchanged, on 2 Jun 2026; the price rose 3.3% and no new share was listed."""
    days = pd.bdate_range("2026-01-01", "2026-06-30")
    prices = _rows("GENUSPOWER", days, [100.0] * len(days))
    real, ghost = pd.Timestamp("2026-02-06"), pd.Timestamp("2026-06-02")
    actions = pd.DataFrame({"symbol": "GENUSPOWER", "kind": "demerger", "ex_date": [real, ghost], "purpose": "DEMERGER"})
    flat = pd.DataFrame({"GENUSPOWER": 1.0}, index=days)
    assert _named(prices, actions, flat) == ["GENUSPOWER 2026-02-06: DEMERGER", "GENUSPOWER 2026-06-02: DEMERGER"]
    taken = flat.copy()
    taken.loc[taken.index < real, "GENUSPOWER"] = 0.98
    assert _named(prices, actions, taken) == []
    moved = pd.DataFrame({"symbol": "GENUSPOWER", "kind": "demerger", "ex_date": [pd.Timestamp("2026-01-30"), real], "purpose": "DEMERGER"})
    assert _named(prices, moved, taken) == []                    # its first ex-date, a week before the one it had (IDFC 2015, YAARI 2022)
    ended = actions.assign(ex_date=pd.Timestamp("2026-07-10"))    # the share has not traded since: nothing to take out yet
    assert _named(prices, ended, flat) == []


def test_the_check_follows_a_company_to_the_ticker_it_traded_under():
    """NSE lists the 2009 demerger under RELMEDIA; the prices of that day are under ADLABSFILM."""
    days = pd.bdate_range("2024-01-01", periods=80)
    prices = pd.concat([_rows("OLD", days[:50], [100.0] * 40 + [90.0] * 10), _rows("LATER", days[50:], [90.0] * 30, first_prev=90.0),
                        _rows("NEW", days[60:], [20.0] * 20, first_prev=100.0)])
    actions = pd.DataFrame([{"symbol": "LATER", "ex_date": days[40], "purpose": "Scheme Of Arrangement", "kind": "scheme"}])
    flat = pd.DataFrame(1.0, index=days, columns=["OLD", "LATER", "NEW"])
    assert _named(prices, actions, flat, {"OLD": {"new_symbol": "LATER"}}) == [f"OLD {days[40].date()}: NEW listed on {days[60].date()}"]


def test_the_build_names_it_in_its_report_and_a_fault_in_the_check_does_not_stop_it(monkeypatch):
    from scripts import build_nse_long_prices as b

    days = pd.bdate_range("2026-01-01", periods=60)
    p = _rows("AAA", days, [100.0] * 60).assign(high=101.0, low=99.0, volume=[1000.0 + i for i in range(60)], value=1e5, mkt="N")
    actions = pd.DataFrame([{"symbol": "AAA", "ex_date": days[30], "purpose": "Demerger", "series": "EQ", **classify_purpose("Demerger")}])
    _, _, report = b.build(p, actions, {}, {}, ["AAA"], first=b.first_rows(p))
    assert report["demergers_not_taken_out"] == [f"AAA {days[30].date()}: Demerger"]
    monkeypatch.setattr(b, "missed_demergers", lambda *a: 1 / 0)
    _, _, report = b.build(p, actions, {}, {}, ["AAA"], first=b.first_rows(p))
    assert report["demergers_not_taken_out"] == ["not checked: ZeroDivisionError: division by zero"]


def test_preference_shares_given_free_stay_out_of_the_two_year_store():
    """Behind the ranking and the record a payout stays as it is (F80): the store keeps BASIS_KINDS, the long build reads READ_KINDS."""
    close = frame([640, 647.55, 606.35, 588.45])
    rows = acts(close, (2, "Scheme Of Arrangement - Bonus Ncrps 4:1"), (1, "Dividend - Rs 2 Per Share"))
    assert na.basis_actions(rows)["kind"].tolist() == ["dividend"]
    assert na.basis_actions(rows, na.READ_KINDS)["kind"].tolist() == ["bonus_preference", "dividend"]
