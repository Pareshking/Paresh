"""S446, the monthly record job of the Nifty 500: what stops it, its first write by hand, and the rehearsal of January 2027.

`rehearse_january.py fourth-list` runs the real nights and freezes in a sandbox (docs/archive/S446_NIFTY_500/REHEARSAL.md);
here are the three stops themselves, and that the rehearsal notices when one of them is not there."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

from scripts import rehearse_january as rj
from scripts import update_track_record as utr
from src.engine import extra_universe as xu
from src.engine import systems

ROOT = Path(__file__).resolve().parents[1]
JAN = pd.Period("2027-01", "M")
START = systems.inception(xu.SYSTEM_500)
DAYS = pd.bdate_range("2025-12-01", "2027-02-02")
WORKFLOW = ROOT / ".github" / "workflows" / "monthly_track_record.yml"


def ledger(last="2026-12", revision="abc"):
    return {"months": {str(m): {"strategy": 0.0, "freeze_revision": revision} for m in pd.period_range(START, last, freq="M")}}


# -- no evidence of the month before --------------------------------------------------------------------------------------

def test_the_record_of_the_500_never_begins_by_itself():
    """Without this the scheduled run would write 2026 the first night the code is on main, without anybody asking."""
    said = utr._no_evidence(xu.SYSTEM_500, {}, START, 12, None)
    assert "2025-12 is not in the record" in said and "--force --note" in said
    for other in xu.SYSTEMS:
        assert utr._no_evidence(other, {}, systems.inception(other), 2, None) is None


def test_january_waits_for_the_evidence_file_of_december(tmp_path):
    ask = lambda held, box=None: utr._no_evidence(xu.SYSTEM_500, held, START, 13, box)          # noqa: E731
    assert ask(ledger()) is None
    assert ask(ledger("2026-11")) is None, "two months to strike: the first one's evidence is asked for"
    assert "without its evidence file" in ask(ledger(revision=None))
    assert "evidence file of 2026-12 is not in" in ask(ledger(), str(tmp_path))
    (tmp_path / "freeze_500_2026-12.zip").write_bytes(b"x")
    assert ask(ledger(), str(tmp_path)) is None
    assert utr._no_evidence(xu.SYSTEM_500, ledger("2027-01", None), START, 13, None) is None, "nothing new to strike: no stop"


# -- a list changed after the signal night --------------------------------------------------------------------------------

def timeline(day, added=("NEWCO",), removed=("OLDCO",)):
    return {"baseline": {"date": "2025-01-01", "symbols": ["A", "OLDCO"]}, "aliases": {},
            "changes": [{"date": day, "added": list(added), "removed": list(removed)}]}


def late(day, frozen=True, months=14, system=xu.SYSTEM_500, **who):
    done = {str(m) for m in pd.period_range(START, "2026-12", freq="M")} if frozen else set()
    return utr._late_list(system, timeline(day, **who), DAYS, START, months, done)


@pytest.fixture
def notices(monkeypatch, tmp_path):
    """The notices on record: none, until a test writes one."""
    held = tmp_path / "notices.json"
    def write(*rows):
        held.write_text(json.dumps({"notices": [
            {"issued": "2027-01-15", "notice": "made_up.pdf", "effective": day, "mentions": True, "included": [], "excluded": [],
             "parts": {"nifty_500": {"included": added, "excluded": removed}}} for day, added, removed in rows]}))
    write()
    monkeypatch.setattr(utr.index_notices, "TOTAL_MARKET_LEDGER", held)
    return write


def test_a_list_changed_after_the_signal_night_stops_the_500(notices):
    """28 January decides February's portfolio, on the list of 1 February. NSE's file changes on the 29th, unannounced."""
    said = late("2027-01-29")
    assert "after the signal night of 28 Jan 2027" in said and "NEWCO in, OLDCO out" in said and "February 2027" in said
    assert late("2027-02-01") and late("2027-01-28") is None and late("2027-02-02") is None
    assert late("2027-01-29", system=xu.SYSTEM_1000) is None and late("2027-01-29", system=xu.SYSTEM_750) is None


def test_a_change_with_its_notice_or_looked_at_by_a_person_passes(notices, monkeypatch):
    notices(("2027-02-01", ["NEWCO"], ["OLDCO"]))
    assert late("2027-01-29") is None
    notices(("2027-02-01", ["NEWCO"], []))
    assert "none in, OLDCO out" in late("2027-01-29"), "the half no notice names still stops it"
    notices(("2026-10-01", ["NEWCO"], ["OLDCO"]))
    assert late("2027-01-29"), "a notice of October does not speak of January"
    from scripts import update_membership_history as umh
    monkeypatch.setattr(umh, "accepted_change", lambda key, a, r: (key, a, r) == ("nifty_500", ["NEWCO"], ["OLDCO"]))
    assert late("2027-01-29") is None


def test_a_worked_out_month_is_not_asked_about_its_signal_night(notices, monkeypatch):
    """January's shares were fixed on 2 January: with February as the first month live, a change of 31 December is no stop."""
    assert late("2026-12-31", months=13) is None
    monkeypatch.setitem(xu.RECORDED_FROM, xu.SYSTEM_500, "2027-01")
    assert "signal night of 30 Dec 2026" in late("2026-12-31", months=13)


