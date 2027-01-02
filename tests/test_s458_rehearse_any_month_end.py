"""S458: the rehearsal (scripts/rehearse_january.py) for any month's end: its dates, its plans against the record's trades,
the freeze of every record the workflow saves."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import pytest

from scripts import rehearse_january as rj

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / rj.FREEZE_WORKFLOW


@pytest.mark.parametrize("month, want", [
    ("2026-12", ("2026-12-30", "2026-12-31", "2027-01-01", "2027-01-01", "2027-01-01 19:00:00", "2027-01-28")),
    ("2027-01", ("2027-01-28", "2027-01-29", "2027-02-01", "2027-02-01", "2027-02-01 19:00:00", "2027-02-25")),
    # 1 May is a Saturday and a holiday: the first session is Monday the 3rd, and the month is saved that night.
    ("2027-04", ("2027-04-29", "2027-04-30", "2027-05-01", "2027-05-03", "2027-05-03 19:00:00", "2027-05-28")),
])
def test_the_days_of_a_months_end_come_from_nses_calendar(month, want):
    d = rj.month_end(month)
    assert tuple(d[k] for k in ("signal", "fill", "list", "after", "freeze", "next")) == want


def test_the_rehearsal_saves_every_record_the_workflow_saves_and_there_are_no_others():
    from src.engine.extra_universe import SYSTEMS
    from src.engine.freeze_bundle import system_key
    from src.engine.systems import ledger_path
    from src.engine.track_record import SHADOWS

    runs = rj.freeze_runs(WORKFLOW)
    keys = [rj.record_key(a) for a in runs]
    assert keys[0] == "750" and len(keys) == len(set(keys))
    ledgers = [*(ledger_path(s) for s in SYSTEMS), *(b.ledger_path for b in SHADOWS.values())]
    assert set(keys) == {system_key(p) for p in ledgers}          # a practice book with no freeze step would show here
    assert {rj.ledger_file(k) for k in keys} == {p.name for p in ledgers}
    assert ["--shadow", "best_mix"] in runs and ["--system", "nano"] in runs


def test_a_step_a_person_asks_for_is_not_part_of_a_freeze_night(tmp_path):
    f = tmp_path / "w.yml"
    f.write_text("jobs:\n  freeze:\n    steps:\n"
                 "      - run: python scripts/update_track_record.py\n"
                 "      - if: success() && inputs.first_write == '2026'\n"
                 "        run: python scripts/update_track_record.py --system 1000 --force\n"
                 "      - run: |\n          for S in nano 1000; do\n            python scripts/update_track_record.py --system \"$S\" || {\n"
                 "              echo no\n            }\n          done\n          python scripts/update_track_record.py --shadow\n")
    assert rj.freeze_runs(f) == [[], ["--system", "nano"], ["--system", "1000"], ["--shadow"]]


def test_who_gains_nothing_at_a_freeze():
    keys = [rj.record_key(a) for a in rj.freeze_runs(WORKFLOW)]
    begin = {"track_record_shadow_mid25.json", "track_record_shadow_long20.json", "track_record_shadow_best_mix.json"}
    assert set(rj.silent_records(keys, "2026-12")) == begin          # January's practice books had not begun
    assert rj.silent_records(keys, "2027-01") == ["track_record_combined.json"]          # and Combined has ended
    assert set(rj.running_systems()) >= {"750", "1000", "nano"} and "combined" not in rj.running_systems()


def _ledger(**months):
    return json.dumps({"months": months}).encode()


def test_a_freeze_that_moves_an_old_month_misses_one_or_wakes_an_ended_record_is_named():
    before = {"track_record.json": _ledger(**{"2026-12": {"strategy": .01}}),
              "track_record_nano.json": _ledger(**{"2026-12": {"strategy": .02}}),
              "track_record_combined.json": _ledger(**{"2026-12": {"strategy": .03}}),
              "record_books.json": json.dumps({"750": {"2026-12": {"book": [1]}}}).encode()}
    good = {"track_record.json": _ledger(**{"2026-12": {"strategy": .01}, "2027-01": {"strategy": .04}}),
            "track_record_nano.json": _ledger(**{"2026-12": {"strategy": .02}, "2027-01": {"strategy": .04}}),
            "track_record_combined.json": before["track_record_combined.json"],
            "track_record_shadow_mid25.json": _ledger(**{"2027-01": {"strategy": .05}}),
            "record_books.json": json.dumps({"750": {"2026-12": {"book": [1]}, "2027-01": {"book": [2]}}}).encode()}
    silent = ["track_record_combined.json"]
    assert rj.freeze_faults_of(before, good, silent, "2027-01") == []
    bad = {**good, "track_record.json": _ledger(**{"2026-12": {"strategy": .011}, "2027-01": {"strategy": .04}}),
           "track_record_nano.json": before["track_record_nano.json"],
           "track_record_combined.json": _ledger(**{"2026-12": {"strategy": .03}, "2027-01": {"strategy": .04}}),
           "record_books.json": json.dumps({"750": {"2026-12": {"book": [3]}, "2027-01": {"book": [2]}}}).encode()}
    said = rj.freeze_faults_of(before, bad, silent, "2027-01")
    assert said == ["750: the stored book of 2026-12 moved", "track_record.json: 2026-12 moved",
                    "track_record_combined.json: gained 2027-01, expected nothing",
                    "track_record_nano.json: gained nothing, expected 2027-01"]


def test_the_record_must_trade_the_plan_on_the_planned_day():
    planned = {"750": {"book": ["AAA", "BBB"], "sells": ["BBB"], "buys": ["CCC"], "fill": "2027-01-29"}}

    def held(names, fill="2027-01-29"):
        return pd.DataFrame({"system": "750", "Symbol": names, "fill_date": fill})
    assert rj.trade_faults(planned, held(["AAA", "CCC"])) == []
    assert rj.trade_faults(planned, held(["AAA", "BBB"])) == ["750: sold none, planned BBB", "750: bought none, planned CCC"]
    assert rj.trade_faults(planned, held(["AAA", "CCC"], "2027-02-01")) == ["750: filled on 2027-02-01, planned for 2027-01-29"]
    assert rj.trade_faults(planned, held([]))[0] == "750: no book"


def test_a_freeze_a_day_late_must_save_the_same_month_and_books():
    one = {"750": {"row": {"strategy": .01, "benchmark": .02, "alpha": -.01, "config": "a"}, "books": {"2027-01": {"AAA": .5}, "2027-02": {"AAA": .5}}}}
    assert rj.freeze_differences(one, json.loads(json.dumps(one))) == []
    two = json.loads(json.dumps(one))
    two["750"]["row"]["strategy"], two["750"]["books"]["2027-02"] = .011, {"BBB": .5}
    assert rj.freeze_differences(one, two) == ["750: strategy 0.01, then 0.011", "750: the 2027-02 book AAA out, BBB in"]


def test_nses_closes_can_stay_where_the_month_before_left_them():
    """The published closes are extended by the monthly freeze alone, so on a signal night they end a month earlier than the prices."""
    source = (ROOT / "scripts" / "rehearse_january.py").read_text(encoding="utf-8")
    assert source.count("publish_nse_closes.sh") == 1
    jobs = {p.name for p in (ROOT / ".github" / "workflows").glob("*.yml") if "publish_nse_closes.sh" in p.read_text(encoding="utf-8")}
    assert jobs == {"monthly_track_record.yml", "nse_closes_restore.yml", "nse_prices_backfill.yml"}


def test_the_steps_run_inside_a_sandbox_are_python_and_know_their_steps(tmp_path):
    compile(rj.PLANS, "plans", "exec")
    compile(rj.REPLAY, "replay", "exec")
    (tmp_path / rj.MARKER).write_text("x")
    with pytest.raises(SystemExit, match="no such step"):
        rj.night(tmp_path, tmp_path / "cache", "http://127.0.0.1:1", skip=("backtest",))
    for step in (lambda: rj.plans(tmp_path, tmp_path, "http://127.0.0.1:1", tmp_path / "p.json", ["750"]),
                 lambda: rj.freeze(tmp_path, tmp_path, "http://127.0.0.1:1", tmp_path / "b", "2027-01")):
        with pytest.raises(SystemExit, match="nothing serves"):
            step()


def test_the_stamp_the_new_pages_read_moves_with_the_evening():
    """Without it every page said "splits after 2 January are not checked" on a rehearsed evening (S458)."""
    log = {"last_checked": "2027-01-02", "announced": {"checked": "2027-01-02", "rows": [1]}, "events": {}}
    got = rj.restamp(log, rj.STAMPS["data/corporate_actions_log.json"], "2027-01-28")
    assert got == {"last_checked": "2027-01-28", "announced": {"checked": "2027-01-28", "rows": [1]}, "events": {}}
    assert log["announced"]["checked"] == "2027-01-02"
