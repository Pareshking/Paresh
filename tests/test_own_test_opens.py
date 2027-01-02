"""S425: the day's first price as a part of its close, from the exchange's own rows to a reader's own test at the next day's open."""
from __future__ import annotations

import json
import re
import time

import numpy as np
import pandas as pd
import pytest
import yaml

from scripts import build_nse_long_prices as long
from scripts import build_own_test_opens as build
from scripts import check_own_test_opens as check
from scripts import r2_retention
from src.engine.owntest import files
from src.loaders import nse_history, nse_long
from src.loaders import own_test_tables as ot
from src.storage import r2, reader
from tests.test_s388_long_build_to_its_report import AT, CUT, _rows

DAYS = pd.DatetimeIndex([*pd.bdate_range("2007-12-26", "2008-01-04"), *pd.bdate_range("2009-12-28", "2010-01-08")])
LATE = DAYS >= build.LONG_FROM


def rows(symbol, days, close, part=1.0, series="EQ", high=1.03, low=.95):
    c = np.broadcast_to(np.asarray(close, float), len(days))
    return pd.DataFrame({"date": days, "mkt": "N", "series": series, "symbol": symbol, "open": c * part, "high": c * high, "low": c * low, "close": c, "volume": 1e5})


# ── a share's day ─────────────────────────────────────────────────────────────

def test_a_day_without_a_first_price_stays_blank():
    d = rows("A", DAYS[:6], 100.0, np.array([1.01, 0, np.nan, 1.04, .94, 1.03]))
    got = build.part(d)
    assert got.iloc[[0, 5]].tolist() == [1.01, 1.03]                # the last is the day's high itself
    assert got.iloc[1:5].isna().all()                               # none, none, above the day's high, below its low
    assert build.part(rows("A", DAYS[:1], 0.0)).isna().all()        # no close


def test_the_first_price_is_read_from_the_row_the_close_came_from():
    """The best series of the day, under the ticker of today; a second ticker fills only the days on which the first had no close."""
    d = DAYS[:4]
    pack = pd.concat([rows("A", d[:2], 100, 1.01), rows("A", d, 50, .99, series="BE"), rows("B", d[2:], 20, 0.0), rows("OLDB", d, 20, 1.02), rows("C", d, 5, 1.0, series="N1")])
    got = build.nse_parts(pack, {"OLDB": "B"}, pd.Index(["A", "B", "C"]))
    assert got["A"].round(9).tolist() == [1.01, 1.01, .99, .99]
    assert got["B"].iloc[:2].tolist() == [1.02, 1.02] and got["B"].iloc[2:].isna().all()       # B's own close stands on the last two days, and it has no open there
    assert got["C"].isna().all()                                                               # a bond


def test_a_first_price_beyond_any_price_limit_stays_blank():
    """On the day a company is split off the first price can still have it in it, while the corrected closes have the fall out: Adani Enterprises on 3 June 2015,
    five times the close. The open of a plain split stands: it moved with the close. Before July 2001 the limits were narrower."""
    days = pd.DatetimeIndex(["1998-08-03", "1998-08-04", "2015-06-02", "2015-06-03"])
    close = pd.DataFrame({"DEMERGED": [np.nan, np.nan, 82.57, 82.57], "SPLIT": [np.nan, np.nan, 50.0, 51.0], "OLD": [10.0, 10.0, np.nan, np.nan], "CALM": [10.0, 10.0, 10.5, 10.5]}, index=days)
    part = pd.DataFrame({"DEMERGED": [np.nan, np.nan, 1.0, 5.2237], "SPLIT": [np.nan, np.nan, 1.0, .99], "OLD": [1.0, 1.19, np.nan, np.nan], "CALM": [1.0, 1.17, 1.0, 1.21]}, index=days)
    got = build.near(part, close)
    assert np.isnan(got.at[days[3], "DEMERGED"]) and got.at[days[2], "DEMERGED"] == 1.0         # a share's first day has no close before it
    assert got["SPLIT"].equals(part["SPLIT"]) and got.at[days[0], "OLD"] == 1.0 and np.isnan(got.at[days[1], "OLD"])
    assert got["CALM"].tolist() == [1.0, 1.17, 1.0, 1.21]                                      # within the limit of its time