# -- what January is called ------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("first,called", [("2027-02", "backfill"), ("2027-01", "recorded")])
def test_one_constant_says_what_january_is_called(monkeypatch, first, called):
    """RECORDED_FROM and nothing else: the month's numbers are the same either way, 2026 stays worked out."""
    from src.engine import track_record as tr
    monkeypatch.setitem(xu.RECORDED_FROM, xu.SYSTEM_500, first)
    line = pd.Series(np.linspace(100, 120, len(DAYS)), index=DAYS)
    ask = lambda held, to, **k: tr.finalize_months(held, line[:to], line[:to], "x", pd.Timestamp(to),          # noqa: E731
                                                   recorded_from=systems.recorded_from(xu.SYSTEM_500), **k)[0]
    held = ask({"months": {}, "inception": "2026-01"}, "2027-01-12", force=True)
    assert len(held["months"]) == 12 and {m["origin"] for m in held["months"].values()} == {"backfill"}
    got = ask(held, "2027-02-01")["months"]
    assert got["2027-01"]["origin"] == called and {m["origin"] for k, m in got.items() if k < "2027"} == {"backfill"}
    monkeypatch.setitem(xu.RECORDED_FROM, xu.SYSTEM_500, "2030-01")
    other = ask(held, "2027-02-01")["months"]["2027-01"]
    assert {**other, "origin": called} == got["2027-01"]


# -- the workflow ------------------------------------------------------------------------------------------------------------

def test_the_first_write_is_asked_for_by_a_person_once_and_before_the_loop():
    doc = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))
    steps = [s for job in doc["jobs"].values() for s in job["steps"]]
    force = [s for s in steps if "--force" in s.get("run", "").replace("# ", "")]
    assert len(force) == 1 and force[0]["if"] == "success() && inputs.first_write_500 == '2026'"
    run = force[0]["run"]
    assert "--system 500 --force --note" in run and "-e data/track_record_500.json" in run and "2027-01" in run
    assert steps.index(force[0]) < next(i for i, s in enumerate(steps) if "nano combined 1000 500" in s.get("run", ""))
    box = doc[True]["workflow_dispatch"]["inputs"]["first_write_500"]
    assert box["default"] == "" and not box["required"]


@pytest.mark.parametrize("month,held,runs", [("2027-01", False, True), ("2027-01", True, False), ("2027-02", False, False)])
def test_the_first_write_runs_in_january_and_never_over_a_record(tmp_path, month, held, runs):
    """The step's own lines, with a stand-in for python and for the date."""
    import os
    import subprocess
    doc = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))
    run = next(s["run"] for job in doc["jobs"].values() for s in job["steps"] if "first_write_500" in s.get("if", ""))
    (tmp_path / "bin").mkdir()
    (tmp_path / "data").mkdir()
    for name, line in (("python", 'echo "ran $*"'), ("date", f"echo {month}")):
        (tmp_path / "bin" / name).write_text(f"#!/bin/sh\n{line}\n")
        (tmp_path / "bin" / name).chmod(0o755)
    if held:
        (tmp_path / "data" / "track_record_500.json").write_text("{}")
    got = subprocess.run(["bash", "-e", "-c", run], cwd=tmp_path, capture_output=True, text=True,
                         env={**os.environ, "PATH": f"{tmp_path / 'bin'}:{os.environ['PATH']}"})
    assert (got.returncode == 0) is runs and ("ran scripts/update_track_record.py --system 500 --force" in got.stdout) is runs


