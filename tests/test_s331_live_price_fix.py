"""S331: actions the live long file missed (user, 26 Dec 2026: "yes, correct the 35 errors"; "i don't want any gaps")."""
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
    assert na.LOCK_SIDES == (-1,)                       # user, 26 Dec 2026: falls only
    up = frame([300, 300, 100, 105, 110.25, 111])
    f, _ = na.action_factors(up, acts(up, (2, "Demerger")))
    assert na.adjust(up, f)["AAA"].iloc[4] / na.adjust(up, f)["AAA"].iloc[2] == pytest.approx(1.1025)
    f, v = na.action_factors(close, acts(close, (2, "Demerger")))
    adj = na.adjust(close, f)["AAA"]
    assert v["verdict"].tolist() == ["demerger"]
    assert adj.iloc[:6].to_numpy() == pytest.approx(np.full(6, 82.3))
    assert adj.iloc[6] / adj.iloc[5] == pytest.approx(84 / 82.3)


def test_a_run_up_is_its_own_choice_and_one_limit_day_does_not_count(monkeypatch):
    monkeypatch.setattr(na, "LOCK_SIDES", (-1, 1))
    up = frame([300, 300, 16, 16.8, 17.65, 17.7])
    assert len(na.locked_moves(up["AAA"], up.index[2])) == 2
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
    return pd.DataFrame({"date": days, "series": "EQ", "symbol": symbol, "close": closes,
                         "prev_close": [first_prev, *closes[:-1]]})


def test_a_demerger_the_price_did_not_show_is_named():
    """NSE gives a demerged company its parent's last close as its first previous close (ZEEMEDIA 2017, WELCORP 2014)."""
    from scripts.build_nse_long_prices import missed_demergers

    days = pd.bdate_range("2024-01-01", periods=80)
    parent = [100.0 + i / 10 for i in range(80)]
    ex, listed = days[40], days[60]
    prices = pd.concat([_rows("OLD", days, parent), _rows("NEW", days[60:], [20.0] * 20, first_prev=parent[39]),
                        _rows("IPO", days[50:], [30.0] * 30, first_prev=55.55)])
    actions = pd.DataFrame({"symbol": ["OLD"], "kind": ["scheme"], "ex_date": [ex]})
    flat = pd.DataFrame({"OLD": 1.0}, index=days)
    assert missed_demergers(prices, actions, flat) == [f"OLD {ex.date()}: NEW listed on {listed.date()}"]
    taken = flat.copy()
    taken.loc[taken.index < ex, "OLD"] = 0.9
    assert missed_demergers(prices, actions, taken) == []


def test_a_rights_issue_with_no_price_is_named():
    """INDHOTEL 2014 and TATAINVEST 2008: NSE's words carry no price, so the build must say what it left in."""
    from scripts.build_nse_long_prices import rights_without_a_price

    days = pd.bdate_range("2024-01-01", periods=20)
    texts = {"CCD": "9 Ccds For Every 40 Equity Shares", "NONE": "Rights 2:3", "PRICED": "Rights 2:3 @ Premium Rs 10/-", "DONE": "Rhts 1 Zccb/War : 5 Eq",
             "NCD": "Redemption Of Ncds"}
    actions = pd.DataFrame([{"symbol": s, "ex_date": days[10], "purpose": t, **classify_purpose(t)} for s, t in texts.items()])
    factors = pd.DataFrame({s: 1.0 for s in texts}, index=days)
    factors.loc[factors.index < days[10], "DONE"] = 0.9
    assert [x.split()[0] for x in rights_without_a_price(actions, factors)] == ["CCD", "NONE"]


def test_the_checks_follow_a_company_to_the_ticker_it_traded_under():
    """NSE lists the 2009 demerger under RELMEDIA; the prices of that day are under ADLABSFILM."""
    from scripts.build_nse_long_prices import missed_demergers, rights_without_a_price
    from src.loaders import nse_prices as npx

    days = pd.bdate_range("2024-01-01", periods=80)
    prices = pd.concat([_rows("OLD", days[:50], [100.0] * 40 + [90.0] * 10), _rows("LATER", days[50:], [90.0] * 30, first_prev=90.0),
                        _rows("NEW", days[60:], [20.0] * 20, first_prev=100.0)])
    raw = prices.pivot(index="date", columns="symbol", values="close")
    actions = pd.DataFrame([{"symbol": "LATER", "ex_date": days[i], "purpose": t, **classify_purpose(t)}
                            for i, t in ((40, "Scheme Of Arrangement"), (20, "Rights 2:3"))])
    then = npx.on_trading_symbol(actions, raw, {"OLD": {"new_symbol": "LATER"}})
    flat = pd.DataFrame(1.0, index=days, columns=["OLD", "LATER", "NEW"])
    assert missed_demergers(prices, then, flat) == [f"OLD {days[40].date()}: NEW listed on {days[60].date()}"]
    assert [x.split()[0] for x in rights_without_a_price(then, flat)] == ["OLD"]


