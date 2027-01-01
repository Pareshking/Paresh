"""S338: open, high, low and volume on the basis of the site's adjusted closes (src/loaders/nse_ohlcv.py).

Owner, 27 Dec 2026: "Is NSE long file have Open, Close, Low, High etc saved? If not we should have it".
"""
import importlib.util
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

import src.engine.pipeline  # noqa: F401  (import order: avoids a circular import)
from scripts import build_nse_long_prices as b
from scripts import check_long_publish as clp
from src.engine.early_history import join_close
from src.loaders import nse_ohlcv as no

ROOT = Path(__file__).resolve().parents[1]
PRE = ROOT / "nse_index_rebuild" / "pre2010"
DAYS = pd.bdate_range("2016-01-04", periods=8)
NONE = pd.DataFrame(columns=["date", "series", "symbol", "ex_date", "purpose", "kind", "price_factor"])


def _bars(symbol, closes, series="EQ", days=DAYS, volume=1000.0):
    return pd.DataFrame({"date": days[:len(closes)], "mkt": "N", "series": series, "symbol": symbol, "close": closes,
                         "prev_close": np.nan, "open": [c * 0.99 for c in closes], "high": [c * 1.03 for c in closes],
                         "low": [c * 0.97 for c in closes], "volume": volume, "value": [c * volume for c in closes]})


def _action(symbol, day, kind, purpose, factor=np.nan):
    return {"date": day, "series": "EQ", "symbol": symbol, "ex_date": day, "purpose": purpose, "kind": kind, "price_factor": factor}


def _run(rows, actions, notes=None, keep=None, cells=None, bse=None):
    prices = pd.concat(rows, ignore_index=True)
    actions = pd.DataFrame(actions or [], columns=NONE.columns)
    notes = notes or {}
    detail: dict = {}
    keep = keep or sorted(prices["symbol"].unique())
    # the day bse_fill would have added
    if cells is not None:
        from unittest import mock
        with mock.patch.object(b.bse_fill, "fill", side_effect=lambda close, *_a, **_k: (
                close.combine_first(cells.assign(date=pd.to_datetime(cells["date"])).pivot(index="date", columns="symbol", values="bse_close")),
                cells, pd.DataFrame(columns=b.bse_fill.GAP_COLUMNS))):
            adj, _v, rep = b.build(prices, actions, notes, notes.get("renames") or {}, keep, bse=bse, detail=detail)
    else:
        adj, _v, rep = b.build(prices, actions, notes, notes.get("renames") or {}, keep, detail=detail)
    out = no.build(adj, detail, no.day_rows(prices, cells, bse))
    grid = out.pivot(index="date", columns="ticker", values="close").reindex(index=adj.index)
    for c in adj:                                      # every cell of the close file, the repeated names through `repeats`
        np.testing.assert_array_equal(grid[detail["repeats"].get(c, c)].to_numpy(), adj[c].to_numpy())
    assert (out["high"] >= out["low"]).all() and not any(m.any() for m in no.faults(out).values())
    return out.set_index(["ticker", "date"]), rep


def test_a_split_multiplies_volume_and_a_demerger_does_not():
    out, _ = _run([_bars("SPLT", [500, 505, 510, 102, 103]), _bars("DMRG", [200, 202, 204, 120, 121])],
                  [_action("SPLT", DAYS[3], "split", "Fv Split Rs.10 To Rs.2", 0.2), _action("DMRG", DAYS[3], "demerger", "Demerger")])
    s, d = out.loc["SPLT"], out.loc["DMRG"]
    assert s["volume"].tolist() == [5000, 5000, 5000, 1000, 1000] and s["high"].iloc[0] == pytest.approx(500 * 1.03 * 0.2)
    assert d["volume"].tolist() == [1000] * 5 and d["price_factor"].iloc[0] == pytest.approx(120 / 204)
    assert d["share_factor"].eq(1).all() and d["raw_close"].iloc[0] == 200 and d["open"].iloc[0] == pytest.approx(200 * .99 * 120 / 204)