@pytest.fixture
def folder(tmp_path):
    """The files as the nightly job has them: a share renamed since, a split since, a day taken from BSE, a company the early file alone holds."""
    new, gone = np.linspace(100, 160, len(DAYS)), np.linspace(40, 30, len(DAYS))
    before = pd.Timestamp("2010-01-01") > DAYS
    early = pd.concat([rows("NEWNAME", DAYS[before], new[before], .98), rows("GONE", DAYS[before], gone[before], 1.02)]).rename(columns={"symbol": "company"}).assign(adj_close=lambda d: d["close"] / 2)
    early.loc[early["date"] == DAYS[1], "open"] = np.nan                                       # BSE alone dealt that day, before 2008
    early.astype({"company": "category"}).to_parquet(tmp_path / "early_full.parquet")
    close = pd.DataFrame({"NEWNAME": new[LATE] / 2, "OLD2": new[LATE] / 2}, index=DAYS[LATE])
    close.to_parquet(tmp_path / nse_long.CLOSE_FILE)
    (tmp_path / nse_long.REPORT_FILE).write_text(json.dumps({"renames_landed": {"OLDNAME": "NEWNAME"}}))
    nse = LATE & (DAYS[10] != DAYS)
    pack = pd.concat([rows("OLDNAME", DAYS[nse & before], new[nse & before], 1.01), rows("NEWNAME", DAYS[nse & ~before], new[nse & ~before], 1.01)])
    pack.to_parquet(tmp_path / build.RAW_PACK)
    pd.DataFrame({"symbol": ["OLDNAME"], "date": [DAYS[10]], "bse_code": [500001], "bse_close": [new[10]]}).to_csv(tmp_path / build.FILL_CELLS, index=False)
    rows("x", DAYS[10:11], new[10], .97).assign(code=500001)[["date", "code", "open", "high", "low"]].to_parquet(tmp_path / "bse.parquet")
    return tmp_path


def run(folder, monkeypatch, *more) -> int:
    monkeypatch.chdir(folder)
    monkeypatch.setattr(build, "LEAST", {"2008 on": .9, "before": .7})                         # four days are no year
    monkeypatch.setattr("sys.argv", ["x", "--early-full", "early_full.parquet", "--long", ".", "--bse", "bse.parquet", "--out", "out", *more])
    return build.main()


def test_the_file_covers_both_times_and_stands_on_no_basis(folder, monkeypatch):
    assert run(folder, monkeypatch) == 0
    got = pd.read_parquet(folder / "out" / ot.OPENS_FILE)
    assert (got.dtypes == "float32").all() and list(got.columns) == ["GONE", "NEWNAME", "OLD2"]
    want = np.where(LATE, 1.01, .98)
    want[1], want[10] = np.nan, .97                                                            # the day BSE alone dealt in before 2008; the one whose close is BSE's since
    assert np.allclose(got["NEWNAME"].reindex(DAYS), want, equal_nan=True, atol=1e-5)          # the split since does not show: an open and a close move alike
    assert np.allclose(got["OLD2"].reindex(DAYS)[LATE], want[LATE], atol=1e-5) and got["OLD2"].reindex(DAYS)[~LATE].isna().all()       # the ticker kept twice
    assert got["GONE"].notna().sum() == (pd.Timestamp("2010-01-01") > DAYS).sum() - 1
    shape = build.told(folder / "out" / ot.OPENS_FILE)
    assert (shape["days"], shape["last"], shape["opens"]) == (len(got), DAYS[-1], int(got.notna().to_numpy().sum()))


def test_a_pack_without_opens_writes_nothing_and_says_what_fills_it(folder, monkeypatch, capsys):
    """Until a build has read every session again. An hour of nights that fail would hide one that matters, so it is a warning."""
    pack = pd.read_parquet(folder / build.RAW_PACK)
    for short in (pack.drop(columns="open"), pack.assign(open=np.nan), pack.assign(open=pack["open"].where(pack["date"] >= DAYS[-1]))):
        short.to_parquet(folder / build.RAW_PACK)
        assert run(folder, monkeypatch) == 0 and not (folder / "out" / ot.OPENS_FILE).exists()
        assert re.search(r"::warning::.*full=yes", capsys.readouterr().out)