def _payout_frames(screener_after):
    days = pd.bdate_range("2026-08-24", periods=20)
    nse = pd.DataFrame({"X": [80.0] * 10 + [80.0] * 10}, index=days)       # adjusted: no fall
    nse.attrs["payouts"] = [("X", days[10], 0.8)]
    return days, pd.DataFrame({"X": [100.0] * 10 + [screener_after] * 10}, index=days), nse


def test_a_large_payout_comes_out_of_screeners_closes_once():
    from src.loaders.price_source import take_out_payouts

    days, scr, nse = _payout_frames(80.0)
    out, report = take_out_payouts(scr, nse)
    assert report["applied"] == [f"X {days[10].date()}"] and (out["X"] == 80.0).all()
    assert scr["X"].iloc[0] == 100.0                                      # the caller's frame is not touched
    again, report = take_out_payouts(out, nse)
    assert again is out and report["already out"]                         # Screener (or a first pass) already did it
    _, odd, nse = _payout_frames(90.0)
    same, report = take_out_payouts(odd, nse)
    assert same is odd and report["unclear"]                              # a step that is not the payout is left alone
    assert take_out_payouts(scr, None)[0] is scr


def test_the_ranking_takes_large_payouts_out():      # user, 26 Dec 2026
    from src.core import config

    assert config.RANKING_TAKES_OUT_PAYOUTS is True


def test_a_preference_bonus_reaches_the_ranking_through_nses_fill():
    """The ranking fills Screener's gaps from nse_prices.adjusted_close, so a payout read there can move a rank: SIYSIL, 21 Aug 2026."""
    from src.loaders import nse_prices as npx

    close = frame([640, 647.55, 606.35, 588.45])
    rows = acts(close, (2, "Scheme Of Arrangement - Bonus Ncrps 4:1"), (2, "Scheme Of Arrangement - Bonus Ncrps 3:1"))
    out, report = npx.adjusted_close(close, rows, ["AAA"])
    assert out["AAA"].iloc[2] / out["AAA"].iloc[1] == pytest.approx((606.35 + 70) / 647.55, rel=1e-4)
    assert [p[0] for p in report["payouts"]] == ["AAA"]


def test_the_record_and_the_ranking_read_one_price_over_a_large_payout():
    """The record blends Screener in by itself (nse_prices.blend_screener): without this the page would rank on one price and the book on another."""
    from src.loaders import nse_prices as npx

    days, scr, nse = _payout_frames(80.0)
    store = pd.concat({("X", "Close"): scr["X"], ("X", "Volume"): scr["X"] * 0 + 1}, axis=1)
    out, report = npx.blend_screener(nse, store, payouts=nse.attrs["payouts"])
    assert (out["X"] == 80.0).all() and report["payouts_taken_out"] == [f"X {days[10].date()}"]
    left, report = npx.blend_screener(nse, store)
    assert left["X"].iloc[0] == 100.0 and report["payouts_taken_out"] == []


def _demerger_frames(screener):
    """TRIVENI, 22-24 Jul 2026, in short: the ex-date's fall, two days locked at the 5% limit, then free trading."""
    from src.loaders import nse_prices as npx

    raw = frame([400, 400, 300, 285, 270.75, 275, 280])
    nse, report = npx.adjusted_close(raw, acts(raw, (2, "Demerger")), ["AAA"])
    nse.attrs["demergers"] = report["demergers"]
    return frame(screener), nse


def test_a_demerger_is_valued_as_the_backtest_values_it():
    """Owner, 27 Dec 2026: "Should the live ranking value demergers the way the Backtest does? ... Yes"."""
    from src.core import config
    from src.loaders import nse_prices as npx
    from src.loaders.price_source import value_demergers

    assert config.RANKING_DEMERGERS_AS_NSE is True
    # Screener's own estimate: 290 a share before, so the locked days read as a fall of 6.6%
    scr, nse = _demerger_frames([288, 290, 300, 285, 270.75, 275, 280])
    out, report = value_demergers(scr, nse)
    r = out["AAA"].pct_change()
    assert report["applied"] == ["AAA 2026-01-07"] and r.iloc[2:5].abs().max() < 1e-6
    assert r.iloc[1] == pytest.approx(290 / 288 - 1) and r.iloc[5] == pytest.approx(275 / 270.75 - 1)      # other days: Screener's
    assert out["AAA"].iloc[4:].tolist() == [270.75, 275, 280] and scr["AAA"].iloc[1] == 290
    again, report = value_demergers(out, nse)
    assert again is out and report["already out"]
    raw, nse = _demerger_frames([400, 400, 300, 285, 270.75, 275, 280])                                    # not adjusted yet
    assert value_demergers(raw, nse)[0]["AAA"].iloc[1] == pytest.approx(270.75)
    odd, nse = _demerger_frames([900, 900, 300, 285, 270.75, 275, 280])                                    # another fault: left, named
    same, report = value_demergers(odd, nse)
    assert same is odd and report["unclear"]
    store = pd.concat({("AAA", "Close"): scr["AAA"]}, axis=1)
    blended, report = npx.blend_screener(nse, store, demergers=nse.attrs["demergers"])                     # the record reads the same price
    assert blended["AAA"].to_numpy() == pytest.approx(out["AAA"].to_numpy(), rel=1e-6) and report["demergers_valued"]
