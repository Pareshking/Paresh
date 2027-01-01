"""NSE adjusted prices: the Bc file's splits and bonuses, applied where the price confirms them."""

import numpy as np
import pandas as pd

from src.loaders import nse_adjusted as na
from src.loaders import price_rules


def _rows(sym, closes, prevs, series="EQ", vol=100.0):
    days = pd.bdate_range("2026-01-05", periods=len(closes))
    return pd.DataFrame({
        "date": days, "series": series, "symbol": sym, "mkt": "N",
        "close": closes, "prev_close": prevs, "high": closes, "low": closes,
        "volume": vol, "value": 1.0,
    })


def _split_frame():
    # 1:5 split on day 3. NSE's previous close is NOT adjusted (as in its
    # real files: ADANIPOWER, 22 Sep 2025), so the Bc file carries the action.
    a = _rows("ABC", [100.0, 102.0, 21.0, 22.0], [99.0, 100.0, 102.0, 21.0])
    b = _rows("XYZ", [50.0, 51.0, 52.0, 53.0], [49.0, 50.0, 51.0, 52.0])
    idx = _rows("", [1.0, 1.0, 1.0, 1.0], [1.0, 1.0, 1.0, 1.0]).assign(mkt="Y", security="NIFTY 50")
    return pd.concat([a, b, idx], ignore_index=True)


def _actions(*rows):
    return pd.DataFrame(rows, columns=["symbol", "kind", "ex_date", "price_factor"])


SPLIT = ("ABC", "split", pd.Timestamp("2026-01-07"), 0.2)


def test_a_split_from_the_bc_file_is_applied_backwards():
    adj, f, v = na.adjusted_frames(_split_frame(), _actions(SPLIT))
    assert np.isclose(f.at[pd.Timestamp("2026-01-07"), "ABC"], 0.2)
    assert np.allclose(adj["close"]["ABC"].tolist(), [20.0, 20.4, 21.0, 22.0])
    assert np.allclose(adj["volume"]["ABC"].tolist(), [500.0, 500.0, 100.0, 100.0])
    assert np.allclose(adj["close"]["XYZ"].tolist(), [50.0, 51.0, 52.0, 53.0])
    assert v["verdict"].tolist() == ["applied"]
    assert "" not in adj["close"].columns                 # index rows dropped


def test_an_action_the_price_does_not_confirm_is_not_applied():
    # Bc lists the split twice (a revised date) and a bonus XYZ's price never saw.
    adj, f, v = na.adjusted_frames(_split_frame(), _actions(
        SPLIT, ("ABC", "split", pd.Timestamp("2026-01-08"), 0.2),
        ("XYZ", "bonus", pd.Timestamp("2026-01-08"), 0.5)))
    assert (f != 1.0).sum().sum() == 1                    # only the real ex-date
    assert v.set_index(["symbol", "date"])["verdict"].to_dict() == {
        ("ABC", pd.Timestamp("2026-01-07")): "applied",
        ("ABC", pd.Timestamp("2026-01-08")): "no move",
        ("XYZ", pd.Timestamp("2026-01-08")): "no move",
    }
    assert np.allclose(adj["close"]["XYZ"].tolist(), [50.0, 51.0, 52.0, 53.0])


def test_without_the_action_the_drop_is_listed_as_unexplained():
    w = na.wide(_split_frame())
    f, _v = na.action_factors(w["close"], _actions())
    j = na.unexplained_jumps(w["close"], f)
    assert j["symbol"].tolist() == ["ABC"] and np.isclose(j["move"].iat[0], 21 / 102)
    f2, _v = na.action_factors(w["close"], _actions(SPLIT))
    assert na.unexplained_jumps(w["close"], f2).empty


def test_eq_is_preferred_when_a_stock_trades_in_both_series():
    both = pd.concat([_rows("ABC", [10.0], [10.0], "BE"), _rows("ABC", [11.0], [11.0], "EQ")])
    assert na.wide(both)["close"].iat[0, 0] == 11.0


def test_level_drift_flags_an_adjustment_one_side_missed():
    adj, _f, _v = na.adjusted_frames(_split_frame(), _actions(SPLIT))
    screener = adj["close"].copy()
    screener.loc[:"2026-01-06", "ABC"] *= 5                    # never adjusted the split
    d = na.level_drift(adj["close"], screener)
    assert d.index[0] == "ABC" and d.loc["ABC", "max_drift"] > 0.5
    assert d.loc["XYZ", "max_drift"] == 0


