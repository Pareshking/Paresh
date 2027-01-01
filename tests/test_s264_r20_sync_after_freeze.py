"""S264 round 20: the data-sync scripts' silent failures, each made loud (held for after the 1-5 Dec freeze).

One test per finding. No network: every fetcher, R2 reader and `gh` call is replaced, and every file is a
temporary one.
"""
from __future__ import annotations

import importlib
import importlib.util
import json
import sys
from datetime import date
from pathlib import Path
from types import SimpleNamespace

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]


def _bench(days, source="nse"):
    idx = pd.DatetimeIndex(pd.to_datetime(days), name="date")
    return pd.DataFrame({"nifty500": 100.0, "nifty50": 50.0, "source": source}, index=idx)


# --- C07-029 -------------------------------------------------------------------------------------------------

def test_c07_029_a_ranking_with_no_frame_raises_so_the_old_table_is_dropped(monkeypatch):
    from scripts import sync_data as sd
    from src.loaders import nse_prices, price_source, screener_loader

    monkeypatch.setattr(screener_loader, "load_store", lambda: pd.DataFrame({"x": [1.0]}))
    monkeypatch.setattr(nse_prices, "middle_close", lambda symbols: None)
    monkeypatch.setattr(price_source, "ranking_frames", lambda store, symbols, middle: None)
    with pytest.raises(RuntimeError, match="neither Screener nor NSE"):
        sd._precompute_rankings(["AAA"], pd.DataFrame({"Symbol": ["AAA"]}), pd.Series({"AAA": 1.0}))


# --- C11-032 -------------------------------------------------------------------------------------------------

def test_c11_032_an_empty_universe_is_a_noted_failure_and_drops_the_restored_table(tmp_path, monkeypatch):
    from src.core import config
    from src.engine.extra_universe import SYSTEM_NANO

    pcs = importlib.import_module("scripts.precompute_systems")
    monkeypatch.setattr(config, "PRICES_FILE", str(tmp_path / "prices.parquet"))
    stale = tmp_path / pcs.asset_name(SYSTEM_NANO)
    stale.write_bytes(b"yesterday's table")
    monkeypatch.setattr(pcs, "fetch_indices_data", lambda names: pd.DataFrame({"Symbol": []}))
    monkeypatch.setattr(pcs.xl, "members", lambda: pd.DataFrame({"Symbol": []}))
    monkeypatch.setattr(pcs.xl, "system_universe", lambda system, base, extra: pd.DataFrame({"Symbol": []}))
    monkeypatch.setattr(sys, "argv", ["precompute_systems.py", "--system", SYSTEM_NANO])
    assert pcs.main() == 0
    assert not stale.exists()
    assert "empty universe" in (tmp_path / "precompute_failures.txt").read_text()
    monkeypatch.setattr(sys, "argv", ["precompute_systems.py", "--extra", "x"])
    with pytest.raises(SystemExit):           # --extra is gone
        pcs.main()


# --- C07-030 -------------------------------------------------------------------------------------------------

def test_c07_030_a_much_shorter_ath_snapshot_is_refused_and_a_full_one_replaces_the_file(tmp_path, capsys):
    from scripts import sync_data as sd

    path = tmp_path / "nse_all_time_highs.csv"
    pd.DataFrame({"Symbol": [f"S{i}" for i in range(100)], "ATH": 1.0}).to_csv(path, index=False)
    before = path.read_bytes()
    short = pd.DataFrame({"Symbol": [f"S{i}" for i in range(80)], "ATH": 2.0})
    assert sd.write_ath_snapshot(short, str(path)) is False
    assert path.read_bytes() == before
    assert "::warning::All-time-high snapshot not written: 80 symbols against 100" in capsys.readouterr().out
    full = pd.DataFrame({"Symbol": [f"S{i}" for i in range(95)], "ATH": 3.0})   # within 10%
    assert sd.write_ath_snapshot(full, str(path)) is True
    assert len(pd.read_csv(path)) == 95 and not list(tmp_path.glob("*.tmp"))


# --- C07-032 -------------------------------------------------------------------------------------------------

