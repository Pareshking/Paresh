"""Audit limits that fail a job on a regression (S47): scripts/audit_limits.py and its wiring."""
import copy
import json
from datetime import date
from pathlib import Path

import pandas as pd
import pytest
import yaml

from scripts import audit_limits as al
from scripts import nse_history_audit as audit

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / ".github" / "workflows"

# The long-file audits' summaries as the build of 10 Oct 2026 wrote them
# (run 38043565842), trimmed to what the limits read. Each reference's stocks and
# common days are run 46574959032's (1 Dec 2026), and the symbol changes are the
# 10 Dec inputs with BSE's table under the rule of S264 C10-015 (scripts/audit_limits.py, 11 Dec); source B and
# Yahoo breaks per event (C10-013).
COMPARED = {ref: {"stocks": s, "common_days": d} for ref, (s, d) in al.LONG_COMPARED.items()}
LONG = {
    "summary.json": {
        "yahoo_levels": {"days_within_2pct": 0.8938, **COMPARED["yahoo"]},
        "eod2_levels": {"days_within_2pct": 0.8774, **COMPARED["eod2"]},
        "source_b_levels": {"days_within_2pct": 0.9162, **COMPARED["source_b"]},
        "ss_levels": {"days_within_2pct": 0.9813, "days_behind": 7, **COMPARED["ss"]},
        "marketlens_levels": {"days_within_2pct": 0.8697, **COMPARED["marketlens"]},
        "tejhq_levels": {"days_within_2pct": 0.4073, **COMPARED["tejhq"]},
        "breaks_unexplained": {"yahoo": 175, "eod2": 7, "source_b": 152, "ss": 0, "marketlens": 16, "tejhq": 27},
        "breaks": [{"ref": "eod2", "who": "eod2", "n": 186}, {"ref": "eod2", "who": "ours", "n": 7},
                   {"ref": "marketlens", "who": "marketlens", "n": 400},
                   {"ref": "marketlens", "who": "ours", "n": 16}, {"ref": "ss", "who": "ss", "n": 45},
                   {"ref": "tejhq", "who": "ours", "n": 211}, {"ref": "tejhq", "who": "tejhq", "n": 207},
                   {"ref": "source_b", "who": "ours", "n": 152}, {"ref": "source_b", "who": "source_b", "n": 786},
                   {"ref": "yahoo", "who": "ours", "n": 175}, {"ref": "yahoo", "who": "yahoo", "n": 183}],
        "big_moves": {"down confirmed": 1211, "down disputed": 2, "down fake": 1, "down unverified": 545,
                      "up confirmed": 243, "up disputed": 1, "up fake": 2, "up unverified": 292},
    },
    "screener_summary.json": {"intervals_within_2pct": 0.9781, "level_shifts": 538,
                              "level_shifts_ours_moved": 240},
    # S310: the same audit on the live store, files published 22 Dec 2026, since 2026-01-01.
    "screener_live_summary.json": {"symbols_compared": 1220, "intervals": 289631, "intervals_within_2pct": 1.0,
                                   "level_shifts": 4, "level_shifts_ours_moved": 0,
                                   "level_shift_names_ours_moved": [],
                                   "level_shift_names_screener_moved": [
                                       f"{n}: screener moved" for n in sorted(al.SCREENER_LIVE_STEPS)]},
    "raw_summary.json": {
        "bar_exceptions": {"average price outside the range": 1372, "close below low": 137,
                           "close above high": 103},
        "symbol_changes": {"no ISIN history": 140, "same ISIN": 166, "same issuer, another ISIN today": 11,
                           "after the ISIN history, not judged": 5, "old symbol has no NSE price": 3},
        "calendar": {"dropped by the build (a holiday copy?)": 73},
    },
    "bse_fill_verify.json": {"share_of_cells_with_a_reference": 0.9813, "outlier_cells": 71},
    "nse_long_report.json": {"unpriced": ["TRIVENIPT"],
                             "renames_not_joined": [f"{n}: why" for n in sorted(al.RENAMES_NOT_JOINED)]},
}

