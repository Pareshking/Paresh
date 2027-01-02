"""S310, the 23 Dec 2026 audit's price-audit findings (docs/archive/AUDIT_2026-12-23.md section 5).

F28 (U05b-02, -04, -07): Saturday compares the long file with the LIVE Screener store (its steps on a named list), the
calendar's "session NSE traded that R2 lacks" has a limit of 0, and three checks no longer read "clean" on a
comparison of nothing. F29 (U05b-03): the Friday SS run takes as many rounds as the ranked stocks need.
"""
from __future__ import annotations

import json
import math
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from scripts import audit_limits as al

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / ".github" / "workflows"


def _live(screener_side, ours_side=(), symbols=1220, intervals=289_631):
    return {"symbols_compared": symbols, "intervals": intervals, "intervals_within_2pct": 1.0,
            "level_shifts": len(screener_side) + len(ours_side), "level_shifts_ours_moved": len(ours_side),
            "level_shift_names_ours_moved": [f"{n}: ours moved" for n in ours_side],
            "level_shift_names_screener_moved": [f"{n}: screener moved" for n in screener_side]}


def _live_limits():
    return [lim for lim in al.LONG_LIMITS if lim.file == "screener_live_summary.json"]


def _run_limits(tmp_path, live: dict, capsys) -> tuple[int, str]:
    """audit_limits.py long on today's summaries (test_audit_limits.LONG) with `live` as the live-store run's."""
    from tests.test_audit_limits import LONG

    for name, doc in {**LONG, "screener_live_summary.json": live}.items():
        (tmp_path / name).write_text(json.dumps(doc), encoding="utf-8")
    rc = al.main(["long", "--audit", str(tmp_path), "--report", str(tmp_path / "nse_long_report.json")])
    return rc, capsys.readouterr().out


# ── F28: the live-store comparison ───────────────────────────────────────────

def test_the_known_steps_are_named_and_screeners_side_only_warns():
    known = sorted(al.SCREENER_LIVE_STEPS)
    assert known == ["FMGOETZE 2026-09-04", "JAGRAN 2026-06-05", "PTC 2026-08-10", "SIYSIL 2026-08-21",
                     "TRIVENI 2026-07-23", "VERANDA 2026-10-06"]
    assert al.check({"screener_live_summary.json": _live(known)}, _live_limits()) == []
    assert al.check({"screener_live_summary.json": _live(known)}, al.LONG_WARNINGS) == []
    # A new 10%+ dividend: Screener moved, the long file took it out (owner, 3 Oct 2026). A warning, not a failure.
    new_payout = _live(known + ["NEWDIV 2027-02-10"])
    assert al.check({"screener_live_summary.json": new_payout}, _live_limits()) == []
    assert al.check({"screener_live_summary.json": new_payout}, al.LONG_WARNINGS) == [
        "screener_live_summary.json: level_shift_names_screener_moved: not on the named list: NEWDIV 2027-02-10"]
    # An action our build missed: ours moved. A failure, by name.
    missed = _live(known, ours_side=["CUB 2026-12-07"])
    assert al.check({"screener_live_summary.json": missed}, _live_limits()) == [
        "screener_live_summary.json: level_shift_names_ours_moved: not on the named list: CUB 2026-12-07"]


def test_the_cli_warns_on_a_screener_side_step_and_fails_on_ours(tmp_path, capsys):
    known = sorted(al.SCREENER_LIVE_STEPS)
    rc, out = _run_limits(tmp_path, _live(known + ["NEWDIV 2027-02-10"]), capsys)
    assert rc == 0 and "long price file: every audit limit holds" in out
    assert "::warning::long price file: a lasting step where Screener moved, not named in audit_limits.py" in out
    assert "NEWDIV 2027-02-10" in out
    rc, out = _run_limits(tmp_path, _live(known, ours_side=["CUB 2026-12-07"]), capsys)
    assert rc == 1 and "level_shift_names_ours_moved: not on the named list: CUB 2026-12-07" in out
    assert "::warning::" not in out
    rc, out = _run_limits(tmp_path, _live(known), capsys)
    assert rc == 0 and "::warning::" not in out


def test_a_live_comparison_of_nothing_or_none_at_all_fails():
    broken = al.check({"screener_live_summary.json": _live([], symbols=0, intervals=0)}, _live_limits())
    assert [b.split(":")[1].strip() for b in broken] == ["symbols_compared", "intervals"]
    assert al.check({}, _live_limits())[0].endswith("(the audit did not run to the end)")


def _series(days, rng, start=100.0):
    return start * np.exp(np.cumsum(rng.normal(0, 0.01, len(days))))


