"""S331, F92: BSE's close on the days NSE did not deal in a share, before 2010 (nse_index_rebuild/pre2010/bse_days.py)."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

from src.engine import early_history as eh

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("s331_bse_days", ROOT / "nse_index_rebuild" / "pre2010" / "bse_days.py")
bd = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bd)
DAYS = pd.bdate_range("2002-01-01", periods=800)
NONE = pd.DatetimeIndex([])


def _nse(missing) -> pd.Series:
    s = pd.Series(100.0, index=DAYS)
    s.iloc[missing] = np.nan
    return s.dropna()


def _bse(close=101.0, volume=5_000.0, silent=()) -> pd.DataFrame:
    d = pd.DataFrame({"close": close, "volume": volume, "value": 5e5}, index=DAYS)
    d.iloc[list(silent), :] = np.nan
    return d


def test_a_hole_takes_bses_close_and_nses_own_day_is_never_touched():
    got, log = bd.one(_nse(slice(50, 60)), {"1": _bse()}, DAYS, NONE)
    assert list(got["date"]) == list(DAYS[50:60]) and (got["close"] == 101).all()
    assert log == [[DAYS[50], 10, 10, 10, ""]]


def test_another_share_or_a_silent_bse_fills_nothing():
    assert bd.one(_nse(slice(50, 60)), {"1": _bse(close=120.0)}, DAYS, NONE)[1][0][4] == "prices differ"
    assert bd.one(_nse(slice(50, 60)), {"1": _bse(silent=range(50, 60))}, DAYS, NONE)[1][0][4] == "BSE did not trade"
    assert bd.one(_nse(slice(50, 60)), {}, DAYS, NONE)[0].empty


def _scattered(level=1.0) -> pd.DataFrame:
    """BSE's closes of a thinly traded share: 8% over NSE's and 8% under it by turns, around `level`."""
    return _bse(close=np.where(np.arange(len(DAYS)) % 2, 108.0, 92.0) * level)


def test_a_thinly_traded_share_is_the_same_share_when_its_prices_differ_both_ways():
    """F95: a long hole and the days after NSE's last one are filled; in a short hole NSE's last close is as near."""
    assert len(bd.one(_nse(slice(200, 200 + bd.LONG + 1)), {"1": _scattered()}, DAYS, NONE)[0]) == bd.LONG + 1
    assert bd.one(_nse(slice(200, 200 + bd.LONG)), {"1": _scattered()}, DAYS, NONE)[1] == [[DAYS[200], bd.LONG, bd.LONG, 0, "prices differ"]]
    assert len(bd.one(_nse(slice(200, 800)), {"1": _scattered()}, DAYS, NONE)[0]) == bd.AFTER_END
    assert bd.one(_nse(slice(0, 300)), {"1": _scattered()}, DAYS, NONE)[0].empty      # before NSE took it in: nothing stands there, so nothing is guessed


def test_a_thinly_traded_share_whose_price_is_another_level_stays_a_hole():
    for b in (_scattered(1.07), _scattered(.93), _bse(close=np.where(np.arange(len(DAYS)) % 2, 120.0, 80.0))):
        assert bd.one(_nse(slice(200, 800)), {"1": b}, DAYS, NONE)[0].empty
    few = _scattered()
    few.iloc[:200 - bd.LEVEL_LEAST + 1] = np.nan          # 19 days to compare are too few to call the level
    assert bd.one(_nse(slice(200, 800)), {"1": few}, DAYS, NONE)[0].empty


def test_of_two_codes_the_one_that_fits_is_read():
    got, _ = bd.one(_nse(slice(50, 60)), {"1": _bse(close=300.0), "2": _bse(close=100.5)}, DAYS, NONE)
    assert set(got["code"]) == {"2"}


def test_no_fill_near_an_ex_date_the_exchanges_did_not_share():
    got, _ = bd.one(_nse(slice(50, 90)), {"1": _bse()}, DAYS, DAYS[[90]])
    assert len(got) and (DAYS[90] - got["date"].max()).days > bd.ACTION_DAYS
    # An action of a day NSE did not deal in is dated by BSE: its days are filled.
    assert len(bd.one(_nse(slice(50, 90)), {"1": _bse()}, DAYS, DAYS[[70]])[0]) == 40


def test_after_nses_last_day_the_share_goes_on_until_bse_falls_silent():
    gone = _nse(slice(100, 800))
    got, _ = bd.one(gone, {"1": _bse(silent=range(150, 170))}, DAYS, NONE)
    assert got["date"].max() == DAYS[149]
    assert len(bd.one(gone, {"1": _bse()}, DAYS, NONE)[0]) == bd.AFTER_END
    assert bd.one(gone, {"1": _bse()}, DAYS, NONE, goes_on=False)[0].empty


def test_one_odd_trade_is_not_a_price():
    b = _bse()
    b.iloc[55, 0], b.iloc[55, 1] = 150.0, 100.0
    got, _ = bd.one(_nse(slice(50, 60)), {"1": b}, DAYS, NONE)
    assert DAYS[55] not in set(got["date"]) and len(got) == 9


def test_the_rows_say_whose_price_it_is_and_the_money_of_both_is_kept():
    rows = pd.DataFrame({"company": "X", "symbol": "XOLD", "series": "EQ", "date": DAYS, "close": 100.0, "volume": 10.0, "value": 1000.0})
    rows = rows.drop(index=range(50, 60))
    # every session is a session of NSE's: another share trades through
    rows = pd.concat([rows, pd.DataFrame({"company": "Y", "symbol": "Y", "series": "EQ", "date": DAYS, "close": 5.0,
                                                                                   "volume": 1.0, "value": 5.0})], ignore_index=True)
    b = _bse().rename_axis("date").reset_index().assign(company="XOLD Z", code="1")
    out, holes = bd.add(rows, b, pd.DataFrame({"ticker": [], "date": pd.to_datetime([])}), {"XOLD": "X", "Z": "Z", "Y": "Y"})
    x = out[out["company"] == "X"]
    assert x["exchange"].value_counts().to_dict() == {"NSE": 790, "BSE": 10}
    assert (x.loc[x["exchange"] == "BSE", ["symbol", "value"]] == ["XOLD", 0.0]).all().all() and (x["bse_value"] == 5e5).all()
    assert x["gap_days"].max() <= 3 and len(holes) == 1


def test_the_year_before_nse_took_a_share_in_is_bses():
    late = _nse(slice(0, 300))
    got, _ = bd.one(late, {"1": _bse()}, DAYS, NONE)
    assert got["date"].min() >= DAYS[300] - pd.Timedelta(days=bd.BEFORE_DAYS) and len(got) > 250
    split = _bse()
    split.iloc[:200, 0] = 505.0         # a fall no action names: what came before may be another share
    assert bd.one(late, {"1": split}, DAYS, NONE)[0]["date"].min() == DAYS[200]
    assert bd.one(late, {"1": split}, DAYS, DAYS[[200]])[0]["date"].min() < DAYS[200]
    assert bd.one(late, {"1": _bse(silent=range(220, 240))}, DAYS, NONE)[0]["date"].min() == DAYS[240]


def test_two_companies_under_one_label_do_not_add_up():
    rows = pd.DataFrame({"company": "X", "symbol": "X", "series": "EQ", "date": DAYS, "close": 100.0, "volume": 10.0, "value": 1000.0})
    two = pd.concat([_bse().rename_axis("date").reset_index().assign(company="X", code=c, close=p, value=v) for c, p, v in (("1", 101.0, 7.0), ("2", 40.0, 900.0))])
    out, _ = bd.add(rows, two, pd.DataFrame({"ticker": [], "date": pd.to_datetime([])}), {"X": "X"})
    assert len(out) == len(DAYS) and (out["bse_value"] == 7.0).all()


def test_the_nifty_50_never_counts_a_company_twice():
    for index in ("nifty_50", "nifty_next_50"):
        t = json.loads((ROOT / eh.LISTS_FILE).read_text(encoding="utf-8"))["indices"][index]
        now = set(t["baseline"]["symbols"])
        for c in t["changes"]:
            now = now - set(c["removed"]) | set(c["added"])
            assert len(now) <= 50, (index, c["date"])
            assert not {"BAJAJ-AUTO", "BAJAJHLDNG"} <= now and not {"STERLITE", "STERLITIND"} <= now


# ── A share that was paid for ─────────────────────────────────────────────────

def test_a_share_taken_over_is_worth_its_last_price_and_one_that_failed_is_not():
    days = pd.bdate_range("2007-01-01", "2011-06-30")
    a = np.full(len(days), 100.0)
    a[300:] = np.nan
    px, _ok, stopped = eh.period_rules(pd.DataFrame({"PAID": a, "FAILED": a}, index=days), stop_value=0.5, paid=["PAID"])
    assert px["PAID"].iloc[300] == pytest.approx(100) and px["FAILED"].iloc[300] == pytest.approx(50)
    assert set(stopped) == {"PAID", "FAILED"}
    b = a.copy()
    b[100:150] = np.nan                 # an earlier silence of a share taken over later: nobody was paid then
    px, *_ = eh.period_rules(pd.DataFrame({"PAID": b}, index=days), stop_value=0.5, paid=["PAID"])
    assert px["PAID"].iloc[100] == pytest.approx(50) and px["PAID"].iloc[300] == pytest.approx(100)


def test_a_share_whose_holders_got_nothing_is_worth_nothing():
    """Global Trust Bank, August 2004: no shares of Oriental Bank and no money (RBI, 14 Aug 2004)."""
    days = pd.bdate_range("2003-01-01", "2011-06-30")
    a = np.full(len(days), 100.0)
    a[100:150] = a[400:] = np.nan
    px, *_ = eh.period_rules(pd.DataFrame({"GONE": a}, index=days), stop_value=0.5, nothing=["GONE"])
    assert px["GONE"].iloc[100] == pytest.approx(50) and px["GONE"].iloc[399] == 100 and 0 < px["GONE"].iloc[400] < 0.02


def test_the_list_of_paid_shares_is_the_endings_tables():
    e = pd.read_csv(ROOT / "nse_index_rebuild" / "pre2010" / "endings.csv", dtype=str)
    paid = set(json.loads((ROOT / eh.LISTS_FILE).read_text(encoding="utf-8"))["paid"])
    got_none = e["holder_got"].fillna("").str.startswith("nothing")
    assert len(paid) == (e["how"].isin(["merged", "restructured", "delisted"]) & ~got_none).sum()
    nothing = json.loads((ROOT / eh.LISTS_FILE).read_text(encoding="utf-8"))["nothing"]
    assert nothing == sorted(e.loc[got_none, "company"]) == ["GLOBLTRUST"]
    assert not paid & set(e.loc[e["how"].isin(["suspended", "withdrawn by NSE", "wound up"]), "company"])


def test_an_action_of_a_day_only_bse_traded_carries_its_own_ex_date():
    """Bharat Bijlee split on 9 Sep 2005 while NSE did not deal in it; the factor stood on NSE's next day, 14 months later."""
    a = pd.read_csv(ROOT / "nse_index_rebuild" / "pre2010" / "actions.csv", dtype=str, keep_default_na=False)
    assert not a["source"].str.contains("taken out where trading resumed").any()
    assert a.loc[a["ticker"] == "BBL", "date"].tolist().count("2005-09-09") == 1


def test_the_job_reads_bses_table_before_it_builds():
    steps = yaml.safe_load((ROOT / ".github" / "workflows" / "nse_early_prices.yml").read_text(encoding="utf-8"))["jobs"]["build"]["steps"]
    runs = [s.get("run", "") for s in steps]
    read = next(i for i, r in enumerate(runs) if "publish_files.py bse early" in r)
    assert "early/bse_history.parquet" in runs[read + 1] and "build_prices.py" in runs[read + 1]
