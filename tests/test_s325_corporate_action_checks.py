"""S325 (owner, 24 Dec 2026: "yes, add the confirmation line"; "Shouldn't we have one section ... upcoming and past
corporate actions being tracked and confirmation like tick"): each announced action is checked against NSE's own close."""
import argparse
import json
import re

import numpy as np
import pandas as pd
import pytest

from scripts import check_corporate_actions as cca
from src.core import datasets
from src.engine import action_checks as ac
from src.ui.views import data_view as dv

DAYS = pd.bdate_range("2026-11-02", "2026-12-24")
TODAY = pd.Timestamp("2026-12-24")
FACE = "Face Value Split (Sub-Division) - From Rs 10/- Per Share To Rs 2/- Per Share"


def _act(symbol, kind, ex, purpose, factor=np.nan, face=np.nan):
    return {"symbol": symbol, "series": "EQ", "kind": kind, "ex_date": pd.Timestamp(ex), "purpose": purpose,
            "price_factor": factor, "face_value": face}


def _printed(ex, factor, level=1000.0, day_move=1.02):
    """NSE's closes as printed: flat, a real move of `day_move` on the ex-date, and the level cut by `factor`."""
    s = pd.Series(level, index=DAYS)
    s[s.index >= pd.Timestamp(ex)] = level * day_move * factor
    return s


def _run(ours, printed, acts, events=(), today=TODAY):
    return ac.announced_checks(pd.DataFrame(acts), pd.DataFrame(ours), pd.DataFrame(printed), list(events), today)


def test_a_restated_split_is_ok_and_shows_the_days_own_move():
    p = _printed("2026-12-10", 0.2)
    ours = p.copy()
    ours[ours.index < "2026-12-10"] *= 0.2
    (row,) = _run({"A": ours}, {"A": p}, [_act("A", "split", "2026-12-10", FACE, 0.2)])
    assert (row["status"], row["by"]) == (ac.OK, "source")
    assert row["printed"] == pytest.approx(-0.796) and row["ours"] == pytest.approx(0.02) and row["taken_out"] == 0.2


def test_an_unadjusted_step_is_a_check_until_our_own_rule_takes_it_out():
    p = _printed("2026-12-10", 0.2)
    acts = [_act("A", "split", "2026-12-10", FACE, 0.2)]
    (row,) = _run({"A": p}, {"A": p}, acts)
    assert row["status"] == ac.CHECK and row["ours"] == row["printed"]
    event = {"symbol": "A", "date": "2026-12-10", "ratio": 0.2, "kind": "split/bonus"}
    (row,) = _run({"A": p}, {"A": p}, acts, [event])
    assert (row["status"], row["by"], row["ours"]) == (ac.OK, "rule", pytest.approx(0.02))


@pytest.mark.parametrize("wrong", [0.25, 0.04, 0.202])
def test_a_wrong_ratio_or_one_applied_twice_is_a_check(wrong):
    p = _printed("2026-12-10", 0.2)
    ours = p.copy()
    ours[ours.index < "2026-12-10"] *= wrong
    assert _run({"A": ours}, {"A": p}, [_act("A", "split", "2026-12-10", FACE, 0.2)])[0]["status"] == ac.CHECK


def test_two_actions_on_one_day_multiply():
    p = _printed("2026-12-23", 0.05)
    ours = p.copy()
    ours[ours.index < "2026-12-23"] *= 0.05
    (row,) = _run({"BOSCHLTD": ours}, {"BOSCHLTD": p},
                  [_act("BOSCHLTD", "split", "2026-12-23", FACE, 0.2), _act("BOSCHLTD", "bonus", "2026-12-23", "Bonus 3:1", 0.25)])
    assert row["status"] == ac.OK and row["factor"] == 0.05
    assert ac.label(row) == "Split 5 for 1 and bonus 3:1" and ac.scaling(row) == "older prices ÷\u00a020"


def test_a_rights_issue_reads_its_face_value_off_the_stocks_other_rows():
    # SMLMAH, 2:7 at Rs 3,496 + 10, ex 20 Nov 2026: the announced list gives no face value (found on real data).
    p = pd.Series(5677.6, index=DAYS)
    p[p.index >= "2026-11-20"] = 4989.4
    ours = p.copy()
    ours[ours.index < "2026-11-20"] *= 0.915003
    acts = [_act("SMLMAH", "rights", "2026-11-20", "Rights 2:7 @ Premium Rs 3496/-"),
            _act("SMLMAH", "dividend", "2026-07-03", "Dividend - Rs 23.50 Per Share", face=10.0)]
    (row,) = _run({"SMLMAH": ours}, {"SMLMAH": p}, acts)
    assert row["status"] == ac.OK and row["ours"] == pytest.approx(-0.0396, abs=1e-4)
    assert _run({"SMLMAH": p}, {"SMLMAH": p}, acts)[0]["status"] == ac.CHECK