def test_a_missed_one_for_three_bonus_on_a_synthetic_store_fails_the_saturday_limits(tmp_path):
    """CUB's 1:3 bonus of 7 Dec 2026 left unapplied (x0.75) passed the nightly 50% check and the frozen copy (U05b-02)."""
    from scripts import audit_against_screener as aas

    rng = np.random.default_rng(7)
    days = pd.bdate_range("2026-01-01", "2026-12-22")
    closes = pd.DataFrame({s: _series(days, rng) for s in ("CUB", "TCS", "INFY")}, index=days)
    cols = pd.MultiIndex.from_product([closes.columns, ["Close", "Volume"]])
    store = pd.DataFrame(index=days, columns=cols, dtype=float)
    for s in closes:
        store[(s, "Close")], store[(s, "Volume")] = closes[s], 1000.0
    store.to_parquet(tmp_path / "screener_prices.parquet")
    ours = closes.copy()
    ours.loc[ours.index < "2026-12-07", "CUB"] /= 0.75          # the bonus not applied before its ex-date
    ours.to_parquet(tmp_path / "nse_long_close.parquet")
    argv = ["--ours", str(tmp_path / "nse_long_close.parquet"), "--screener", str(tmp_path / "screener_prices.parquet"),
            "--out", str(tmp_path / "audit"), "--since", "2026-01-01", "--name", "screener_live", "--name-steps"]
    assert aas.main(argv) == 0
    assert sorted(p.name for p in (tmp_path / "audit").iterdir()) == [
        "screener_live_level_shifts.csv", "screener_live_point_mismatches.csv", "screener_live_summary.json"]
    summary = json.loads((tmp_path / "audit" / "screener_live_summary.json").read_text())
    assert summary["level_shift_names_screener_moved"] == []
    assert len(summary["level_shift_names_ours_moved"]) == 1
    assert summary["level_shift_names_ours_moved"][0].startswith("CUB 2026-12-07: ours moved (ours x0.7")
    broken = al.check({"screener_live_summary.json": summary},
                      [lim for lim in _live_limits() if lim.kind == "names"])
    assert broken == ["screener_live_summary.json: level_shift_names_ours_moved: not on the named list: CUB 2026-12-07"]
    # Screener's side of the same step (Screener left a bonus unapplied, the long file did not): a warning only.
    closes.to_parquet(tmp_path / "nse_long_close.parquet")
    lagging = store.copy()
    lagging.loc[lagging.index < "2026-12-07", ("CUB", "Close")] /= 0.75
    lagging.to_parquet(tmp_path / "screener_prices.parquet")
    aas.main(argv)
    summary = json.loads((tmp_path / "audit" / "screener_live_summary.json").read_text())
    assert summary["level_shift_names_ours_moved"] == []
    assert [n.split(":")[0] for n in summary["level_shift_names_screener_moved"]] == ["CUB 2026-12-07"]
    assert al.check({"screener_live_summary.json": summary}, [lim for lim in _live_limits() if lim.kind == "names"]) == []
    assert len(al.check({"screener_live_summary.json": summary}, al.LONG_WARNINGS)) == 1
    # Applied on both sides, the same files carry no step.
    store.to_parquet(tmp_path / "screener_prices.parquet")
    aas.main(argv)
    summary = json.loads((tmp_path / "audit" / "screener_live_summary.json").read_text())
    assert summary["level_shift_names_ours_moved"] == summary["level_shift_names_screener_moved"] == []
    # The frozen copy's run keeps its own names and writes no step list.
    aas.main(argv[:6] + ["--out", str(tmp_path / "frozen")])
    frozen = json.loads((tmp_path / "frozen" / "screener_summary.json").read_text())
    assert not [k for k in frozen if k.startswith("level_shift_names")]


def test_the_saturday_build_runs_the_live_comparison_after_the_frozen_one():
    doc = yaml.safe_load((WORKFLOWS / "nse_long_prices.yml").read_text(encoding="utf-8"))
    step = next(s for s in doc["jobs"]["build"]["steps"] if s.get("name") == "Audit the new file")
    run = step["run"]
    live = run.index("--name screener_live --name-steps")
    assert run.index("--screener refs/screener_max_history.parquet --out audit") < live
    assert "--pattern screener_prices.parquet" in run and "--screener refs/screener_live.parquet" in run
    assert "--since 2026-01-01" in run[live - 200:live]
    assert live < run.index("zip -q ../long_price_audit_latest.zip")       # in the artifact
    assert "screener_live_summary.json" in run[run.index('echo "## Audit"'):]
    assert "if gh release download" in run          # a failed download costs the other audits nothing


# ── F28: the calendar audit's count ──────────────────────────────────────────