# The history audit's counts in its first scheduled run, 41762106737 (4 Nov 2026), the
# baseline (S47); the fields the limits do not read are from the 2 Oct run, 37047812302.
HISTORY = {"summary.json": {"sessions": 4739, "stocks": 4486, "missing_weekdays": 35,
                            "missing_weekdays_settled": 35, "gap_days": 73, "copied_sessions": 73,
                            "calendar_flags": 80,
                            "actions": {"no move": 82, "applied": 570, "no price": 310, "demerger": 97},
                            "unexplained_jumps": 922, "renames": 688, "renames_refused": 56}}


def test_the_2_oct_history_counts_now_fail():
    """Tightened to the 4 Nov run (S47): the 2 Oct counts would be a regression now."""
    old = {"summary.json": {**HISTORY["summary.json"], "gap_days": 87, "unexplained_jumps": 1401,
                            "renames_refused": 142, "actions": {"no move": 584}}}
    assert len(al.check(old, al.HISTORY_LIMITS)) == 4


def test_todays_long_file_audits_pass():
    assert al.check(LONG, al.LONG_LIMITS) == []


def test_todays_history_audit_passes():
    assert al.check(HISTORY, al.HISTORY_LIMITS) == []


@pytest.mark.parametrize("file, path, worse", [
    ("summary.json", ("big_moves", "up fake"), 2),
    ("summary.json", ("big_moves", "down disputed"), 3),
    ("screener_summary.json", ("level_shifts_ours_moved",), 266),
    ("raw_summary.json", ("calendar", "dropped by the build (a holiday copy?)"), 74),
    ("raw_summary.json", ("symbol_changes", "no ISIN history"), 141),
    ("raw_summary.json", ("symbol_changes", "ISIN changed"), 1),
    ("bse_fill_verify.json", ("outlier_cells",), 72),
    ("nse_long_report.json", ("unpriced",), ["TRIVENIPT", "NEWONE"]),
])
def test_one_more_finding_than_the_baseline_fails(file, path, worse):
    docs = copy.deepcopy(LONG)
    cur = docs[file]
    for key in path[:-1]:
        cur = cur[key]
    cur[path[-1]] = worse
    broken = al.check(docs, al.LONG_LIMITS)
    assert len(broken) == 1 and path[-1] in broken[0]


def test_a_new_break_where_ours_moved_fails_even_against_a_clean_reference():
    docs = copy.deepcopy(LONG)
    docs["summary.json"]["breaks"].append({"ref": "ss", "who": "ours", "n": 1})
    assert al.check(docs, al.LONG_LIMITS) == ["summary.json: breaks_by / ss / ours: 1 > 0 allowed"]
    docs["summary.json"]["breaks"][1]["n"] = 3            # eod2, ours: 2 -> 3
    assert len(al.check(docs, al.LONG_LIMITS)) == 2


def test_a_verdict_the_audit_did_not_write_counts_as_none():
    docs = copy.deepcopy(LONG)
    del docs["summary.json"]["big_moves"]["up fake"]
    del docs["raw_summary.json"]["bar_exceptions"]["close above high"]
    assert al.check(docs, al.LONG_LIMITS) == []


def test_shares_may_drift_by_the_tolerance_but_not_beyond():
    docs = copy.deepcopy(LONG)
    docs["summary.json"]["yahoo_levels"]["days_within_2pct"] = 0.8938 - al.SHARE_TOLERANCE + 0.0001
    assert al.check(docs, al.LONG_LIMITS) == []
    docs["summary.json"]["yahoo_levels"]["days_within_2pct"] = 0.8938 - al.SHARE_TOLERANCE - 0.0001
    broken = al.check(docs, al.LONG_LIMITS)
    assert len(broken) == 1 and "yahoo_levels" in broken[0] and "required" in broken[0]
    # TejHQ adjusts within an ISIN only: its share is not a limit.
    docs = copy.deepcopy(LONG)
    docs["summary.json"]["tejhq_levels"]["days_within_2pct"] = 0.1
    assert al.check(docs, al.LONG_LIMITS) == []


def test_a_missing_summary_or_section_fails():
    docs = copy.deepcopy(LONG)
    del docs["raw_summary.json"]
    broken = al.check(docs, al.LONG_LIMITS)
    assert broken and all("no raw_summary.json" in b for b in broken)
    docs = copy.deepcopy(LONG)
    del docs["summary.json"]["yahoo_levels"]
    assert al.check(docs, al.LONG_LIMITS) == [f"summary.json: yahoo_levels / {key}: not in the summary"
                                              for key in ("days_within_2pct", "stocks", "common_days")]
    docs = copy.deepcopy(LONG)
    docs["screener_summary.json"]["intervals_within_2pct"] = None
    assert al.check(docs, al.LONG_LIMITS) == ["screener_summary.json: intervals_within_2pct: no value"]