def test_compare_rankings_reports_overlap_and_order():
    a = pd.DataFrame({"Symbol": list("ABCD"), "Rank": [1, 2, 3, 4]})
    b = pd.DataFrame({"Symbol": list("BACE"), "Rank": [1, 2, 3, 4]})
    r = na.compare_rankings(a, b, top=(2,))
    assert r["common"] == 3 and r["top2_overlap"] == 2
    assert r["only_a"] == ["D"] and r["only_b"] == ["E"]


def test_a_missing_session_is_found_from_the_previous_close():
    # Day 3's previous close is a session we never collected (a Budget
    # Sunday): most stocks' previous close is not our last close.
    days = pd.bdate_range("2026-01-05", periods=4)
    rows = []
    for sym in ["A", "B", "C", "D"]:
        closes = [100.0, 100.0, 103.0, 104.0]
        prevs = [100.0, 100.0, 102.0 if sym != "D" else 100.0, 103.0]  # 102: the missing session
        rows.append(pd.DataFrame({"date": days, "series": "EQ", "symbol": sym, "mkt": "N",
                                  "close": closes, "prev_close": prevs, "high": closes,
                                  "low": closes, "volume": 1.0, "value": 1.0}))
    w = na.wide(pd.concat(rows))
    g = na.gap_days(w["close"], w["prev_close"])
    assert list(g.index) == [days[2]] and np.isclose(g.iat[0], 0.75)


def test_the_ex_date_matches_whatever_type_it_was_stored_as():
    for ex in (pd.Timestamp("2026-01-07").date(), "2026-01-07",
               pd.Timestamp("2026-01-07").as_unit("ms")):
        _adj, f, v = na.adjusted_frames(_split_frame(), _actions(("ABC", "split", ex, 0.2)))
        assert v["verdict"].tolist() == ["applied"], ex
        assert np.isclose(f.at[pd.Timestamp("2026-01-07"), "ABC"], 0.2), ex


def test_an_ex_date_printed_month_first_is_found_on_the_swapped_date():
    # E2E's 1:10 split went ex on 6 Mar 2026; Bc printed it as 2026-06-03.
    days = pd.bdate_range("2026-02-26", "2026-06-10")
    close = pd.DataFrame({"E2E": np.where(days < pd.Timestamp("2026-03-06"), 100.0, 10.2)}, index=days)
    f, v = na.action_factors(close, _actions(("E2E", "split", pd.Timestamp("2026-06-03"), 0.1)))
    assert v["verdict"].tolist() == ["date swapped"]
    assert v["session"].iat[0] == pd.Timestamp("2026-03-06")
    assert np.isclose(f.at[pd.Timestamp("2026-03-06"), "E2E"], 0.1) and (f != 1.0).sum().sum() == 1
    # A day past the 12th cannot be a swap: nothing is applied.
    f, v = na.action_factors(close, _actions(("E2E", "split", pd.Timestamp("2026-05-20"), 0.1)))
    assert v["verdict"].tolist() == ["no move"] and (f == 1.0).all().all()


def test_a_demerger_is_priced_at_the_ex_dates_fall():
    closes = [100.0, 101.0, 64.0, 65.0]                  # 36.6% left with the new company
    w = na.wide(_rows("VEDL", closes, closes))
    f, v = na.action_factors(w["close"], _actions(("VEDL", "demerger", pd.Timestamp("2026-01-07"), np.nan)))
    assert v["verdict"].tolist() == ["demerger"]
    assert np.isclose(f.at[pd.Timestamp("2026-01-07"), "VEDL"], 64 / 101)
    rising = na.wide(_rows("X", [100.0, 101.0, 103.0, 104.0], [100.0] * 4))
    f, v = na.action_factors(rising["close"], _actions(("X", "demerger", pd.Timestamp("2026-01-07"), np.nan)))
    assert v["verdict"].tolist() == ["no move"] and (f == 1.0).all().all()