def test_c07_032_a_rebuild_that_drops_priced_former_members_or_lost_screener_is_refused(tmp_path):
    import scripts.sync_former_member_prices as sync

    meta = tmp_path / "meta.json"
    meta.write_text(json.dumps({"by_source": {"screener": 0, "screener+nse": 2, "nse": 1}}))
    old = pd.DataFrame({"AAA": [1.0], "BBB": [2.0], "CCC": [3.0]})
    needed = ["AAA", "BBB", "CCC"]
    dropped = sync.refused(old, needed, ["AAA", "BBB"], {"AAA": "screener+nse", "BBB": "nse"}, meta_file=meta)
    assert dropped.startswith("1 former members") and "CCC" in dropped
    no_screener = sync.refused(old, needed, needed, {s: "nse" for s in needed}, meta_file=meta)
    assert "Screener priced none" in no_screener
    good = {"AAA": "screener+nse", "BBB": "screener+nse", "CCC": "nse"}
    assert sync.refused(old, needed, needed, good, meta_file=meta) == ""
    assert sync.refused(old, ["AAA"], ["AAA"], good, meta_file=meta) == ""   # a name no longer needed may go


# --- C10-020 -------------------------------------------------------------------------------------------------

def test_c10_020_neither_benchmark_file_is_written_over_with_fewer_rows_or_from_an_unreadable_start(
        tmp_path, monkeypatch, capsys):
    from scripts import build_benchmark_indices as bbi, build_benchmarks as bb
    from src.loaders import benchmark_indices as bi, benchmark_store as bs

    path = tmp_path / "benchmarks.csv"
    start = _bench(["2026-11-02", "2026-11-03", "2026-11-04"])
    bs.write(start, path)
    before = path.read_bytes()
    assert bb.write_guarded(_bench(["2026-11-03", "2026-11-04", "2026-11-05"]), start, path) is False
    assert path.read_bytes() == before
    assert "lack 1 of the 3 dates on file (from 2026-11-02" in capsys.readouterr().out
    assert bb.write_guarded(_bench(["2026-11-02", "2026-11-03", "2026-11-04", "2026-11-05"]), start, path)
    assert len(bs.read(path)) == 4 and not list(tmp_path.glob("*.tmp"))

    cut = tmp_path / "cut.csv"                   # rows, but no usable header: read() gives an empty frame
    cut.write_text("dat\n2026-11-02,1\n2026-11-03,2\n")
    monkeypatch.setattr(bs, "FILE", cut)
    assert bb.main(["--update"]) == 1
    assert cut.read_text() == "dat\n2026-11-02,1\n2026-11-03,2\n"

    long = tmp_path / "benchmark_indices.csv"
    rows = pd.DataFrame({"date": pd.to_datetime(["2026-11-02", "2026-11-02", "2026-11-03"]),
                         "index": ["nifty50", "nifty500", "nifty50"], "close": 1.0, "source": "nse"})
    bi.write(rows, long)
    before = long.read_bytes()
    assert bbi.write_guarded(rows.iloc[1:], rows, long) is False        # (2 Nov, nifty50) lost
    assert long.read_bytes() == before
    assert bbi.write_guarded(rows, rows, long) and long.read_bytes() == before
    monkeypatch.setattr(bi, "FILE", cut)
    assert bbi.main(["--nse-only"]) == 1


# --- C10-021 -------------------------------------------------------------------------------------------------

def test_c10_021_a_missed_session_is_asked_again_and_a_long_stall_is_filled_oldest_first():
    from scripts import build_benchmarks as bb

    days = [d for d in bb.weekdays_between(date(2026, 11, 2), date(2026, 12, 1))
            if d not in (date(2026, 11, 18), date(2026, 11, 24))]     # 18 Nov raised; 24 Nov a holiday
    asked = bb.days_to_ask(_bench(days), date(2026, 12, 3), 30)
    assert date(2026, 11, 18) in asked                                  # the hole, asked again
    assert date(2026, 11, 24) not in asked                              # NSE's list rules it out
    assert asked[-2:] == [date(2026, 12, 2), date(2026, 12, 3)]
    stalled = bb.days_to_ask(_bench(["2026-09-01"]), date(2026, 12, 3), 5)
    assert stalled == [date(2026, 9, 2), date(2026, 9, 3), date(2026, 9, 4), date(2026, 9, 7), date(2026, 9, 8)]
    assert bb.days_to_ask(_bench(days), date(2026, 12, 3), 0) == []


# --- C11-029 -------------------------------------------------------------------------------------------------

