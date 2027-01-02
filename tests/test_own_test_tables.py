"""S388: the days a share stood at its price limit, read from the day's own bar; printed prices from the starts of their stretches."""
from __future__ import annotations

import inspect
import json
import re

import numpy as np
import pandas as pd
import pytest
import yaml

from scripts import build_own_test_tables as build
from scripts import r2_retention
from src.engine import early_history as eh
from src.engine.owntest import files
from src.loaders import nse_early, nse_long
from src.loaders import own_test_tables as ot

DAYS = pd.bdate_range("2015-01-01", periods=8)


def bar(symbol, closes, highs=None, lows=None, days=DAYS, factor=1.0):
    c = np.array(closes, float)
    return pd.DataFrame({"symbol": symbol, "date": days[:len(c)], "close": c * factor, "high": np.array(highs or c * 1.02) * factor,
                         "low": np.array(lows or c * .98) * factor, "raw_close": c})


def test_a_close_at_the_band_and_at_the_days_end_is_a_lock():
    d = bar("A", [100, 95, 90.25, 99.25, 99, 118.8], highs=[101, 99, 90.25, 99.25, 101, 118.8], lows=[99, 95, 90.25, 91, 98, 100])
    got = ot.locks(d).set_index("date")["value"].to_dict()
    assert got == {DAYS[1]: -1, DAYS[2]: -2, DAYS[3]: 1, DAYS[5]: 1}
    # a fall of the same size whose low is lower still, or that ends a rupee away, is none
    assert ot.locks(bar("A", [100, 95], lows=[99, 93])).empty and ot.locks(bar("A", [100, 94], lows=[99, 94])).empty


def test_an_adjusted_price_gives_the_same_locks():
    x = dict(closes=[100, 95, 90.25], highs=[101, 99, 90.25], lows=[99, 95, 90.25])
    assert (ot.locks(bar("A", **x))["value"].to_numpy() == ot.locks(bar("A", **x, factor=.137))["value"].to_numpy()).all()


def test_a_share_at_its_limit_after_a_demerger_is_locked_though_the_corrected_price_stands_still():
    """AGI stood at its lower limit for four days after its demerger of August 2019. Those falls are taken out with the demerger (S426), and with them the locks went: a sale that
    nobody could make counted as made (user, 31 Dec 2026: "if stock is locked at price limit, one can't buy or sell")."""
    d = bar("A", [200, 120, 108, 97.2, 99], highs=[201, 125, 112, 97.2, 101], lows=[199, 119, 108, 97.2, 97])
    d["factor"] = [97.2 / 200, 97.2 / 120, .9, 1, 1]
    for c in ("close", "high", "low"):
        d[c] = d["raw_close"] * d["factor"] if c == "close" else d[c] * d["factor"]
    assert d["close"].round(6).tolist() == [97.2, 97.2, 97.2, 97.2, 99]
    assert ot.locks(d).set_index("date")["value"].to_dict() == {DAYS[2]: -1, DAYS[3]: -2}          # not the ex-date, whose fall is the demerger's own
    split = bar("B", [100, 50, 47.5], highs=[101, 51, 50], lows=[99, 49, 47.5])
    split["close"] = [50, 50, 47.5]
    assert ot.locks(split).set_index("date")["value"].to_dict() == {DAYS[2]: -1}


def test_the_bands_are_the_periods_own():
    old = pd.bdate_range("1999-01-04", periods=3)
    assert len(ot.locks(bar("A", [100, 92], lows=[99, 92], days=old))) == 1            # 8%, a band of 1999
    assert ot.locks(bar("A", [100, 92], lows=[99, 92])).empty                          # and none of 2015
    assert ot.locks(bar("A", [100, 95], lows=[99, 95], days=old)).empty


