"""S297 (owner, 10 Dec 2026: "Yes"): High Beta 50's 14 withheld sessions of 14 Jul - 1 Aug 2014
filled from niftyindices.com, the index provider's own history, close only. NSE's files print
the index at half its level on those days; the store keeps what NSE printed. Rows are NSE's own,
from its all-indices files of the dates named."""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.loaders import nse_indices as ni

HEAD = ("Index Name,Index Date,Open Index Value,High Index Value,Low Index Value,Closing Index Value,"
        "Points Change,Change(%),Volume,Turnover (Rs. Cr.),P/E,P/B,Div Yield\n")
# NSE's files of 11, 14 Jul and 1, 4 Aug 2014.
HIGH_BETA = ["CNX High Beta,11-07-2014,-,-,-,1842.37,-110.23,-5.65,534954685,7558.39,13.65,1.05,1.59",
             "CNX High Beta,14-07-2014,-,-,-,933.3,-909.08,-49.34,348116599,5557.6,13.72,1.04,1.56",
             "CNX High Beta,01-08-2014,-,-,-,944.61,-9.3,-0.98,476830692,7201.02,13.92,1.05,1.53",
             "CNX High Beta,04-08-2014,-,-,-,1916.77,27.56,1.46,279650372,4725.94,14.16,1.07,1.51"]
# NSE's printed close on each withheld day (its files of those dates), to check the table against.
NSE_PRINTED = {"2014-07-14": 933.30, "2014-07-15": 960.05, "2014-07-16": 985.18, "2014-07-17": 995.41,
               "2014-07-18": 987.42, "2014-07-21": 986.35, "2014-07-22": 981.21, "2014-07-23": 982.40,
               "2014-07-24": 986.43, "2014-07-25": 954.55, "2014-07-28": 947.11, "2014-07-30": 954.55,
               "2014-07-31": 953.91, "2014-08-01": 944.61}
KEY = "nifty_high_beta_50"


def _store() -> pd.DataFrame:
    aliases = ni.load_aliases()
    store = None
    for r in HIGH_BETA:
        store = ni.merge(store, ni.parse_file((HEAD + r + "\n").encode(), aliases))
    return store


def test_the_table_holds_the_14_withheld_days_each_twice_nses_print_with_its_source():
    every = ni.replaced()
    t = every[every["key"] == KEY]
    assert len(t) == 14
    assert {f"{d:%Y-%m-%d}" for d in t["date"]} == set(NSE_PRINTED)
    for d, c in zip(t["date"], t["close"]):
        assert abs(c - 2 * NSE_PRINTED[f"{d:%Y-%m-%d}"]) <= 0.011, d
    assert set(t["source"]) == {"niftyindices.com"} and t["evidence"].str.len().gt(0).all()
    # Every committed row is on a withheld day: the loader would drop any other, so the raw file
    # is read too.
    raw = pd.read_csv(ni.REPLACED)
    assert len(raw) == len(every)


def test_two_style_indices_printed_low_have_the_providers_closes():
    """F113: Nifty100 Low Volatility 30 stood about 4% low in NSE's files for 141 sessions, Equal Weight 1.3% low for two."""
    t = ni.replaced().groupby("key")["date"].agg(["min", "max", "size"])
    assert [*map(str, (d.date() for d in t.loc["nifty100_low_volatility_30", ["min", "max"]])), t.loc["nifty100_low_volatility_30", "size"]] == ["2016-10-06", "2017-05-03", 141]
    assert [*map(str, (d.date() for d in t.loc["nifty100_equal_weight", ["min", "max"]])), t.loc["nifty100_equal_weight", "size"]] == ["2015-05-29", "2015-06-01", 2]
    c = ni.read_compact().pivot(index="date", columns="key", values="close")
    low, all100 = c["nifty100_low_volatility_30"], c["nifty_100"]
    assert low["2016-10-06"] == 6890.54 and low["2017-05-03"] == 7209.68 and low["2016-10-05"] == 6908.91 and low["2017-05-04"] == 7231.96
    apart = (low.pct_change(fill_method=None) - all100.pct_change(fill_method=None)).loc["2016-10-01":"2017-05-31"].abs()
    assert apart.max() < 0.015          # as printed: 3.8 and 4.2 points on the two days it changed over
    year = lambda s: s.loc["2017"].dropna().iloc[-1] / s.loc["2016"].dropna().iloc[-1] - 1  # noqa: E731
    assert round(100 * (year(low) - year(all100)), 1) == -2.9


def test_the_apps_copy_carries_the_filled_closes_and_the_store_keeps_nses_prints():
    store = _store()
    assert sorted(store["close"].round(2)) == [933.3, 944.61, 1842.37, 1916.77]
    c = ni.compact(store, {KEY})
    assert len(c) == 16  # 11 Jul, the 14 filled days, 4 Aug
    by = c.set_index(c["date"].dt.strftime("%Y-%m-%d"))
    assert by.loc["2014-07-14", "close"] == 1866.59 and by.loc["2014-08-01", "close"] == 1889.21
    filled = by.loc[list(NSE_PRINTED)]
    assert filled[["pe", "pb", "div_yield"]].isna().all().all()  # not checked against a second source
    assert not filled["derived"].any()
    assert by.loc["2014-07-11", "pe"] == 13.65  # the days either side keep NSE's ratios