def test_a_value_that_is_not_a_number_breaks_its_limit():
    # S264 C10-012 (a): NaN < bound and NaN > bound are both False, so a NaN passed either kind.
    docs = copy.deepcopy(LONG)
    docs["summary.json"]["yahoo_levels"]["days_within_2pct"] = float("nan")
    docs["raw_summary.json"]["bar_exceptions"]["close below low"] = float("nan")
    assert al.check(docs, al.LONG_LIMITS) == [
        "summary.json: yahoo_levels / days_within_2pct: nan is not a number (nothing was compared)",
        "raw_summary.json: bar_exceptions / close below low: nan is not a number (nothing was compared)"]


def test_a_reference_that_was_not_compared_fails_though_it_shows_no_breaks():
    # S264 C10-012 (b): a reference missing from breaks_by read as 0 breaks, and TejHQ and
    # MarketLens have no share limit, so nothing showed their comparison had run.
    # TejHQ's own limit is on the breaks no dividend explains (S247).
    assert set(al.LONG_COMPARED) == set(al.LONG_BREAKS_OURS) | set(al.LONG_WITHIN_2PCT) | {"tejhq"}
    docs = copy.deepcopy(LONG)
    docs["summary.json"]["breaks"] = [b for b in docs["summary.json"]["breaks"] if b["ref"] != "tejhq"]
    del docs["summary.json"]["tejhq_levels"]
    assert al.check(docs, al.LONG_LIMITS) == ["summary.json: tejhq_levels / stocks: not in the summary",
                                              "summary.json: tejhq_levels / common_days: not in the summary"]
    # Compared, but with far fewer stocks or days than the last audited build.
    docs = copy.deepcopy(LONG)
    docs["summary.json"]["marketlens_levels"].update(stocks=100, common_days=200_000)
    assert [b.split(":")[1] for b in al.check(docs, al.LONG_LIMITS)] == [
        " marketlens_levels / stocks", " marketlens_levels / common_days"]
    # Down to the floor is fine.
    docs = copy.deepcopy(LONG)
    for ref, (stocks, days) in al.LONG_COMPARED.items():
        docs["summary.json"][f"{ref}_levels"].update(stocks=int(stocks * al.COMPARED_FLOOR),
                                                     common_days=int(days * al.COMPARED_FLOOR))
    assert al.check(docs, al.LONG_LIMITS) == []


def test_a_reference_sharing_no_stock_fails_the_limits_end_to_end(tmp_path):
    # S264 C10-012: audit_long_prices wrote days_within_2pct NaN for a reference with no common
    # stock, and the limits passed it.
    import numpy as np

    from scripts import audit_long_prices as alp

    days = pd.bdate_range("2025-01-01", periods=120)
    close = pd.Series(100 * np.exp(np.cumsum(np.random.default_rng(1).normal(0, 0.01, len(days)))), index=days)
    pd.DataFrame({"AAA": close}).to_parquet(tmp_path / "ours.parquet")
    pd.DataFrame({"ZZZ": close}).to_parquet(tmp_path / "ref.parquet")
    alp.main(["--ours", str(tmp_path / "ours.parquet"), "--ref", f"yahoo={tmp_path / 'ref.parquet'}",
              "--out", str(tmp_path / "audit")])
    written = json.loads((tmp_path / "audit" / "summary.json").read_text())["yahoo_levels"]
    docs = copy.deepcopy(LONG)
    docs["summary.json"]["yahoo_levels"] = written
    broken = al.check(docs, al.LONG_LIMITS)
    assert [b.split(":")[1].strip() for b in broken] == [
        "yahoo_levels / days_within_2pct", "yahoo_levels / stocks", "yahoo_levels / common_days"]