def test_a_file_that_tells_less_than_the_published_one_is_not_written(folder, monkeypatch):
    assert run(folder, monkeypatch) == 0
    (folder / "out" / ot.OPENS_FILE).rename(folder / ot.OPENS_FILE)
    assert run(folder, monkeypatch, "--old", ".") == 0                                         # the same again
    close = pd.read_parquet(folder / nse_long.CLOSE_FILE)
    close.iloc[:-1].to_parquet(folder / nse_long.CLOSE_FILE)
    with pytest.raises(SystemExit, match="the published file has"):
        run(folder, monkeypatch, "--old", ".")
    assert not (folder / "out" / ot.OPENS_FILE).exists()
    close.to_parquet(folder / nse_long.CLOSE_FILE)
    pack = pd.read_parquet(folder / build.RAW_PACK)
    pack.assign(open=pack["open"].where(pack["date"] < "2010-01-06", pack["high"] * 2)).to_parquet(folder / build.RAW_PACK)
    with pytest.raises(SystemExit, match="of the closes of 2010 have an open"):                # opens no day could have had
        run(folder, monkeypatch)


# ── from R2's day files ───────────────────────────────────────────────────────

def test_a_build_that_reads_every_session_again_fills_the_opens(monkeypatch, tmp_path):
    """The long file's build through main() on a made-up R2: no pack, so every day file is read, and the opens of all of them land in the pack; the next
    night takes them from there and reads the new session alone. Then the opens' own file: times the corrected close it is the corrected open."""
    all_rows = _rows().assign(open=lambda d: (d["close"] * np.where(d.index % 2, 1.004, .995)).round(2))
    asked = []

    class Shelf:
        def __init__(self, *_): pass

        from_env = classmethod(lambda cls: cls())

        def resolve_current(self, dataset, as_of=None):
            return dataset, as_of

        def read_parquet(self, key):
            assert key[0] == nse_history.R2_PRICES
            asked.append(key[1])
            return all_rows[all_rows["date"] == key[1]].assign(date=key[1], trades=7)
    for where, name in ((r2, "R2Archive"), (r2, "R2Config"), (reader, "R2DatasetReader")):
        monkeypatch.setattr(where, name, Shelf)
    days = sorted(all_rows["date"].unique())
    acts = pd.DataFrame([{"symbol": s, "series": "EQ", "ex_date": AT, "purpose": p, "face_value": 10.0, **long_kind(p)} for s, (c, p) in CUT.items() if c])
    monkeypatch.setattr(long, "read_bc_rows", lambda *a, **k: acts)
    monkeypatch.setattr(long, "read_actions", lambda *a, **k: acts.copy())
    monkeypatch.setattr(long.nh, "r2_days", lambda *a, **k: {d.date() for d in days[:-1]})
    say = ["--until", "2026-12-31", "--out", str(tmp_path / "one"), "--pack", str(tmp_path / "none.parquet")]
    assert long.main(say) == 0 and len(asked) == len(days) - 1
    monkeypatch.setattr(long.nh, "r2_days", lambda *a, **k: {d.date() for d in days})
    asked.clear()
    assert long.main([*say[:2], "--out", str(tmp_path / "two"), "--pack", str(tmp_path / "one" / long.PACK_FILE)]) == 0
    assert asked == [f"{days[-1]:%Y-%m-%d}"]
    pack = pd.read_parquet(tmp_path / "two" / long.PACK_FILE)
    assert len(pack) == len(all_rows) and pack["open"].gt(0).all()

    rows("NEWNAME", DAYS[~LATE], 10.0).rename(columns={"symbol": "company"}).assign(adj_close=10.0).to_parquet(tmp_path / "early_full.parquet")
    monkeypatch.setattr("sys.argv", ["x", "--early-full", str(tmp_path / "early_full.parquet"), "--long", str(tmp_path / "two"), "--out", str(tmp_path / "two")])
    assert build.main() == 0
    close = pd.read_parquet(tmp_path / "two" / nse_long.CLOSE_FILE)
    part = ot.open_parts(pd.DatetimeIndex(close.index).as_unit("ns"), close.columns, tmp_path / "two" / ot.OPENS_FILE)
    raw = {c: all_rows.pivot(index="date", columns="symbol", values=c)[close.columns].to_numpy() for c in ("open", "close")}
    assert np.allclose(part * close.to_numpy(), raw["open"] * close.to_numpy() / raw["close"], rtol=6e-5)
    k = list(days).index(AT)
    j = list(close.columns).index("INFY")
    assert raw["open"][k, j] / raw["close"][k - 1, j] < .25 and .9 < part[k, j] * close["INFY"].iloc[k] / close["INFY"].iloc[k - 1] < 1.1     # the split of five is in the price and not here