def test_a_ratio_that_cannot_be_known_is_not_checked_and_never_warns():
    # Found on tonight's prices, 24 Dec 2026: SMLMAH with no face value on any row read as a fault that was not there.
    p = pd.Series(5677.6, index=DAYS)
    p[p.index >= "2026-11-20"] = 4989.4
    ours = p.copy()
    ours[ours.index < "2026-11-20"] *= 0.915003
    rights = [_act("SMLMAH", "rights", "2026-11-20", "Rights 2:7 @ Premium Rs 3496/-")]
    assert _run({"SMLMAH": ours}, {"SMLMAH": p}, rights)[0]["status"] == ac.WAITING
    # A split NSE's own price did not move by (a moved ex-date): neither a tick nor a fault.
    flat = pd.Series(1000.0, index=DAYS)
    assert _run({"A": flat}, {"A": flat}, [_act("A", "split", "2026-12-10", FACE, 0.2)])[0]["status"] == ac.WAITING


def test_a_demerger_is_ok_only_when_its_fall_is_gone():
    p = _printed("2026-12-10", 0.4)
    ours = p.copy()
    ours[ours.index < "2026-12-10"] *= 0.408
    acts = [_act("D", "demerger", "2026-12-10", "Demerger")]
    assert _run({"D": ours}, {"D": p}, acts)[0]["status"] == ac.OK
    assert _run({"D": p}, {"D": p}, acts)[0]["status"] == ac.CHECK


def test_due_waiting_and_the_window():
    p = _printed("2026-12-10", 0.2)
    acts = [_act("A", "split", "2027-01-08", FACE, 0.2), _act("B", "bonus", "2026-12-10", "Bonus 1:1", 0.5),
            _act("A", "split", "2026-11-05", FACE, 0.2), _act("A", "split", "2027-01-20", FACE, 0.2),
            _act("A", "dividend", "2026-12-10", "Dividend - Rs 5 Per Share"), _act("GONE", "bonus", "2026-12-10", "Bonus 1:1", 0.5)]
    rows = _run({"A": p, "B": p}, {"A": p}, acts)
    assert [(r["symbol"], r["ex_date"], r["status"]) for r in rows] == [
        ("A", "2027-01-08", ac.DUE), ("B", "2026-12-10", ac.WAITING)]
    assert _run({}, {}, acts) == [] and ac.announced_checks(None, pd.DataFrame({"A": p}), None, [], TODAY) == []


def test_weekly_history_is_compared_over_the_same_two_days():
    # The store's older years are weekly: NSE's one-day move against our week's read as 29 false alarms in two years.
    p = pd.Series(np.linspace(1000, 1200, len(DAYS)), index=DAYS)
    p[p.index >= "2026-12-10"] *= 0.5
    ours = p.copy()
    ours[ours.index < "2026-12-10"] *= 0.5
    ours = ours[(ours.index.day_of_week == 4)].reindex(DAYS)
    assert _run({"A": ours}, {"A": p}, [_act("A", "bonus", "2026-12-10", "Bonus 1:1", 0.5)])[0]["status"] == ac.OK


@pytest.mark.parametrize("terms, kinds, want", [
    (["FVSPLT FRM RS 10 TO RS 2"], ["split"], "Split 5 for 1"),
    (["CNSLDATNRE1 TO RS10"], ["consolidation"], "Consolidation 1 for 10"),
    (["Face Value Split (Sub-Division) - From Rs 5 /- Per Share To Re 1/- Per Share"], ["split"], "Split 5 for 1"),
    (["Rights 51:290 @ Premium Rs 73/-"], ["rights"], "Rights issue 51:290"),
    (["BONUS 1:1"], ["bonus"], "Bonus 1:1"), (["Demerger"], ["demerger"], "Demerger")])
def test_the_action_in_a_readers_words(terms, kinds, want):
    assert ac.label({"terms": terms, "kinds": kinds}) == want


def _night(tmp_path, monkeypatch, ours, printed, acts, capsys):
    log = tmp_path / "log.json"
    log.write_text(json.dumps({"schema_version": 1, "events": {}}))
    monkeypatch.setattr(cca, "_nse_printed", lambda end: (pd.DataFrame(printed) if printed else None, None))
    monkeypatch.setattr(cca, "nse_actions", lambda: pd.DataFrame(acts))
    monkeypatch.setattr(cca, "ist_today", lambda: TODAY.date())
    cca._check_announced(argparse.Namespace(log=str(log), dry_run=False), pd.DataFrame(ours))
    return json.loads(log.read_text()), capsys.readouterr().out