def test_c11_029_only_a_404_on_a_day_nse_lists_as_closed_is_recorded_closed(tmp_path):
    from scripts import nse_collect as nc

    def fetch(day):
        if day == date(2026, 11, 17):
            raise nc.NotABundle("HTTP 503")
        return None

    sent, logged = [], []
    stats = nc.collect([date(2026, 1, 26), date(2026, 11, 17), date(2026, 11, 18)], fetch=fetch,
                       publish=lambda path, **k: sent.append(k["dataset"]), workdir=tmp_path,
                       sleep=lambda s: None, today=date(2026, 12, 3), log=logged.append)
    assert stats["closed"] == [date(2026, 1, 26)]                       # Republic Day, on NSE's list
    assert stats["failed"] == [date(2026, 11, 17)]                      # a 503 is asked again
    assert stats["unexplained"] == [date(2026, 11, 18)]                 # a session NSE has no bundle for
    assert sent == ["nse/closed_days"]
    assert any(line.startswith("::warning::NSE has no bundle for 2026-11-18") for line in logged)

    session = nc._StatusSession(SimpleNamespace(get=lambda *a, **k: SimpleNamespace(status_code=502)))
    assert session.get("https://example.invalid").status_code == 502 and session.status == 502


# --- C07-033 -------------------------------------------------------------------------------------------------

def test_c07_033_closes_and_actions_are_replaced_together_and_needed_is_read_once(tmp_path, monkeypatch):
    from scripts import sync_nse_prices as snp
    from src.loaders import nse_history as nh, nse_prices as npx

    old = pd.DataFrame({"AAA": [1.0]}, index=pd.DatetimeIndex(["2026-02-02"]))
    snp.write(old, pd.DataFrame(columns=npx.ACTION_COLS), tmp_path)
    before = (tmp_path / "closes.parquet").read_bytes()

    class Cut:
        def to_parquet(self, *a, **k):
            raise OSError("disk full")

    with pytest.raises(OSError):
        snp._put({"closes.parquet": old.assign(AAA=9.0), "actions.parquet": Cut()}, tmp_path)
    assert (tmp_path / "closes.parquet").read_bytes() == before          # not new closes beside old actions

    calls = []
    monkeypatch.setattr(snp, "needed", lambda notes, nifty_1000=False: calls.append(nifty_1000) or ["AAA"])
    prices = pd.DataFrame([[pd.Timestamp("2026-02-03"), "CM", "EQ", "AAA", 2.0, 2.0, 2.0, 2.0, 1, 1.0]],
                          columns=nh.KEEP)
    merged, _, added = snp.merge_sessions(old, pd.DataFrame(columns=npx.ACTION_COLS), prices, pd.DataFrame(), {})
    assert added == 1 and calls == [False]


# --- C10-026 -------------------------------------------------------------------------------------------------

def test_c10_026_a_nanocap_list_far_shorter_than_last_months_is_refused(tmp_path, monkeypatch, capsys):
    import scripts.build_extra_universe as bxu
    import src.storage.r2 as r2
    import src.storage.reader as reader

    listing = tmp_path / "ind_nanocap_list.csv"
    listing.write_text("Symbol\nOLD\n")
    history = tmp_path / "nanocap_membership.json"
    history.write_text(json.dumps({"schema_version": 1, "months": {"2026-10-30": {
        "effective_from": "2026-11-02", "count": 100, "unclassified": 0, "symbols": [f"S{i}" for i in range(100)]}}}))
    before = (listing.read_bytes(), history.read_bytes())

    class Reader:
        def __init__(self, archive):
            pass

        def resolve_current(self, dataset, as_of):
            return "key"

        def read_parquet(self, key):
            return pd.DataFrame()

    count = {"n": 70}
    monkeypatch.setattr(bxu, "LIST_PATH", listing)
    monkeypatch.setattr(bxu, "HISTORY_PATH", history)
    monkeypatch.setattr(bxu, "EQUITY_LIST", tmp_path / "absent.csv")
    monkeypatch.setattr(r2, "R2Config", SimpleNamespace(from_env=lambda: None))
    monkeypatch.setattr(r2, "R2Archive", lambda config: None)
    monkeypatch.setattr(reader, "R2DatasetReader", Reader)
    monkeypatch.setattr(bxu, "present_dates", lambda archive, dataset: [])
    monkeypatch.setattr(bxu, "_total_market", lambda day=None: set())
    monkeypatch.setattr(bxu, "_classification", lambda: {})
    monkeypatch.setattr(bxu.xu, "membership_day", lambda dates, today: date(2026, 11, 30))
    # The made-up history is not judged by the machine's date (S309 L3, tested in test_s309_freeze_guards.py): from
    # 22:30 IST on 30 Dec 2026 it lacks the list then due, and main() says so with exit 2.
    monkeypatch.setattr(bxu, "due_signal_day", lambda now=None: None)
    monkeypatch.setattr(bxu.xu, "with_isins", lambda listed, equity: listed)
    monkeypatch.setattr(bxu.xu, "members", lambda caps, tm, cls: pd.DataFrame({
        "Symbol": [f"S{i}" for i in range(count["n"])], "ISIN Code": "", "Industry": "x",
        "MarketCapCr": 3000.0}))
    assert bxu.main([]) == 1
    assert (listing.read_bytes(), history.read_bytes()) == before
    assert "gave 70 stocks against 100 the month before, more than 20% fewer" in capsys.readouterr().out
    count["n"] = 85
    assert bxu.main([]) == 0
    assert len(pd.read_csv(listing)) == 85
    assert json.loads(history.read_text())["months"]["2026-11-30"]["count"] == 85


