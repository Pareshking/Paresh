"""Guards on the daily sync workflow file.

This file has failed silently twice in ways nothing else could catch. Once a
step declared both `uses` and `run`, which is invalid, so GitHub rejected the
workflow on every push and the nightly schedule never fired -- 200 consecutive
failed runs. Then the price cache key never changed, so the cache was written
once and never again.

Neither is visible from the application's tests, and both only show up in a log
nobody reads. They are cheap to assert here.
"""
import pathlib

import pytest
from datetime import UTC

# Imported, not importorskip: PyYAML is pinned in requirements.txt (pyyaml==6.0.4), so a skip would only
# hide a missing dependency (S264 T04-020).
import yaml

WORKFLOW = pathlib.Path(__file__).resolve().parents[1] / ".github/workflows/daily_sync.yml"


@pytest.fixture(scope="module")
def steps():
    spec = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))
    return spec["jobs"]["sync"]["steps"]


def _cache_steps(steps):
    return [s for s in steps if str(s.get("uses", "")).startswith("actions/cache")]


def _cache_step(steps, kind="restore"):
    for step in _cache_steps(steps):
        if kind in str(step.get("uses", "")):
            return step
    pytest.fail(f"the workflow no longer has a price cache {kind} step")


def test_no_step_declares_both_uses_and_run(steps):
    """The mistake that cost 200 runs. GitHub rejects the whole workflow."""
    for step in steps:
        assert not ("uses" in step and "run" in step), (
            f"step {step.get('name')!r} declares both uses and run"
        )


def test_the_price_cache_key_changes_every_run(steps):
    """actions/cache entries are immutable.

    A constant key means the very first run writes the cache and every run
    after it logs "Cache hit occurred on the primary key ..., not saving
    cache" and throws its updated copy away. The cached history then ages one
    day per day while the incremental top-up grows to match.
    """
    key = _cache_step(steps)["with"]["key"]
    assert "github.run_id" in key or "github.sha" in key, (
        f"cache key {key!r} is constant, so the cache can never be rewritten"
    )


def test_the_cache_still_falls_back_to_the_newest_previous_entry(steps):
    """A rotating key hits nothing on its own; restore-keys is what saves it.

    Without a prefix fallback, every run would start from an empty cache and
    re-download two years of history -- strictly worse than the bug being
    fixed.
    """
    restore = _cache_step(steps)["with"]["restore-keys"]
    prefixes = [line.strip() for line in str(restore).splitlines() if line.strip()]
    key = _cache_step(steps)["with"]["key"]

    assert prefixes, "a rotating key with no restore-keys never restores anything"
    assert any(key.startswith(p) for p in prefixes), (
        f"none of the restore-keys {prefixes} is a prefix of the key {key!r}"
    )


def test_the_save_step_writes_the_key_the_restore_step_asked_for():
    """Where the rotation was almost missed.

    The workflow has TWO cache steps, and only the restore one was updated at
    first. A save pinned to the old constant key would have gone on skipping
    exactly as before, so the rotation would have changed nothing at all.
    """
    spec = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))
    steps = spec["jobs"]["sync"]["steps"]

    restore = _cache_step(steps, "restore")["with"]["key"]
    save = _cache_step(steps, "save")["with"]["key"]

    assert save == restore, "the save writes a different key than the restore reads"


def test_the_cache_is_saved_even_when_the_sync_fails():
    """A run that dies after the download still holds history worth keeping."""
    spec = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))
    steps = spec["jobs"]["sync"]["steps"]
    assert _cache_step(steps, "save").get("if") == "always()"


# ── The schedule ─────────────────────────────────────────────────────────────
#
# One scheduled slot, 23:00 IST on weekdays. The 02:00 UTC recovery slot was
# dropped on 24 Nov 2026 (S225 (8)): recovery is the run chained after the
# Screener sync and screener_catchup.yml's dispatch. (The note that stood here
# described Yahoo's day-and-a-half publication; Yahoo was retired as a price
# source on 2 Oct 2026.)

@pytest.fixture(scope="module")
def spec():
    return yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))


def _triggers(spec):
    # PyYAML parses a bare `on:` key as the boolean True, not the string "on".
    return spec.get("on") or spec.get(True)


def _crons(spec):
    return [entry["cron"] for entry in _triggers(spec)["schedule"]]


def test_the_night_slot_is_present_and_the_morning_slot_is_gone(spec):
    """S225 (8), owner 24 Nov 2026: "Drop 02:00". Recovery is the chained night
    run and screener_catchup.yml's dispatch, not a third slot."""
    crons = _crons(spec)
    assert "30 17 * * 1-5" in crons, "the night slot is gone"
    assert not any(c.startswith("0 2 ") for c in crons), "the 02:00 slot is back"
    assert "Screener daily price sync (overnight)" in _triggers(spec)["workflow_run"]["workflows"]
    catchup = (WORKFLOW.parent / "screener_catchup.yml").read_text(encoding="utf-8")
    assert "daily_sync" in catchup


def test_the_night_slot_lands_at_23_00_in_india(spec):
    """The cron is written in UTC; the market it serves is not. Read from the
    workflow itself, so a changed cron is caught here (S264 T01-022).

    23:00 IST is after NSE's PR bhavcopy (published after 21:00 IST) and on the
    same IST day as the session. GitHub's queue can fire it hours late; the
    workflow's own comment gives the measurements.
    """
    from datetime import datetime, timedelta, timezone

    IST = timezone(timedelta(hours=5, minutes=30))
    crons = _crons(spec)
    assert len(crons) == 1, f"one scheduled slot since S225 (8), found {crons}"
    minute, hour, _dom, _month, weekdays = crons[0].split()
    t = datetime(2026, 9, 22, int(hour), int(minute), tzinfo=UTC).astimezone(IST)
    assert t.strftime("%H:%M") == "23:00", f"{crons[0]!r} runs at {t:%H:%M} IST, not 23:00"
    assert t.date() == datetime(2026, 9, 22).date(), "the slot moved to the next IST day"
    assert weekdays == "1-5"


def test_two_runs_cannot_run_over_each_other(spec):
    """The scheduled run and the chained or dispatched one write the same
    rotating cache and both commit to main.

    A second runner starting mid-commit would race the rebase-and-retry push.
    Queued, not cancelled: a run already fetching prices is worth finishing.
    """
    conc = spec.get("concurrency")
    assert conc, "two triggers with no concurrency guard"
    assert conc.get("cancel-in-progress") is False, (
        "cancelling in progress would kill a run mid-fetch and lose its cache"
    )