def test_the_night_says_one_line_for_a_new_ex_date_and_warns_when_it_did_not_arrive(tmp_path, monkeypatch, capsys):
    good, bad = _printed("2026-12-24", 1 / 3), _printed("2026-12-10", 0.2)
    ours = good.copy()
    ours[ours.index < "2026-12-24"] /= 3
    acts = [_act("SBCL", "bonus", "2026-12-24", "Bonus 2:1", 1 / 3), _act("BAD", "split", "2026-12-10", FACE, 0.2)]
    log, out = _night(tmp_path, monkeypatch, {"SBCL": ours, "BAD": bad}, {"SBCL": good, "BAD": bad}, acts, capsys)
    assert "✓ SBCL, Bonus 2:1, ex 24 Dec 2026: adjusted at the source. NSE printed -66.0%, ours moved +2.0%" in out
    assert "::warning::BAD, Split 5 for 1, ex 10 Dec 2026: did NOT reach our prices" in out
    assert log["announced"]["checked"] == "2026-12-24" and log["announced"]["rule_now"] == 0
    assert [r["status"] for r in log["announced"]["rows"]] == [ac.OK, ac.CHECK] and log["events"] == {}


def test_a_job_that_cannot_read_nses_files_keeps_the_last_rows(tmp_path, monkeypatch, capsys):
    p = _printed("2026-12-10", 0.2)
    log, out = _night(tmp_path, monkeypatch, {"A": p}, None, [_act("A", "split", "2026-12-10", FACE, 0.2)], capsys)
    assert "announced" not in log and "not checked here" in out and "::warning::" not in out


@pytest.mark.parametrize("ours, by, status", [("restated", "source", ac.OK), ("raw", "source", ac.CHECK)])
def test_nses_daily_files_as_r2_serves_them(monkeypatch, tmp_path, ours, by, status):
    """SBCL, bonus 2:1, ex 24 Dec 2026, NSE's own closes. The daily files carry plain dates, not timestamps."""
    import scripts.reconcile_report as rr
    days = [d.date() for d in pd.to_datetime(["2026-12-22", "2026-12-23", "2026-12-24"])]
    long = pd.DataFrame({"date": days, "symbol": "SBCL", "series": "EQ", "close": [1128.7, 1165.4, 385.4],
                         "prev_close": [1134.0, 1128.7, 1165.4], "high": 1.0, "low": 1.0, "volume": 1.0, "value": 1.0})
    monkeypatch.setattr(rr, "read_r2", lambda start, end: (long, None))
    monkeypatch.setattr(cca, "nse_actions", lambda: pd.DataFrame([_act("SBCL", "bonus", "2026-12-24", "Bonus 2:1", 1 / 3)]))
    monkeypatch.setattr(cca, "ist_today", lambda: TODAY.date())
    s = pd.Series([1128.7, 1165.4, 385.4], index=pd.to_datetime(days))
    if ours == "restated":
        s.iloc[:2] /= 3
    log = tmp_path / "log.json"
    log.write_text(json.dumps({"schema_version": 1, "events": {}}))
    cca._check_announced(argparse.Namespace(log=str(log), dry_run=False), pd.DataFrame({"SBCL": s}))
    (row,) = json.loads(log.read_text())["announced"]["rows"]
    assert (row["status"], row["by"]) == (status, by) and row["printed"] == pytest.approx(-0.6693, abs=1e-4)
    if ours == "restated":
        assert row["ours"] == pytest.approx(-0.0079, abs=1e-4)


def test_the_stored_rows_survive_the_merge_of_two_logs():
    from scripts.merge_actions_log import merge
    rows = {"checked": "2026-12-24", "rule_now": 0, "rows": []}
    assert merge({"events": {}, "announced": rows}, {"events": {}})["announced"] == rows


# ── The Data page ────────────────────────────────────────────────────────────

ROWS = [{"symbol": "STYLAMIND", "ex_date": "2027-01-08", "kinds": ["split"], "terms": [FACE], "factor": 0.2, "status": "due"},
        {"symbol": "TECHM", "ex_date": "2026-11-30", "kinds": ["bonus"], "terms": ["Bonus 1:1"], "factor": 0.5,
         "status": "ok", "printed": -0.476, "ours": 0.048, "by": "source", "session": "2026-11-30"}]