def test_the_rupees_traded_are_never_adjusted_and_the_mirrors_days_are_put_right():
    """R2's mirror rows of 2010-2018 carry the value x 1e5, whole days at a time (src/loaders/nse_value.py)."""
    rows = [_bars("SPLT", [500, 505, 510, 102, 103]), _bars("OTHR", [50, 51, 52, 53, 54])]
    want = {r["symbol"].iloc[0]: r["value"].tolist() for r in rows}
    for r in rows:
        r.loc[1:2, "value"] *= 1e5
    out, _ = _run(rows, [_action("SPLT", DAYS[3], "split", "Fv Split Rs.10 To Rs.2", 0.2)])
    assert {t: out.loc[t]["value"].tolist() for t in want} == want


def test_a_bonus_and_a_large_dividend_of_one_day_are_told_apart():
    out, _ = _run([_bars("BOTH", [400, 400, 400, 150, 151])],
                  [_action("BOTH", DAYS[3], "bonus", "Bonus 1:1", 0.5), _action("BOTH", DAYS[3], "dividend", "Dividend Rs 100 Per Share")])
    first = out.loc["BOTH"].iloc[0]
    assert first["share_factor"] == 0.5 and first["volume"] == 2000
    assert first["price_factor"] < 0.45                    # the dividend is in the price alone


def test_rights_and_dividends_leave_volume_alone():
    out, _ = _run([_bars("RGHT", [100, 100, 100, 76, 76]), _bars("DVDD", [100, 100, 100, 80, 80])],
                  [_action("RGHT", DAYS[3], "rights", "Rights 1:1 @ Premium Rs 40"), _action("DVDD", DAYS[3], "dividend", "Dividend Rs 20 Per Share")])
    assert out["volume"].eq(1000).all() and out.loc["DVDD"]["price_factor"].iloc[0] == pytest.approx(0.8)


def test_a_correction_says_what_it_did_to_the_shares():
    """A 1:10 consolidation at a rename (PAISALO 2011) divides volume by ten; a priced demerger (PAISALO 2012) leaves it."""
    old, new = _bars("OLDN", [10, 11, 10], volume=5000.0), _bars("NEWN", [101, 100, 98, 99], days=DAYS[3:])
    notes = {"renames": {"OLDN": {"new_symbol": "NEWN"}}, "corrections": [
        {"symbol": "NEWN", "before": str(DAYS[3].date()), "factor": 10.0, "share_factor": 10.0},
        {"symbol": "NEWN", "before": str(DAYS[5].date()), "factor": 0.95}]}
    out, rep = _run([old, new], [], notes, keep=["NEWN", "OLDN"])
    s = out.loc["NEWN"]
    assert s["volume"].tolist() == [500, 500, 500, 1000, 1000, 1000, 1000] and rep["renames_joined"] == 1
    assert s["price_factor"].iloc[0] == pytest.approx(9.5) and "OLDN" not in out.index.get_level_values(0)   # the repeated name once


def test_a_correction_that_replaces_an_action_takes_its_shares_too():
    notes = {"corrections": [{"symbol": "WRNG", "before": str(DAYS[3].date()), "factor": 0.25, "share_factor": 0.25}]}
    out, rep = _run([_bars("WRNG", [100, 100, 100, 26, 26])], [_action("WRNG", DAYS[3], "split", "Fv Split Rs.10 To Rs.3", 0.3)], notes)
    assert rep["corrections_replacing_an_action"] and out.loc["WRNG"]["share_factor"].iloc[0] == 0.25


def test_the_row_the_close_came_from_is_used_and_a_zero_is_blank():
    """EQ before T0 (a T0 row carries EQ's close with a two-share range) and before BE; NSE's 0 is no price."""
    t0 = _bars("AAAA", [100, 101]).assign(series="T0", open=100.4, high=100.5, low=100.4, volume=2.0)
    rows = _bars("AAAA", [100, 101])
    out, _ = _run([t0, rows], [])
    assert out["volume"].eq(1000).all() and set(out["series"]) == {"EQ"}
    rows.loc[1, ["open", "high", "low"]] = 0.0
    day = no.day_rows(rows)
    assert day.loc[1, ["open", "high", "low"]].isna().all() and day.loc[0, "open"] > 0