def test_one_action_listed_twice_is_applied_once():
    """NSE's daily Bc file and its yearly list carry the same split, worded
    differently. Multiplied, a 1:5 split became x0.04 and went unapplied
    (HDFCBANK 2019, ADANIPOWER 2025 in the 2008-2026 audit)."""
    twice = pd.DataFrame([
        {"symbol": "ABC", "kind": "split", "ex_date": pd.Timestamp("2026-01-07"),
         "price_factor": 0.2, "purpose": "FACE VALUE SPLIT (SUB-DIVISION) - FROM RS 10/- PER SHARE TO RS 2/- PER SHARE"},
        {"symbol": "ABC", "kind": "split", "ex_date": "2026-01-07",
         "price_factor": 0.2, "purpose": "FVSPLT FRM RS 10 TO RS 2"},
    ])
    adj, f, v = na.adjusted_frames(_split_frame(), twice)
    assert np.isclose(f.at[pd.Timestamp("2026-01-07"), "ABC"], 0.2)
    assert v["verdict"].tolist() == ["applied"]
    assert np.allclose(adj["close"]["ABC"].tolist(), [20.0, 20.4, 21.0, 22.0])


def test_the_same_split_under_a_month_first_date_is_not_applied_again():
    """MCX 2026: the Bc file said 2 Jan, the yearly list 1 Feb (month-first).
    Both found the 2 Jan fall; applied twice, the long file showed a x5 jump."""
    days = pd.DatetimeIndex(["2026-01-05", "2026-01-06", "2026-01-07", "2026-01-08",
                             "2026-06-30", "2026-07-01", "2026-07-02"])
    close = pd.DataFrame({"ABC": [100.0, 102.0, 21.0, 22.0, 23.0, 23.1, 23.2]}, index=days)
    rows = _actions(("ABC", "split", pd.Timestamp("2026-01-07"), 0.2),
                    ("ABC", "split", pd.Timestamp("2026-07-01"), 0.2))
    f, v = na.action_factors(close, rows)
    assert np.isclose(f.at[pd.Timestamp("2026-01-07"), "ABC"], 0.2) and (f != 1.0).sum().sum() == 1
    assert sorted(v["verdict"]) == ["applied", "duplicate"]


def test_two_different_actions_on_one_day_still_multiply():
    both = _actions(("ABC", "bonus", pd.Timestamp("2026-01-07"), 0.5),
                    ("ABC", "split", pd.Timestamp("2026-01-07"), 0.4))
    _adj, f, v = na.adjusted_frames(_split_frame(), both)
    assert np.isclose(f.at[pd.Timestamp("2026-01-07"), "ABC"], 0.2)
    assert v["verdict"].tolist() == ["applied"]


def test_a_holiday_stored_as_a_copy_of_the_session_before_is_found():
    days = pd.bdate_range("2024-01-22", periods=5)
    rng = np.random.default_rng(3)
    close = pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(0, 0.01, (5, 40)), axis=0)), index=days)
    vol = pd.DataFrame(rng.integers(1_000, 9_000, (5, 40)).astype(float), index=days)
    close.iloc[2], vol.iloc[2] = close.iloc[1], vol.iloc[1]      # 24 Jan repeats 23 Jan
    close.iloc[4, :3] = close.iloc[3, :3]                      # a few unchanged stocks: normal
    out = na.copied_sessions(close, vol)
    assert list(out.index) == [days[2]]


def test_a_stretch_in_bz_is_priced_and_eq_still_wins_a_shared_day():
    """UNITECH, SUPREMEINF: moved to trade-for-trade (BZ), they dropped out of
    the price file, and the return to EQ read as one fake jump over the gap."""
    eq = _rows("UNITECH", [7.0, np.nan, np.nan, 7.4], [7.0] * 4).dropna(subset=["close"])
    bz = _rows("UNITECH", [7.1, 7.2, 7.5, 9.9], [7.0] * 4, series="BZ")
    close = na.wide(pd.concat([eq, bz], ignore_index=True))["close"]["UNITECH"]
    assert close.tolist() == [7.0, 7.2, 7.5, 7.4]          # EQ on its days, BZ between
    from src.engine import extra_universe
    assert "BZ" not in extra_universe.SERIES               # the Nano Cap universe is unchanged