def test_the_section_groups_what_is_coming_and_what_is_done():
    out = dv.section_actions(ROWS, TODAY)
    assert out.index("Coming up") < out.index("STYLAMIND") < out.index("Last 45 days") < out.index("TECHM")
    assert "In 15 days" in out and "✓</b> Adjusted" in out and "−47.6%" in out and "+4.8%" in out
    assert dv.section_actions([], TODAY) == ""
    assert dv.actions_heading(ROWS, TODAY) == "1 checked in the last 45 days is in our prices; 1 is coming up."
    bad = [*ROWS, {**ROWS[1], "symbol": "BAD", "status": "check"}]
    assert dv.actions_heading(bad, TODAY).startswith("1 of 2 did not reach our prices correctly: BAD")
    assert "!</b> Check" in dv.section_actions(bad, TODAY)


def test_text_from_nse_is_escaped():
    assert "<script>" not in dv.section_actions([{**ROWS[1], "symbol": "<script>x"}], TODAY)


def test_every_file_has_its_update_time_and_the_order_is_how_often_then_when():
    page = [d for d in datasets.DATASETS if d.page]
    assert all(datasets.updates(d) for d in page)
    kinds = [d.kind for d in sorted(page, key=datasets.arrival)]
    assert kinds == sorted(kinds, key=[datasets.DAILY, datasets.WEEKLY, datasets.MONTHLY].index)
    said = [datasets.updates(d) for d in sorted((d for d in page if d.kind == datasets.DAILY), key=datasets.arrival)]
    assert said == sorted(said)          # "Each evening" before "Each night"
    lines = [(d, {"Latest": "23 Dec 2026", "Status": "On the session"}) for d in sorted(page, key=datasets.arrival)]
    out = dv.section_files(lines)
    assert [out.index(h) for h in ("Every market day", "Every week", "Every month")] == sorted(
        out.index(h) for h in ("Every market day", "Every week", "Every month"))
    assert len(re.findall(r"<tr><td", out)) == len(page) == 26


def test_the_title_claims_nothing_about_actions_before_a_check():
    assert dv.title([], [], checked=False) == "Every price and file is up to date."


def test_the_price_job_collects_nses_file_before_it_is_read():
    """The outside clock starts the price job before GitHub starts nse_collect's evening runs (24 Dec 2026)."""
    import yaml
    from pathlib import Path
    wf = yaml.safe_load((Path(__file__).resolve().parents[1] / ".github/workflows/screener_sync.yml").read_text(encoding="utf-8"))
    steps = {s.get("name"): (i, s) for i, s in enumerate(wf["jobs"]["screener"]["steps"])}
    collect, sync, check = (steps[n] for n in ("Collect the last NSE sessions", "Run screener sync",
                                               "Check the Screener store for corporate actions"))
    assert collect[0] < sync[0] < check[0] and "nse_collect.py --recent 3" in collect[1]["run"]
    assert collect[1]["continue-on-error"] is True
    assert {"R2_ACCESS_KEY_ID", "R2_SECRET_ACCESS_KEY", "R2_ENDPOINT", "R2_BUCKET"} <= set(check[1]["env"])


def test_the_title_names_what_is_late():
    assert dv.title([], []) == "Prices, files and corporate actions are all in order."
    assert dv.title(["Foreign flows"], ["BAD"]) == "1 file is late and 1 corporate action needs a check: Foreign flows, BAD."
    assert dv._short("3 sessions late, behind its rule") == "3 sessions late" and dv._late("3 sessions late, behind its rule")
    assert not dv._late("2 sessions late, within its rule")


def test_the_record_line_keeps_data_healths_three_counts():
    ev = [{"symbol": "PGIL", "date": "2026-09-11", "kind": "split/bonus"}, {"symbol": "HEG", "date": "2026-09-07", "kind": "unclassified"}]
    said = dv.record_line(ev, 0)
    assert "2 times (splits or bonuses 1, possible demergers 1)" in said and "11 Sep 2026" in said and "none is needed now" in said
    assert "1 is still needed" in dv.record_line(ev, 1) and "still" not in dv.record_line(ev, None)


def test_the_page_draws_and_configuration_no_longer_reports(offline_market_data):
    from tests._config_page import go, open_config
    at = open_config()
    shown = " ".join(str(getattr(h, "value", "") or getattr(h.proto, "body", "")) for h in at.main if h is not None)
    assert "Data files" not in shown and "Files the pages read" not in shown
    go(at, "data")


def test_a_move_is_stored_fine_enough_to_be_rounded_once():
    """S351 row 19: S. P. Apparels, 984.00 to 214.05, is -78.2%; stored at four places it read -78.3%."""
    from src.ui import formats as fmt
    p = _printed("2026-12-10", 214.05 / 984.0, level=984.0, day_move=1.0)
    ours = p.copy()
    ours[ours.index < "2026-12-10"] *= 0.2
    (row,) = _run({"A": ours}, {"A": p}, [_act("A", "split", "2026-12-10", FACE, 0.2)])
    assert fmt.pct(row["printed"]) == "−78.2%"