def test_the_file_is_written_and_read_back(tmp_path):
    close = pd.DataFrame({"A": [10.0, 11, 12, 13, 14, 15, 16, 17], "B": 5.0}, index=DAYS)
    actual = close.copy()
    actual.loc[DAYS[:3], "A"] *= 5                                # a split of one into five on the fourth day
    lock = pd.DataFrame({"symbol": ["A"], "date": [DAYS[2]], "value": [-2.0]})
    trade = pd.DataFrame({"symbol": ot.ALL, "date": DAYS, "value": 7.5})
    ot.write(tmp_path / ot.FILE, DAYS[5], lock=lock, price=ot.stretches(actual, close), turnover=trade)
    t = ot.Tables.read(tmp_path / ot.FILE)
    cols = pd.Index(["A", "B", "C"])
    grid = t.lock_grid(DAYS, cols)
    assert grid[2, 0] == -2 and np.abs(grid).sum() == 2
    ratio = t.ratio(close.reindex(columns=cols).to_numpy(), DAYS, cols)
    assert np.allclose(ratio[:, 0], [5, 5, 5, 1, 1, 1, 1, 1]) and np.allclose(ratio[:, 1], 1) and np.isnan(ratio[:, 2]).all()
    assert t.through == DAYS[5] and t.turnover().eq(7.5).all()


def test_after_the_tables_last_day_only_a_plain_price_is_trusted():
    close = pd.DataFrame({"A": 10.0, "B": 10.0}, index=DAYS)
    rows = pd.DataFrame({"kind": "price", "symbol": ["A", "B"], "date": [DAYS[0]] * 2, "value": [50.0, 10.0]})
    ratio = ot.Tables(rows, DAYS[4]).ratio(close.to_numpy(), DAYS, close.columns)
    assert np.isnan(ratio[5:, 0]).all() and np.allclose(ratio[5:, 1], 1) and np.allclose(ratio[:5, 0], 5)


def test_a_test_reads_the_two_files_todays_backtest_reads(monkeypatch, tmp_path):
    """A file not at hand is said, not guessed; a folder that holds them is read first."""
    old, new = pd.DataFrame({"A": [1.0]}, index=[pd.Timestamp("2009-12-31")]), pd.DataFrame({"A": [2.0]}, index=[pd.Timestamp("2010-01-04")])
    monkeypatch.delenv("BACKTEST_PAGE_FILES", raising=False)
    monkeypatch.setattr(nse_early, "close", lambda: old)
    monkeypatch.setattr(nse_long, "load", lambda with_value: (new, None, {"revision": "two"}))
    early, late, report = files.closes()
    assert (early.iloc[0, 0], late.iloc[0, 0], report["revision"]) == (1, 2, "two")
    monkeypatch.setattr(nse_early, "close", lambda: None)
    with pytest.raises(FileNotFoundError):
        files.closes()
    (old * 5).to_parquet(tmp_path / nse_early.CLOSE_FILE)
    (new * 5).to_parquet(tmp_path / nse_long.CLOSE_FILE)
    monkeypatch.setenv("BACKTEST_PAGE_FILES", str(tmp_path))
    early, late, report = files.closes()
    assert (early.iloc[0, 0], late.iloc[0, 0]) == (5, 10) and report["revision"].startswith("folder:")


# ── the nightly step (S395) ───────────────────────────────────────────────────

def test_two_makings_of_the_years_before_2008_are_seen():
    """The closes and the early file must be one line: a split after 2008 moves all of a share's old prices alike, another line does not."""
    days = pd.bdate_range("2001-07-02", periods=80)
    line = pd.Series(np.linspace(100, 140, len(days)), index=days)
    close = pd.DataFrame({"A": line / 5, "B": line, "C": np.nan}, index=days)
    early = pd.concat([pd.DataFrame({"company": pd.Categorical([c] * len(days)), "date": days, "adj_close": line.to_numpy()}) for c in "AB"])
    assert build.other_making(close, early) == 0
    early.loc[(early["company"] == "B") & (early["date"].dt.day % 2 == 0), "adj_close"] *= 1.01
    assert build.other_making(close, early) > 40