def test_a_scheme_is_priced_as_a_demerger_only_on_a_deep_fall():
    """ALEMBICLTD 2011: 'Scheme Of Arrangement' (Alembic Pharma demerged), -65%
    on the ex-date; a scheme day that fell 3% stays a real move."""
    from src.loaders import nse_bundle as nb

    assert nb.classify_purpose("Scheme Of Arrangement")["kind"] == "scheme"
    deep = na.wide(_rows("ALEMBICLTD", [100.0, 101.0, 35.0, 36.0], [100.0] * 4))["close"]
    f, v = na.action_factors(deep, _actions(("ALEMBICLTD", "scheme", pd.Timestamp("2026-01-07"), np.nan)))
    assert v["verdict"].tolist() == ["demerger"] and np.isclose(f.at[pd.Timestamp("2026-01-07"), "ALEMBICLTD"], 35 / 101)
    mild = na.wide(_rows("X", [100.0, 101.0, 98.0, 99.0], [100.0] * 4))["close"]
    f, v = na.action_factors(mild, _actions(("X", "scheme", pd.Timestamp("2026-01-07"), np.nan)))
    assert v["verdict"].tolist() == ["no move"] and (f == 1.0).all().all()


def _closes(**cols):
    return pd.DataFrame(cols, index=pd.bdate_range("2020-07-15", periods=len(next(iter(cols.values())))))


def test_a_rights_issue_is_priced_at_the_theoretical_ex_rights_price():
    """M&MFIN, 1:1 at Rs 50 (face 2 + premium 48), ex 22 Jul 2020: Screener's step is x0.6097."""
    close = _closes(MMF=[207.9, 229.6, 227.9, 153.85, 148.6])
    acts = pd.DataFrame({"symbol": ["MMF", "MMF"], "kind": ["rights", "rights"],
                         "ex_date": [close.index[3]] * 2, "price_factor": [np.nan, np.nan],
                         "purpose": ["Rights 1:1 @ Premium Rs 48/-"] * 2,
                         "face_value": [2.0, np.nan]})     # the Bc row lacks it; once only
    f, v = na.action_factors(close, acts)
    assert np.isclose(f.at[close.index[3], "MMF"], (227.9 + 50.0) / (2 * 227.9))
    assert (f != 1.0).sum().sum() == 1
    assert v["verdict"].tolist() == ["rights"]


def test_a_rights_face_value_that_contradicts_the_stocks_history_is_not_used():
    """INFIBEAM, Rights 67:267 at Rs 10 (face Re 1 + premium Rs 9), ex 26 Jun 2025.

    NSE's list states face value Rs 10 on that row alone; every row since the
    2017 split (Rs 10 -> Re 1) says 1.0. With Rs 10 the issue reads Rs 19 and
    the factor x0.979; Re 1 gives x0.8940, the step MarketLens and SS show (S108).
    """
    close = pd.DataFrame({"INFIBEAM": [20.40, 21.20, 17.49]},
                         index=pd.DatetimeIndex(["2025-06-24", "2025-06-25", "2025-06-26"]))
    day = close.index[2]
    acts = pd.DataFrame({
        "symbol": ["INFIBEAM"] * 4,
        "kind": ["split", "dividend", "rights", "rights"],
        "ex_date": [pd.Timestamp("2017-08-31"), pd.Timestamp("2024-08-07"), day, day],
        "price_factor": [0.1, np.nan, np.nan, np.nan],
        "purpose": ["Face Value Split (Sub-Division) - From Rs 10/- Per Share To Re 1/- Per Share",
                    "Annual General Meeting/Dividend - Rs 0.05 Per Share",
                    "Rights 67:267 @ Premium Rs 9/-", "RIGHTS 67:267@PRM RS 9/-"],
        "face_value": [1.0, 1.0, 10.0, np.nan]})
    f, v = na.action_factors(close, acts)
    assert np.isclose(f.at[day, "INFIBEAM"], na.rights_factor(21.20, 10.0, 67, 267))
    assert np.isclose(f.at[day, "INFIBEAM"], 0.8940, atol=1e-4)


def test_a_rights_face_value_after_a_split_is_kept():
    """A face value that changed through a split between the rows is the new one."""
    close = _closes(ABC=[100.0, 101.0, 80.0])
    acts = pd.DataFrame({"symbol": ["ABC"] * 3, "kind": ["dividend", "split", "rights"],
                         "ex_date": [pd.Timestamp("2019-01-10"), pd.Timestamp("2020-01-10"), close.index[2]],
                         "price_factor": [np.nan, 0.5, np.nan],
                         "purpose": ["Dividend - Rs 2 Per Share", "Face Value Split From Rs 10/- To Rs 5/-",
                                     "Rights 1:4 @ Premium Rs 15/-"],
                         "face_value": [10.0, 5.0, 5.0]})
    f, _ = na.action_factors(close, acts)
    assert np.isclose(f.at[close.index[2], "ABC"], na.rights_factor(101.0, 20.0, 1, 4))