def test_a_session_r2_lacks_now_breaks_a_limit(tmp_path):
    from scripts import audit_raw_bars as arb

    days = pd.bdate_range("2026-12-01", "2026-12-10")
    lost = days[4]
    ours = days.drop(lost)
    pack = pd.DataFrame({"date": ours, "symbol": "X", "series": "EQ", "close": 1.0})
    bench = tmp_path / "benchmarks.csv"
    pd.DataFrame({"date": days, "nifty50": 1.0}).to_csv(bench, index=False)
    cal = arb.calendar_sync(pd.DatetimeIndex(ours), pack, benchmarks=bench)
    raw = {"raw_rows": 1, "bar_exceptions": {}, "symbol_changes": {}, "calendar": cal["reading"].value_counts().to_dict()}
    limits = [lim for lim in al.LONG_LIMITS if lim.file == "raw_summary.json"]
    assert al.check({"raw_summary.json": raw}, limits) == [
        "raw_summary.json: calendar / a session NSE traded that R2 lacks: 1 > 0 allowed"]
    raw["calendar"] = {"dropped by the build (a holiday copy?)": 73}      # the 19 Dec Saturday audit
    assert al.check({"raw_summary.json": raw}, limits) == []


# ── F28: "compared nothing" is not clean ─────────────────────────────────────