# --- C10-030 -------------------------------------------------------------------------------------------------

def test_c10_030_a_snapshot_moving_most_of_the_index_is_refused_and_the_run_fails(tmp_path, monkeypatch, capsys):
    from scripts import build_membership_history as bmh

    members = [f"STOCK{i}" for i in range(100)]
    hist = tmp_path / "membership_history.json"
    hist.write_text(json.dumps({"schema_version": 1, "index": "nifty_total_market",
                                "baseline": {"date": "2026-11-02", "symbols": sorted(members)}, "changes": []}))
    path = "data/indices/ind_niftytotalmarket_list.csv"
    (tmp_path / "data" / "indices").mkdir(parents=True)
    (tmp_path / path).write_text("Symbol\n" + "\n".join(members + ["STOCKNEW"]) + "\n")   # today: one joins

    def git(*args):
        if args[0] == "log":
            return "c1 2026-11-20\n"
        return "Symbol\n" + "\n".join(members[:20]) + "\n"              # a file cut off at 20 of 100 rows

    monkeypatch.setattr(bmh, "_git", git)
    monkeypatch.setattr(bmh, "ROOT", tmp_path)
    monkeypatch.setattr(bmh, "ist_today", lambda: date(2026, 12, 3))
    assert bmh.main(["--history", str(hist), "--path", path]) == 1
    out = capsys.readouterr().out
    assert "::error::nifty_total_market membership snapshot not recorded: 2026-11-20 adds 0 and removes 80" in out
    assert "skipped=0" in out
    saved = json.loads(hist.read_text())
    assert saved["changes"] == [{"date": "2026-12-03", "added": ["STOCKNEW"], "removed": []}]

    hist.write_text(json.dumps({"schema_version": 1, "index": "nifty_total_market",
                                "baseline": {"date": "2026-11-02", "symbols": sorted(members)}, "changes": []}))
    assert bmh.main(["--history", str(hist), "--path", path, "--force"]) == 0
    assert json.loads(hist.read_text())["changes"][0]["removed"] == sorted(members[20:])


# --- C10-037 -------------------------------------------------------------------------------------------------

def test_c10_037_a_nano_rebuild_keeps_the_files_columns_or_is_refused(tmp_path, monkeypatch, capsys):
    from scripts import build_weekly_fill_extra as wf
    from src.loaders import nse_prices as npx

    out = tmp_path / "weekly_fill_nano.parquet"
    days = pd.DatetimeIndex(["2025-01-02", "2025-01-03"], name="date")
    pd.DataFrame({"AAA": [1.0, 2.0], "GONE": [3.0, 4.0]}, index=days).astype("float32").to_parquet(out)
    before = out.read_bytes()
    pack = tmp_path / "pack.parquet"
    pd.DataFrame({"x": [1]}).to_parquet(pack)
    asked = []

    def build(raw, actions, symbols, notes=None, bse=None):
        asked.append(set(symbols))
        cols = [s for s in sorted(symbols) if s != "GONE" or len(asked) > 1]
        return pd.DataFrame(1.0, index=days, columns=cols).astype("float32"), {}

    monkeypatch.setattr(wf, "fill_symbols", lambda: {"AAA"})            # GONE has left the Nifty 1000
    monkeypatch.setattr(wf, "merged_actions", lambda bc, yearly: pd.DataFrame())
    monkeypatch.setattr(wf, "build_nano", build)
    monkeypatch.setattr(npx, "load", lambda: None)
    argv = ["--nano", "--raw-pack", str(pack), "--actions-pack", str(pack), "--out", str(out)]
    assert wf.main(argv) == 1                                           # the rebuild lost GONE
    assert asked[0] == {"AAA", "GONE"} and out.read_bytes() == before
    assert "the rebuild has no closes for 1 stocks the file holds (GONE)" in capsys.readouterr().out
    assert wf.main(argv) == 0
    assert list(pd.read_parquet(out).columns) == ["AAA", "GONE"]