def test_the_tables_come_from_the_two_files_the_backtest_joins(monkeypatch, tmp_path):
    """A share renamed since, a day taken from BSE, a company the early file alone holds, and a split after both: on the files as the jobs write them."""
    days = pd.DatetimeIndex([*pd.bdate_range("2007-12-26", "2008-01-04"), *pd.bdate_range("2009-12-28", "2010-01-08")])
    steps = lambda *at: 100.0 * np.cumprod([1.05 if i in at else 1.0 for i in range(len(days))])
    new, gone = steps(2, 6, 10, 15), steps(3)                                   # 5% up, closed at the day's high, each time
    in_early = days < eh.JOIN
    rows = [{"company": c, "date": d, "high": p, "low": p if c == "GONE" else p * .97, "close": p, "value": 3e7, "adj_close": p / (1 if c == "GONE" else 1)}
            for c, line in (("NEWNAME", new), ("GONE", gone)) for d, p in zip(days[in_early], line[in_early], strict=True)]
    pd.DataFrame(rows).astype({"company": "category"}).to_parquet(tmp_path / "early_full.parquet")
    pd.DataFrame(rows).assign(series="EQ")[["date", "value", "series"]].to_parquet(tmp_path / "early_raw.parquet")
    pd.DataFrame({"NEWNAME": new[in_early], "GONE": gone[in_early]}, index=days[in_early]).to_parquet(tmp_path / "early_close.parquet")
    late = days >= build.LONG_FROM
    pd.DataFrame({"NEWNAME": new[late] / 2, "OLD2": new[late] / 2}, index=days[late]).to_parquet(tmp_path / nse_long.CLOSE_FILE)       # a split since, and the ticker kept twice
    (tmp_path / nse_long.REPORT_FILE).write_text(json.dumps({"renames_landed": {"OLDNAME": "NEWNAME"}}))
    from_bse = days[10]
    pack = [{"date": d, "mkt": "N", "series": "EQ", "symbol": "OLDNAME" if d < eh.JOIN else "NEWNAME", "close": p, "prev_close": p, "high": p, "low": p * .97, "volume": 1e5, "value": p * 1e5}
            for d, p in zip(days[late], new[late], strict=True) if d != from_bse]
    pd.DataFrame(pack).to_parquet(tmp_path / build.RAW_PACK)
    pd.DataFrame({"symbol": ["OLDNAME"], "date": [from_bse], "bse_code": [500001], "bse_close": [new[10]]}).to_csv(tmp_path / build.FILL_CELLS, index=False)
    pd.DataFrame({"date": [from_bse], "code": [500001], "high": [new[10]], "low": [new[10]]}).to_parquet(tmp_path / "bse.parquet")
    say = ["x", "--early-close", "early_close.parquet", "--early-full", "early_full.parquet", "--early-raw", "early_raw.parquet", "--long", ".", "--bse", "bse.parquet", "--out", "out"]
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("sys.argv", say)
    assert build.main() == 0
    t = ot.Tables.read(tmp_path / "out" / ot.FILE)
    lock = t.of("lock")
    at = {s: {days.get_loc(d): v for d, v in zip(g["date"], g["value"], strict=True)} for s, g in lock.groupby("symbol")}
    assert at == {"NEWNAME": {2: 1, 6: 1, 10: 2, 15: 1}, "OLD2": {i: v for i, v in ((6, 1), (10, 2), (15, 1)) if late[i] and i > np.flatnonzero(late)[0]}, "GONE": {3: 2}}
    price = t.of("price").set_index("symbol")["value"]
    assert price["NEWNAME"] == new[0] and price["GONE"] == gone[0] and len(price) == 3
    assert t.through == days[-1] and t.turnover().iloc[0] == 6


def test_a_file_that_tells_less_than_the_published_one_does_not_go_out():
    lock = pd.DataFrame({"kind": "lock", "symbol": "A", "date": DAYS, "value": -1.0})
    old, day = ot.Tables(lock[:6], DAYS[5]), DAYS[7]
    assert build.faults(ot.Tables(lock, day), day, old) == [] == build.faults(ot.Tables(lock, day), day)
    assert "the closes on" in build.faults(ot.Tables(lock[:7], DAYS[6]), day, old)[0]
    fewer = build.faults(ot.Tables(lock[3:], day), day, old)
    assert len(fewer) == 1 and "3 days at a limit" in fewer[0] and "has 6" in fewer[0]
    assert len(build.faults(ot.Tables(lock[:4], DAYS[3]), DAYS[3], old)) == 2