def _check_long(tmp_path, long: pd.DataFrame, store: pd.DataFrame, capsys, monkeypatch):
    import importlib.util
    import sys

    spec = importlib.util.spec_from_file_location("chk310", ROOT / "scripts" / "check_long_against_screener.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    long.to_parquet(tmp_path / "long.parquet")
    store.to_parquet(tmp_path / "store.parquet")
    monkeypatch.setattr(mod, "MIN_SYMBOLS", 3)
    monkeypatch.setattr(sys, "argv", ["chk", "--long", str(tmp_path / "long.parquet"),
                                      "--screener", str(tmp_path / "store.parquet")])
    return mod.main(), capsys.readouterr().out


def _store_of(closes: pd.DataFrame) -> pd.DataFrame:
    cols = pd.MultiIndex.from_product([closes.columns, ["Close", "Volume"]])
    out = pd.DataFrame(index=closes.index, columns=cols, dtype=float)
    for s in closes:
        out[(s, "Close")], out[(s, "Volume")] = closes[s], 1000.0
    return out


def test_the_nightly_step_check_says_when_it_compared_too_little(tmp_path, capsys, monkeypatch):
    rng = np.random.default_rng(3)
    days = pd.bdate_range("2025-09-01", "2026-12-22")         # the year price_source.from_screener asks for
    closes = pd.DataFrame({s: _series(days, rng) for s in ("AAA", "BBB", "CCC")}, index=days)
    rc, out = _check_long(tmp_path, closes, _store_of(closes), capsys, monkeypatch)
    assert rc == 0 and "agree on every 50%+ move over the last 60 sessions (3 stocks)" in out
    other = closes.rename(columns=lambda s: s + "X")          # no stock in common: it used to say "agree"
    rc, out = _check_long(tmp_path, closes, _store_of(other), capsys, monkeypatch)
    assert rc == 2 and "::error::compared too little to say: 0 stocks priced by both over 0 sessions" in out
    rc, out = _check_long(tmp_path, closes.iloc[-20:], _store_of(closes), capsys, monkeypatch)
    assert rc == 2 and "3 stocks priced by both over 19 sessions" in out


def test_the_large_dividend_list_says_where_it_stops():
    from scripts import audit_raw_bars as arb

    acts = pd.DataFrame({"symbol": ["A", "B"], "ex_date": pd.to_datetime(["2026-09-04", "2026-10-02"]),
                         "purpose": "Dividend"})
    long_days = pd.bdate_range("2026-12-01", "2026-12-22")
    assert arb.dividends_reach(acts, long_days) == {"dividends_listed_to": "2026-10-02",
                                                    "dividends_not_checked_after": "2026-10-02"}
    recent = pd.bdate_range("2026-10-01", "2026-10-30")
    assert arb.dividends_reach(acts, recent) == {"dividends_listed_to": "2026-10-02", "dividends_not_checked_after": None}
    assert arb.dividends_reach(acts.iloc[:0], long_days)["dividends_not_checked_after"] == "its start"


def test_large_dividends_are_looked_for_after_the_yearly_list_ends(tmp_path):
    """S458: the yearly lists on the release end on 9 October 2026; the days after come from NSE's daily files."""
    from scripts import audit_raw_bars as arb

    listed = pd.DataFrame({"symbol": ["A"], "ex_date": pd.to_datetime(["2026-10-09"]), "purpose": "Dividend - Rs 2 Per Share"})
    daily = tmp_path / "nse_actions_pack.parquet"
    rows = [("2026-12-10", "B", "2026-12-15", "INTDIV - RS 30 PER SH"), ("2026-12-11", "B", "2026-12-15", "INTDIV - RS 30 PER SH"),
            ("2026-08-05", "C", "2026-10-08", "INTDIV - RS 23 PER SH"),              # before the list's end: the list has it
            ("2026-09-11", "D", "2026-12-09", "INTDIV - RS 50 PER SH")]              # 12 September, day and month exchanged
    pd.DataFrame(rows, columns=["date", "symbol", "ex_date", "purpose"]).assign(
        date=lambda d: pd.to_datetime(d["date"]), ex_date=lambda d: pd.to_datetime(d["ex_date"])).to_parquet(daily)
    acts = arb.with_later(listed, daily)
    assert list(acts["symbol"]) == ["A", "B"]
    assert arb.dividends_reach(acts, pd.bdate_range("2026-12-01", "2026-12-22"))["dividends_not_checked_after"] is None
    pack = pd.DataFrame([(d, "EQ", "B", c, c, c, c, c, 10.0, 10.0 * c) for d, c in (("2026-12-14", 200.0), ("2026-12-15", 171.0))],
                        columns=["date", "series", "symbol", "close", "prev_close", "open", "high", "low", "volume", "value"])
    assert arb.large_dividends(pack, acts, {"A", "B"}).iloc[0]["yield"] == 0.15
    assert arb.with_later(listed, None) is listed and arb.with_later(listed, tmp_path / "none.parquet") is listed


def test_the_sample_check_says_where_its_calendar_stops():
    from scripts import nse_sample_check as nsc

    cal = [d.date() for d in pd.bdate_range("2026-09-21", "2026-10-01")]
    have = {d.date() for d in pd.bdate_range("2026-09-21", "2026-10-09")} - {date(2026, 10, 7)}
    cov = nsc.coverage(cal, have, date(2026, 9, 21), closed=set())
    assert cov["missing_open"] == []                        # 7 Oct is missing from R2, but past the calendar
    assert cov["calendar_ends"] == date(2026, 10, 1)
    assert cov["after_calendar"] == [d.date() for d in pd.bdate_range("2026-10-02", "2026-10-09")
                                     if d.date() != date(2026, 10, 7)]
    text = (ROOT / "scripts" / "nse_sample_check.py").read_text(encoding="utf-8")
    assert "Not checked{reach}" in text


# ── F29: the Friday SS run's rounds ──────────────────────────────────────────

def test_the_friday_run_takes_the_rounds_every_ranked_stock_needs():
    from scripts import sync_ss

    assert sync_ss.weekly_rounds(40, {f"S{i}" for i in range(1232)}) == 35      # 22 Dec: 35 as before
    assert sync_ss.weekly_rounds(40, {f"S{i}" for i in range(1472)}) == 37      # January with the Ultra Nano list
    assert sync_ss.weekly_rounds(40, {f"S{i}" for i in range(35 * 40 + 1)}) == 36
    assert sync_ss.weekly_rounds(50, {f"S{i}" for i in range(2000)}) == 40


def test_the_rounds_cli_prints_the_number_last(monkeypatch, capsys):
    from scripts import sync_ss

    monkeypatch.setattr(sync_ss, "ranked_names", lambda: {f"S{i}" for i in range(1472)})
    monkeypatch.setattr(sync_ss, "universe", lambda: (_ for _ in ()).throw(AssertionError("fetches nothing")))
    assert sync_ss.main(["--weekly-rounds", "40"]) == 0
    assert capsys.readouterr().out.strip().splitlines()[-1] == "37"


def test_the_workflow_follows_the_ranked_count_and_its_timeout_fits():
    doc = yaml.safe_load((WORKFLOWS / "ss_sync.yml").read_text(encoding="utf-8"))
    on = doc.get(True, doc.get("on"))
    assert on["workflow_dispatch"]["inputs"]["rounds"]["default"] == ""
    job = doc["jobs"]["sync"]
    assert job["env"]["ROUNDS"] == "${{ inputs.rounds || '' }}"
    step = next(s for s in job["steps"] if s.get("name") == "Download gently")["run"]
    assert 'python scripts/sync_ss.py --weekly-rounds "$PER_ROUND" | tail -n 1' in step
    assert step.index("--weekly-rounds") < step.index('for i in $(seq 1 "$ROUNDS")')
    assert "ROUNDS=35" in step                          # backfill, history, or a failed count: 35 as before
    # 18 Dec 2026: 35 rounds in 88 minutes (2.5 a round). January's 37 rounds, with a margin of a third, still fit.
    assert math.ceil(37 * 2.52 * 4 / 3) + 10 < job["timeout-minutes"]
