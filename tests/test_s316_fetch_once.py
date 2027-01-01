"""A fetch already done is skipped (S316), and the results dates join the evening chain (S362).

Since the outside clock (S307) every weeknight fetched Screener twice and ran the daily sync two or three times. The times
below are those of real runs of December 2026."""
import importlib.util
import json
import sys
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import yaml

from src.core.market_time import INDIA_TZ

ROOT = Path(__file__).resolve().parents[1]


def _script(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules.setdefault(name, mod)     # data_catchup's dataclasses look themselves up there
    spec.loader.exec_module(mod)
    return mod


fd = _script("fetch_done")
dc = _script("data_catchup")
DAY = date(2026, 12, 21)                                   # a Monday; it settled at 17:00 UTC
CLOCK = datetime(2026, 12, 21, 20, 25, tzinfo=UTC)         # the catch-up's run
LATE = datetime(2026, 12, 21, 21, 38, tzinfo=UTC)          # GitHub's own slot, which fetched it all again


def _screener(now=LATE, target=DAY, store=DAY, cut=None, success=CLOCK, missing=()):
    return fd.screener_left(now, target, store, cut, success, list(missing), 1511)


def _daily(target=DAY, store=DAY, published=CLOCK + timedelta(minutes=55), success=CLOCK + timedelta(minutes=56), behind=()):
    return fd.daily_left(target, store, published, success, list(behind), 14)


def test_the_late_slot_is_skipped_once_the_night_is_done():
    run, why = _screener()
    assert not run and "session 2026-12-21 is in the published store, 1,511 of 1,511 ranked stocks" in why
    run, why = _daily()
    assert not run and "session 2026-12-21 is in the store" in why and "none of its 14 dated files is behind" in why


@pytest.mark.parametrize("change, said", [
    ({"store": date(2026, 12, 18)}, "2026-12-21 is due"),
    ({"store": None}, "nowhere"),
    ({"target": None}, "cannot tell"),
    ({"cut": DAY}, "partway"),
    ({"success": None}, "has succeeded"),
    ({"success": datetime(2026, 12, 21, 16, 59, tzinfo=UTC)}, "has succeeded"),   # before the session settled
    ({"missing": ["SDE"]}, "SDE"),
])
def test_anything_left_lets_the_walk_run(change, said):
    run, why = _screener(**change)
    assert run and said in why


@pytest.mark.parametrize("change, said", [
    ({"store": date(2026, 12, 18)}, "NSE's closes"),                              # a night Screener was out
    ({"published": None}, "since the store was published"),
    ({"success": None}, "since the store was published"),
    ({"success": CLOCK}, "since the store was published"),                        # ranked the store before this one
    ({"behind": ["data/nse_market_caps.csv"]}, "data/nse_market_caps.csv"),
    ({"target": None}, "cannot tell"),
])
def test_anything_left_lets_the_daily_sync_run(change, said):
    run, why = _daily(**change)
    assert run and said in why


def test_the_weekend_slots_walk_and_fridays_late_one_does_not():
    # 25 Dec's slot started 00:46 IST on Saturday; the day it belongs to is Friday.
    friday = {"target": date(2026, 12, 18), "store": date(2026, 12, 18), "success": datetime(2026, 12, 18, 17, 8, tzinfo=UTC)}
    assert not _screener(now=datetime(2026, 12, 19, 3, 0, tzinfo=UTC), **friday)[0]
    for now in (datetime(2026, 12, 19, 17, 34, tzinfo=UTC), datetime(2026, 12, 20, 17, 42, tzinfo=UTC), datetime(2026, 12, 21, 5, 0, tzinfo=UTC)):
        run, why = _screener(now=now, **friday)
        assert run and "weekend" in why


def test_the_last_sessions_of_a_month_always_run():
    # 29 and 30 Dec 2026: the repeats still changed the lists the month-end ranks on. 24 and 28 Dec: they did not.
    assert [fd.sessions_left(date(2026, 12, d)) for d in (24, 28, 29, 30, 31)] == [4, 3, 2, 1, 0]
    for d, always in ((28, False), (29, True), (30, True), (31, True)):
        day = date(2026, 12, d)
        late = datetime(2026, 12, d, 21, 0, tzinfo=UTC)
        done = datetime(2026, 12, d, 17, 8, tzinfo=UTC)
        assert _screener(now=late, target=day, store=day, success=done)[0] is always
        assert _daily(target=day, store=day, published=done, success=late)[0] is always


def test_the_slot_is_the_workflows_own():
    on = yaml.safe_load((ROOT / ".github/workflows/screener_sync.yml").read_text(encoding="utf-8"))[True]
    minute, hour = on["schedule"][0]["cron"].split()[:2]
    assert (fd.SLOT.hour, fd.SLOT.minute) == (int(hour), int(minute)) and len(on["schedule"]) == 1


def _store(path, **closes):
    """A published store: {symbol: its closes}, ending on DAY."""
    idx = pd.date_range(end=str(DAY), periods=8, freq="B")
    frame = pd.DataFrame({(s, k): c for s, c in closes.items() for k in ("Close", "Volume")}, index=idx)
    frame.columns = pd.MultiIndex.from_tuples(frame.columns)
    frame.to_parquet(path)
    return path


def _lists(tmp_path, **names):
    d = tmp_path / "data" / "indices"
    d.mkdir(parents=True)
    for f in fd.RANKED:
        pd.DataFrame({"Symbol": names.get(f.split("_")[1], ["ITC"])}).to_csv(d / f, index=False)
    pd.DataFrame({"Symbol": ["ITC", "BANDONLY"]}).to_csv(d / "ind_ultra_nano_band.csv", index=False)
    return d


def test_only_a_newcomer_to_a_ranked_list_is_missing(tmp_path):
    full, gone = np.arange(8.0) + 1, np.where(np.arange(8) < 2, 5.0, np.nan)
    store = _store(tmp_path / "s.parquet", ITC=full, BACK=gone, QUIET=np.where(np.arange(8) == 7, np.nan, 3.0))
    d = _lists(tmp_path, nanocap=["ITC", "NEW", "BACK", "QUIET"], niftytotalmarket=["ITC", "DUMMYINXGN"])
    # NEW is not stored, BACK came back to a list and its closes stopped long ago; a day without a trade is no gap, a
    # placeholder is no stock, and what is only in the price band waits for the next night.
    assert fd.ranked_missing(store, d) == (["BACK", "NEW"], 4)


def _github(monkeypatch, success, published):
    def read(path):
        if "/releases/" in path:
            return {"assets": [{"name": fd.STORE, "updated_at": published}]}
        return {"workflow_runs": [{"run_started_at": success}] if success else []}
    monkeypatch.setattr(fd, "_read", read)


def test_the_look_end_to_end(tmp_path, monkeypatch):
    store = _store(tmp_path / "s.parquet", ITC=np.arange(8.0) + 1)
    _lists(tmp_path)
    _github(monkeypatch, "2026-12-21T20:25:45Z", "2026-12-21T21:20:00Z")
    now = LATE.astimezone(INDIA_TZ)
    assert fd.look("screener", "o/r", store, tmp_path, now)[0] is False
    # No dated file of the daily sync is in this checkout: every one is behind, and the sync runs.
    _github(monkeypatch, "2026-12-21T21:21:11Z", "2026-12-21T21:20:00Z")
    run, why = fd.look("daily", "o/r", store, tmp_path, now)
    assert run and "data/benchmarks.csv" in why


@pytest.mark.parametrize("job", ["screener", "daily"])
@pytest.mark.parametrize("store", ["missing", "broken"])
def test_a_store_that_cannot_be_read_lets_the_run_go_on(tmp_path, monkeypatch, capsys, job, store):
    path = tmp_path / fd.STORE
    if store == "broken":
        path.write_bytes(b"half a download")
    _github(monkeypatch, "2026-12-21T20:25:45Z", "2026-12-21T21:20:00Z")
    monkeypatch.setattr("src.core.market_time.ist_now", lambda: LATE.astimezone(INDIA_TZ))
    assert fd.main(["--job", job, "--repo", "o/r", "--published", str(tmp_path), "--event", "schedule"]) == 0
    said = capsys.readouterr().out
    assert "run=yes" in said and "the store ends nowhere" in said


def test_who_asked_is_never_refused_and_a_failed_look_runs(tmp_path, monkeypatch, capsys):
    out, summary = tmp_path / "out", tmp_path / "summary"
    monkeypatch.setenv("GITHUB_OUTPUT", str(out))
    monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(summary))
    monkeypatch.setattr(fd, "look", lambda *a, **k: (False, "done"))
    args = ["--job", "screener", "--repo", "o/r", "--published", str(tmp_path)]
    assert fd.main([*args, "--event", "schedule"]) == 0
    assert fd.main([*args, "--event", "workflow_run"]) == 0
    assert fd.main([*args, "--event", "workflow_dispatch"]) == 0
    assert fd.main([*args, "--event", "schedule", "--attempt", "2"]) == 0

    def broken(*a, **k):
        raise RuntimeError("502")
    monkeypatch.setattr(fd, "look", broken)
    assert fd.main([*args, "--event", "schedule"]) == 0
    assert out.read_text().split() == ["run=no", "run=no", "run=yes", "run=yes", "run=yes"]
    assert "could not tell" in capsys.readouterr().out
    assert summary.read_text().splitlines()[0] == "Stopped: done"      # a green run without a commit says why