def _ss_store(folder, days, close, symbols=("AAA",)):
    """SS's store as its job saves it: two files, a row a share and day, paise."""
    folder.mkdir()
    rows = pd.DataFrame([{"date": d.date().isoformat(), "symbol": s, "close": round(c * 100)} for s in symbols for d, c in zip(days, close)])
    half = len(rows) // 2
    rows[:half].to_parquet(folder / "ss_prices_2018.parquet", index=False)
    rows[half:].to_parquet(folder / "ss_prices_2019.parquet", index=False)


def test_a_folder_is_read_as_sss_store_in_rupees_its_last_sessions_only(tmp_path):
    """S247: the weekly check reads the store the Friday job renews, not the copy of October."""
    from scripts import audit_long_prices as alp

    days = pd.bdate_range("2018-01-01", periods=alp.STORE_SESSIONS + 40)
    close = [100 + i / 10 for i in range(len(days))]
    _ss_store(tmp_path / "ss", days, close, ("AAA", "BBB"))
    got = alp.closes(tmp_path / "ss")
    assert list(got.columns) == ["AAA", "BBB"] and len(got) == alp.STORE_SESSIONS and got.index[-1] == days[-1]
    assert got["BBB"].tolist() == pytest.approx(close[-alp.STORE_SESSIONS:])
    (tmp_path / "none").mkdir()
    with pytest.raises(FileNotFoundError):
        alp.closes(tmp_path / "none")


@pytest.mark.parametrize("late, warned", [(7, False), (30, True)])
def test_a_store_that_stopped_is_a_warning_and_never_a_failure(tmp_path, capsys, late, warned):
    from scripts import audit_long_prices as alp

    days = pd.bdate_range("2025-01-01", periods=120)
    close = [100 + i / 10 for i in range(len(days))]
    pd.DataFrame({"AAA": close}, index=days).to_parquet(tmp_path / "ours.parquet")
    kept = days[days <= days[-1] - pd.Timedelta(days=late)]
    _ss_store(tmp_path / "ss", kept, close)
    alp.main(["--ours", str(tmp_path / "ours.parquet"), "--ref", f"ss={tmp_path / 'ss'}", "--out", str(tmp_path / "audit")])
    got = json.loads((tmp_path / "audit" / "summary.json").read_text())["ss_levels"]
    assert got["days_behind"] == (days[-1] - kept[-1]).days and got["days_within_2pct"] == 1.0
    docs = copy.deepcopy(LONG)
    docs["summary.json"]["ss_levels"]["days_behind"] = got["days_behind"]
    for name, doc in docs.items():
        (tmp_path / name).write_text(json.dumps(doc), encoding="utf-8")
    assert al.main(["long", "--audit", str(tmp_path), "--report", str(tmp_path / "nse_long_report.json")]) == 0
    assert ("SS's store has not been renewed" in capsys.readouterr().out) is warned


def test_the_weekly_check_reads_the_living_store():
    step = next(s for s in yaml.safe_load((WORKFLOWS / "nse_long_prices.yml").read_text(encoding="utf-8"))["jobs"].popitem()[1]["steps"] if s.get("id") == "audit")["run"]
    audit_call = step[step.index("audit_long_prices.py"):step.index("audit_against_screener.py")]
    assert "--ref ss=refs/ss " in audit_call and "--dir refs/ss --pattern 'ss_prices_*.parquet'" in step


def test_every_limit_is_a_named_constant_with_its_baseline():
    text = (ROOT / "scripts" / "audit_limits.py").read_text(encoding="utf-8")
    assert "run 38043565842" in text and "run 41762106737" in text
    for lim in (*al.LONG_LIMITS, *al.HISTORY_LIMITS):
        assert lim.kind in ("max", "min", "names")
        assert (lim.bound and all(isinstance(n, str) for n in lim.bound)) if lim.kind == "names" else lim.bound >= 0


def test_the_cli_exits_1_on_a_regression_and_0_otherwise(tmp_path, capsys):
    for name, doc in LONG.items():
        (tmp_path / name).write_text(json.dumps(doc), encoding="utf-8")
    argv = ["long", "--audit", str(tmp_path), "--report", str(tmp_path / "nse_long_report.json")]
    assert al.main(argv) == 0
    worse = copy.deepcopy(LONG["summary.json"])
    worse["big_moves"]["down fake"] = 5
    (tmp_path / "summary.json").write_text(json.dumps(worse), encoding="utf-8")
    assert al.main(argv) == 1
    assert "::error::long price file audit limit: summary.json: big_moves / down fake: 5 > 1 allowed" \
        in capsys.readouterr().out