# --- C10-046 -------------------------------------------------------------------------------------------------

def test_c10_046_unreachable_closes_are_a_failure_not_a_clean_check(monkeypatch, capsys):
    from scripts import check_symbol_changes as csc
    from src.loaders import nse_prices

    monkeypatch.setattr(nse_prices, "closes_path", lambda directory: None)
    monkeypatch.setattr(sys, "argv", ["check_symbol_changes.py", "--fail-on-new"])
    assert csc.main() == 2
    assert "::warning::SKIP" in capsys.readouterr().out


# --- C11-012 -------------------------------------------------------------------------------------------------

def _data_catchup():
    name = "data_catchup_s264_r20"
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / "data_catchup.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod             # its dataclasses look themselves up there
        spec.loader.exec_module(mod)
    return sys.modules[name]


def test_c11_012_one_failed_dispatch_does_not_stop_the_rest_and_the_run_exits_1(monkeypatch, capsys):
    dc = _data_catchup()
    seen = []
    monkeypatch.setattr(dc, "_gh_retrying", lambda *args, check=True: seen.append(args) or "{}")
    dc._gh("repos/o/r/issues")
    assert seen == [("api", "repos/o/r/issues")]                        # alert_green_scan's retrying helper

    calls = []

    def gh(*args, check=True):
        calls.append(args)
        if "a.yml" in args[2]:
            raise RuntimeError("gh api -X POST: HTTP 502")
        return ""

    monkeypatch.setattr(dc, "_gh", gh)
    monkeypatch.setattr(dc, "check", lambda *a: None)
    monkeypatch.setattr(dc, "run_state", lambda repo, workflow: dc.RunState())
    monkeypatch.setattr(dc, "long_file_held", lambda repo: False)
    monkeypatch.setattr(dc, "last_pack_commit", lambda root: None)
    monkeypatch.setattr(dc, "open_issues", lambda repo: {})
    monkeypatch.setattr(dc, "clock_runs", lambda repo: [])      # the outside clock's read (F4): not called yet
    monkeypatch.setattr(dc, "calendar_gap", lambda today, covers: None)
    monkeypatch.setattr(dc, "plan", lambda *a, **k: [dc.Action("a.yml", "dispatch", "behind", ()),
                                                     dc.Action("b.yml", "dispatch", "behind", ())])
    monkeypatch.delenv("GITHUB_STEP_SUMMARY", raising=False)
    assert dc.main(["--repo", "o/r"]) == 1
    assert [c[2] for c in calls] == ["repos/o/r/actions/workflows/a.yml/dispatches",
                                     "repos/o/r/actions/workflows/b.yml/dispatches"]
    assert "::error::gh api -X POST: HTTP 502" in capsys.readouterr().out


# --- C11-025 -------------------------------------------------------------------------------------------------

def test_c11_025_a_verdict_cleared_on_main_is_not_put_back_by_a_run():
    spec = importlib.util.spec_from_file_location("merge_actions_log_r20", ROOT / "scripts" / "merge_actions_log.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    main = {"events": {"2026-03-02:AAA": {"first_seen": "2026-03-03"},
                       "2026-04-30:VEDL": {"first_seen": "2026-05-01"},
                       "2026-05-04:BBB": {"first_seen": "2026-05-05", "verdict": "price_move"}}}
    run = {"events": {"2026-03-02:AAA": {"first_seen": "2026-03-03", "verdict": "price_move",
                                         "verdict_note": "Owner, 1 Nov 2026: a real fall", "move": 3.0},
                      "2026-04-30:VEDL": {"first_seen": "2026-05-01", "verdict": "corporate_action",
                                          "verdict_note": "Screener restated the history (checked 2026-12-01): "
                                                          "a corporate action."},
                      "2026-05-04:BBB": {"first_seen": "2026-05-05", "verdict": "corporate_action",
                                         "verdict_note": "an old hand note"}}}
    events = m.merge(main, run)["events"]
    assert events["2026-03-02:AAA"] == {"first_seen": "2026-03-03", "move": 3.0}    # cleared on main: stays so
    assert events["2026-04-30:VEDL"]["verdict"] == "corporate_action"              # a run's own verdict stands
    assert events["2026-05-04:BBB"] == {"first_seen": "2026-05-05", "verdict": "price_move"}   # absent note too
    assert m.RUN_VERDICT_NOTE in (ROOT / "scripts" / "check_corporate_actions.py").read_text(encoding="utf-8")