@pytest.mark.parametrize("file, job, name", [("screener_sync.yml", "screener", "screener"), ("daily_sync.yml", "sync", "daily")])
def test_both_jobs_look_first_and_lose_no_night_to_it(file, job, name):
    jobs = yaml.safe_load((ROOT / ".github/workflows" / file).read_text(encoding="utf-8"))["jobs"]
    assert list(jobs) == ["look", job]
    look, work = jobs["look"], jobs[job]
    assert look["continue-on-error"] is True and "workflow_dispatch" not in look["if"] and "schedule" in look["if"]
    assert f"fetch_done.py --job {name} " in look["steps"][-1]["run"]
    assert work["needs"] == "look"
    # A look that failed or was not asked leaves the answer empty: only a clear "no" stops the job.
    assert "!cancelled()" in work["if"] and "needs.look.outputs.run != 'no'" in work["if"]
    if name == "daily":      # a failed Screener run still ranks nothing
        for cond in (look["if"], work["if"]):
            assert "github.event.workflow_run.conclusion == 'success'" in cond


# --- the alert scan reads past a run that stopped ---------------------------------------------------------------

def test_the_scan_reads_past_a_run_that_stopped(monkeypatch):
    scan = _script("alert_green_scan")
    jobs = {1: [("look", "skipped"), ("sync", "success")],       # the catch-up's: nobody looked, it worked
            2: [("look", "success"), ("sync", "skipped")],       # GitHub's slot: it stopped
            3: [("look", "success"), ("sync", "success")]}

    def run(n, took=40, **kw):
        end = LATE + timedelta(seconds=took)
        return {"id": n, "name": scan.LOOKS_FIRST[1], "conclusion": "success", "status": "completed", "head_branch": "main",
                "event": "schedule", "created_at": f"2026-12-2{n}T00:00:00Z", "run_started_at": LATE.isoformat(),
                "updated_at": end.isoformat(), **kw}
    asked = []

    def gh(*args, **kw):
        asked.append(args[1])
        if "/jobs" in args[1]:
            n = int(args[1].split("/runs/")[1].split("/")[0])
            return json.dumps({"jobs": [{"name": j, "conclusion": c} for j, c in jobs[n]]})
        if args[1].endswith("workflows?per_page=100"):
            return json.dumps({"workflows": [{"name": scan.LOOKS_FIRST[1], "id": 7}, {"name": "Other", "id": 8}]})
        return json.dumps({"workflow_runs": [run(1), run(2), run(3, took=900)] if "/7/" in args[1] else [run(2, name="Other")]})
    monkeypatch.setattr(scan, "_gh", gh)
    got = scan._runs("o/r", [scan.LOOKS_FIRST[1], "Other"])
    assert [(r["name"], r["id"]) for r in got] == [(scan.LOOKS_FIRST[1], 1), (scan.LOOKS_FIRST[1], 3), ("Other", 2)]
    assert sum("/jobs" in a for a in asked) == 2                 # a run of full length, or of another workflow, is not asked about
    assert not scan.stopped("o/r", run(2, conclusion="failure"))