def test_history_audit_fails_on_limits_only_after_writing_its_report(tmp_path):
    (tmp_path / "summary.json").write_text(json.dumps(HISTORY["summary.json"]), encoding="utf-8")
    assert audit.check_limits(tmp_path, log=lambda *a: None) == 0
    worse = {**HISTORY["summary.json"], "unexplained_jumps": 923}
    (tmp_path / "summary.json").write_text(json.dumps(worse), encoding="utf-8")
    lines = []
    assert audit.check_limits(tmp_path, log=lines.append) == 1
    assert any("unexplained_jumps: 923 > 922" in line for line in lines)
    assert audit.check_limits(tmp_path / "nowhere", log=lambda *a: None) == 1


def test_a_weekday_of_the_last_week_is_not_yet_a_missing_day(tmp_path):
    """A holiday is a known closed day only a week later (nse_collect): not a fault before."""
    result = {"per_year": pd.Series({2026: 3}), "missing": [date(2026, 9, 1), date(2026, 10, 9)],
              "gap_days": pd.Series(dtype=float), "copies": pd.Series(dtype=float), "calendar": {},
              "verdicts": pd.DataFrame(columns=["verdict"]), "jumps": pd.DataFrame(columns=["date"]),
              "renames": 0, "refused": [], "stocks": 1}
    audit.write(result, tmp_path, date(2026, 9, 1), date(2026, 10, 12))
    summary = json.loads((tmp_path / "summary.json").read_text())
    assert summary["missing_weekdays"] == 2 and summary["missing_weekdays_settled"] == 1


# --- the workflows -------------------------------------------------------------------------

def _wf(name):
    doc = yaml.safe_load((WORKFLOWS / name).read_text(encoding="utf-8"))
    return doc, doc.get(True) or doc.get("on")


def _cron_day(cron):
    """The day of month a 'm h D * *' cron fires on."""
    return int(cron.split()[2])


def test_the_yearly_list_is_imported_monthly_before_the_full_rebuild_and_the_audit():
    imp, imp_on = _wf("nse_history_import.yml")
    aud, aud_on = _wf("nse_history_audit.yml")
    imp_cron, aud_cron = imp_on["schedule"][0]["cron"], aud_on["schedule"][0]["cron"]
    assert imp_cron.split()[0] != "0" and aud_cron.split()[0] != "0"
    # Import on day 2, then the audit on day 3; the long file re-reads everything every Saturday.
    assert _cron_day(imp_cron) < _cron_day(aud_cron)
    steps = {s.get("name", ""): s for s in imp["jobs"]["import"]["steps"]}
    actions = next(s for n, s in steps.items() if n.startswith("Corporate actions"))
    assert "date -u +%Y) - 1" in actions["run"]          # last year and this year when scheduled
    for name in ("Fetch the bhavcopy mirror (data/ only)", "Prices R2 lacks, oldest first"):
        assert "github.event_name != 'schedule'" in steps[name]["if"]


def test_the_long_file_rereads_everything_on_every_scheduled_saturday():
    # Owner, 13 Oct 2026: a full rebuild every Saturday, not only the second.
    doc, on = _wf("nse_long_prices.yml")
    assert on["schedule"][0]["cron"] == "30 3 * * 6"
    steps = doc["jobs"]["build"]["steps"]
    first = steps[0]
    assert first["if"] == "github.event_name == 'schedule'"
    assert "FULL=yes" in first["run"] and "-ge" not in first["run"]
    pack = next(s for s in steps if s.get("name") == "The raw-history pack from the last build")
    assert pack["if"] == "env.FULL != 'yes'"
    assert "inputs.full == 'yes'" in doc["jobs"]["build"]["env"]["FULL"]