def test_a_day_filled_from_bse_carries_bses_own_bar_and_its_flag():
    nse = _bars("GAPP", [100, 101, 102, 21, 22]).drop(index=[1])
    cells = pd.DataFrame({"symbol": ["GAPP"], "date": [DAYS[1].date()], "bse_code": [500001], "bse_close": [101.5]})
    bse = pd.DataFrame({"date": [DAYS[1], DAYS[1]], "code": [500001, 500002], "open": [100.5, 1], "high": [103.0, 1], "low": [99.0, 1], "shares": [50, 1], "value": [5060.0, 1]})
    out, _ = _run([nse], [_action("GAPP", DAYS[3], "split", "Fv Split Rs.10 To Rs.2", 0.2)], cells=cells, bse=bse)
    d = out.loc[("GAPP", DAYS[1])]
    assert d["exchange"] == "BSE" and d["high"] == pytest.approx(103 * .2) and d["volume"] == 250 and d["raw_close"] == 101.5 and d["value"] == 5060
    assert (out["exchange"] == "NSE").sum() == 4


def test_a_row_that_is_not_the_closes_own_stops_the_build():
    rows = _bars("AAAA", [100, 101, 102])
    detail: dict = {}
    adj, _v, _r = b.build(rows, NONE, {}, {}, ["AAAA"], detail=detail)
    with pytest.raises(ValueError, match="raw close"):
        no.build(adj, detail, no.day_rows(rows.assign(close=[100, 101, 103])))


def test_a_fault_in_the_bars_never_stops_the_closes(tmp_path, capsys):
    path = tmp_path / no.OHLCV_FILE
    path.write_bytes(b"old")
    got = b.ohlcv_file(pd.DataFrame(), {}, pd.DataFrame(), pd.DataFrame(), None, path)
    assert "error" in got and not path.exists() and "::error::" in capsys.readouterr().out


def test_every_correction_that_multiplied_shares_says_so():
    kept_apart = {("FEL", "2008-11-05"), ("GUJNRECOKE", "2010-05-06"), ("JISLJALEQS", "2011-11-08"),    # a bonus in another kind of share
                  ("SUNCLAYLTD", "2023-03-24")}
    for c in json.loads((ROOT / "data/nse_prices/notes.json").read_text(encoding="utf-8"))["corrections"]:
        ratio = re.search(r"split of|\bsplit\b|bonus|consolidation|new shares \(Rs 2\) for every 20|for every 2 shares held, 1", c["evidence"], re.I)
        if ratio and "share_factor" not in c:
            assert (c["symbol"], c["before"]) in kept_apart, c["symbol"]
        if "share_factor" in c and c["symbol"] not in ("KIRLOSBROS", "ASIANHOTNR"):      # these two also handed out a new company
            assert c["share_factor"] == c["factor"], c["symbol"]