def test_the_scan_knows_every_workflow_that_looks_first():
    scan = _script("alert_green_scan")
    texts = [p.read_text(encoding="utf-8") for p in (ROOT / ".github/workflows").glob("*.yml")]
    assert sorted(yaml.safe_load(t)["name"] for t in texts if "python scripts/fetch_done.py" in t) == sorted(scan.LOOKS_FIRST)


# --- S362: the results dates in the evening --------------------------------------------------------------------

SETTLED = datetime(2026, 12, 29, 17, 0, tzinfo=UTC)


def _evening(last_success, busy=False, **kw):
    runs = {"results_calendar.yml": dc.RunState(busy=busy, last_success=last_success)}
    return [(a.writer, a.verb) for a in dc.plan([], runs, held=False, covered=set(), **{"settled": SETTLED, **kw})]


def test_the_evening_call_starts_the_results_calendar_once():
    start = [("results_calendar.yml", "dispatch")]
    # 29 Dec: GitHub's slot of the evening before ran 06:09 IST that morning, and the file read as the day's.
    assert _evening(datetime(2026, 12, 29, 0, 39, tzinfo=UTC)) == start
    assert _evening(None) == start
    # The clock's next calls, and the weekend's: it ran after the session settled.
    assert _evening(datetime(2026, 12, 29, 17, 8, tzinfo=UTC)) == []
    assert _evening(datetime(2026, 12, 29, 0, 39, tzinfo=UTC), busy=True) == []
    assert _evening(datetime(2026, 12, 29, 0, 39, tzinfo=UTC), settled=None) == []