def test_the_long_file_audits_run_before_the_publish_and_saturday_holds_it_back():
    # S225 (1), owner, 24 Nov 2026: "Hold back on Saturday". The audits run before
    # the publish; a breach on the scheduled build keeps last week's file live and
    # holds the nightly builds (which run no audits) until a build passes again.
    doc, _ = _wf("nse_long_prices.yml")
    steps = doc["jobs"]["build"]["steps"]
    names = [s.get("name", s.get("uses", "")) for s in steps]
    by = dict(zip(names, steps))
    audit_i, limits = names.index("Audit the new file"), names.index("Audit limits")
    screener = names.index("Steps Screener does not have")
    hold, lift = names.index("Hold the file back after a Saturday breach"), names.index("Lift the hold when the audits pass")
    held, publish = names.index("Is the file held back?"), names.index("Publish to the data-latest release")
    r2 = names.index("Publish to R2")
    upload = next(i for i, s in enumerate(steps) if str(s.get("uses", "")).startswith("actions/upload-artifact"))
    assert audit_i < limits < screener < hold < lift < held < publish < r2 < upload
    assert "audit_limits.py long" in steps[limits]["run"]
    assert "continue-on-error" not in steps[limits]
    gate = by["Publish to the data-latest release"]["if"]
    assert "github.event_name != 'schedule'" in gate
    assert "steps.limits.outcome == 'success'" in gate and "steps.steps_check.outcome == 'success'" in gate
    assert "steps.hold.outputs.held != 'yes'" in gate and "steps.size.outcome == 'success'" in gate
    assert "steps.release.outcome == 'success'" in by["Publish to R2"]["if"]
    assert "github.event_name == 'schedule'" in by["Hold the file back after a Saturday breach"]["if"]
    assert "nse_long_hold.json" in by["Hold the file back after a Saturday breach"]["run"]
    assert "env.NIGHTLY != 'yes'" in by["Lift the hold when the audits pass"]["if"]
    assert "env.NIGHTLY == 'yes'" in by["Is the file held back?"]["if"]
    # Breadth reads the published file, so it follows the R2 publish, not the audit.
    assert "steps.r2.outcome == 'success'" in by["Breadth on the members of each date, and the signal tests (S150)"]["if"]
    # Uploaded even when the limits fail; skipped only on the nightly build, which
    # runs no audit (owner, 21 Nov 2026: the nightly build is the cheap one).
    assert steps[upload]["if"] == "always() && env.NIGHTLY != 'yes'"