def test_a_rights_issue_at_or_above_the_market_changes_nothing():
    close = _closes(ABC=[100.0, 101.0, 99.0])
    acts = pd.DataFrame({"symbol": ["ABC"], "kind": ["rights"], "ex_date": [close.index[2]],
                         "price_factor": [np.nan], "purpose": ["Rights 1:4 @ Premium Rs 100/-"],
                         "face_value": [10.0]})
    f, v = na.action_factors(close, acts)
    assert (f == 1.0).all().all()
    assert v["verdict"].tolist() == ["not in the money"]


@price_rules.newest_rules()
def test_a_rights_issue_larger_than_the_floor_counts_only_when_the_price_fell_with_it():
    """TIL, 28:10 at Rs 10, ex 26 Mar 2024: x0.276 by the terms, x0.282 in NSE's price (F98)."""
    def run(after):
        close = _closes(TIL=[560.0, 557.6, after])
        acts = pd.DataFrame({"symbol": ["TIL"], "kind": ["rights"], "ex_date": [close.index[2]],
                             "price_factor": [np.nan], "purpose": ["Rights 28:10 @ Premium Rs 0/-"],
                             "face_value": [10.0]})
        f, v = na.action_factors(close, acts)
        return f.at[close.index[2], "TIL"], v["verdict"].tolist()

    factor, verdict = run(157.15)
    assert np.isclose(factor, na.rights_factor(557.6, 10.0, 28, 10)) and verdict == ["rights"]
    assert run(555.0) == (1.0, ["not in the money"])


def test_a_rights_issue_without_an_issue_price_is_listed_not_guessed():
    close = _closes(ABC=[100.0, 101.0, 80.0])
    acts = pd.DataFrame({"symbol": ["ABC"], "kind": ["rights"], "ex_date": [close.index[2]],
                         "price_factor": [np.nan], "purpose": ["Rights 5:6"], "face_value": [10.0]})
    f, v = na.action_factors(close, acts)
    assert (f == 1.0).all().all()
    assert v["verdict"].tolist() == ["no terms"]


def test_a_small_bonus_the_market_hides_is_applied_once():
    """KTKBANK 1:10 on 17 Mar 2020: x0.909, but the day fell only x0.957."""
    close = _closes(KTK=[60.0, 58.0, 55.5, 54.0])
    day = close.index[2]
    f, v = na.action_factors(close, _actions(
        ("KTK", "bonus", day, 1 / 1.1),
        ("KTK", "bonus", day + pd.Timedelta(days=1), 1 / 1.1)))   # the other list's date
    assert np.isclose(f.at[day, "KTK"], 1 / 1.1)
    assert (f != 1.0).sum().sum() == 1
    assert v["verdict"].tolist() == ["small, applied", "duplicate"]


def test_a_large_factor_the_price_contradicts_is_still_refused():
    close = _closes(ABC=[100.0, 101.0, 99.0])
    f, v = na.action_factors(close, _actions(("ABC", "bonus", close.index[2], 0.5)))
    assert (f == 1.0).all().all()
    assert v["verdict"].tolist() == ["no move"]


def _dividend(sym, day, text):
    return pd.DataFrame({"symbol": [sym], "kind": ["dividend"], "ex_date": [day],
                         "price_factor": [np.nan], "purpose": [text]})


def test_a_large_dividend_is_taken_out_of_the_price_before_it():
    """PFIZER, Rs 360 on 5 Dec 2013 against 1,711.25, closing 1,283.30: factor
    C / (C + D), so the ex-date return is the holder's (1,283.30 + 360) / 1,711.25 - 1."""
    close = _closes(PFIZER=[1730.75, 1711.25, 1283.30, 1248.0])
    f, v = na.action_factors(close, _dividend("PFIZER", close.index[2], "Interim Dividend - Rs 360/- Per Share"))
    assert np.isclose(f.at[close.index[2], "PFIZER"], 1283.30 / (1283.30 + 360))
    adj = close["PFIZER"] * na.factor_after(f)["PFIZER"]
    assert np.isclose(adj.iloc[2] / adj.iloc[1] - 1, (1283.30 + 360) / 1711.25 - 1)
    assert v["verdict"].tolist() == ["large dividend"]