def test_only_the_results_calendar_is_asked_again_in_the_evening():
    from src.core import datasets as ds
    assert [w for w, x in ds.WRITERS.items() if x.evening] == ["results_calendar.yml"]


def test_a_calendar_that_is_behind_is_started_once_not_twice(tmp_path):
    from src.core import datasets as ds
    d = ds.BY_FILE["data/results_calendar_meta.json"]
    (tmp_path / "data").mkdir()
    (tmp_path / d.file).write_text(json.dumps({"fetched_on": "2026-12-24"}))
    found = [dc.check(d, tmp_path, date(2026, 12, 29), date(2026, 12, 29))]
    actions = dc.plan(found, {}, held=False, covered=set(), settled=SETTLED)
    assert [(a.writer, a.verb, a.files) for a in actions] == [("results_calendar.yml", "dispatch", (d.file,))]


def test_closes_published_after_the_ranking_let_the_daily_sync_run(monkeypatch):
    """S419: 1 January 2027. The store came at 12:54 UTC, the daily sync ranked it at 12:54 to 12:59, and December's lock published
    NSE's closes at 13:13: the app refused the ranking, and the look would have left it so until Monday night."""
    at = {"screener_prices.parquet": "2027-01-01T12:54:36Z", "nse_closes.parquet": "2027-01-01T13:13:26Z", "rankings.parquet": "2027-01-01T12:57:34Z"}
    monkeypatch.setattr(fd, "_read", lambda path: {"assets": [{"name": n, "updated_at": t} for n, t in at.items()]})
    day, ranked = date(2027, 1, 1), datetime(2027, 1, 1, 12, 54, 52, tzinfo=UTC)
    run, why = fd.daily_left(day, day, fd.published_at("o/n"), ranked, [], 9)
    assert run and "NSE's closes" in why
    at["nse_closes.parquet"] = "2026-12-01T13:00:00Z"          # an ordinary night: only the store is new
    assert fd.published_at("o/n") == datetime(2027, 1, 1, 12, 54, 36, tzinfo=UTC)
    assert not fd.daily_left(day, day, fd.published_at("o/n"), ranked, [], 9)[0]
    del at["screener_prices.parquet"]                           # no store: cannot tell, as before
    assert fd.published_at("o/n") is None


def test_the_catch_up_reads_both_files_too_and_only_the_lock_publishes_the_closes():
    """The same two files in the catch-up's own question; and no nightly job publishes the closes, or each look would start the next."""
    text = (ROOT / ".github/workflows/screener_catchup.yml").read_text()
    ask = text[text.index("published=$("):text.index("daily=$(")]
    assert all(f'.name=="{n}"' in ask for n in fd.RANKED_ON) and "max" in ask
    writers = {p.name for p in (ROOT / ".github/workflows").glob("*.yml") if "publish_nse_closes.sh" in p.read_text()}
    assert writers == {"monthly_track_record.yml", "nse_closes_restore.yml", "nse_prices_backfill.yml"}