def _expr():
    import importlib.util
    spec = importlib.util.spec_from_file_location("_gha_expr", Path(__file__).with_name("_gha_expr.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.evaluate


# Each kind of build as the steps leave it: a nightly build runs no audit (limits skipped) and reads
# the hold; Saturday's and a manual build run the audits and never read the hold.
_BUILDS = {
    "saturday": {"github.event_name": "schedule", "env.NIGHTLY": "no", "steps.limits.outcome": "success"},
    "nightly": {"github.event_name": "workflow_run", "env.NIGHTLY": "yes", "steps.limits.outcome": "skipped",
                "steps.hold.outputs.held": "no"},
    # The catch-up (scripts/data_catchup.py, dispatch_inputs) sends nightly=yes.
    "nightly by dispatch": {"github.event_name": "workflow_dispatch", "env.NIGHTLY": "yes",
                            "steps.limits.outcome": "skipped", "steps.hold.outputs.held": "no"},
    "manual": {"github.event_name": "workflow_dispatch", "env.NIGHTLY": "no", "steps.limits.outcome": "success"},
}


def test_a_screener_step_stops_the_publish_of_every_build_unless_a_manual_one_gives_a_reason():
    # S264 K01-003: a one-day move of 50%+ that Screener lacks (a missed split) published on a
    # nightly build; the gate read steps_check only on `schedule`. In 20 runs from 24 Nov to
    # 2 Dec 2026 the check never failed, so the gate costs no night of today's record. Since
    # 4 Dec (decided by rule, owner to confirm) a manual build stops on a step too, and passes
    # one only with a reason in `steps_override`, which the override step writes to the run's
    # summary: if Screener is the one wrong, nothing else would publish until the day leaves the
    # check's 60 sessions.
    evaluate = _expr()
    doc, _ = _wf("nse_long_prices.yml")
    by = {s.get("name"): s for s in doc["jobs"]["build"]["steps"]}
    publish = by["Publish to the data-latest release"]["if"]
    hold = by["Hold the file back after a Saturday breach"]["if"]
    override = by["Override a failed Screener step check"]["if"]
    for kind, build in _BUILDS.items():
        ok = {"steps.size.outcome": "success", "steps.steps_check.outcome": "success", **build}
        assert evaluate(publish, ok), f"{kind}: a clean build must publish"
        stepped = {**ok, "steps.steps_check.outcome": "failure"}
        assert not evaluate(publish, stepped), f"{kind}: a Screener step must stop the publish"
        # Only a manual build may be overridden, and only through the step that records the reason.
        assert evaluate(override, stepped) == (kind == "manual"), f"{kind}: who may override"
        assert not evaluate(override, ok), f"{kind}: nothing to override on a clean check"
        if kind == "manual":
            assert evaluate(publish, {**stepped, "steps.steps_override.outputs.override": "yes"})
        # The Saturday hold is unchanged (S225 (1), owner: "Hold back on Saturday"): only the
        # scheduled build writes nse_long_hold.json; a nightly or manual step is held by the
        # gate alone, and the next build checks again.
        assert evaluate(hold, stepped) == (kind == "saturday"), kind
    # The audit limits keep their rule: Saturday holds on a breach, a manual build publishes past
    # one (the owner's override, used on 1 Dec 2026, runs 46562672541 and 46571447841).
    breach = {"steps.size.outcome": "success", "steps.steps_check.outcome": "success", "steps.limits.outcome": "failure"}
    assert not evaluate(publish, {**_BUILDS["saturday"], **breach})
    assert evaluate(publish, {**_BUILDS["manual"], **breach})
    # A held nightly build publishes nothing; a failed size check stops every build.
    assert not evaluate(publish, {**_BUILDS["nightly"], "steps.size.outcome": "success",
                                  "steps.steps_check.outcome": "success", "steps.hold.outputs.held": "yes"})
    assert not evaluate(publish, {**_BUILDS["manual"], "steps.size.outcome": "failure",
                                  "steps.steps_check.outcome": "success"})
    assert not evaluate(publish, {**_BUILDS["manual"], "steps.size.outcome": "success",
                                  "steps.steps_check.outcome": "success"}, {"cancelled": True})


def test_the_history_audit_fails_on_limits_but_still_writes_its_summary_and_artifact():
    doc, _ = _wf("nse_history_audit.yml")
    steps = doc["jobs"]["audit"]["steps"]
    names = [s.get("name", s.get("uses", "")) for s in steps]
    run, limits = names.index("Audit"), names.index("Audit limits")
    upload = next(i for i, s in enumerate(steps) if str(s.get("uses", "")).startswith("actions/upload-artifact"))
    assert "GITHUB_STEP_SUMMARY" in steps[run]["run"]
    assert run < limits < upload
    assert "audit_limits.py history --audit reports/nse_audit" in steps[limits]["run"]
    assert steps[limits]["if"] == "inputs.fail_on_limits != 'no'"     # on for every scheduled run
    assert steps[upload]["if"] == "always()"


def test_a_dispatch_can_run_as_a_nightly_build_and_keep_the_hold():
    # S247 (1 Dec 2026): a manual build publishes past a hold and lifts it on passing audits;
    # `nightly: yes` makes a dispatched build behave as the night's, so a re-run cannot bypass the hold.
    doc, on = _wf("nse_long_prices.yml")
    assert on["workflow_dispatch"]["inputs"]["nightly"]["default"] == "no"
    assert "inputs.nightly == 'yes'" in doc["jobs"]["build"]["env"]["NIGHTLY"]
    assert "github.event_name == 'workflow_run'" in doc["jobs"]["build"]["env"]["NIGHTLY"]


def test_an_unjoined_rename_not_on_the_named_list_fails_by_name():
    # S247 (b): a count let a new unjoined rename replace an old one unseen.
    docs = copy.deepcopy(LONG)
    names = docs["nse_long_report.json"]["renames_not_joined"]
    names[0] = "NEWOLD->NEWNEW: price moves +300% across the join"
    assert al.check(docs, al.LONG_LIMITS) == [
        "nse_long_report.json: renames_not_joined: not on the named list: NEWOLD->NEWNEW"]
    docs["nse_long_report.json"]["renames_not_joined"] = names[1:]   # one fewer is fine
    assert al.check(docs, al.LONG_LIMITS) == []
    docs["nse_long_report.json"]["renames_not_joined"] = []           # and none at all
    assert al.check(docs, al.LONG_LIMITS) == []