def test_the_nightly_step_builds_from_the_builds_own_files_and_publishes_where_the_site_reads():
    steps = yaml.safe_load((build.ROOT / ".github/workflows/nse_long_prices.yml").read_text(encoding="utf-8"))["jobs"]["build"]["steps"]
    k = next(i for i, s in enumerate(steps) if "(S395)" in s.get("name", ""))
    run, at = steps[k]["run"], {s["id"]: i for i, s in enumerate(steps) if s.get("id")}
    assert at["release"] < k and "steps.release.outcome == 'success'" in steps[k]["if"]
    asked = re.findall(r"add_argument|\"(--[\w-]+)\"", inspect.getsource(build.main))
    assert all(f"{name} " in run for name in asked if name and name != "--site")            # the night publishes the very closes it was made from
    assert run.index("build_own_test_tables.py") < run.index("gh release upload") < run.index("r2_publish.py")
    assert f"--dataset {ot.R2_DATASET} " in run and run.count(f"data_cache/nse_long/{ot.FILE}") == 2
    assert r2_retention.KEEP_LATEST_ONLY[ot.R2_DATASET] == 2 and r2_retention.RETAINED_DATASETS[ot.R2_DATASET] == f"archive/{ot.R2_DATASET}"


def test_the_table_can_be_made_alone_and_writes_only_when_asked():
    """own_test_tables.yml, for the day the page goes live (1 Jan 2027): the night's own commands, one file published, a trial without publish=yes."""
    flow = yaml.safe_load((build.ROOT / ".github/workflows/own_test_tables.yml").read_text(encoding="utf-8"))
    night = yaml.safe_load((build.ROOT / ".github/workflows/nse_long_prices.yml").read_text(encoding="utf-8"))
    steps = flow["jobs"]["build"]["steps"]
    words = lambda text: " ".join(text.replace("\\\n", " ").split())
    made, step = (words(next(s["run"] for s in x["jobs"]["build"]["steps"] if "build_own_test_tables.py" in s.get("run", ""))) for x in (flow, night))
    command = re.search(r"python scripts/build_own_test_tables\.py .*?--old published_own_test", step)[0]
    assert command in made and "--site site/nse_long_close.parquet" in made
    long = next(s["run"] for s in night["jobs"]["build"]["steps"] if s.get("name") == "Build")
    theirs = re.search(r"python scripts/build_nse_long_prices\.py (.*)", long)[1].replace('"$IN_SINCE"', "2008-01-01")
    assert any(f"python scripts/build_nse_long_prices.py {theirs}" in s.get("run", "") for s in steps)
    writes = [s for s in steps if re.search(r"release upload|r2_publish|git push|commit_and_push", s.get("run", ""))]
    assert len(writes) == 1 and writes[0]["if"] == "env.PUBLISH == 'yes'" and words(writes[0]["run"]).removeprefix("set -euo pipefail ") in step
    assert flow[True]["workflow_dispatch"]["inputs"]["publish"]["default"] == "no" and list(flow[True]) == ["workflow_dispatch"]
    assert flow["concurrency"]["group"] == night["concurrency"]["group"]


def test_a_table_of_other_closes_than_the_sites_is_not_made():
    site = pd.DataFrame({"A": [1.0, np.nan, 3.0], "B": [4.0, 5.0, 6.0]}, index=DAYS[:3])
    more = pd.DataFrame({"B": [4.0, 5.0, 6.0, 7.0], "A": [1.0, np.nan, 3.0, 3.1], "C": 1.0}, index=DAYS[:4])
    assert build.other_closes(more, site) == 0
    assert build.other_closes(more.assign(A=[1.0, 2.0, 3.0, 3.1]), site) == 1 and build.other_closes(more[["B"]], site) == 2