def test_the_filled_stretch_joins_the_days_either_side_with_no_jump():
    c = ni.compact(_store(), {KEY})
    moves = c["close"].pct_change().dropna().abs()
    assert moves.max() < ni.DERIVED_MAX_MOVE
    seam_in = c.loc[c["date"] == "2014-07-14", "close"].iloc[0] / 1842.37 - 1
    seam_out = 1916.77 / c.loc[c["date"] == "2014-08-01", "close"].iloc[0] - 1
    assert abs(seam_in) < 0.02 and abs(seam_out - 27.56 / 1889.21) < 1e-6  # NSE's own 4 Aug change


def test_a_replacement_on_a_day_nobody_withheld_is_ignored(tmp_path):
    p = tmp_path / "r.csv"
    p.write_text("key,date,close,source,evidence\n"
                 f"{KEY},2014-07-11,9999,x,y\n{KEY},2014-07-14,1866.59,x,y\n", encoding="utf-8")
    t = ni.replaced(p)
    assert [f"{d:%Y-%m-%d}" for d in t["date"]] == ["2014-07-14"]
    c = ni.compact(_store(), {KEY}, replaced_path=p)
    assert c.loc[c["date"] == "2014-07-11", "close"].iloc[0] == 1842.37


def test_a_series_is_never_extended_past_its_own_days():
    rows = pd.DataFrame({"date": pd.to_datetime(["2014-07-21", "2014-07-23"]), "key": [KEY, KEY],
                         "close": [1.0, 1.0], "pe": np.nan, "pb": np.nan, "div_yield": np.nan, "derived": False})
    out = ni.add_replaced(rows)
    assert [f"{d:%Y-%m-%d}" for d in out["date"]] == ["2014-07-21", "2014-07-22", "2014-07-23"]
    assert out["close"].tolist() == [1972.69, 1962.42, 1964.81]
    other = rows.assign(key="nifty_50")
    assert ni.add_replaced(other).equals(other)


def test_read_compact_fills_a_history_frozen_without_the_days_and_is_unchanged_by_one_with_them(tmp_path):
    # Production on 10 Dec: the history frozen 8 Dec (76aa01a) lacks the 14 withheld days.
    store = _store()
    h, r = tmp_path / "h.parquet", tmp_path / "r.csv"
    ni.compact(store, {KEY}, replaced_path=tmp_path / "none.csv").to_parquet(h, index=False)
    r.write_text("", encoding="utf-8")
    assert len(pd.read_parquet(h)) == 2
    got = ni.read_compact(h, r)
    assert len(got) == 16 and got.loc[got["date"] == "2014-07-30", "close"].iloc[0] == 1909.10
    # A later freeze writes them into the history; reading it again changes nothing.
    ni.compact(store, {KEY}).to_parquet(h, index=False)
    again = ni.read_compact(h, r)
    pd.testing.assert_frame_equal(again, got)


def test_the_nightly_run_does_not_name_the_filled_days_as_waiting_for_a_freeze(tmp_path):
    store = _store()
    h = tmp_path / "h.parquet"
    ni.compact(store, {KEY}, replaced_path=tmp_path / "none.csv").to_parquet(h, index=False)
    # compact() reads the committed groups table; High Beta is a stock index there.
    assert KEY in ni.stock_index_keys()
    assert ni.unfrozen_changes(store, history=h).empty


def test_a_level_printed_wrong_keeps_the_ratios_that_were_right():
    """Low Volatility 30 from October 2016 to May 2017: with the right closes the whole of its P/E, P/B and yield had gone from Indices for seven months.
    NSE counts them from the members; at the end of the misprint they moved as the right level did. High Beta's fortnight stays without them."""
    w = ni.withheld().set_index("key")["ratios"].fillna("").to_dict()
    assert w == {KEY: "", "nifty100_low_volatility_30": "kept", "nifty100_equal_weight": "kept"}
    h = ni.read_compact()
    g = h[h["key"] == "nifty100_low_volatility_30"].set_index("date").loc["2016-10-05":"2017-05-04"]
    assert len(g) == 143 and g[["pe", "pb", "div_yield"]].notna().all().all() and g["close"].pct_change().iloc[[1, -1]].abs().max() < .004
    assert g.at[pd.Timestamp("2017-05-03"), "close"] == 7209.68 and g.at[pd.Timestamp("2017-05-03"), "pe"] == 23.35
    assert h[(h["key"] == KEY) & h["date"].between("2014-07-14", "2014-08-01")]["pe"].isna().all()
    assert ni.add_replaced(h).equals(h)


def test_the_copy_made_from_the_store_has_them_too(tmp_path):
    """Else the night's check would name 143 changed rows every evening."""
    lv, days = "nifty100_low_volatility_30", pd.to_datetime(["2016-10-05", "2016-10-06", "2017-05-04"])
    store = pd.DataFrame({"date": days, "name": "x", "key": lv, "close": [6908.91, 6621.23, 7231.96], "pe": [24.75, 24.27, 23.42], "pb": 4.3, "div_yield": 1.5, "derived": False})
    c = ni.compact(store, {lv})
    held = c[c["date"] == days[1]].iloc[0]
    assert (held["close"], held["pe"], held["pb"], held["div_yield"]) == (6890.54, 24.27, 4.3, 1.5)