@price_rules.newest_rules()
def test_one_payout_under_two_dates_is_taken_out_once():
    """S342: FMGOETZE's Rs 94 of 4 Sep 2026 is also listed on 9 Apr 2026, day and month exchanged. Were the price to
    fall on both days, only the larger fall is the payout's; two equal payouts of other dates both count."""
    idx = pd.bdate_range("2026-04-07", "2026-09-08")
    s = pd.Series(600.0, index=idx)
    ghost, real = pd.Timestamp("2026-04-09"), pd.Timestamp("2026-09-04")
    s[s.index >= ghost] = 540.0
    s[s.index >= real] = 440.0
    text = "Interim Dividend - Rs 94 Per Share"
    acts = pd.concat([_dividend("FMGOETZE", ghost, text), _dividend("FMGOETZE", real, text)])
    f, v = na.action_factors(s.to_frame("FMGOETZE"), acts)
    assert v["verdict"].tolist() == ["duplicate", "large dividend"]
    assert f.at[ghost, "FMGOETZE"] == 1.0 and np.isclose(f.at[real, "FMGOETZE"], 440 / 534)
    other = pd.Timestamp("2026-04-20")
    s = pd.Series(600.0, index=idx)
    s[s.index >= other] = 540.0
    s[s.index >= real] = 440.0
    acts = pd.concat([_dividend("ABC", other, text), _dividend("ABC", real, text)])
    assert na.action_factors(s.to_frame("ABC"), acts)[1]["verdict"].tolist() == ["large dividend"] * 2


def test_every_amount_in_a_dividend_text_is_added():
    close = _closes(NAVIN=[420.0, 418.10, 332.80])
    f, _ = na.action_factors(close, _dividend(
        "NAVIN", close.index[2], "Final Dividend Rs.6.50 Per Share And Special Dividend Rs.60 Per Share"))
    assert np.isclose(f.at[close.index[2], "NAVIN"], 332.80 / (332.80 + 66.5))


def test_an_ordinary_dividend_is_left_in_the_price():
    close = _closes(ABC=[100.0, 101.0, 98.0])
    f, v = na.action_factors(close, _dividend("ABC", close.index[2], "Dividend - Rs 3 Per Share"))
    assert (f == 1.0).all().all() and v.empty


def test_a_large_dividend_the_price_did_not_pay_out_is_not_applied():
    close = _closes(ABC=[100.0, 101.0, 100.0])
    f, v = na.action_factors(close, _dividend("ABC", close.index[2], "Special Dividend - Rs 40 Per Share"))
    assert (f == 1.0).all().all()
    assert v["verdict"].tolist() == ["no move"]


def test_a_rights_premium_is_not_read_as_a_dividend():
    close = _closes(JMC=[175.0, 172.55, 167.5])
    f, _ = na.action_factors(close, _dividend("JMC", close.index[2], "Rht1:5@Prem-Rs100/Div-Rs2bc Dates And Purpose Revised"))
    assert (f == 1.0).all().all()


def test_level_drift_skips_a_stock_the_sources_share_no_day_for():
    # 2026-10-14: TRIVENIPT's one NSE close fell before its first Screener
    # close; idxmax raised on the all-NA column and the app went down.
    idx = pd.bdate_range("2026-10-05", periods=6)
    nse = pd.DataFrame({"OLD": 100.0, "NEW": np.nan}, index=idx)
    nse.loc[idx[3], "NEW"] = 684.0
    screener = nse.copy()
    screener["NEW"] = np.nan
    screener.loc[idx[4]:, "NEW"] = [700.0, 710.0]
    d = na.level_drift(nse, screener)
    assert d.index.tolist() == ["OLD"] and d.loc["OLD", "max_drift"] == 0


def test_an_nse_short_form_dividend_is_priced_like_the_long_form():
    """S253: INEOSSTYRO's "INTDIV - RS 105 PER SH", 6 Jun 2022, 950.30 -> 847.70 (DSIJ: a
    1,050% second interim dividend). Read as "other" until 1 Dec 2026, it stayed an 11% fall."""
    from src.loaders import nse_bundle as nb
    text = "INTDIV - RS 105 PER SH"
    close = _closes(INEOSSTYRO=[923.35, 950.30, 847.70])
    acts = _dividend("INEOSSTYRO", close.index[2], text).assign(kind=nb.classify_purpose(text)["kind"])
    f, v = na.action_factors(close, acts)
    assert np.isclose(f.at[close.index[2], "INEOSSTYRO"], 847.70 / (847.70 + 105))
    assert v["verdict"].tolist() == ["large dividend"]