def long_kind(purpose: str) -> dict:
    from src.loaders.nse_bundle import classify_purpose
    return classify_purpose(purpose)


# ── the reader ────────────────────────────────────────────────────────────────

def test_only_the_days_and_shares_asked_for_are_read(tmp_path):
    made = pd.DataFrame({f"S{i:03d}": np.round(1 + i / 1000, 4) for i in range(300)}, index=DAYS)
    made.iloc[2, 5] = np.nan
    ot.write_opens(tmp_path / ot.OPENS_FILE, made)
    dates, columns = DAYS[1:5].append(pd.DatetimeIndex(["2030-01-01"])), pd.Index(["S299", "NOT", "S005", "S000"])
    got = ot.open_parts(dates, columns, tmp_path / ot.OPENS_FILE)
    assert got.dtype == np.float32 and got.shape == (5, 4)
    assert np.allclose(got[0], [1.299, np.nan, 1.005, 1.0], equal_nan=True) and np.isnan(got[1, 2]) and np.isnan(got[4]).all()
    (tmp_path / "broken.parquet").write_bytes(b"no")
    assert ot.open_parts(dates, columns, tmp_path / "broken.parquet") is None


def test_the_page_asks_for_the_file_now_and_then_until_it_is_there(monkeypatch, tmp_path):
    asked, here = [], [False]
    monkeypatch.setattr(nse_long, "there", lambda *a: asked.append(a[:2]) or here[0])
    monkeypatch.setattr(ot, "_OPENS", {"there": False, "asked": -np.inf})
    monkeypatch.delenv("BACKTEST_PAGE_FILES", raising=False)
    assert not files.opens_there() and not files.opens_there() and asked == [(ot.OPENS_FILE, ot.OPENS_DATASET)]
    here[0], ot._OPENS["asked"] = True, time.monotonic() - ot.ASK_AGAIN_S - 1
    assert files.opens_there() and files.opens_there() and len(asked) == 2
    monkeypatch.setattr(ot, "_OPENS", {"there": False, "asked": time.monotonic()})
    (tmp_path / ot.OPENS_FILE).write_bytes(b"")
    monkeypatch.setenv("BACKTEST_PAGE_FILES", str(tmp_path))
    assert files.opens_there() and len(asked) == 2


def test_a_slow_answer_does_not_hold_the_page(monkeypatch):
    monkeypatch.setattr(nse_long, "there", lambda *a: time.sleep(.3) or True)
    monkeypatch.setattr(ot, "_OPENS", {"there": False, "asked": -np.inf})
    assert not ot.opens_there(wait=.01)
    time.sleep(.6)
    assert ot.opens_there(wait=.01)                                                            # the answer that came late


def test_the_file_is_there_on_disk_on_r2_or_on_the_release(monkeypatch, tmp_path):
    said = {"r2": None, "release": None}
    monkeypatch.setattr(nse_long, "_named_on_r2", lambda name, dataset: said["r2"])
    monkeypatch.setattr(nse_long, "_named_by_release", lambda base, name: said["release"])
    ask = lambda: nse_long.there(ot.OPENS_FILE, ot.OPENS_DATASET, "https://x", tmp_path)
    assert not ask()
    for k in said:
        said[k] = "a"
        assert ask()
        said[k] = None
    (tmp_path / ot.OPENS_FILE).write_bytes(b"")
    assert ask()


# ── NSE's second file ─────────────────────────────────────────────────────────

