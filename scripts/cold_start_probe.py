"""Measure a genuine Umiya V1 cold start in production.

A cold start is not "the app after a deploy" — it is the first session to
reach a container whose /tmp cache is empty, because that session is the one
that pays for every load and computation the cache would have held. This probe therefore does not
assume coldness from the fact that a deploy happened; it reads the cache
snapshot the application records before any fetch runs and refuses to report
a cold measurement unless the container actually was cold.

Two clocks are combined:

* Browser-side, measured here: when the app became reachable, when the
  Streamlit shell appeared, when the Screener UI first became usable, and
  when the page became fully interactive.
* Process-side, recorded by src/core/startup_metrics and published in a
  hidden element: per-stage durations (universe, price history, market caps,
  quant engine), the counters (memo misses, market-cap download attempts,
  compute-gate waits) and the facts (symbol counts, the price source and its
  coverage, where the market caps came from). Every key the app records is
  printed, so a new one needs no change here.

The process-side numbers survive across sessions, so the real cold-start cost
is still readable even if something else connected to the container first.
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

import requests

# One navigation implementation for both probes; see scripts/_streamlit_nav.py.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _streamlit_nav import missing_pages, nav_count, open_page  # noqa: E402
# The pages to find: the app's one list of titles (it imports nothing, so no app dependency is needed here).
sys.path.append(str(Path(__file__).resolve().parents[1]))
from src.ui.page_titles import PAGE_TITLES as TABS  # noqa: E402
from playwright.sync_api import sync_playwright

URL = os.getenv("UMIYA_PRODUCTION_URL", "https://paresh.streamlit.app/").rstrip("/") + "/"
OUT = Path(os.getenv("UMIYA_PROBE_OUT", "artifacts/cold_start_probe"))
METRICS_ID = "umiya-startup-metrics"

# How long to keep waiting for the app to answer at all after a redeploy.
REACHABLE_TIMEOUT_S = int(os.getenv("UMIYA_REACHABLE_TIMEOUT_S", "600"))
# How long a cold pipeline is allowed to run before we stop and report it.
READY_BUDGET_S = int(os.getenv("UMIYA_READY_BUDGET_S", "1500"))
POLL_S = 5
# The telemetry element lands only after the whole script run finishes.
METRICS_WAIT_S = int(os.getenv("UMIYA_METRICS_WAIT_S", "600"))


# Printed in the header already.
FACTS_SHOWN_ABOVE = ("cache_at_startup", "cold_container")
FACT_WIDTH = 120


def fact_lines(facts: dict) -> list[str]:
    """Every fact the app recorded, sorted by name, each value cut to FACT_WIDTH characters.

    Until 2 Dec 2026 this printed a list of 13 names, 7 of which no code had written since Yahoo was retired on
    2 Oct 2026, while facts the app does write (price_source, price_coverage, ranking_precompute) were left out
    (S264 C11-001). The stages and counters were already printed whole for the same reason.
    """
    lines = []
    for k in sorted(facts):
        if k in FACTS_SHOWN_ABOVE:
            continue
        v = facts[k]
        text = v if isinstance(v, str) else json.dumps(v, default=str)
        if len(text) > FACT_WIDTH:
            text = text[:FACT_WIDTH - 3] + "..."
        lines.append(f"  {k:<32}: {text}")
    return lines or ["  (none recorded)"]


def wait_until_reachable(session: requests.Session) -> dict:
    """Poll until the app host answers, recording the outage window."""
    started = time.monotonic()
    first_error = None
    attempts = 0
    while time.monotonic() - started < REACHABLE_TIMEOUT_S:
        attempts += 1
        try:
            r = session.get(URL, timeout=30, allow_redirects=True)
            if r.status_code == 200:
                return {
                    "reachable": True,
                    "waited_s": round(time.monotonic() - started, 1),
                    "attempts": attempts,
                    "first_error": first_error,
                }
            first_error = first_error or f"HTTP {r.status_code}"
        except Exception as exc:
            first_error = first_error or f"{type(exc).__name__}: {str(exc)[:120]}"
        time.sleep(POLL_S)
    return {
        "reachable": False,
        "waited_s": round(time.monotonic() - started, 1),
        "attempts": attempts,
        "first_error": first_error,
    }


def app_frame(page):
    for frame in page.frames:
        try:
            if frame.locator('[data-testid="stApp"]').count() > 0:
                return frame
        except Exception:
            continue
    return page.main_frame


def read_metrics(page) -> dict | None:
    """Read the process-side telemetry from whichever frame carries it."""
    for frame in page.frames:
        try:
            node = frame.locator(f"#{METRICS_ID}")
            if node.count() == 0:
                continue
            raw = node.first.text_content(timeout=5_000)
            if raw:
                return json.loads(raw)
        except Exception:
            continue
    return None


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    report: dict = {
        "url": URL,
        "probe_started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "ready_budget_s": READY_BUDGET_S,
    }

    session = requests.Session()
    session.headers["User-Agent"] = (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36"
    )
    report["reachability"] = reach = wait_until_reachable(session)
    print("reachability:", json.dumps(reach), flush=True)
    if not reach["reachable"]:
        report["verdict"] = "UNREACHABLE"
        (OUT / "cold_start.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
        raise SystemExit(1)

    marks: dict[str, float] = {}
    timeline: list[dict] = []

    with sync_playwright() as p:
        launch = {"headless": True, "args": ["--no-sandbox"]}
        exe = os.getenv("UMIYA_CHROMIUM_PATH")
        if exe:
            launch["executable_path"] = exe
        browser = p.chromium.launch(**launch)
        context = browser.new_context(viewport={"width": 1920, "height": 1080})
        page = context.new_page()

        t0 = time.monotonic()
        page.goto(URL, wait_until="domcontentloaded", timeout=180_000)
        marks["navigation_complete_s"] = round(time.monotonic() - t0, 1)

        deadline = time.monotonic() + READY_BUDGET_S
        metrics_blob = None
        while time.monotonic() < deadline:
            elapsed = round(time.monotonic() - t0, 1)
            frame = app_frame(page)
            try:
                n_app = frame.locator('[data-testid="stApp"]').count()
                n_tabs = nav_count(frame)
                n_spin = frame.locator('[data-testid="stSpinner"]').count()
                n_exc = frame.locator('[data-testid="stException"]').count()
            except Exception:
                n_app = n_tabs = n_spin = n_exc = 0

            if n_app and "app_shell_s" not in marks:
                marks["app_shell_s"] = elapsed
            if n_spin and "pipeline_running_first_seen_s" not in marks:
                marks["pipeline_running_first_seen_s"] = elapsed
            if n_tabs and "screener_ui_usable_s" not in marks:
                marks["screener_ui_usable_s"] = elapsed

            timeline.append({
                "t_s": elapsed, "stApp": n_app, "stTabs": n_tabs,
                "stSpinner": n_spin, "stException": n_exc,
            })
            print(json.dumps(timeline[-1]), flush=True)

            if n_exc:
                marks["exception_s"] = elapsed
                break
            if n_tabs:
                break
            time.sleep(POLL_S)

        # Fully interactive: every tab control present and a real tab switch
        # completes and repaints.
        if "screener_ui_usable_s" in marks:
            frame = app_frame(page)
            # A page collapsed into the top nav's overflow dropdown is present,
            # not missing -- with eleven pages that is most of them on a narrow
            # viewport, so this opens the dropdowns before concluding anything.
            report["tabs_missing"] = missing_pages(frame, TABS, page)
            try:
                open_page(frame, "Sectors", page)
                frame.wait_for_timeout(1800)
                open_page(frame, "Screener", page)
                frame.wait_for_timeout(1200)
                marks["fully_interactive_s"] = round(time.monotonic() - t0, 1)
            except Exception as exc:
                report["interaction_error"] = f"{type(exc).__name__}: {str(exc)[:160]}"

        # The telemetry element is emitted at the very END of the script run,
        # after all tab bodies have executed (some do network I/O
        # of its own). On a cold run the tabs become visible long before that,
        # so reading opportunistically here returns nothing and misreports a
        # healthy cold start as "no telemetry". Wait for it.
        metrics_deadline = time.monotonic() + METRICS_WAIT_S
        metrics_blob = None
        while time.monotonic() < metrics_deadline:
            metrics_blob = read_metrics(page)
            if metrics_blob:
                break
            print(json.dumps({"t_s": round(time.monotonic() - t0, 1),
                              "waiting_for": "startup telemetry"}), flush=True)
            time.sleep(POLL_S)
        report["metrics_wait_s"] = round(time.monotonic() - t0, 1)
        try:
            page.screenshot(path=str(OUT / "cold_start_final.png"))
        except Exception:
            pass
        context.close()
        browser.close()

    report["browser_marks_s"] = marks
    report["timeline"] = timeline
    report["app_metrics"] = metrics_blob

    facts = (metrics_blob or {}).get("facts", {})
    stages = (metrics_blob or {}).get("stages", {})
    counters = (metrics_blob or {}).get("counters", {})
    cold = facts.get("cold_container")
    report["cold_container"] = cold

    if metrics_blob is None:
        report["verdict"] = "NO_TELEMETRY"
    elif cold is True:
        report["verdict"] = "COLD_MEASUREMENT"
    elif cold is False:
        report["verdict"] = "WARM_CONTAINER_NOT_A_COLD_MEASUREMENT"
    else:
        report["verdict"] = "INDETERMINATE"

    (OUT / "cold_start.json").write_text(json.dumps(report, indent=2), encoding="utf-8")

    print("\n============== COLD START MEASUREMENT ==============", flush=True)
    print(f"verdict                     : {report['verdict']}", flush=True)
    print(f"cold container (cache empty): {cold}", flush=True)
    if metrics_blob:
        print(f"module import (UTC)         : {metrics_blob.get('module_import_utc')}", flush=True)
        print(f"module age at read          : {metrics_blob.get('uptime_s')}s", flush=True)
        print(f"process identity            : {json.dumps(metrics_blob.get('process'))}", flush=True)
        print(f"cache at startup            : {json.dumps(facts.get('cache_at_startup'))}", flush=True)
    print("\n-- browser-observed --", flush=True)
    for k in ("navigation_complete_s", "app_shell_s", "pipeline_running_first_seen_s",
              "screener_ui_usable_s", "fully_interactive_s", "exception_s"):
        if k in marks:
            print(f"  {k:<32}: {marks[k]}s", flush=True)
    # EVERY stage the app recorded, ordered by when it ran -- not a list of
    # names kept here.
    #
    # This used to name seven stages explicitly, and the app has grown past
    # them. Run 35051332884 printed a tidy seven-line table that silently
    # omitted corporate_actions, ranking_snapshot_fetch, precomputed_ranking
    # and engine_base -- engine_base being the very stage the run was
    # dispatched to measure. The numbers had to be recovered by downloading
    # the artifact and reading the JSON by hand, which is exactly the work the
    # printed summary exists to save.
    #
    # A whitelist here can only ever be as current as the last person to
    # remember it, and the stage it forgets is the new one -- which is the one
    # being investigated. Sorting by start time keeps the pipeline order the
    # old list was really encoding, without encoding it.
    print("\n-- application stages --", flush=True)
    for name, s in sorted(
        stages.items(), key=lambda kv: kv[1].get("started_at_s") or 0.0
    ):
        repeats = s.get("repeats") or 0
        # Only the FIRST run of each stage is timed (src/core/startup_metrics),
        # so a high repeat count means this process served many script runs --
        # not that the duration shown is an average of them.
        extra = f"  (first of {repeats + 1} runs)" if repeats else ""
        print(f"  {name:<24} start {s.get('started_at_s') or 0.0:>8.2f}s  "
              f"dur {s.get('duration_s') or 0.0:>8.2f}s{extra}", flush=True)
    if not stages:
        print("  (none recorded)", flush=True)
    print("\n-- fetch counters --", flush=True)
    for k in sorted(counters):
        print(f"  {k:<36}: {counters[k]:g}", flush=True)
    if not counters:
        print("  (none - nothing was fetched or computed in this process)", flush=True)
    memo_misses = {k: v for k, v in counters.items() if k.startswith("memo_miss")}
    if metrics_blob and not memo_misses:
        print("  NOTE: no memo misses, so Streamlit served every cached call "
              "from a warm cache - these timings are not a cold pipeline.",
              flush=True)
    elif not metrics_blob:
        print("  NOTE: no telemetry was published, so nothing can be said "
              "about the cache state from counters.", flush=True)
    print("\n-- facts --", flush=True)
    for line in fact_lines(facts):
        print(line, flush=True)
    if report.get("tabs_missing"):
        print(f"\n  MISSING TABS: {report['tabs_missing']}", flush=True)
    print("====================================================", flush=True)

    if report["verdict"] in ("NO_TELEMETRY", "INDETERMINATE"):
        raise SystemExit(1)
    # A measurement is only worth having if the app it measured worked. The
    # verdict above is about the CONTAINER; these are about the app, and each
    # used to end in a green run: an exception on screen, a navigation that
    # never rendered within the budget, or pages missing from the menu.
    broken = [
        why for why, bad in (
            ("an exception was rendered", "exception_s" in marks),
            ("the navigation never rendered", "screener_ui_usable_s" not in marks),
            (f"pages missing: {report.get('tabs_missing')}", bool(report.get("tabs_missing"))),
            (f"interaction failed: {report.get('interaction_error')}", "interaction_error" in report),
        ) if bad
    ]
    if broken:
        print("APP NOT HEALTHY: " + "; ".join(broken), flush=True)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