@pytest.fixture(scope="module")
def bp():
    spec = importlib.util.spec_from_file_location("s338_build_prices", PRE / "build_prices.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_every_action_before_2010_is_read_as_shares_or_price(bp):
    """share_factors raises on an action whose words are mixed and that share_factors.csv does not name."""
    key, actions = bp.chains(), pd.read_csv(PRE / "actions.csv", parse_dates=["date"])
    companies = sorted(set(actions["ticker"].map(key)))
    frame = pd.DataFrame({"company": companies, "date": pd.Timestamp("1997-07-01")})
    got = dict(zip(companies, bp.share_factors(frame, actions, key)))
    assert (np.array(list(got.values())) > 0).all()
    only = {t: actions[actions["ticker"].map(key) == t] for t in (key["RELIANCE"], key["EICHER"], key["GESHIP"])}
    assert got[key["RELIANCE"]] == pytest.approx(only[key["RELIANCE"]].loc[lambda d: d["action"].str.contains("bonus"), "factor"].prod())
    assert got[key["EICHER"]] == pytest.approx(1.666667)
    with pytest.raises(ValueError, match="needs its own row"):
        bp.share_factors(frame, pd.DataFrame({"date": [pd.Timestamp("1999-01-04")], "ticker": ["RELIANCE"], "factor": [.4],
                                              "action": ["bonus 1:1 and rights 1:1 at Rs 60"]}), key)


def test_the_two_eras_join_as_the_backtest_joins_their_closes():
    old, new = pd.bdate_range("2009-12-01", "2009-12-31"), pd.bdate_range("2009-12-21", "2010-01-15")

    def table(ticker, days, price, share, exchange="NSE"):
        c = np.linspace(100, 110, len(days))
        return pd.DataFrame({"ticker": ticker, "date": days, "open": c, "high": c + 1, "low": c - 1, "close": c * price, "volume": 1000 / share, "value": c * 1000,
                             "raw_close": c, "price_factor": price, "share_factor": share, "series": "EQ", "exchange": exchange}).assign(
            open=lambda d: d["open"] * price, high=lambda d: d["high"] * price, low=lambda d: d["low"] * price).astype(
            dict.fromkeys(["open", "high", "low", "close", "volume", "raw_close"], "float32"))

    early = pd.concat([table("OLDNAME", old, 1.0, 1.0), table("GONE", old, 0.5, 0.5)], ignore_index=True)
    long = pd.concat([table("TODAY", new, 0.1, 0.2), table("LATE", new, 1.0, 1.0)], ignore_index=True)
    out = no.join(early, long, {"OLDNAME": "TODAY"})
    assert not out.duplicated(["ticker", "date"]).any() and set(out["ticker"]) == {"TODAY", "GONE", "LATE"}
    wide = lambda f, names=None: f.assign(ticker=f["ticker"].astype(str).replace(names or {})).pivot(index="date", columns="ticker", values="close")  # noqa: E731
    want, unscaled = join_close(wide(early, {"OLDNAME": "TODAY"}), wide(long))
    got = wide(out).reindex(index=want.index, columns=want.columns)
    np.testing.assert_array_equal(got.to_numpy("float32"), want.to_numpy("float32"))
    first = out[out["ticker"] == "TODAY"].iloc[0]
    assert first["volume"] == pytest.approx(5000) and first["share_factor"] == pytest.approx(0.2) and unscaled == []


def _file(folder, opens=1.0, sessions=300, name=no.OHLCV_FILE, swap=False):
    folder.mkdir(exist_ok=True)
    d = pd.bdate_range("2015-01-01", periods=sessions)
    f = pd.DataFrame({"ticker": pd.Categorical(["AAAA"] * sessions), "date": d, "open": 1.0, "high": 2.0, "low": 1.0, "close": 1.5, "volume": 1.0, "value": 1.5,
                      "raw_close": 1.5, "price_factor": 1.0, "share_factor": 1.0, "series": pd.Categorical(["EQ"] * sessions),
                      "exchange": pd.Categorical(["NSE"] * sessions)})
    f.loc[f.index[:int(sessions * (1 - opens))], "open"] = np.nan
    if swap:
        f.loc[0, "low"] = 3.0
    no.write(f, folder / name)
    return folder


def test_the_guard_refuses_a_short_file_and_one_without_opens(tmp_path):
    old, none = _file(tmp_path / "old"), tmp_path / "none"
    none.mkdir()
    assert clp.ohlcv_problems(_file(tmp_path / "new", sessions=301), old) == []
    assert any("covers" in p for p in clp.ohlcv_problems(_file(tmp_path / "short", sessions=200), old))
    assert any("no open" in p for p in clp.ohlcv_problems(_file(tmp_path / "blank", opens=0.5), old))
    assert any("high under the low" in p for p in clp.ohlcv_problems(_file(tmp_path / "swap", swap=True), old))
    assert clp.ohlcv_problems(old, none) and clp.ohlcv_problems(old, none, first_build=True) == []
    assert clp.ohlcv_problems(none, old) == [f"no {no.OHLCV_FILE} was built"]
    assert clp.main(["--ohlcv", "--new", str(old), "--old", str(old)]) == 0


def test_a_pack_that_lost_its_opens_is_refused(tmp_path):
    d = pd.DataFrame({"date": DAYS, "close": 1.0, "open": 1.0})
    d.to_parquet(tmp_path / "with.parquet")
    d.drop(columns="open").to_parquet(tmp_path / "without.parquet")
    assert clp.opens(tmp_path / "with.parquet") == len(DAYS) and clp.opens(tmp_path / "without.parquet") == 0


def test_the_nightly_publishes_the_bars_apart_from_the_closes():
    doc = yaml.safe_load((ROOT / ".github/workflows/nse_long_prices.yml").read_text(encoding="utf-8"))
    steps = {s.get("id"): s for s in doc["jobs"]["build"]["steps"] if s.get("id")}
    assert steps["ohlcv"]["continue-on-error"] and steps["ohlcv_release"]["continue-on-error"]
    assert "nse_long_ohlcv" not in steps["release"]["run"] and "nse_long_ohlcv" not in steps["r2"]["run"]
    assert "steps.release.outcome == 'success'" in steps["ohlcv_release"]["if"] and "steps.ohlcv.outcome == 'success'" in steps["ohlcv_release"]["if"]