@pytest.fixture
def second(tmp_path, monkeypatch):
    """Our file of 40 days and NSE's second file of each, made up; `asked` is what was asked of NSE."""
    days = pd.bdate_range("2012-01-02", periods=40)
    part = pd.DataFrame({s: np.round(1 + .001 * i + .0005 * np.arange(40), 4) for i, s in enumerate(["A", "B", "NEW"])}, index=days)
    ot.write_opens(tmp_path / ot.OPENS_FILE, pd.concat([part, pd.DataFrame({"GONE": [1.01, *[np.nan] * 11]}, index=pd.bdate_range("2005-03-01", periods=12))]).sort_index())
    (tmp_path / "report.json").write_text(json.dumps({"renames_landed": {"OLD": "NEW"}}))
    asked, state = [], {"days": set(days.date), "off": 0.0, "refuse": False}

    def fetch(day, session):
        asked.append(day)
        if state["refuse"]:
            raise check.nb.NSEBlocked("HTTP 403")
        if day not in state["days"]:
            return None
        lines = [f"{ {'NEW': 'OLD'}.get(s, s) },EQ,{100 * part.at[pd.Timestamp(day), s] * (1 + state['off'] * (s == 'B')):.3f},110,90,100,100,100,1000,100000,x,10,IN," for s in part]
        return ("SYMBOL,SERIES,OPEN,HIGH,LOW,CLOSE,LAST,PREVCLOSE,TOTTRDQTY,TOTTRDVAL,TIMESTAMP,TOTALTRADES,ISIN,\n" + "\n".join([*lines, "GONE,EQ,5,6,4,5,5,5,10,50,x,1,IN,"])).encode()
    monkeypatch.setattr(check.nb, "fetch_full_bhavcopy", fetch)
    monkeypatch.setattr(check, "PAUSE_S", 0)
    monkeypatch.setattr("sys.argv", ["x", "--opens", str(tmp_path / ot.OPENS_FILE), "--report", str(tmp_path / "report.json"), "--days", "20"])
    return asked, state


def test_the_opens_are_held_against_nses_second_file_on_days_drawn_by_chance(second, capsys):
    asked, state = second
    assert check.main() == 0 and len(set(asked)) == 20
    said = capsys.readouterr().out
    assert "20 of 20 days read" in said and "60 opens in both files, 100.00% within 0.1%" in said and "0 only in NSE's second file" in said
    first = list(asked)
    asked.clear()
    assert check.main() == 0 and asked == first                                                # the same days again
    state["off"] = .004
    assert check.main() == 1 and "B: " in capsys.readouterr().out


def test_the_check_stops_at_a_refusal_and_when_nse_serves_no_file(second, capsys):
    asked, state = second
    state["refuse"] = True
    assert check.main() == 1 and len(asked) == 1
    asked.clear()
    state.update(refuse=False, days=set())
    assert check.main() == 1 and len(asked) == check.SILENT and "does not serve this machine" in capsys.readouterr().out


# ── the nightly step ──────────────────────────────────────────────────────────

def test_the_nightly_step_builds_from_the_builds_own_files_and_publishes_where_the_site_reads():
    steps = yaml.safe_load((build.ROOT / ".github/workflows/nse_long_prices.yml").read_text(encoding="utf-8"))["jobs"]["build"]["steps"]
    k = next(i for i, s in enumerate(steps) if "(S425)" in s.get("name", ""))
    run_, at = steps[k]["run"], {s["id"]: i for i, s in enumerate(steps) if s.get("id")}
    assert at["release"] < k and "steps.release.outcome == 'success'" in steps[k]["if"] and steps[k]["continue-on-error"]
    assert all(f"{name} " in run_ for name in ("--early-full", "--long", "--bse", "--out", "--old"))
    order = [run_.index(w) for w in ("build_own_test_opens.py", f"[ ! -f data_cache/nse_long/{ot.OPENS_FILE} ]", f"[ ! -f published_opens/{ot.OPENS_FILE} ]", "check_own_test_opens.py",
                                     "gh release upload", "r2_publish.py")]
    assert order == sorted(order) and "set -euo pipefail" in run_         # nothing goes out on a night that wrote nothing, nor a first file NSE's second one does not confirm
    assert f"--dataset {ot.OPENS_DATASET} " in run_ and f"--release-asset {ot.OPENS_FILE} " in run_
    assert r2_retention.KEEP_LATEST_ONLY[ot.OPENS_DATASET] == 2 and r2_retention.RETAINED_DATASETS[ot.OPENS_DATASET] == f"archive/{ot.OPENS_DATASET}"