# -- the rehearsal -------------------------------------------------------------------------------------------------------------

def test_the_rehearsal_knows_the_500_everywhere():
    assert rj.SYSTEM_KEYS[-1] == rj.FREEZES[-1] == xu.SYSTEM_500 and set(rj.FREEZES) == set(rj.SYSTEM_KEYS) == set(xu.RUN)
    labels = [label for label, _ in rj.night_steps(False)]
    assert set(rj.NIGHT_FILES) < set(labels) and [x for x in labels if x in rj.NIGHT_FILES] == list(rj.NIGHT_FILES)
    loop = next(line for line in WORKFLOW.read_text(encoding="utf-8").splitlines() if "for SYSTEM in" in line)
    assert loop.split("in ")[1].split(";")[0].split() == list(rj.FREEZES[1:])
    shares = json.loads((ROOT / rj.PORTFOLIO).read_text(encoding="utf-8"))["shares"]
    assert len(shares) == 20 and all({"symbol", "weight_pct"} <= set(s) for s in shares)


def test_the_rehearsal_fails_when_a_fault_does_not_stop_the_500_or_moves_another():
    month = {"strategy": 0.01, "benchmark": 0.02, "origin": "recorded"}
    before = {"500": {"2026-12": month}}
    clean = {s: {"2027-01": month} for s in rj.FREEZES}
    after = {**clean, "500": before["500"]}
    rcs = {s: int(s == "500") for s in rj.FREEZES}
    said = "✗ 2027-01-28: 1 Nifty 500 member(s) without a close: ABC"
    ask = rj.judge_fault
    assert ask("no close", rcs, said, before, after, clean) == []
    assert ask("late list", rcs, said, before, after, clean) == ['the Nifty 500 stopped for another reason than "changed after the signal night"']
    assert ask("no close", {**rcs, "500": 0}, said, before, clean, clean) == ["the Nifty 500 froze all the same", "its ledger changed"]
    assert ask("no close", {**rcs, "1000": 1}, said, before, after, clean) == ["1000 did not freeze (rc 1)"]
    moved = {**after, "750": {"2027-01": {**month, "strategy": 0.011}}}
    assert ask("no close", rcs, said, before, moved, clean) == ["750's months are not those without the fault"]


def test_the_late_lists_swap_stays_inside_the_total_market():
    head = "Company Name,Industry,Symbol,Series,ISIN Code"
    row = lambda s: f"{s} Ltd.,X,{s},EQ,INE{s}"          # noqa: E731
    lists = {"nifty_500": [head, row("A"), row("BIG")], "nifty_smallcap_250": [head, row("BIG")], "nifty_microcap_250": [head, row("SMALL")]}
    got = rj.swap_sizes({k: "\r\n".join(v) + "\r\n" for k, v in lists.items()}, "BIG", "SMALL")
    names = {k: [line.split(",")[2] for line in text.splitlines()[1:]] for k, text in got.items()}
    assert names == {"nifty_500": ["A", "SMALL"], "nifty_smallcap_250": ["SMALL"], "nifty_microcap_250": ["BIG"]}


def test_a_close_is_taken_out_of_both_files_and_of_one_day_only(tmp_path):
    days = pd.to_datetime(["2027-01-27", "2027-01-28", "2027-01-29"])
    (tmp_path / "serve").mkdir()
    (tmp_path / "data" / "nse_prices").mkdir(parents=True)
    store = pd.DataFrame(1.0, index=days, columns=pd.MultiIndex.from_product([["A", "B"], ["Close", "Volume"]]))
    store.to_parquet(tmp_path / "serve" / "screener_prices.parquet")
    pd.DataFrame(1.0, index=days, columns=["A", "B"]).to_parquet(tmp_path / "data" / "nse_prices" / "closes.parquet")
    rj.blank_close(tmp_path, "A", "2027-01-28")
    got = pd.read_parquet(tmp_path / "serve" / "screener_prices.parquet")
    assert got.isna().sum().sum() == 1 and pd.isna(got.loc["2027-01-28", ("A", "Close")])
    got = pd.read_parquet(tmp_path / "data" / "nse_prices" / "closes.parquet")
    assert got.isna().sum().sum() == 1 and pd.isna(got.loc["2027-01-28", "A"])
