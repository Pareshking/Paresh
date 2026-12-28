"""Umiya V1 production QA — evidence-first, Streamlit-aware.

Design principles (replaces the earlier timeout-escalation harness):

1. Reachability, bootstrap, and application readiness are three DIFFERENT
   questions. Each is probed and reported separately so a failure can be
   attributed to the application, the QA harness, or the infrastructure.

2. `/_stcore/health` is NOT a proof of application health on Streamlit
   Community Cloud: the edge serves the same SPA shell (HTTP 200) for every
   path. We record what the endpoint actually returned and only treat a
   literal ``ok`` body as a genuine Streamlit health signal.

3. Readiness is a STATE MACHINE over the real Streamlit DOM, not a single
   ``get_by_text("Screener")`` wait. The app has distinguishable terminal
   states (tabs rendered / st.error / st.exception) and one non-terminal
   state (spinner = data pipeline still running). Reporting *which* state the
   app is in is the whole point; "did not become visible in N seconds" is not
   a diagnosis and is never fixed by raising N.

4. The cold data pipeline is expensive, so exactly ONE application session is
   established and every viewport and tab is exercised against that warm
   session.
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import requests

# Both probes drive the app's navigation through ONE implementation; see the
# module docstring for why. sys.path is primed from __file__ so this resolves
# whether the script is run directly or loaded by path from a test.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _streamlit_nav import (  # noqa: E402
    LAST_OPEN_DIAGNOSIS, MENU_DID_NOT_OPEN, NAV_CONTAINERS, QA_USER_AGENT, _close_custom_popover,
    _open_custom_popover, missing_pages, nav_count, nav_diagnostics, open_page,
)
# The pages to walk: the app's one list of titles (it imports nothing, so no app dependency is needed here).
sys.path.append(str(Path(__file__).resolve().parents[1]))
from src.ui.page_titles import PAGE_TITLES as TABS  # noqa: E402
# Imported inside main(), not at module scope. The state classifier below is
# pure logic and is unit-tested by tests/test_qa_state_classifier.py, which runs
# in the ordinary validation job where playwright is NOT installed -- it is a QA
# workflow dependency, not a requirements.txt one. A module-level import made
# that whole test file uncollectable.

URL = os.getenv("UMIYA_PRODUCTION_URL", "https://paresh.streamlit.app/").rstrip("/") + "/"
HEALTH_URL = URL.rstrip("/") + "/_stcore/health"
# The health endpoint that actually belongs to OUR app. Streamlit Community
# Cloud mounts the app under /~/+/, and only that path reaches the Python
# process -- it answers the literal body "ok". The bare /_stcore/health above
# is the wrapper's, and returns the SPA shell for any path, which is why point
# 2 in this module's docstring exists. Measured 2026-08-18: wrapper 9272 bytes
# of HTML, app 2 bytes of "ok". This is the only liveness proof available
# without a browser, and it is what the harness falls back on when one cannot
# run -- an app whose dependencies failed to install does not answer here.
APP_HEALTH_URL = URL.rstrip("/") + "/~/+/_stcore/health"
OUT = Path(os.getenv("UMIYA_QA_OUT", "artifacts/production_qa"))

# Budget for the cold data pipeline. This is a REPORTING horizon, not a pass
# condition: exceeding it is recorded as an application-performance finding
# with the state the app was actually in, never silently retried at a larger N.
READY_BUDGET_S = int(os.getenv("UMIYA_READY_BUDGET_S", "420"))
POLL_S = 10
# The first visit is read every second, so its time is known to the second (owner, 18 Dec 2026). Read every
# POLL_S, it was known only to the nearest 10 s: 11.6-11.9 s in 12 of 16 runs, 13-18 Dec 2026, and 21.7-21.8 s in 4.
FIRST_LOAD_POLL_S = 1
# How long the previous page's menu may stay on screen while the new page's
# run finishes before it counts as stuck open (audit_configuration).
MENU_CLOSE_WAIT_MS = 10_000
# How long the page's own run may take before the menu is judged at all.
MENU_RUN_WAIT_MS = 60_000
METRICS_ID = "umiya-startup-metrics"
# Commit this run intends to test. The workflow passes github.sha; the app
# publishes the revision it is actually serving. Without this the probe can
# connect before Streamlit has swapped builds and report a good commit red --
# which is exactly what happened to c151597, whose QA started two seconds
# after the push.
EXPECTED_SHA = (os.getenv("UMIYA_EXPECTED_SHA") or "").strip().lower()


def _stale_modules(loaded: str | None, served: str | None) -> list[str]:
    """src/ files that differ between the code the process imported and disk.

    Streamlit re-executes app.py on every rerun but keeps already-imported
    modules until the process restarts, and Streamlit Cloud pulls a push
    without restarting. `served` (git on disk) then says the new commit while
    everything under src/ is still the build the process started on. That is
    what hid #177 on 2026-09-25: the menu fix was "served" and not running.

    Only src/ counts: app.py is re-read every run, scripts/ and docs/ never
    reach the process, and a requirements.txt change restarts it anyway.
    Empty when there is nothing to compare or git cannot answer.

    This is a wiring check, not a check of what is running (S264 C12-007).
    `loaded` is startup_metrics.LOADED_REVISION, which app.py's module-level
    `metrics.mark_code_current()` moves to disk's revision on every run, after
    src.core.code_reload has checked the loaded modules. So the two differ
    only when app.py no longer calls it (or the reloader before it), or the
    page was drawn by a process that has not rerun app.py since the pull. A
    module the reloader failed to reload is not seen here: that is covered by
    tests/test_code_reload.py, and comparing what code_reload actually holds
    (its per-file stamps) would need code_reload to publish them.
    """
    loaded = (loaded or "").strip().lower()
    served = (served or "").strip().lower()
    if not loaded or not served or loaded == served:
        return []
    import subprocess

    try:
        out = subprocess.run(
            ["git", "diff", "--name-only", loaded, served, "--", "src/"],
            capture_output=True, text=True, timeout=20,
        )
    except (OSError, subprocess.SubprocessError):
        return []
    if out.returncode != 0:
        return []
    return [ln for ln in out.stdout.splitlines() if ln.strip()]


def _known(sha: str) -> bool:
    """True when `sha` is in this checkout, fetching main once when it is not (S263 B6).

    The data sync pushes a [skip ci] commit minutes after a merge; Streamlit Cloud serves it while this run's
    checkout predates it, so `git merge-base` knew nothing of the served build and every check called a
    newer build that contains the trigger a mismatch (runs 46600119958, 46580050508 on 1 Dec 2026)."""
    import subprocess

    def have() -> bool:
        return subprocess.run(["git", "cat-file", "-e", f"{sha}^{{commit}}"],
                              capture_output=True, timeout=20).returncode == 0
    try:
        if have():
            return True
        subprocess.run(["git", "fetch", "--quiet", "origin", "main"], capture_output=True, timeout=60)
        return have()
    except (OSError, subprocess.SubprocessError):
        return False


def _serves_expected(served: str) -> bool:
    """True when the served build IS, or DESCENDS FROM, the triggering commit.

    Exact-match only used to fail every run after a merge that the daily data
    sync followed within minutes: production was already on the sync commit,
    which contains the merge, and the probe spent its whole 300 s budget
    waiting for a swap back to an older build that would never come -- then
    reported the merge red. Needs the git history (fetch-depth: 0); without it
    this falls back to exact matching.
    """
    served = (served or "").strip().lower()
    if not served or not EXPECTED_SHA:
        return False
    if EXPECTED_SHA.startswith(served[:7]):
        return True
    import subprocess

    if not _known(served):
        return False
    try:
        return subprocess.run(
            ["git", "merge-base", "--is-ancestor", EXPECTED_SHA, served],
            capture_output=True, timeout=20,
        ).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False
DEPLOY_WAIT_S = int(os.getenv("UMIYA_DEPLOY_WAIT_S", "300"))


def _data_only_lag(served: str) -> list[str]:
    """The files between an OLDER served build and the triggering commit, when all are under data/.

    Owner, 22 Nov 2026 (S186: "6 pass"): Streamlit Cloud is often minutes behind
    a data-only commit (the nightly sync's `chore(data)` pushes), and the probe
    reported that as an [INFRASTRUCTURE] failure (e.g. run 41900593875, 4 Nov)
    although the code it tested is the code of the trigger. Empty -- so the run
    still fails -- when the served build is not an ancestor of the trigger, when
    git cannot answer, when nothing differs, or when any file outside data/
    differs (code, app.py, requirements, config).
    """
    served = (served or "").strip().lower()
    if not served or not EXPECTED_SHA:
        return []
    import subprocess

    try:
        if subprocess.run(["git", "merge-base", "--is-ancestor", served, EXPECTED_SHA],
                          capture_output=True, timeout=20).returncode != 0:
            return []
        out = subprocess.run(["git", "diff", "--name-only", served, EXPECTED_SHA],
                             capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.SubprocessError):
        return []
    if out.returncode != 0:
        return []
    files = [ln.strip() for ln in out.stdout.splitlines() if ln.strip()]
    return files if files and all(f.startswith("data/") for f in files) else []


def correspondence(served: str) -> tuple[str, dict | None, str | None]:
    """(label, failure or None, note or None): the served build judged against the trigger.

    A served build that is the trigger, or descends from it, matches. An older
    one fails as INFRASTRUCTURE unless only data/ files lie between the two
    (_data_only_lag): then the run passes with a note saying so, and any real
    page failure the checks find still fails it.
    """
    if EXPECTED_SHA.startswith(served.lower()[:7]):
        return "match", None, None
    if _serves_expected(served):
        # A NEWER build that contains the triggering commit -- in practice the
        # automated data-sync commit that lands right after a merge.
        return "match (newer build)", None, None
    lag = _data_only_lag(served)
    if lag:
        return "data-only lag", None, (
            f"Streamlit Cloud still serves {served[:7]}, not {EXPECTED_SHA[:7]}, after "
            f"{DEPLOY_WAIT_S}s, but the {len(lag)} file(s) between them are all data "
            f"({', '.join(lag[:5])}{', ...' if len(lag) > 5 else ''}): the code under test is "
            f"the trigger's. Passed with this note when every page check passes (S186).")
    return "mismatch", classify(
        f"Tested build {served[:7]} but this run was triggered by "
        f"{EXPECTED_SHA[:7]}; Streamlit had not finished swapping "
        f"builds within {DEPLOY_WAIT_S}s. This result does not "
        f"describe the triggering commit.",
        "INFRASTRUCTURE"), None
# The app emits its telemetry element as the LAST thing the script run does,
# after the page's body (_nav.run() in app.py). Reading it the instant the
# navigation appears loses that race every time and reports the deploy check
# unverifiable, which is what run 32127263814 did (when the pages were still
# st.tabs). Wait for the element the way cold_start_probe.py does.
METRICS_WAIT_S = int(os.getenv("UMIYA_METRICS_WAIT_S", "180"))
# The same wait for the data-source line, on a page already warm (about 1 s live).
SOURCE_WAIT_S = 30

VIEWPORTS = {
    "desktop_1920x1080": (1920, 1080),
    "desktop_1440x900": (1440, 900),
    "desktop_1366x768": (1366, 768),
    "desktop_1280x800": (1280, 800),
    "desktop_1024x768": (1024, 768),
    "mobile_390x844": (390, 844),
    "mobile_375x812": (375, 812),
    "mobile_360x800": (360, 800),
}

# Viewports on which the Configuration panel is read value-by-value rather than
# merely checked for tracebacks. One desktop and the phone size the defect was
# reported from; doing all eight would triple the run for no new information.
CONFIG_AUDIT_VIEWPORTS = ("desktop_1280x800", "mobile_390x844")

# Viewports on which EVERY page is opened and rendered. Under `st.tabs` all
# eleven bodies were already in the DOM, so clicking through them was nearly
# free; under `st.navigation` each one is a server round trip, and 11 pages x 8
# viewports is 88 script runs against a single Streamlit Cloud container. Run
# 301 spent its entire 35-minute workflow budget on that and was killed without
# printing a verdict.
#
# So: open every page on one desktop and on the phone size the config defect was
# reported from. The other six still check what they exist to check -- that the
# nav renders, that every page is REACHABLE (including from the overflow
# dropdown, which is where most of them live on a narrow screen), that nothing
# threw, and that the layout does not overflow horizontally. What they no
# longer do is re-render eleven pages that two other viewports just rendered.
FULL_WALK_VIEWPORTS = ("desktop_1280x800", "mobile_390x844")

RUNTIME_TOKENS = (
    "Traceback", "KeyError:", "ImportError:", "IndexError:", "TypeError:",
    "ValueError:", "AttributeError:", "StreamlitAPIException",
)
# Streamlit Cloud wrapper states that mean "we never got to the app at all".
# Needles must be DISTINCTIVE PHRASES from Streamlit Cloud's own wrapper pages.
# A bare "404" here matched the app's own header -- ">50 EMA: 404 (54%)", the
# number of stocks above their 50-day EMA -- and run 32129132689 reported a
# fully rendered, healthy app as cloud_not_found at t=412.4s. Nothing that can
# occur in ordinary market data belongs in this table.
CLOUD_STATES = {
    "asleep": ("has gone to sleep", "get this app back up"),
    "cloud_error": ("Error running app", "Oh no.", "connection error"),
    "not_found": ("You do not have access", "page not found",
                  "404: page not found", "this app does not exist"),
    "login": ("Sign in to continue", "Continue with Google", "Sign in with"),
}

# What the browser reports on every run that neither the app nor this repository
# can change (S264 C12-001). Read on 2 Dec 2026 from the 100 Production QA runs on
# main 45213434807 (23 Nov) to 46887773189: no page error and no 5xx in any, and
# the only 404s were the six URLs below. Every console error was a 404 or 403
# echo of a load (all of them in the 12 full reports from 46622607270; the first
# five, which is all a log prints, in the rest). No run records the 403's URL
# (they listed 404s and 5xx only); one live probe on 2 Dec found it.
# (signal, HTTP status or None for any, URL regex, why it is noise)
KNOWN_BROWSER_NOISE = (
    ("response", 404, r"^https://(cdn\.heapanalytics\.com|sdk\.us\.heap-api\.com)/js/heap-\.js$",
     "Streamlit Cloud's wrapper loads Heap analytics with an empty app id; third-party telemetry"),
    ("response", 404, r"^https://[a-z0-9-]+\.streamlit\.app/api/v2/user/details$",
     "Streamlit Cloud's wrapper asks who the viewer is; an anonymous viewer gets 404"),
    ("response", 403, r"^https://[a-z0-9-]+\.streamlit\.app/api/v1/app/event/open$",
     "Streamlit Cloud's wrapper logs an 'app opened' event; refused for an anonymous viewer"),
    ("response", 404, r"^https?://[^/]+(/~/\+)?/[a-z0-9_-]+/_stcore/(health|host-config)$",
     "Streamlit's frontend, opened at a page's own path, tries that path as its server base before "
     "the mount, which answers (getPossibleBaseUris in its bundle); the framework's, not the app's"),
)
# Hosts the app's own code loads from, judged as the app (src/ui/lw_chart.py's lightweight-charts).
APP_ASSET_HOSTS = ("cdn.jsdelivr.net",)
# A console error that only echoes a failed response; the response itself is judged.
_RESPONSE_ECHO = "Failed to load resource: the server responded with a status of"
_STACK_URL = re.compile(r"(?:https?|wss?)://[^\s)'\"]+")


def classify(msg: str, kind: str) -> dict:
    """Every failure carries an explicit attribution class."""
    return {"kind": kind, "detail": msg}


def browser_origin(url: str, base: str | None = None) -> str:
    """Whose an error is: "app", "wrapper", "asset" or "third_party".

    "app" is the app's own mount (/~/+/ on Community Cloud, the whole host when
    run locally) and its component frames (about:srcdoc); "wrapper" is Streamlit
    Cloud's page around it on the same host; "asset" a host the app's own code
    loads from. A page error with no URL in its stack counts as the app's.
    """
    if not url or url.split(":", 1)[0] in ("about", "blob", "data"):
        return "app"
    host = urlparse(base or URL).netloc
    parts = urlparse(url)
    if parts.netloc == host:
        wrapped = host.endswith(".streamlit.app")
        return "app" if not wrapped or parts.path.startswith("/~/+/") else "wrapper"
    if parts.netloc in APP_ASSET_HOSTS:
        return "asset"
    return "third_party"


def _known_noise(signal: str, url: str, status: int | None = None) -> str | None:
    for sig, code, pattern, reason in KNOWN_BROWSER_NOISE:
        if sig == signal and (code is None or code == status) and re.search(pattern, url or ""):
            return reason
    return None


def judge_browser_signals(responses, console, page_errors, websocket_seen: bool,
                          app_ready: bool, base: str | None = None) -> tuple[list[dict], dict]:
    """Failures from what the browser saw, and a summary for the report (S264 C12-001).

    `responses` is [(status, url)] for every response of 400 or more, `console`
    [(text, source url)] for console errors, `page_errors` [(message, first
    stack url)] for uncaught exceptions. Collected and printed for months, these
    never failed a run, so any number of them passed.

    Fails the run: anything from the app itself (any page error, console error
    or response of 400+ on its mount, in its component frames or on a host its
    code loads from) as APPLICATION -- a 5xx from that CDN is INFRASTRUCTURE --
    and any 5xx from Streamlit Cloud's wrapper on the app's host, INFRASTRUCTURE.
    Everything else (the wrapper's 4xx and script errors, third-party hosts) is a
    warning: nothing here can fix it, and KNOWN_BROWSER_NOISE explains what each
    run shows. No websocket on a rendered app means the browser capture itself is
    broken, so the zeros above prove nothing: QA.
    """
    groups: dict[tuple[str, str], list[str]] = {}
    noise: dict[str, int] = {}
    warnings: list[str] = []

    def judge(signal: str, url: str, line: str, status: int | None = None) -> None:
        reason = _known_noise(signal, url, status)
        if reason:
            noise[reason] = noise.get(reason, 0) + 1
            return
        where = browser_origin(url, base)
        if where == "app" or (where == "asset" and (status or 0) < 500):
            kind = "APPLICATION"
        elif (where == "asset" or where == "wrapper") and (status or 0) >= 500:
            kind = "INFRASTRUCTURE"
        else:
            warnings.append(line)
            return
        groups.setdefault((kind, where), []).append(line)

    for status, url in responses:
        judge("response", url, f"{status} {url}", status)
    for text, url in console:
        if not text.startswith(_RESPONSE_ECHO):
            judge("console", url, f"console error: {text} @ {url or 'no source'}")
    for message, url in page_errors:
        judge("pageerror", url, f"page error: {message} @ {url or 'no source'}")

    failures = []
    labels = {"app": "the app's own pages", "asset": "a host the app's code loads from",
              "wrapper": "Streamlit Cloud's wrapper on the app's host"}
    for (kind, where), lines in groups.items():
        distinct = sorted(set(lines))
        failures.append(classify(
            f"Browser errors from {labels[where]}: {len(lines)} ({len(distinct)} distinct): "
            + "; ".join(distinct[:5]) + (" ..." if len(distinct) > 5 else "")
            + ". Noise nobody can fix goes in KNOWN_BROWSER_NOISE with its reason.", kind))
    if app_ready and not websocket_seen:
        failures.append(classify(
            "The app rendered but the browser never saw its websocket (_stcore/stream), which "
            "every Streamlit render needs: the capture is not working, so the browser checks "
            "saw nothing.", "QA"))
    return failures, {"known_noise": noise, "warnings": sorted(set(warnings))[:40]}


def judge_reachability(viewport: str, unreachable: list[str],
                       diagnosis: list[str]) -> tuple[list[dict], str]:
    """(failures, the progress line) for one viewport's missing_pages result.

    A menu that is on screen but would not open is its own failure, with
    _streamlit_nav's reason for it (S264 C10-004); that reason was recorded in
    LAST_OPEN_DIAGNOSIS and read by nothing, and the run printed "ok".
    """
    if MENU_DID_NOT_OPEN in unreachable:
        why = "; ".join(diagnosis) or "no reason recorded"
        return [classify(
            f"{viewport}: the navigation menu is on screen but did not open ({why}), "
            f"so a reader here cannot reach its pages", "APPLICATION")], f"menu did not open: {why}"
    if unreachable:
        return [classify(f"{viewport}: pages unreachable from the navigation: {unreachable}",
                         "APPLICATION")], str(unreachable)
    return [], "ok"


# How long a ticker click may take to open the stock page.
TICKER_CLICK_WAIT_S = 60
BACK_WAIT_S = 30   # one Back press after the ticker click (S236 F16)


def judge_stock_link(stock_link: dict) -> list[dict]:
    """Failures for the ticker-click probe (S264 C12-002).

    It used to fail only when the stock page opened but the address bar did not
    follow; no link found, a click that raised, or a click that never reached the
    stock page all passed. No link found is the harness's (QA): the click was not
    tested, and it is not blamed on the app.
    """
    click = stock_link.get("click") or {}
    if not stock_link.get("link_found"):
        nav = stock_link.get("navigate_to_screener")
        return [classify(
            f"No ticker link was found on the Screener, so a ticker click was not tested: "
            f"{click.get('error') or click}"
            + (f"; opening the Screener raised {nav}" if nav else ""), "QA")]
    if click.get("error"):
        return [classify(f"Clicking a ticker on the Screener raised: {click['error']}", "APPLICATION")]
    if not click.get("reached_stock_page"):
        return [classify(
            f"A ticker click did not open the stock page within {TICKER_CLICK_WAIT_S}s "
            f"(state {click.get('state')}): {click}", "APPLICATION")]
    if "stock=" not in str(click.get("to")):
        return [classify(
            "A ticker click opened the stock page but the address bar did not follow, so it "
            f"cannot be refreshed or shared: {click}", "APPLICATION")]
    back = stock_link.get("back")
    if back is None:   # a report from before S236 F16
        return []
    if back.get("error"):
        return [classify(f"Pressing Back after the ticker click raised: {back['error']}", "QA")]
    if not back.get("left_stock_page"):
        return [classify(
            f"One Back press after a ticker click left the stock page on screen for {BACK_WAIT_S}s: "
            f"streamlit.app's page added a second history entry again (S236 F16): {back}", "APPLICATION")]
    if "stock=" in str(back.get("to")):
        return [classify(
            "Back left the stock page but the address bar still names the stock, so a refresh "
            f"reopens it (S236 F16): {back}", "APPLICATION")]
    return []


def http_probe() -> dict:
    """HTTP reachability using a cookie-holding session.

    Streamlit Cloud bootstraps an anonymous viewer session via a redirect
    handshake that MINTS a cookie. A client that discards cookies between
    redirects sees an infinite redirect loop and misreports the app as down,
    so a Session (persistent cookie jar) is mandatory here.
    """
    session = requests.Session()
    session.headers["User-Agent"] = QA_USER_AGENT
    result: dict = {}
    for name, target in (("app", URL), ("health", HEALTH_URL),
                         ("app_health", APP_HEALTH_URL)):
        started = time.perf_counter()
        try:
            r = session.get(target, timeout=45, allow_redirects=True)
            body = r.text[:200]
            result[name] = {
                "status": r.status_code,
                "elapsed_s": round(time.perf_counter() - started, 2),
                "final_url": r.url,
                "bytes": len(r.content),
                "redirects": len(r.history),
                # A real Streamlit health endpoint answers with the literal
                # body "ok". Anything else here is the Cloud SPA shell and
                # says nothing about whether the Python app is alive.
                "is_streamlit_health_ok": body.strip().lower().startswith("ok"),
                "looks_like_spa_shell": "<!doctype html" in body.lower(),
            }
        except Exception as exc:
            result[name] = {
                "error": f"{type(exc).__name__}: {exc}",
                "elapsed_s": round(time.perf_counter() - started, 2),
            }
    return result


def read_telemetry(page) -> dict | None:
    """The running app's startup telemetry, or None if it has not emitted yet."""
    for frame in page.frames:
        try:
            node = frame.locator(f"#{METRICS_ID}")
            if node.count() == 0:
                continue
            raw = node.first.text_content(timeout=5_000)
            if raw:
                return json.loads(raw) or {}
        except Exception:
            continue
    return None


def await_telemetry(page, wait_s: float, poll_s: float = POLL_S) -> dict | None:
    """read_telemetry, asked again until the page has emitted it or `wait_s` has gone."""
    deadline = time.perf_counter() + max(0, wait_s)
    telemetry = read_telemetry(page)
    while telemetry is None and time.perf_counter() < deadline:
        time.sleep(poll_s)
        telemetry = read_telemetry(page)
    return telemetry


def read_revision(page, wait_s: int = 0) -> tuple[str | None, str]:
    """Revision the running app reports, plus why it could not be read.

    Returns (revision, reason). The reason distinguishes the two ways this can
    come back empty -- the app never published telemetry at all, versus it
    published telemetry that carries no revision -- because they have different
    causes and only the second one is about git metadata on the Streamlit host.
    """
    telemetry = await_telemetry(page, wait_s)
    if telemetry is None:
        return None, "no_telemetry_element"
    rev = telemetry.get("revision")
    if not rev:
        return None, "telemetry_without_revision"
    return rev, "ok"


# S303 F1 (11 Dec 2026): the dates the live site shows, against the dates its own commit holds. For a
# day S302 served 9 Dec market caps while main held 10 Dec's: an old copy on the app's disk was judged
# fresh by its age, and no check compared what the site showed with what was committed.
# (date fact, label, the loader's path fact, the committed file whose newest AsOf the site must reach)
LIVE_DATE_FILES = (
    ("mcap_as_of", "Market caps", "mcap_path", "data/nse_market_caps.csv"),
    ("ath_as_of", "All-time highs", "ath_path", "data/nse_all_time_highs.csv"),
)
# Reported, not failed: the ATH date is noted only when the momentum compute reads the snapshot, which a
# precompute hit skips, so after a data-only commit the fact can keep the process's earlier date while
# the page is right. The header pill's 3-trading-day rule still fails a real lag (judge_header_pill).
# Market caps are read on every run (app.load_all_data) and their cache drops on a new revision.
_REPORT_ONLY = frozenset({"ath_as_of"})
_REPO_ROOT = Path(__file__).resolve().parents[1]
# A data commit reaches the app minutes before app_pack.yml publishes the pack built from it, and the app asks
# R2 for a new pack every 15 minutes (src/loaders/app_pack.REFRESH_S), then clears its cached loaders (S303
# F2). A date behind a commit younger than this is that window, reported but not failed.
FRESH_COMMIT_GRACE_S = 60 * 60


def committed_age_s(rel_path: str, revision: str | None) -> float | None:
    """Seconds since the commit that last changed `rel_path` at `revision`; None when git cannot say."""
    import subprocess

    if not revision:
        return None
    try:
        out = subprocess.run(["git", "log", "-1", "--format=%ct", revision, "--", rel_path], cwd=_REPO_ROOT,
                             capture_output=True, text=True, check=True, timeout=30).stdout.strip()
        return max(0.0, time.time() - int(out)) if out else None
    except Exception:  # noqa: BLE001 -- unknown age: judged as before, without the grace
        return None


def committed_as_of(rel_path: str, revision: str | None) -> tuple[str, str]:
    """(newest AsOf in `rel_path` at `revision`, where it was read), or ("", where).

    The served revision's own file, so a site that has not yet deployed a data commit is not called
    behind (S186). The working tree only when that revision's file cannot be read.
    """
    import csv
    import io
    import subprocess

    text, where = None, "working tree"
    if revision:
        try:
            text = subprocess.run(["git", "show", f"{revision}:{rel_path}"], cwd=_REPO_ROOT,
                                  capture_output=True, text=True, check=True, timeout=30).stdout
            where = revision[:7]
        except Exception:  # noqa: BLE001 -- the object may be missing from a shallow clone
            text = None
    if text is None:
        path = _REPO_ROOT / rel_path
        if not path.exists():
            return "", where
        text = path.read_text(encoding="utf-8")
    try:
        stamped = [str(row.get("AsOf") or "").strip()[:10] for row in csv.DictReader(io.StringIO(text))]
    except Exception:  # noqa: BLE001 -- unreadable: nothing to compare with
        return "", where
    stamped = [s for s in stamped if s]
    return (max(stamped) if stamped else ""), where


def judge_live_dates(facts: dict, committed: dict, ages: dict | None = None) -> tuple[list[dict], dict]:
    """(failures, rows): a date the site shows that is older than the one its commit holds fails.

    `committed` maps each date fact to committed_as_of's (date, where). A fact the site did not report is
    a row, not a failure: the header pill already reads "Late: ... date unknown" to the reader then.
    """
    failures: list[dict] = []
    rows: dict = {}
    for key, label, path_key, _file in LIVE_DATE_FILES:
        live = str(facts.get(key) or "").strip()[:10]
        held, where = committed.get(key, ("", ""))
        row = {"live": live or None, "committed": held or None, "read_at": where,
               "path": facts.get(path_key)}
        age = (ages or {}).get(key)
        if age is not None:
            row["commit_age_min"] = round(age / 60)
        if held and live and live < held and key in _REPORT_ONLY:
            row["verdict"] = "behind (reported, not failed)"
        elif held and live and live < held and age is not None and age < FRESH_COMMIT_GRACE_S:
            row["verdict"] = f"behind, {round(age / 60)} min after its commit (reported, not failed)"
        elif held and live and live < held:
            row["verdict"] = "behind"
            failures.append(classify(
                f"{label}: the site shows {live} but its commit ({where}) holds {held}. The app is serving an "
                f"older copy than its own data (the S302 class: a disk cache or pack judged fresh by age); "
                f"its loader reported path '{facts.get(path_key)}'.", "APPLICATION"))
        elif held and not live:
            row["verdict"] = "not reported"
        else:
            row["verdict"] = "ok"
        rows[label] = row
    return failures, rows


def read_header_pill(frame) -> dict | None:
    """The header's date pill as the reader sees it: its text and whether it is the amber "Late:" one."""
    try:
        pill = frame.locator(".hdr-pill").first
        if pill.count() == 0:
            return None
        return {"text": " ".join(pill.inner_text(timeout=5_000).split()),
                "late": "hdr-pill-warn" in (pill.get_attribute("class", timeout=5_000) or "")}
    except Exception:  # noqa: BLE001 -- a missing pill is reported as None
        return None


def judge_header_pill(pill: dict | None) -> list[dict]:
    """A "Late:" pill fails: the site is telling every reader a source is past its allowed lag.

    The pill's rule is the site's own (src/ui/components._FRESHNESS_SOURCES: prices and market caps may be
    1 trading day behind, all-time highs 3), so this cannot disagree with what the reader was shown.
    """
    if not pill or not pill.get("late"):
        return []
    return [classify(f"The site's header reads \"{pill.get('text')}\": a source is older than the site "
                     f"allows, and every reader sees that warning.", "DATA")]


def wait_for_deploy(page, served: str | None, why: str, deadline: float,
                    started: float) -> tuple[str | None, str]:
    """Reload until the app serves the triggering commit, or until `deadline` (a perf_counter time).

    Every wait inside a pass is cut to the time left: the readiness poll after the
    reload (at most READY_BUDGET_S) and the telemetry read (at most METRICS_WAIT_S).
    Checking the deadline only at the top of a pass let one pass run about 10 minutes
    against the 300 s DEPLOY_WAIT_S the report names (C12-005). What can still run past
    the deadline is one pass's fixed steps: a reload (its own 120 s timeout), one state
    read and one telemetry read.
    """
    def left() -> float:
        return max(0.0, deadline - time.perf_counter())

    while served and not _serves_expected(served) and left() > 0:
        print(json.dumps({
            "waiting_for_deploy": EXPECTED_SHA[:7],
            "currently_served": served[:7],
            "t_s": round(time.perf_counter() - started, 1),
        }), flush=True)
        time.sleep(min(POLL_S, left()))
        page.reload(wait_until="domcontentloaded", timeout=120_000)
        ready_by = time.perf_counter() + min(READY_BUDGET_S, left())
        while read_state(page)["state"] != "ready" and time.perf_counter() < ready_by:
            time.sleep(min(POLL_S, max(0.0, ready_by - time.perf_counter())))
        served, why = read_revision(page, wait_s=min(METRICS_WAIT_S, left()))
    return served, why


NAV_WAIT_S = 20.0
_NAV_CONTROLS = ('[data-testid="stPageLink"], [data-testid="stTopNavLink"], '
                 '[data-testid="stSidebarNavLink"], [data-testid="stPopover"] button')


def wait_for_navigation(page, frame, budget_s: float = NAV_WAIT_S):
    """The app frame once it shows a navigation control, or the last frame seen.

    Re-acquires the frame on each poll: after a page change Community Cloud can
    replace the app's iframe, and a stale handle reads an empty document.
    """
    deadline = time.perf_counter() + budget_s
    while True:
        try:
            frame = app_frame(page)
            if frame.locator(_NAV_CONTROLS).count() > 0:
                return frame
        except Exception:
            pass
        if time.perf_counter() >= deadline:
            return frame
        page.wait_for_timeout(500)


def app_frame(page):
    """Return the frame that actually hosts the Streamlit app.

    Streamlit Community Cloud serves a wrapper SPA and mounts the app inside a
    nested iframe. Querying only the top-level frame finds an empty body no
    matter how long you wait, which is exactly how a healthy app gets
    misreported as "never rendered".
    """
    for frame in page.frames:
        try:
            if frame.locator('[data-testid="stApp"]').count() > 0:
                return frame
        except Exception:
            continue
    # Fall back to the largest non-blank frame, then the main frame. Only
    # frames on the app's own host: Community Cloud also embeds a
    # statuspage.io widget, and on 2026-09-26 this fallback returned it, so
    # the ticker probe searched the status widget for tickers.
    app_host = urlparse(page.url).netloc
    for frame in page.frames:
        try:
            if urlparse(frame.url).netloc not in ("", app_host):
                continue
            if frame != page.main_frame and frame.locator("body").inner_text(
                    timeout=2_000).strip():
                return frame
        except Exception:
            continue
    return page.main_frame


def judge_data_source(facts: dict | None) -> tuple[str, list[dict]]:
    """Where the live app's files came from, read from its telemetry facts (S310 F32, audit U13-04). Reported, not
    failed, for now: no run has yet printed the live values, and a file served from the release by design would turn
    every run red in launch week. Once a week of runs shows R2 for every file, return the failure below.

    QA read the footer's "Data from:" line, which the owner had removed (#764, 3 Dec 2026): every run waited ~20 s
    and printed "not shown", so a site serving the release files while R2 could not be reached passed. The app
    records, for each file it reads, `source_<label>` ("r2" or "release", app_source.record) and, for each R2 fetch,
    `r2_<label>` ("ok", "not_configured" or the exception's name). `facts` is None when the page showed no telemetry
    in SOURCE_WAIT_S: another answer than a page that recorded nothing."""
    if facts is None:
        return f"not read (no telemetry on the page in {SOURCE_WAIT_S} s)", []
    sources = {k[len("source_"):]: v for k, v in facts.items() if k.startswith("source_")}
    r2 = {k[len("r2_"):]: v for k, v in facts.items()
          if k.startswith("r2_") and not k.endswith(("_as_of", "_s")) and v != "ok"}
    if not sources:
        return "not read (the app recorded no source)", []
    backup = sorted(label for label, where in sources.items() if where != "r2")
    if not backup:
        return f"R2 ({len(sources)} files)", []
    why = ", ".join(f"{label}: {r2[label]}" for label in backup if label in r2)
    line = f"the backup copy for {', '.join(backup)}" + (f" (R2 {why})" if why else "") + f", R2 for {len(sources) - len(backup)}"
    # Report-only (see the docstring); the failure to return once the live values are known:
    # classify(f"The live site serves {line}: its pages read the release and committed files, which the footer calls
    # the backup copy.", "INFRASTRUCTURE")
    return line, []


def read_state(page) -> dict:
    """Classify what the browser is ACTUALLY showing right now."""
    frame = app_frame(page)
    frames_info = [f.url[:120] for f in page.frames]
    try:
        body = frame.locator("body").inner_text(timeout=10_000)
    except Exception as exc:
        return {"state": "dom_unreadable", "detail": str(exc)[:200],
                "frames": frames_info, "body": ""}

    def count(sel: str) -> int:
        try:
            return frame.locator(sel).count()
        except Exception:
            return 0

    st_exception = count('[data-testid="stException"]')
    # The app's own navigation, whichever primitive renders it. It moved from
    # `st.tabs` to `st.navigation(position="top")` so that only the active page
    # executes; readiness means "the app's nav is on screen", not "stTabs
    # exists". Both are accepted so this classifier survives the migration in
    # either direction.
    st_tabs = nav_count(frame)
    st_spinner = count('[data-testid="stSpinner"]')
    st_app = count('[data-testid="stApp"]')

    info = {
        "body_len": len(body),
        "stApp": st_app, "stNav": st_tabs,
        # Only when the nav is missing: say what IS there.
        **({"nav_dom": nav_diagnostics(frame)} if not st_tabs and st_app else {}),
        "stSpinner": st_spinner, "stException": st_exception,
        "n_frames": len(page.frames),
        "frames": frames_info,
        "body_head": body[:300].replace("\n", " | "),
    }

    # Only the WRAPPER can be in a cloud state. If Streamlit has rendered the
    # app's navigation then we are looking at the application itself, and any
    # resemblance to wrapper text is the app's own content -- belt and braces
    # alongside the phrase list above.
    if not st_tabs:
        for label, needles in CLOUD_STATES.items():
            if any(n.lower() in body.lower() for n in needles):
                return {"state": f"cloud_{label}", **info}

    if st_exception:
        return {"state": "app_exception", **info}
    # Either spelling: the app said "initialize" until 12 Oct 2026. Its message is now "Prices could not be
    # loaded just now" (app.py), which read as "unknown" and was reported as a QA fault after the full wait
    # (S264 C01-032: a failed Nifty 750 load now shows that message rather than an exception box).
    if any(n in body for n in ("Failed to initialise market data", "Failed to initialize market data",
                               "Prices could not be loaded just now")):
        return {"state": "app_data_init_failed", **info}
    if st_tabs:
        return {"state": "ready", **info}
    if st_spinner or "Loading market data" in body:
        return {"state": "pipeline_running", **info}
    # Current production uses a keyed custom navigation container whose page-link
    # DOM can be absent from the frame inspected by the probe even though the
    # application itself is fully rendered. The stable application shell markers
    # below are emitted by the live Screener page; use them as a readiness proof
    # only when Streamlit has mounted the app, no spinner is active, and no
    # exception/data-init failure was detected above.
    if st_app and "Universe:" in body and "NIFTY" in body:
        return {"state": "ready", **info}
    if st_app and len(body.strip()) == 0:
        return {"state": "app_shell_blank", **info}
    return {"state": "unknown", **info}


def first_load_over(state: str) -> bool:
    """The first visit has reached an end: the app is ready or broken, or Streamlit Cloud is in a state of its own."""
    return state in ("ready", "app_exception", "app_data_init_failed") or state.startswith("cloud_")


# Stamped by the browser itself, in every frame, as the DOM changes: when the app mounted, when its menu
# showed, and when its run last finished. A state read from Python can take many seconds while the app is
# still drawing (one took about 18 s on 18 Dec 2026), so polling alone cannot time the first visit to the second.
FIRST_LOAD_MARKS_JS = """
(() => {
  if (window.__qaFirstLoad) return;
  const marks = window.__qaFirstLoad = {};
  const now = () => performance.timeOrigin + performance.now();
  const NAV = %s;
  const check = () => {
    const app = document.querySelector('[data-testid="stApp"]');
    if (!app) return;
    if (marks.app == null) marks.app = now();
    if (marks.menu == null && document.querySelector(NAV)) marks.menu = now();
    const run = app.getAttribute('data-test-script-state');
    if (run === 'notRunning') {
      if (marks.ran && marks.idle == null) marks.idle = now();
    } else {
      if (run === 'running') marks.ran = true;
      marks.idle = null;
    }
  };
  new MutationObserver(check).observe(document, {subtree: true, childList: true, attributes: true,
                                                attributeFilter: ['data-test-script-state']});
})();
""" % json.dumps(", ".join(NAV_CONTAINERS))


def read_first_load_marks(page, started_epoch: float) -> dict:
    """The first visit's moments as the browser stamped them, in seconds from the visit's start (time.time()
    at the goto): the app mounted (app_s), its menu showed (menu_s), the page under the menu was drawn
    (drawn_s: the start of the run's last finish). {} when the app's frame holds no marks."""
    try:
        marks = app_frame(page).evaluate("() => window.__qaFirstLoad || null")
    except Exception:
        return {}
    out = {}
    for key, name in (("app", "app_s"), ("menu", "menu_s"), ("idle", "drawn_s")):
        value = (marks or {}).get(key)
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            out[name] = round(value / 1000 - started_epoch, 1)
    return out


def poll_first_load(page, started: float, budget_s: float = READY_BUDGET_S, poll_s: float = FIRST_LOAD_POLL_S,
                    keep_every_s: float = POLL_S) -> tuple[dict, list[dict]]:
    """Read the app's state every `poll_s` until the first visit is over or `budget_s` is spent.

    Returns the last state and the samples kept: each change of state, one every `keep_every_s` while a
    state holds, and the last read. Keeping every read would make the log ten times longer during a slow
    cold start and tell nothing more. It stops at the first end state, ready or broken, rather than waiting
    out the clock on a single selector.
    """
    timeline: list[dict] = []
    state: dict = {"state": "not_started"}
    sample: dict | None = None
    kept_at, kept_state = None, None
    deadline = time.perf_counter() + budget_s
    while time.perf_counter() < deadline:
        state = read_state(page)
        now = time.perf_counter()
        sample = {"t_s": round(now - started, 1), **state}
        over = first_load_over(state["state"])
        if over or state["state"] != kept_state or kept_at is None or now - kept_at >= keep_every_s:
            timeline.append(sample)
            print(json.dumps({k: v for k, v in sample.items() if k != "body"})[:500], flush=True)
            kept_at, kept_state = now, state["state"]
        if over:
            break
        time.sleep(min(poll_s, max(0.0, deadline - time.perf_counter())))
    if sample is not None and (not timeline or timeline[-1] is not sample):
        timeline.append(sample)
    return state, timeline


# The app's facts on its shared price frames (src/loaders/shared_prices.py, S304 A) and daily history
# (src/loaders/daily_history_store.py, S304 B). A process notes them when it resolves the frames, which is
# on the first visit after a cache drop, so they describe that visit, not necessarily this run's.
PRICE_FRAME_FACTS = ("resolved_prices_disk", "resolved_prices_s", "daily_history_published")


def price_frames_line(report: dict) -> str:
    """"hit in 0.4s (first visit after the last cache drop)": S304 A's reading, from the page's telemetry."""
    secs = report.get("resolved_prices_s")
    return (f"{report.get('resolved_prices_disk')}" + (f" in {secs}s" if secs is not None else "")
            + " (first visit after the last cache drop)")


def first_load_line(report: dict) -> str:
    """The first visit's times as the verdict prints them: when the menu showed and when the page under it
    was drawn (its run finished and stayed finished), and on which build, when QA then waited for another.
    The browser's own stamps (report["first_load"]) where it has them; else the times Python read."""
    marks = report.get("first_load") or {}
    ready = marks.get("menu_s", report.get("ready_after_s"))
    drawn = marks.get("drawn_s", report.get("first_page_drawn_s"))
    why = report.get("first_page_drawn_why")
    if drawn is not None:
        page_part = f"page drawn {drawn:.1f}s"
    elif why == RUN_NEVER_SEEN:
        page_part = "page already drawn at the first read"
    elif why:
        page_part = f"page not drawn {PAGE_TIMEOUT_S:.0f}s after the menu"
    else:
        page_part = "page not timed"
    line = f"menu {ready:.1f}s, {page_part}"
    first, served = report.get("first_load_revision"), report.get("served_revision")
    if first and served and first != served:
        line += f" (timed on {first}; QA then waited for {served})"
    return line



DEEP_LINK_SYMBOL = os.getenv("UMIYA_DEEP_LINK_SYMBOL", "WELCORP")


def audit_nav_styling(frame) -> dict:
    """Is the navigation CSS actually reaching the browser?

    The nav is styled by class (`.st-key-app_nav`), which depends on Streamlit
    emitting an `st-key-` class for a keyed container and on the app's
    stylesheet being injected before the row renders. Both are true in theory.
    This app has spent a day proving that theory and the deployed DOM are
    different questions, so read the COMPUTED style off a real nav link.

    Reports rather than asserts exact pixels: the values are design choices and
    will change. What it catches is the stylesheet not applying at all, which
    is the failure that looks identical to "you are on an older build".
    """
    out: dict = {}
    try:
        row = frame.locator('[class*="st-key-app_nav"]').first
        out["nav_row_present"] = bool(row.count())
        # The links are not inside the header row. The ☰ popover renders its
        # body in a floating overlay elsewhere in the document, and only while
        # it is open -- so this looked inside the row, found nothing on every
        # run, and reported "no page link" instead of ever measuring the CSS.
        opened = _open_custom_popover(frame)
        link = frame.locator(
            '[data-testid="stPopoverBody"] [data-testid="stPageLink"] a').first
        if not link.count():
            out["error"] = (
                "no page link in the navigation menu"
                + ("" if opened else " (the menu did not open)"))
            return out
        out.update(link.evaluate(
            "el => { const s = getComputedStyle(el); return {"
            "  font_size: s.fontSize, font_weight: s.fontWeight,"
            "  color: s.color, background: s.backgroundColor,"
            "  border_radius: s.borderRadius, height: s.height }; }"))
        active = frame.locator(
            '[data-testid="stPopoverBody"] [class*="st-key-navon_"] '
            '[data-testid="stPageLink"] a').first
        out["active_marked"] = bool(active.count())
        if active.count():
            out["active_color"] = active.evaluate(
                "el => getComputedStyle(el).color")
        # theme.py sets the menu links to 13px; the browser default is ~16px.
        # If this reads like the default, the stylesheet is not applying.
        out["css_applied"] = out.get("font_size", "") not in ("", "16px")
        # How much of the screen the menu eats before any content. It shipped
        # as a six-row ~500px block on a phone because each per-item container
        # defaulted to width="stretch"; a number makes that a measurement
        # rather than an impression.
        box = row.bounding_box()
        if box:
            out["row_height_px"] = round(box["height"])
            out["row_width_px"] = round(box["width"])
            vp = frame.page.viewport_size if hasattr(frame, "page") else None
            if vp and vp.get("height"):
                out["row_pct_of_viewport"] = round(
                    100 * box["height"] / vp["height"])
    except Exception as exc:
        out["error"] = f"{type(exc).__name__}: {exc}"[:180]
    finally:
        _close_custom_popover(frame)
    return out


def judge_nav_styling(ev: dict) -> list:
    """Failures for the navigation stylesheet check.

    `css_applied` is set only once a menu link was measured; an audit that stopped before that
    (the menu did not open, no link in it, an exception) used to pass silently (S264 C12-003).
    Without a reading it is the app's when the nav row rendered, else the harness's.
    """
    if ev.get("css_applied") is False:
        return [classify(f"The navigation stylesheet is not applying: {ev}", "APPLICATION")]
    if "css_applied" not in ev and ev.get("error"):
        return [classify(f"The navigation stylesheet could not be measured: {ev['error']} "
                         f"(nav row present: {ev.get('nav_row_present')})",
                         "APPLICATION" if ev.get("nav_row_present") else "QA")]
    return []


def audit_stock_link_navigation(page) -> dict:
    """Where clicking a ticker actually lands, and what the trip costs.

    The screener table is a sandboxed component iframe with no
    allow-top-navigation, so it cannot navigate the page around it; the app
    injects a script into `window.parent` to do it instead (src/ui/theme.py).
    `window.parent` is the Streamlit app document, mounted by Community Cloud
    at /~/+/, which is why a ticker click leaves `/~/+/?stock=SYM` in the
    address bar.

    Whether pointing that at `window.top` would help depends on two things
    nobody should guess at: whether the app document IS the top document, and
    whether navigating the top costs a full wrapper reload on every click. This
    measures both instead of arguing about them.
    """
    out: dict = {}
    # Go to the Screener first. The previous run measured nothing because the
    # config audit had left the browser on Configuration, where there are no
    # tickers to click -- the probe reported "no ticker link found" and the
    # cost question went unanswered for a round.
    frame = app_frame(page)
    try:
        open_page(frame, "Screener", page)
        settle_after_nav(page, frame)
        frame = app_frame(page)
    except Exception as exc:
        out["navigate_to_screener"] = f"{type(exc).__name__}: {exc}"[:140]
    try:
        out["frame_shape"] = frame.evaluate("""() => ({
            self_url: location.href,
            is_top_document: window === window.top,
            parent_url: (() => { try { return parent.location.href; }
                                 catch (e) { return 'blocked:' + e.name; } })(),
            top_url: (() => { try { return top.location.href; }
                              catch (e) { return 'blocked:' + e.name; } })()
        })""")
    except Exception as exc:
        out["frame_shape"] = {"error": f"{type(exc).__name__}: {exc}"[:140]}

    # Ticker links come in two shapes, and they navigate differently:
    #
    #   Screener table  <a data-stock=...> (and the whole <tr data-stock>)
    #               inside a SANDBOXED COMPONENT IFRAME; the click is
    #               intercepted and a script injected into window.parent
    #               (src/ui/screener_table.py, all three column sets)
    #   Plain links <a href="?stock=..." target="_self"> in the app document:
    #               Top 50 this month, peers on the stock page, sector leaders
    #
    # The card view that used to be the default is gone; `a.sq-sym` stays in
    # the selector list below only so an older deployment still measures.
    # Record which shape was found and in which frame, because the fix for
    # the ugly URL differs between them.
    link = None
    for _attempt in range(10):  # the Screener may still be rendering
        link = _find_ticker_link(page, out)
        if link is not None:
            break
        page.wait_for_timeout(2_000)
    if link is None:
        out["click"] = {
            "error": "no ticker link found",
            "frames": [f.url[:100] for f in page.frames],
        }
        return out
    return _click_ticker(page, link, out)


def _find_ticker_link(page, out: dict):
    for selector in ("a[data-stock]", "a.sq-sym", 'a[href*="stock="]'):
        for f in page.frames:
            try:
                # The first match can be hidden (a collapsed layout) or sit under
                # Cloud's "Manage app" overlay: on 2026-09-26 a click on it timed
                # out after 15s. Take the first one that is actually visible.
                matches = f.locator(selector)
                candidate = None
                for i in range(min(matches.count(), 20)):
                    if matches.nth(i).is_visible():
                        candidate = matches.nth(i)
                        break
                if candidate is not None:
                    out["link_found"] = {
                        "selector": selector,
                        "frame_url": f.url[:120],
                        "in_component_iframe": f.url.startswith("about:"),
                        "href": candidate.get_attribute("href"),
                        "target": candidate.get_attribute("target"),
                    }
                    return candidate
            except Exception:
                continue
    return None


def _click_ticker(page, link, out: dict) -> dict:
    try:
        symbol = link.get_attribute("data-stock") or (link.inner_text() or "").strip()
        before = page.url
        started = time.perf_counter()
        try:
            link.scroll_into_view_if_needed(timeout=5_000)
            link.click(timeout=15_000)
            out["clicked_via"] = "pointer"
        except Exception:
            # Still the browser following the anchor, just without the
            # pointer hit-test that an overlay can intercept.
            link.evaluate("el => el.click()")
            out["clicked_via"] = "script"
        # Wait for the CHANGE, not for readiness. The app is already "ready"
        # when the click happens, so a readiness loop exits on its first
        # iteration and reports whatever was on screen 0.1s later -- which is
        # how this measurement first concluded a ticker click does nothing.
        # Stop when the stock page appears (or the app throws), not when the
        # URL moves: the click reloads the app's frame, the address bar moves
        # first, and stopping there read the old page on all 12 runs on main
        # to 2 Dec 2026 (URL at ~1.3 s, the stock page drawn after it; live,
        # URL 2.5 s, page 3.0 s), which passed only because nothing judged it.
        state: dict = {}
        url_moved_s = None
        deadline = time.monotonic() + TICKER_CLICK_WAIT_S
        while time.monotonic() < deadline:
            state = read_state(page)
            if state.get("state") == "app_exception":
                break
            if url_moved_s is None and page.url != before:
                url_moved_s = round(time.perf_counter() - started, 1)
            try:
                if "Back to screener" in app_frame(page).locator(
                        "body").inner_text(timeout=5_000):
                    break
            except Exception:
                pass
            page.wait_for_timeout(1_000)
        elapsed = round(time.perf_counter() - started, 1)
        # The address bar follows the app's frame through src/ui/host_history.py
        # (S236 F16; the stock page's own write until then): give it a moment.
        for _ in range(10):
            if "stock=" in page.url:
                break
            page.wait_for_timeout(500)
        try:
            body = app_frame(page).locator("body").inner_text(timeout=10_000)
        except Exception:
            body = ""
        out["click"] = {
            "symbol": symbol,
            "from": before[:120],
            "to": page.url[:120],
            "seconds": elapsed,
            "url_moved_s": url_moved_s,
            "state": state.get("state"),
            "reached_stock_page": "Back to screener" in body,
        }
        if out["click"]["reached_stock_page"]:
            out["back"] = _press_back(page)
    except Exception as exc:
        out["click"] = {"error": f"{type(exc).__name__}: {exc}"[:180]}
    return out


def _press_back(page) -> dict:
    """One press of the browser's Back after the ticker click (S236 F16).

    streamlit.app's page added a dead history entry for each step, and the first Back landed on it: the app's
    frame stayed on the stock page. src/ui/host_history.py turns those pushes into replaces, so one Back must
    now take the frame off the stock page, and the address bar must lose ?stock= (a refresh would reopen it).
    """
    started = time.perf_counter()
    try:
        page.evaluate("() => history.back()")
    except Exception as exc:
        return {"error": f"{type(exc).__name__}: {exc}"[:180]}
    left, frame_url = False, ""
    deadline = time.monotonic() + BACK_WAIT_S
    while time.monotonic() < deadline:
        page.wait_for_timeout(1_000)
        try:
            frame = app_frame(page)
            frame_url = frame.url
            # The app's own frame, drawn, off the stock page: the wrapper's frame or a frame still loading is not it.
            if frame.locator('[data-testid="stApp"]').count() == 0 or "stock=" in frame_url:
                continue
            if "Back to screener" not in frame.locator("body").inner_text(timeout=5_000):
                left = True
                break
        except Exception:
            continue
    for _ in range(10):   # the bridge copies the frame's query 0, 1 and 3 s after the page draws
        if "stock=" not in page.url:
            break
        page.wait_for_timeout(500)
    return {"left_stock_page": left, "seconds": round(time.perf_counter() - started, 1),
            "frame": frame_url[:120], "to": page.url[:120]}


DEEP_LINK_DRAW_S = 30   # how long a deep link's page may take to draw once the app's menu shows


def body_once_drawn(page, wanted: str, budget_s: float = DEEP_LINK_DRAW_S) -> str:
    """The app frame's text once `wanted` shows, or once the app's run has finished and stayed finished.

    read_state calls the app "ready" as soon as its menu is on screen, and the menu draws before the page
    under it. A stock link read at that moment missed a stock page that came a second later: QA
    49219024374 (14 Dec 2026, Streamlit 1.67.0) and 50204886556 (18 Dec, 1.68.0) read "no stock page",
    while nine tries by hand on 18 Dec all reached it, in 4 to 12 s.
    """
    deadline = time.monotonic() + budget_s
    quiet, body = 0, ""
    while True:
        frame = app_frame(page)
        try:
            body = frame.locator("body").inner_text(timeout=10_000)
        except Exception:
            body = ""
        if wanted in body or time.monotonic() >= deadline:
            return body
        try:
            run = frame.get_attribute('[data-testid="stApp"]', "data-test-script-state", timeout=2_000)
        except Exception:
            run = None
        quiet = quiet + 1 if run == "notRunning" else 0
        if quiet >= 4:   # finished, and still finished 1.5 s later: nothing more is coming
            return body
        page.wait_for_timeout(500)


def audit_deep_links(page) -> dict:
    """Which shareable URL forms actually reach the app.

    The app's own links are RELATIVE -- `?stock=SYM` -- so they resolve against
    whatever path the app process is mounted at. On Streamlit Community Cloud
    that is `/~/+/`, which is why a reader who opens a stock ends up with
    `paresh.streamlit.app/~/+/?stock=WELCORP` in the address bar rather than
    something they would want to send anyone.

    Whether the SHORT form reaches the same place is a property of the host's
    wrapper, not of this repository, so it is measured here instead of assumed.
    Deep links are how a reader shares a stock, and nothing tested them against
    production until now.
    """
    forms = {
        "short_query": f"{URL}?stock={DEEP_LINK_SYMBOL}",
        "mounted_query": f"{URL}~/+/?stock={DEEP_LINK_SYMBOL}",
        "short_page": f"{URL}configuration",
        "mounted_page": f"{URL}~/+/configuration",
    }
    out: dict = {}
    for label, target in forms.items():
        try:
            page.goto(target, wait_until="domcontentloaded", timeout=90_000)
            state: dict = {}
            deadline = time.monotonic() + 120
            while time.monotonic() < deadline:
                state = read_state(page)
                if state.get("state") in ("ready", "app_exception"):
                    break
                page.wait_for_timeout(2_000)
            body = body_once_drawn(page, "Back to screener")
            out[label] = {
                "final_url": page.url[:160],
                "state": state.get("state"),
                "reached_stock_page": "Back to screener" in body,
                "symbol_shown": DEEP_LINK_SYMBOL in body,
            }
        except Exception as exc:
            out[label] = {"error": f"{type(exc).__name__}: {exc}"[:180]}
    return out


def settle_after_nav(page, frame, budget_ms: int = 12_000) -> float:
    """Wait for the page's script run to finish, not for a fixed interval.

    Under `st.navigation` a page change runs a fresh script on the server, so
    the DOM is not already present behind a CSS toggle the way `st.tabs` left
    it. A constant sleep has to be sized for the slowest page (the backtest) and
    is then wasted on every fast one -- eleven pages times eight viewports, so
    every needless second costs a minute and a half of wall clock.

    Returns the seconds actually waited, so the walk can report where its time
    went instead of leaving that to be guessed from a timeout.
    """
    started = time.perf_counter()
    deadline = started + budget_ms / 1000.0
    settled_for = 0.0
    while time.perf_counter() < deadline:
        try:
            busy = frame.locator('[data-testid="stSpinner"]').count()
        except Exception:
            busy = 0
        if busy:
            settled_for = 0.0
        else:
            settled_for += 0.15
            if settled_for >= 0.45:
                break
        page.wait_for_timeout(150)
    return round(time.perf_counter() - started, 2)


SECTION_CONTROL_WAIT_MS = 20_000
# Configuration's sections, by the names this probe has always used, to the
# anchors of the one-page layout's index links.
SECTION_ANCHORS = {
    "Data & Sync": "cfg-universe",
    "Momentum Signal": "cfg-score",
    "Buy and sell rules": "cfg-rules",
    "Portfolio Risk": "cfg-limits",
    "Data Health": "cfg-health",
}


RESET_BUTTON_WAIT_MS = 10_000


def _find_reset_button(page, frame, wait_ms: int = RESET_BUTTON_WAIT_MS):
    """Configuration's "Reset to defaults" button, waiting for it to render.

    Looked once, with no wait, until 5 Dec: main's run 47450246445 (c59be16, a
    docs-only merge) reported "reset button not found" on both viewports while
    its pages loaded slowly (Portfolio 8.8 s against 5.0 s), and the re-run of
    the same deploy found and clicked it. The button sits below the weight bar,
    so it can arrive after the sliders a snapshot has already read.

    Returns the locator, or None once `wait_ms` has passed without it.
    """
    waited = 0
    while True:
        try:
            btn = frame.get_by_role(
                "button", name=re.compile("Reset to defaults")).first
            if btn.count():
                return btn
        except Exception:
            pass  # re-rendering under us; look again
        if waited >= wait_ms:
            return None
        page.wait_for_timeout(500)
        waited += 500


def _find_section_control(page, frame, section: str,
                          wait_ms: int = SECTION_CONTROL_WAIT_MS, refind=None):
    """The Configuration left-nav control for `section`, waiting for it to render.

    Looked once, 1.8 s after open_page, until run 580: on mobile open_page is
    a full reload of the route, the page was still rendering, and a healthy
    panel was reported as "Momentum Signal: no control found".

    `refind` (the app frame now, e.g. `lambda: app_frame(page)`) is asked on
    each look, as `wait_for_navigation` does: Community Cloud can replace the
    app's iframe after a page change, and a stale handle reads an empty
    document for the whole wait. Main's run 47808248204 (7 Dec, f0f22a3, the
    first run after a deploy) read "no control found" and no sliders on
    desktop_1280x800 after 20 s; its re-run on the same deploy reached the
    panel, and a cold load of the live page showed it within 11 s.

    Returns (locator, "label" | "role") or (None, "none") once `wait_ms` has
    passed without either appearing.
    """
    waited = 0
    while True:
        if refind is not None:
            try:
                frame = refind() or frame
            except Exception:
                pass  # no frame to hand yet; keep the last one
        try:
            # One page since the redesign: every section is always rendered,
            # and the index at the top links to each. Following the link is
            # the reader's motion, and proves the section is on the page.
            anchor = SECTION_ANCHORS.get(section)
            if anchor:
                link = frame.locator(f'.cfg-index a[href="#{anchor}"]').first
                if link.count():
                    return link, "label"
            # The earlier tabbed layout, kept so the probe can still read a
            # deploy that predates it.
            grp = frame.locator('[data-testid="stRadio"]').filter(
                has_text="Momentum Signal")
            if grp.count():
                lab = grp.first.locator("label").filter(has_text=section).first
                if lab.count():
                    return lab, "label"
            opt = frame.get_by_role(
                "radio", name=re.compile(re.escape(section))).first
            if opt.count():
                return opt, "role"
        except Exception:
            pass  # re-rendering under us; look again
        if waited >= wait_ms:
            return None, "none"
        page.wait_for_timeout(500)
        waited += 500


def slider_reading(lines: list[str], label: str, track: list[str]) -> str:
    """The thumb's text from a slider's widget text, for when its thumb test id is not found ("" = unread).

    The widget prints its label, the thumb's value and the track's min and max (Streamlit 1.67: label, value,
    min, max). The fallback took "the second line", which is the min once Streamlit puts the track first
    (S264 C12-006). This drops the label and one copy each of the track's lines (`track`, read from
    stSliderTickBar) and returns the one line left. Anything else stays unread rather than guessed: an unread
    track with min and max still in the text, or a range slider's two thumbs.
    """
    rest = list(lines)
    for known in ([label] if label else []) + list(track):
        if known in rest:
            rest.remove(known)
    return rest[0] if len(rest) == 1 else ""


def audit_configuration(page, frame) -> dict:
    """Read the momentum weight panel off the LIVE app, and try to repair it.

    Run 295 reproduced the report at last, on desktop_1280x800:

        sliders  1M=0.00 3M=0.00 6M=0.00 9M=0.00 12M=0.00
        pill     10% 30% 30% 20% 10%

    So session state is NOT zeroed -- the pill is computed from it six lines
    above the sliders and reads correctly -- yet the sliders render at their
    minimum. That is the signature of session state not reaching the widget,
    and four local environments render it correctly, so keep measuring rather
    than guessing: record which nav clicks land, what the build chip says, one
    slider's markup verbatim, and what the panel's own "Reset to defaults"
    button does, which writes the five keys unconditionally.

    Returns evidence. Judging it is the caller's job.
    """
    out: dict = {"panel_reached": False, "nav_trace": []}
    # The page was just chosen from the ☰ menu. A menu still open now is one
    # the reader has to dismiss by hand, covering part of the page.
    #
    # Judged after the page's run has had time to finish: Streamlit keeps the
    # previous page's elements, the old menu included, on screen until the new
    # run completes, so a check the moment the Configuration panel appears
    # caught that old menu mid-run (runs on 9e64c72 and 7a4de54, with no
    # header change behind either). A menu the reader must close by hand is
    # one still open once the run is over; that is what fails.
    #
    # "Once the run is over" is read from Streamlit's own running indicator,
    # not a fixed wait: minutes after a deploy a cold page run takes longer
    # than MENU_CLOSE_WAIT_MS (run on 2ae8c88: Portfolio and Breadth took 16s
    # in the same pass, and Configuration's menu was judged mid-run).
    try:
        body = frame.locator('[data-testid="stPopoverBody"]').first
        running = frame.locator('[data-testid="stStatusWidget"]')
        open_ms = run_ms = 0
        while run_ms <= MENU_RUN_WAIT_MS and running.count():
            page.wait_for_timeout(500)
            run_ms += 500
        while open_ms <= MENU_CLOSE_WAIT_MS and body.count() and body.is_visible():
            page.wait_for_timeout(500)
            open_ms += 500
        out["menu_open_after_nav"] = bool(body.count() and body.is_visible())
        out["menu_closed_after_ms"] = open_ms
        out["page_run_ms"] = run_ms
    except Exception:
        out["menu_open_after_nav"] = None

    def slider_values() -> dict:
        """Label -> displayed value, from Streamlit's own thumb readout.

        Read the thumb by its test id rather than by position in the widget's
        text: the track also prints its min and max, and a parser that trusts
        "the second line" would report the range instead of the value the
        moment Streamlit reorders that markup -- reading 0.00 for a healthy
        slider, which is the very symptom under investigation. Without the
        thumb's test id, slider_reading takes the line left once the label and
        the track's own min and max are set aside, or leaves the slider unread.

        Every read is individually guarded. Streamlit re-renders while this
        runs, so a handle resolved a moment ago can be detached by the time it
        is read; run 295 lost the whole mobile viewport to one such timeout.
        One unreadable slider must cost one slider.
        """
        vals: dict = {}
        items = frame.locator('[data-testid="stSlider"]')
        try:
            n = items.count()
        except Exception:
            return vals
        for i in range(n):
            try:
                node = items.nth(i)
                try:
                    label = node.locator(
                        '[data-testid="stWidgetLabel"]'
                    ).first.inner_text(timeout=2_000).strip()
                except Exception:
                    label = ""
                raw = ""
                thumb = node.locator('[data-testid="stSliderThumbValue"]').first
                if thumb.count():
                    raw = thumb.inner_text(timeout=2_000).strip()
                if not label or not raw:
                    lines = [ln.strip() for ln in
                             node.inner_text(timeout=2_000).splitlines() if ln.strip()]
                    if not label and lines:
                        label = lines[0]
                    if not raw:
                        bar = node.locator('[data-testid="stSliderTickBar"]').first
                        track = [ln.strip() for ln in bar.inner_text(timeout=2_000).splitlines()
                                 if ln.strip()] if bar.count() else []
                        raw = slider_reading(lines, label, track)
                m = re.search(r"-?\d+(?:\.\d+)?", raw)
                if label and m:
                    vals[label] = float(m.group())
            except Exception:
                continue
        return vals

    def pill_percentages():
        """The normalised vector the panel CLAIMS, parsed from its own pill."""
        try:
            body = frame.locator("body").inner_text(timeout=10_000)
        except Exception:
            return None
        m = re.search(r"Weight vector:\s*([0-9%·.\s]+)", body)
        if not m:
            return None
        return [float(x) for x in re.findall(r"(\d+(?:\.\d+)?)%", m.group(1))]

    def goto(section: str) -> bool:
        """Select a left-nav section the way a person does: by its label.

        Streamlit renders a radio option as a visually hidden <input> behind a
        styled wrapper, so `get_by_role("radio")` resolves to an element that
        the wrapper divs intercept every pointer event for. Run 294 spent its
        full 20s retry budget on each and reported a timeout instead of an
        answer. Click the label; force-click the input only as a fallback.
        """
        nonlocal frame
        target, how = _find_section_control(page, frame, section,
                                            refind=lambda: app_frame(page))
        frame = app_frame(page)  # the frame the reads below must use
        if target is None:
            out["nav_trace"].append(f"{section}: no control found")
            return False
        for force in (False, True):
            try:
                target.click(timeout=8_000, force=force)
                page.wait_for_timeout(1_500)
                out["nav_trace"].append(
                    f"{section}: clicked via {how}{' (forced)' if force else ''}")
                return True
            except Exception as exc:
                last = f"{type(exc).__name__}"
        out["nav_trace"].append(f"{section}: click failed via {how} ({last})")
        return False

    WEIGHT_LABELS = ("1M", "3M", "6M", "9M", "12M")

    def snapshot() -> dict:
        vals = slider_values()
        return {
            "sliders": vals,
            "weights": {k: vals[k] for k in WEIGHT_LABELS if k in vals},
            "pill": pill_percentages(),
        }

    def on_screen(snap: dict) -> bool:
        return len(snap.get("weights") or {}) >= 3

    # Momentum Signal is not the nav's default section, so the click has to
    # land -- but look anyway before giving up, in case it did and something
    # else went wrong.
    goto("Momentum Signal")
    first = snapshot()
    if not on_screen(first):
        out["error"] = (
            f"lookback sliders not on screen; read {sorted(first.get('sliders') or {})}")
        return out
    out["panel_reached"] = True
    out["initial"] = first

    # What the process says it is running. This was briefly a chip in the
    # Configuration status bar; it is diagnostic plumbing, not something a
    # reader should have to look at, so it lives in the hidden telemetry
    # element that the deploy-correspondence check already reads.
    try:
        # The value is not read; the CALL is what matters. It blocks until the
        # body has text (or raises into the except below), which is what keeps
        # read_telemetry from sampling a frame that has not rendered yet.
        frame.locator("body").inner_text(timeout=10_000)
        tele = read_telemetry(page) or {}
        out["build_chip"] = (tele.get("revision") or "")[:7] or None
        out["streamlit_version"] = tele.get("streamlit_version")
    except Exception:
        out["build_chip"] = None
        out["streamlit_version"] = None

    # One slider's markup verbatim. If the DOM carries a correct aria-valuenow
    # while the thumb prints 0.00, that is a rendering fault; if the markup
    # says zero too, the value never left Python.
    try:
        node = frame.locator('[data-testid="stSlider"]').filter(
            has_text=re.compile(r"^\s*1M\s")).first
        if node.count():
            out["first_weight_slider_html"] = node.evaluate(
                "el => el.outerHTML")[:1200]
    except Exception as exc:
        out["first_weight_slider_html"] = f"unreadable: {type(exc).__name__}"

    # The eviction sequence: Streamlit discards widget state for any key whose
    # widget did not render on the previous run, and these sections render one
    # at a time, so a round trip is precisely the motion said to zero them.
    if goto("Portfolio Risk"):
        out["risk_sliders"] = slider_values()
        if goto("Momentum Signal"):
            after = snapshot()
            if on_screen(after):
                out["after_nav"] = after

    # The unconditional repair. The button overwrites all five keys with plain
    # floats and reruns, so if the sliders still read zero afterwards, no write
    # to session state reaches these widgets at all.
    try:
        btn = _find_reset_button(page, frame)
        if btn is not None:
            btn.click(timeout=8_000)
            page.wait_for_timeout(2_500)
            after = snapshot()
            if on_screen(after):
                out["after_reset"] = after
        else:
            out["after_reset_error"] = "reset button not found"
    except Exception as exc:
        out["after_reset_error"] = f"{type(exc).__name__}: {exc}"

    return out


def _on_configuration(url: str) -> bool:
    """Whether the app frame's address is the Configuration page."""
    try:
        return urlparse(url).path.rstrip("/").endswith("/configuration")
    except Exception:
        return False


def configuration_evidence(page, frame) -> dict:
    """Open Configuration and read its panel; open it once more if the app was on another page.

    Main's run 49839975326 (16 Dec 2026, 9d76117, the first run after a deploy): on desktop_1280x800 no
    Momentum Signal control was found for 20 s, and the screenshot taken after it shows the Dashboard, not
    Configuration. Attempt 2 on the same deploy read the panel, and on the live site a Guide -> Configuration
    click at 1280 px landed on Configuration 3 times out of 3. Run 47808248204 (7 Dec) had the same signature.
    Why the first open was left on another page is not known, so it is recorded, not guessed:
    `first_open_landed_on` is the address the app frame showed, and the page is opened again, once. A panel
    missing while the app IS on Configuration is returned as it is, and still fails.
    """
    open_page(frame, "Configuration", page)
    page.wait_for_timeout(1_800)
    ev = audit_configuration(page, app_frame(page))
    if ev.get("panel_reached"):
        return ev
    try:
        landed = app_frame(page).url
    except Exception:
        landed = ""
    if _on_configuration(landed):
        return ev
    open_page(app_frame(page), "Configuration", page)
    page.wait_for_timeout(1_800)
    again = audit_configuration(page, app_frame(page))
    again["first_open_landed_on"] = landed or "unread"
    again["first_open_error"] = ev.get("error")
    return again


def judge_configuration(name: str, ev: dict) -> list:
    """Turn the Configuration evidence into failures, or nothing."""
    found = []
    if not ev.get("panel_reached"):
        return [classify(
            f"{name}/Configuration: could not reach the Momentum Signal panel "
            f"({ev.get('error', 'unknown')})", "QA")]

    for phase in ("initial", "after_nav", "after_reset"):
        snap = ev.get(phase)
        if not snap:
            continue
        sliders = snap.get("sliders") or {}
        weights = snap.get("weights") or {
            k: v for k, v in sliders.items() if k in ("1M", "3M", "6M", "9M", "12M")}
        if len(weights) != 5:
            found.append(classify(
                f"{name}/Configuration [{phase}]: expected 5 lookback sliders, "
                f"read {sorted(weights)} from {sorted(sliders)}", "QA"))
            continue

        order = ["1M", "3M", "6M", "9M", "12M"]
        shown = [weights[k] for k in order]
        if sum(shown) <= 0:
            extra = ""
            if phase == "after_reset":
                extra = (" -- and this is AFTER the panel's own Reset to "
                         "defaults button wrote all five keys, so no write to "
                         "session state is reaching these widgets")
            found.append(classify(
                f"{name}/Configuration [{phase}]: every lookback slider reads "
                f"{shown} -- a zeroed weight vector cannot rank anything, and "
                f"touching one slider submits the displayed zeros for the rest"
                + extra,
                "APPLICATION"))
            continue

        pill = snap.get("pill")
        if pill is None:
            found.append(classify(
                f"{name}/Configuration [{phase}]: weight-vector pill not found",
                "QA"))
            continue
        if len(pill) != 5:
            found.append(classify(
                f"{name}/Configuration [{phase}]: pill parsed as {pill}", "QA"))
            continue
        tot = sum(shown)
        norm = [100.0 * w / tot for w in shown]
        drift = [abs(a - b) for a, b in zip(norm, pill)]
        # The pill rounds to whole percent, so 1pp of disagreement is rounding.
        if max(drift) > 1.5:
            found.append(classify(
                f"{name}/Configuration [{phase}]: sliders normalise to "
                f"{[round(x) for x in norm]}% but the pill claims {pill}% -- "
                f"the panel disagrees with itself about the live weights",
                "APPLICATION"))

    # menu_open_after_nav stays in the report but no longer fails the run:
    # on the 390x844 viewport it read "still open" on every run from 2 Oct
    # while the menu closes in real use -- a headless timing artefact of the
    # capture, not the app (owner, 2026-10-03: "in real no issue, close it").
    # The reset is the check that proves writes reach the widgets. Failing to
    # click it used to be printed and then passed (run 570, desktop).
    if ev.get("after_reset_error"):
        found.append(classify(
            f"{name}/Configuration: Reset to defaults could not be exercised: "
            f"{str(ev['after_reset_error']).splitlines()[0][:160]}", "QA"))

    before = (ev.get("initial") or {}).get("sliders")
    after = (ev.get("after_nav") or {}).get("sliders")
    if before and after and before != after:
        found.append(classify(
            f"{name}/Configuration: navigating away and back changed the "
            f"sliders from {before} to {after}", "APPLICATION"))
    return found


# ── Load time per page (S193 L, owner 23 Nov 2026: "With your recommendation") ─────────────
# Budgets in seconds, by the owner's rule ("budgets set from those numbers"): the slowest warm reading x 1.5,
# rounded up to 0.5 s, taking the larger of the local bench and the first live reading (24 Nov 2026; the live
# site was slower on 9 of 10 pages; docs/archive/S193_ITEM_L_2026-11-24.md). Decided by rule, owner to confirm.
# A page over its budget on two runs in a row fails the run; once is a warning, since one slow reading on a
# shared container is not a regression.
# Backtest 17 -> 31 s (24 Nov): the first live reading (11.3 s) was thin; three later ones read 18.0-20.5 s
# (runs 45263044274, 45271454528 and three new sessions), so the same rule on 20.5 s. Why live never warms: S220.
# Reset 1 Dec 2026 by the owner's rule (24 Nov): each page's slowest reading over the past week's
# Production QA runs x 1.5, rounded up to 0.5 s (69 runs, 45336147105 to 46582291627, TODO S193 L).
# Backtest is kept until S220 is fixed (parked to 2 Feb 2027).
# Owner, 1 Dec 2026 ("With your recommendation"): the 95th-percentile reading of those 69 runs x 1.5 instead
# of the slowest, so one slow reading just after a deploy (Portfolio 13.0 s, usually 4.4 s) does not set the budget.
PAGE_BUDGETS_S = {
    "Dashboard": ("", 6.0), "Portfolio": ("portfolio", 11.0), "Actions": ("actions", 5.0),
    "Sectors": ("sectors", 14.0), "Watchlist": ("watchlist", 3.5), "Market": ("market", 11.0),
    "Indices": ("indices", 6.0), "Backtest": ("backtest", 31.0), "Guide": ("guide", 3.5),
    "Stock": ("?stock=RELIANCE", 5.0),
}
# The bench's rule (scripts/audit_page_bench.py): from the address opened to the moment
# Streamlit's run is over and stays over for SETTLE_S.
PAGE_SETTLE_S = 1.5
PAGE_TIMEOUT_S = 90.0
# The previous run's readings. Nothing in the repository or on R2 holds them: the workflow
# restores this file from the GitHub Actions cache before the run and saves it after, and the
# only reader is the next Production QA run (CLAUDE.md: name who reads it).
PAGE_TIMES_FILE = Path(os.getenv("UMIYA_QA_PAGE_TIMES", ".qa_page_times/page_times.json"))
# "0" records and warns without failing. Default on, as the owner decided; the first live readings
# (23 Nov 2026, from a cloud session, not a GitHub runner) were over budget on 9 of 10 pages, which
# is in TODO S193 (L) for the owner, not loosened here.
PAGE_TIMES_ENFORCE = os.getenv("UMIYA_PAGE_TIMES_ENFORCE", "1") != "0"


# Why a page has no reading (S264 C12-004): only "timeout" is the app's; the others are the harness's.
TIMEOUT, RUN_NEVER_SEEN = "timeout", "run never seen"
PAGE_TIME_WHY: dict[str, str] = {}   # filled by measure_page_loads, for the pages without a reading
LAST_CACHE_DROP: dict = {}   # the app's last cache drop, read from the timed pages (S304)


def time_to_idle(page, t0: float, timeout_s: float = PAGE_TIMEOUT_S, why: dict | None = None) -> float | None:
    """Seconds from t0 until the app's run has finished and stayed finished; None without a reading.

    With `why`, a missing reading says which it was: "timeout" (a run seen that did not finish, or
    the app never answered) or "run never seen" (the app read idle every time, so a run that ended
    before the first poll cannot be told from one that never started).
    """
    quiet_since, seen_run, seen_idle = None, False, False
    while time.perf_counter() - t0 < timeout_s:
        try:
            state = app_frame(page).get_attribute('[data-testid="stApp"]', "data-test-script-state",
                                                  timeout=2_000)
        except Exception:
            state = None
        now = time.perf_counter()
        if state == "running":
            seen_run = True
        elif state == "notRunning":
            seen_idle = True
        if state != "notRunning" or not seen_run:
            quiet_since = None
        elif quiet_since is None:
            quiet_since = now
        elif now - quiet_since >= PAGE_SETTLE_S:
            return round(quiet_since - t0, 2)
        time.sleep(0.1)
    if why is not None:
        why["reason"] = RUN_NEVER_SEEN if seen_idle and not seen_run else TIMEOUT
    return None


def cache_drop_line(drop: dict | None, now: float) -> str:
    """The app's last cache drop as the page times print it (S304): a page read just after one computes from
    nothing. Caches also lapse an hour after they were filled, which no drop records."""
    if not drop:
        return "last cache drop: none since the app's process started (caches also lapse after an hour)"
    ago = (now - float(drop.get("epoch") or now)) / 60
    why = f" (small files only, but everything dropped: {drop['why_all']})" if drop.get("why_all") else ""
    return (f"last cache drop: {drop.get('reason')}{why} at {drop.get('utc')}, {ago:.0f} min before these readings "
            f"({drop.get('count')} in this process; caches also lapse after an hour)")


PAGE_ERRORS: dict[str, list[str]] = {}   # filled by measure_page_loads: errors on a page read after its run ended


def runtime_errors(frame) -> list[str]:
    """The runtime error tokens and Streamlit exception boxes on the page `frame` shows."""
    body = frame.locator("body").inner_text(timeout=10_000)
    hits = [t for t in RUNTIME_TOKENS if t in body]
    if frame.locator('[data-testid="stException"]').count():
        hits.append("stException")
    return hits


def measure_page_loads(browser, base: str) -> dict:
    """Each budgeted page opened once in a new browser session (a new reader on a warm server)."""
    out: dict = {}
    PAGE_TIME_WHY.clear()
    PAGE_ERRORS.clear()
    LAST_CACHE_DROP.clear()
    started = time.time()
    for name, (path, _budget) in PAGE_BUDGETS_S.items():
        ctx = browser.new_context(viewport={"width": 1440, "height": 900})
        page = ctx.new_page()
        try:
            t0 = time.perf_counter()
            page.goto(base + path, wait_until="domcontentloaded", timeout=int(PAGE_TIMEOUT_S * 1000))
            why: dict = {}
            out[name] = time_to_idle(page, t0, why=why)
            if out[name] is None:
                PAGE_TIME_WHY[name] = why.get("reason", TIMEOUT)
            else:
                # Read after the timing: the process's last cache drop, newest page last (S304).
                drop = (read_telemetry(page) or {}).get("last_cache_drop")
                if drop:
                    LAST_CACHE_DROP.clear()
                    LAST_CACHE_DROP.update(drop)
                # The page as its run left it (S309, U13-02): the walk reads each page about 0.5 s after the click,
                # before a warm page's run has ended (no spinner on a warm page), so an error drawn later on Actions,
                # Screener, Market, Indices, Sectors, Watchlist, Backtest, Guide or the stock page was never seen.
                try:
                    hits = runtime_errors(app_frame(page) or page)
                except Exception as exc:   # the timing stands; a failed read is the harness's, said in the log
                    hits = []
                    print(f"    page read {name}: {type(exc).__name__}: {exc}"[:200], flush=True)
                if hits:
                    PAGE_ERRORS[name] = hits
        except Exception as exc:
            out[name] = None
            # A page that did not load in time is a timeout; any other exception is the harness's.
            PAGE_TIME_WHY[name] = (TIMEOUT if type(exc).__name__ == "TimeoutError"
                                   else f"harness error: {type(exc).__name__}")
            print(f"    page time {name}: {type(exc).__name__}: {exc}"[:200], flush=True)
        finally:
            ctx.close()
        print(f"    page time {name:<10} {out[name]}s (budget {_budget:g}s)", flush=True)
    print(f"    {cache_drop_line(dict(LAST_CACHE_DROP), started)}", flush=True)
    return out


# The other two systems' book pages (S311, U13-05): every page above is the Nifty 750's, so a fault only on the deployed
# site and only for Ultra Nano Cap or the Nifty 1000 (their own ranking file, book and price frames in the same
# process) was never opened. Read for errors only, with no time budget: a system's first page computes from nothing.
# Production QA takes about 4 of its 35 minutes; past SYSTEM_PAGES_S the pages not yet opened are named and left.
SYSTEM_PAGES = {f"{name}, {system}": (path, key)
                for system, key in (("Ultra Nano Cap", "nano"), ("Nifty 1000", "1000"))
                for name, path in (("Dashboard", ""), ("Portfolio", "portfolio"), ("Actions", "actions"))}
SYSTEM_PAGES_S = 180.0


def read_system_pages(browser, base: str) -> dict[str, str | list[str]]:
    """Each of SYSTEM_PAGES opened in a new session and read once its run has ended: "ok", the errors on it (a list),
    or why it was not read. The app writes ?sys= back for the system it shows, so a page without it is another's."""
    out: dict[str, str | list[str]] = {}
    started = time.perf_counter()
    for name, (path, key) in SYSTEM_PAGES.items():
        left = SYSTEM_PAGES_S - (time.perf_counter() - started)
        if left <= 0:
            out[name] = f"not read (the {SYSTEM_PAGES_S:g} s for these pages were spent)"
            continue
        ctx = browser.new_context(viewport={"width": 1440, "height": 900})
        page = ctx.new_page()
        try:
            t0 = time.perf_counter()
            page.goto(f"{base}{path}?sys={key}", wait_until="domcontentloaded", timeout=int(PAGE_TIMEOUT_S * 1000))
            why: dict = {}
            took = time_to_idle(page, t0, timeout_s=min(PAGE_TIMEOUT_S, left), why=why)
            if took is None:
                out[name] = f"not read ({why.get('reason', TIMEOUT)})"
                continue
            hits = runtime_errors(app_frame(page) or page)
            if parse_qs(urlparse(page.url).query).get("sys") != [key]:
                hits.append(f"opened another system ({page.url})")
            out[name] = hits or "ok"
        except Exception as exc:   # the harness's: said in the log, never a failure of the app
            out[name] = f"not read ({type(exc).__name__})"
            print(f"    {name}: {type(exc).__name__}: {exc}"[:200], flush=True)
        finally:
            ctx.close()
        print(f"    {name:<26} {out[name]} ({time.perf_counter() - t0:.1f}s)", flush=True)
    return out


def judge_system_pages(pages: dict) -> list[dict]:
    """A failure for each page read with an error on it. A page not read is not one: the same slow page would fail
    the 750's own time budget, and the reason is printed."""
    return [classify(f"{name}: {', '.join(hits)} once its run had ended", "APPLICATION")
            for name, hits in pages.items() if isinstance(hits, list)]


def read_previous_times(path: Path = PAGE_TIMES_FILE) -> dict | None:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def judge_page_times(now: dict, previous: dict | None, why: dict | None = None) -> tuple[list, dict]:
    """Failures for pages over budget on this run and the one before, and a row per page.

    A page with no reading counts as over its budget. `why` (and the previous run's "missing")
    says why a reading is missing; one not given is taken as a timeout. Only slow readings and
    timeouts are the app's: when either run's miss was the harness's (a run never seen, an
    exception), the failure is classed QA (S264 C12-004). With no previous run on record (the
    first run, or a cache that expired), nothing fails: the run is recorded.
    """
    before = (previous or {}).get("seconds") or {}
    before_why = (previous or {}).get("missing") or {}
    rows, failures = {}, []
    for name, (_path, budget) in PAGE_BUDGETS_S.items():
        v, p = now.get(name), before.get(name)
        miss = None if v is not None else (why or {}).get(name, TIMEOUT)
        miss_before = None if p is not None else before_why.get(name, TIMEOUT)
        over = v is None or v > budget
        was_over = name in before and (p is None or p > budget)
        rows[name] = {"seconds": v, "budget": budget, "over": over, "previous": p, "previous_over": was_over,
                      "missing": miss}
        if over and was_over:
            harness = miss not in (None, TIMEOUT) or miss_before not in (None, TIMEOUT)
            failures.append(classify(
                f"{name} is over its {budget:g} s load budget on two runs in a row: "
                f"{f'no reading ({miss})' if v is None else f'{v:g} s'} now, "
                f"{f'no reading ({miss_before})' if p is None else f'{p:g} s'} on run {previous.get('run_id', '?')}",
                "QA" if harness else "APPLICATION"))
    return failures, rows


def write_page_times(now: dict, path: Path = PAGE_TIMES_FILE, why: dict | None = None) -> dict:
    record = {"run_id": os.getenv("GITHUB_RUN_ID", "local"), "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
              "url": URL, "seconds": now,
              "missing": {k: r for k, r in (why or {}).items() if now.get(k) is None}}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(record, indent=2), encoding="utf-8")
    return record


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    # The new look (S388) has its own checks; which one the site shows is read off the site itself.
    import newlook_production_qa as newlook

    if newlook.shows_new_look(URL):
        raise SystemExit(newlook.main())
    failures: list[dict] = []
    report: dict = {"url": URL, "ready_budget_s": READY_BUDGET_S}

    report["http_probe"] = probe = http_probe()
    print("HTTP probe:", json.dumps(probe, indent=2), flush=True)

    app_probe = probe.get("app", {})
    if app_probe.get("status") != 200:
        failures.append(classify(
            f"App URL did not return 200 over HTTP: {app_probe}", "INFRASTRUCTURE"))

    ws_events: list[str] = []
    console_errors: list[str] = []
    page_errors: list[str] = []
    bad_responses: list[str] = []
    # Chrome's console message for a failed subresource is "Failed to load
    # resource: the server responded with a status of 404 ()" -- with no URL in
    # the text. Five of those were reported and could not be explained from the
    # console alone. Record the responses themselves so a 404 names the thing
    # that is missing instead of being a number to shrug at.
    not_found: list[str] = []
    # The same, structured for judge_browser_signals: every response of 400 or
    # more, each console error with its source URL (a failed load's console
    # text names no URL; its location does), each page error with the first
    # URL in its stack.
    error_responses: list[tuple[int, str]] = []
    console_seen: list[tuple[str, str]] = []
    page_errors_seen: list[tuple[str, str]] = []
    timeline: list[dict] = []

    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        launch: dict = {"headless": True, "args": ["--no-sandbox"]}
        exe = os.getenv("UMIYA_CHROMIUM_PATH")
        if exe:
            launch["executable_path"] = exe
        browser = p.chromium.launch(**launch)
        context = browser.new_context(
            viewport={"width": 1920, "height": 1080},
            user_agent=QA_USER_AGENT,
        )
        page = context.new_page()
        page.add_init_script(FIRST_LOAD_MARKS_JS)   # every frame, before the app's own scripts

        def on_console(m) -> None:
            if m.type != "error":
                return
            source = ((m.location or {}).get("url") or "")[:300]
            console_seen.append((m.text[:250], source))
            console_errors.append(f"[{m.type}] {m.text[:250]} @ {source or 'no source'}")

        def on_page_error(e) -> None:
            message = (getattr(e, "message", None) or str(e))[:250]
            stack_url = _STACK_URL.search(getattr(e, "stack", None) or "")
            source = re.sub(r"(:\d+)+$", "", stack_url.group(0)) if stack_url else ""
            page_errors_seen.append((message, source[:300]))
            page_errors.append(message)

        def on_response(r) -> None:
            if r.status < 400:
                return
            error_responses.append((r.status, r.url[:300]))
            if r.status >= 500:
                bad_responses.append(f"{r.status} {r.url[:160]}")
            elif r.status == 404:
                not_found.append(f"{r.status} {r.url[:200]}")

        page.on("websocket", lambda ws: ws_events.append(f"open {ws.url[:160]}"))
        page.on("console", on_console)
        page.on("pageerror", on_page_error)
        page.on("response", on_response)

        state = {"state": "not_started"}
        started, started_epoch = time.perf_counter(), time.time()
        try:
            page.goto(URL, wait_until="domcontentloaded", timeout=120_000)
            report["goto_s"] = round(time.perf_counter() - started, 1)
            report["url_after_goto"] = page.url

            state, samples = poll_first_load(page, started)
            timeline.extend(samples)

            report["ready_state"] = state["state"]
            report["ready_after_s"] = round(time.perf_counter() - started, 1)
            if state["state"] == "ready":
                # The menu draws before the page under it (body_once_drawn): the first page counts as
                # drawn once the app's run has finished and stayed finished.
                _why: dict = {}
                report["first_page_drawn_s"] = time_to_idle(
                    page, started, timeout_s=report["ready_after_s"] + PAGE_TIMEOUT_S, why=_why)
                if report["first_page_drawn_s"] is None:
                    report["first_page_drawn_why"] = _why.get("reason")
                report["first_load"] = read_first_load_marks(page, started_epoch)

            # Deploy correspondence. If the app is still serving the previous
            # commit, this run's result says nothing about the commit that
            # triggered it, so wait for the swap and record what happened
            # rather than reporting the new commit red.
            if state["state"] == "ready" and EXPECTED_SHA:
                deadline_dep = time.perf_counter() + DEPLOY_WAIT_S
                served, why = read_revision(page, wait_s=METRICS_WAIT_S)
                report["first_load_revision"] = (served or "unknown")[:7]   # the build the first load timed
                served, why = wait_for_deploy(page, served, why, deadline_dep, started)

                report["expected_revision"] = EXPECTED_SHA[:7]
                report["served_revision"] = (served or "unknown")[:7]
                _tele = read_telemetry(page) or {}
                loaded = _tele.get("loaded_revision")
                report["loaded_revision"] = (loaded or "unknown")[:7]
                # S210: whether the boot used the published ranking ("hit") or ranked live ("miss_<reason>"),
                # read from the page so nobody needs the Streamlit log to know.
                _facts = _tele.get("facts") or {}
                report["ranking_precompute"] = _facts.get("ranking_precompute")
                report["ranking_precompute_rows"] = _facts.get("ranking_precompute_rows")
                # On a miss, the published table's session and fingerprint beside the app's (S264), and
                # the app's frame cut to its ranked session; on a hit, which of the two matched (S265).
                for _k in ("published_as_of", "expected_as_of", "published_fp", "expected_fp",
                           "ranked_fp", "basis"):
                    if _facts.get(f"ranking_precompute_{_k}") is not None:
                        report[f"ranking_precompute_{_k}"] = _facts.get(f"ranking_precompute_{_k}")
                # S304: how the process last resolved its price frames after a cache drop (from this
                # machine's disk, or built again) and in how long, and where its daily history came from.
                for _k in PRICE_FRAME_FACTS:
                    if _facts.get(_k) is not None:
                        report[_k] = _facts.get(_k)
                stale = _stale_modules(loaded, served)
                if stale:
                    report["stale_modules"] = stale
                    failures.append(classify(
                        f"Production has {(served or '')[:7]} on disk but its "
                        f"process imported src/ at {loaded[:7]} and has not "
                        f"restarted: {len(stale)} src/ file(s) changed since "
                        f"then are NOT running ({', '.join(stale[:5])}). "
                        f"Reboot the app from the Streamlit Cloud dashboard.",
                        "INFRASTRUCTURE"))
                if served is None:
                    report["deploy_correspondence"] = "unverifiable"
                    report["deploy_unverifiable_reason"] = why
                    failures.append(classify(
                        "Could not read the revision production is serving "
                        f"({why}), so this run cannot confirm it tested "
                        f"{EXPECTED_SHA[:7]} rather than the previous build.",
                        "QA"))
                else:
                    label, failure, note = correspondence(served)
                    report["deploy_correspondence"] = label
                    if note:
                        report["deploy_note"] = note
                    if failure:
                        failures.append(failure)
                # S303 F1: each date the site shows against the one the served commit holds, and the
                # header pill the reader sees. Not compared when the served revision is unknown (that is
                # already a QA failure above): main's newer files would call a lagging deploy "behind".
                if served:
                    _held = {key: committed_as_of(path, served) for key, _l, _p, path in LIVE_DATE_FILES}
                    _ages = {key: committed_age_s(path, served) for key, _l, _p, path in LIVE_DATE_FILES}
                    _date_failures, report["live_dates"] = judge_live_dates(_facts, _held, _ages)
                    failures.extend(_date_failures)
                report["header_pill"] = _pill = read_header_pill(app_frame(page))
                failures.extend(judge_header_pill(_pill))

            if state["state"] == "ready":
                pass
            elif state["state"] == "pipeline_running":
                failures.append(classify(
                    f"Application still executing its data pipeline after "
                    f"{READY_BUDGET_S}s (spinner state). Python is running and the "
                    f"websocket is up, so this is an application COLD-START "
                    f"PERFORMANCE defect, not a QA timeout to be raised.",
                    "APPLICATION"))
            elif state["state"] in ("app_exception", "app_data_init_failed"):
                failures.append(classify(
                    f"Application reached a failed terminal state "
                    f"'{state['state']}': {state.get('body_head', '')}", "APPLICATION"))
            elif state["state"].startswith("cloud_"):
                failures.append(classify(
                    f"Never reached the application; Streamlit Cloud wrapper state "
                    f"'{state['state']}': {state.get('body_head', '')}", "INFRASTRUCTURE"))
            else:
                failures.append(classify(
                    f"Unclassified readiness state '{state['state']}': "
                    f"{state.get('body_head', '')}", "QA"))

            # Only exercise the UI against a genuinely ready warm session.
            if state["state"] == "ready":
                report["viewports"] = {}
                for name, (w, h) in VIEWPORTS.items():
                    page.set_viewport_size({"width": w, "height": h})
                    page.wait_for_timeout(600)
                    vp: dict = {"tabs": {}}
                    frame = app_frame(page)
                    # Progress, printed as it happens. The walk used to be
                    # silent until the verdict, so a run that overran the
                    # workflow timeout was killed having reported NOTHING about
                    # where the time went -- which is exactly when you most
                    # need to know. Under st.navigation each page change is a
                    # server round trip rather than a CSS toggle, so this walk
                    # is inherently slower and its cost has to be visible.
                    _vp_started = time.perf_counter()
                    print(f"[viewport] {name} ({w}x{h})", flush=True)
                    if name not in FULL_WALK_VIEWPORTS:
                        # Reachability, not re-rendering. `missing_pages` opens
                        # the overflow dropdowns before concluding anything, so
                        # a page collapsed into one counts as present.
                        # The previous viewport's walk ends on a navigation, so
                        # the app frame can still be reloading here: on
                        # 2026-11-07 (run 42395732641) 1024x768 and 375x812
                        # read zero links in 0.0s and reported all eleven pages
                        # unreachable, then passed on every later run. Wait for
                        # the navigation to be drawn first; a frame that never
                        # draws it still fails below.
                        frame = wait_for_navigation(page, frame)
                        unreachable = missing_pages(frame, TABS, page)
                        vp["pages_unreachable"] = unreachable
                        # Read right after missing_pages, which set it.
                        if MENU_DID_NOT_OPEN in unreachable:
                            vp["menu_open_diagnosis"] = list(LAST_OPEN_DIAGNOSIS)
                        reach_failures, reach = judge_reachability(
                            name, unreachable, LAST_OPEN_DIAGNOSIS)
                        failures.extend(reach_failures)
                        if frame.locator('[data-testid="stException"]').count():
                            failures.append(classify(
                                f"{name}: stException present", "APPLICATION"))
                        print(f"    reachability     {reach}", flush=True)
                        TABS_TO_WALK = []
                    else:
                        TABS_TO_WALK = TABS

                    for tab in TABS_TO_WALK:
                        _page_started = time.perf_counter()
                        try:
                            try:
                                how = open_page(frame, tab, page)
                            except LookupError as exc:
                                vp["tabs"][tab] = "not_visible"
                                failures.append(classify(
                                    f"{name}: page '{tab}' unreachable: {exc}",
                                    "APPLICATION"))
                                continue
                            vp.setdefault("nav_how", {})[tab] = how
                            # Only the active page's script runs now, so the
                            # body arrives after a server round trip rather than
                            # being already in the DOM behind a CSS toggle.
                            # Wait for the RUN to finish rather than a fixed
                            # sleep: settle_after_nav returns as soon as the
                            # spinner clears, which is usually far sooner than
                            # any constant safe enough for the slowest page.
                            settle_after_nav(page, frame)
                            # Streamlit replaces the mounted app frame after a
                            # page navigation. Reacquire it before reading the
                            # new page; retaining the old Frame causes the
                            # viewport-dependent "Frame was detached" failures
                            # seen on the mobile full-walk.
                            frame = app_frame(page)
                            hits = runtime_errors(frame)
                            if hits:
                                vp["tabs"][tab] = f"runtime_error:{hits}"
                                failures.append(classify(
                                    f"{name}/{tab}: runtime error tokens {hits}",
                                    "APPLICATION"))
                            else:
                                vp["tabs"][tab] = "ok"
                            print(f"    {tab:<16} {vp['tabs'][tab]:<10} "
                                  f"via {how} "
                                  f"({time.perf_counter() - _page_started:.1f}s)",
                                  flush=True)
                        except Exception as exc:
                            vp["tabs"][tab] = f"error:{type(exc).__name__}"
                            failures.append(classify(
                                f"{name}/{tab}: {type(exc).__name__}: {exc}", "APPLICATION"))
                    # The tab walk above only asks whether Configuration
                    # renders without a traceback. The reported defect renders
                    # perfectly -- it just shows the wrong numbers -- so read
                    # the values themselves on the sizes that matter.
                    if name in CONFIG_AUDIT_VIEWPORTS:
                        try:
                            ev = configuration_evidence(page, frame)
                            frame = app_frame(page)
                            vp["configuration"] = ev
                            failures.extend(judge_configuration(name, ev))
                            page.screenshot(path=str(OUT / f"{name}_configuration.png"))
                        except Exception as exc:
                            vp["configuration"] = {"error": f"{type(exc).__name__}: {exc}"}
                            failures.append(classify(
                                f"{name}/Configuration audit: "
                                f"{type(exc).__name__}: {exc}", "QA"))

                    overflow = page.evaluate(
                        "document.documentElement.scrollWidth - window.innerWidth")
                    vp["h_overflow_px"] = overflow
                    if w <= 600 and overflow > 24:
                        failures.append(classify(
                            f"{name}: horizontal overflow {overflow}px", "APPLICATION"))
                    page.screenshot(path=str(OUT / f"{name}.png"))
                    vp["elapsed_s"] = round(time.perf_counter() - _vp_started, 1)
                    print(f"[viewport] {name} done in {vp['elapsed_s']}s",
                          flush=True)
                    report["viewports"][name] = vp
                report["nav_styling"] = audit_nav_styling(app_frame(page))
                failures.extend(judge_nav_styling(report["nav_styling"]))

                # Before the deep-link forms, because this one needs the
                # screener as the browser actually left it.
                report["stock_link"] = audit_stock_link_navigation(page)
                failures.extend(judge_stock_link(report["stock_link"]))
                # Where the files came from, from the app's telemetry (S310 F32): the footer no longer says. Waited
                # for: the stock-link probe has just pressed Back, and the page emits its telemetry last (S311; the
                # first live run read it 1 s after Back, before it was there, and printed "recorded no source").
                _tele = await_telemetry(page, SOURCE_WAIT_S, poll_s=1)
                report["data_source"], _source_failures = judge_data_source(
                    None if _tele is None else _tele.get("facts") or {})
                failures.extend(_source_failures)

                # Last, because each form is a full navigation away from the
                # warm session the walk above depends on.
                report["deep_links"] = audit_deep_links(page)
                mounted = report["deep_links"].get("mounted_query", {})
                if not mounted.get("reached_stock_page"):
                    failures.append(classify(
                        f"The app's own stock deep link did not open a stock "
                        f"page: {mounted}", "APPLICATION"))

                # Load time per page (S193 L), on the app's own mount so the wrapper's
                # own load is not counted; every page warm, as the budgets were set.
                print("[page times]", flush=True)
                times = measure_page_loads(browser, URL + "~/+/")
                report["last_cache_drop"] = dict(LAST_CACHE_DROP) or None
                for page_name, hits in PAGE_ERRORS.items():
                    failures.append(classify(
                        f"{page_name}: runtime error tokens {hits} once its run had ended", "APPLICATION"))
                previous = read_previous_times()
                time_failures, report["page_times"] = judge_page_times(times, previous, PAGE_TIME_WHY)
                if PAGE_TIMES_ENFORCE:
                    failures.extend(time_failures)
                else:
                    report["page_time_warnings"] = [f["detail"] for f in time_failures]
                (OUT / "page_times.json").write_text(
                    json.dumps(write_page_times(times, why=PAGE_TIME_WHY), indent=2), encoding="utf-8")

                print("[the other systems' book pages]", flush=True)
                report["system_pages"] = read_system_pages(browser, URL + "~/+/")
                failures.extend(judge_system_pages(report["system_pages"]))
        except Exception as exc:
            failures.append(classify(
                f"Browser session error: {type(exc).__name__}: {exc}", "QA"))
        finally:
            try:
                (OUT / "final_dom.html").write_text(page.content(), encoding="utf-8")
                page.screenshot(path=str(OUT / "final_state.png"))
            except Exception:
                pass
            context.close()
            browser.close()

    report["websockets"] = ws_events
    report["websocket_established"] = any("_stcore/stream" in e for e in ws_events)
    report["console_errors"] = console_errors[:40]
    report["page_errors"] = page_errors[:40]
    report["server_errors_5xx"] = bad_responses[:40]
    report["not_found_404"] = sorted(set(not_found))[:40]
    browser_failures, report["browser"] = judge_browser_signals(
        error_responses, console_seen, page_errors_seen,
        report["websocket_established"], report.get("ready_state") == "ready")
    failures.extend(browser_failures)
    report["timeline"] = timeline
    report["failures"] = failures
    report["failure_classes"] = sorted({f["kind"] for f in failures})

    (OUT / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")

    print("\n================ PRODUCTION QA VERDICT ================", flush=True)
    print(f"readiness state       : {report.get('ready_state')}", flush=True)
    # Independent of the browser, so it still reports when the browser cannot
    # run at all -- and it distinguishes "app is down" from "we could not look".
    _ah = (report.get("http_probe") or {}).get("app_health") or {}
    print(f"app process alive     : {bool(_ah.get('is_streamlit_health_ok'))} "
          f"(HTTP {_ah.get('status', '-')} at /~/+/_stcore/health)", flush=True)
    if EXPECTED_SHA and "deploy_correspondence" not in report:
        print(f"deploy correspondence : not checked (app never reached ready; "
              f"expected {EXPECTED_SHA[:7]})", flush=True)
    elif EXPECTED_SHA:
        reason = report.get("deploy_unverifiable_reason")
        print(f"deploy correspondence : {report.get('deploy_correspondence')} "
              f"(expected {report.get('expected_revision')}, "
              f"served {report.get('served_revision')}"
              + (f", {reason}" if reason else "") + ")", flush=True)
        if report.get("deploy_note"):
            print(f"deploy note           : {report['deploy_note']}", flush=True)
        if report.get("loaded_revision"):
            print(f"modules loaded at     : {report['loaded_revision']}"
                  + (f"  STALE: {len(report['stale_modules'])} src/ file(s) not running"
                     if report.get("stale_modules") else ""), flush=True)
    print(f"time to that state    : {report.get('ready_after_s')}s", flush=True)
    if report.get("ready_state") == "ready":
        print(f"first load            : {first_load_line(report)}", flush=True)
    if "data_source" in report:
        print(f"data loaded from      : {report['data_source']}", flush=True)
    if "resolved_prices_disk" in report:
        print(f"price frames          : {price_frames_line(report)}", flush=True)
    if "daily_history_published" in report:
        print(f"daily history         : {report['daily_history_published']}", flush=True)
    if "ranking_precompute" in report:
        print(f"precomputed ranking   : {report.get('ranking_precompute') or 'not shown'}"
              + (f" ({report['ranking_precompute_rows']} rows)" if report.get("ranking_precompute_rows") else "")
              + (" on the frame cut to its ranked session"
                 if report.get("ranking_precompute_basis") == "ranked_session" else ""), flush=True)
        if "ranking_precompute_published_fp" in report:
            print(f"  published table     : {report.get('ranking_precompute_published_as_of') or '?'}"
                  f" {report.get('ranking_precompute_published_fp') or '?'}; this app:"
                  f" {report.get('ranking_precompute_expected_as_of') or '?'}"
                  f" {report.get('ranking_precompute_expected_fp') or '?'}"
                  + (f", cut to its ranked session {report['ranking_precompute_ranked_fp']}"
                     if report.get("ranking_precompute_ranked_fp") else ""), flush=True)
    print(f"websocket established : {report['websocket_established']}", flush=True)
    print(f"page errors           : {len(page_errors)}", flush=True)
    for e in page_errors[:5]:
        print(f"    {e}", flush=True)
    print(f"console errors        : {len(console_errors)}", flush=True)
    for c in console_errors[:5]:
        print(f"    {c}", flush=True)
    _noise = report["browser"]["known_noise"]
    print(f"known browser noise   : {sum(_noise.values())} (KNOWN_BROWSER_NOISE)", flush=True)
    for _reason, _n in _noise.items():
        print(f"    {_n:>3} x {_reason}", flush=True)
    if report["browser"]["warnings"]:
        print(f"browser warnings      : {len(report['browser']['warnings'])} distinct, "
              f"third-party or Streamlit Cloud's wrapper, not failing the run", flush=True)
        for _w in report["browser"]["warnings"][:10]:
            print(f"    {_w}", flush=True)
    if report["not_found_404"]:
        print(f"404 subresources      : {len(not_found)} "
              f"({len(report['not_found_404'])} distinct)", flush=True)
        for u in report["not_found_404"][:10]:
            print(f"    {u}", flush=True)
    if timeline:
        print(f"frames at last sample : {timeline[-1].get('frames')}", flush=True)
    if report.get("stock_link"):
        print(f"stock link shape      : "
              f"{report['stock_link'].get('frame_shape')}", flush=True)
        if report["stock_link"].get("link_found"):
            print(f"stock link element    : "
                  f"{report['stock_link']['link_found']}", flush=True)
        print(f"stock link click      : "
              f"{report['stock_link'].get('click')} "
              f"(via {report['stock_link'].get('clicked_via')})", flush=True)
    if report.get("nav_styling"):
        print(f"nav styling           : {report['nav_styling']}", flush=True)
    for _label, _info in (report.get("deep_links") or {}).items():
        print(f"deep link [{_label:<14}] {_info}", flush=True)
    for _vn, _vd in (report.get("viewports") or {}).items():
        _cfg = _vd.get("configuration")
        if not _cfg:
            continue
        print(f"config panel [{_vn}]", flush=True)
        if _cfg.get("first_open_landed_on"):
            print(f"    first open        : left on {_cfg['first_open_landed_on']} "
                  f"({_cfg.get('first_open_error')}); opened again", flush=True)
        if _cfg.get("error"):
            print(f"    error             : {_cfg['error']}", flush=True)
        if _cfg.get("build_chip") is not None:
            print(f"    build chip        : {_cfg['build_chip']}", flush=True)
        if _cfg.get("streamlit_version") is not None:
            print(f"    streamlit         : {_cfg['streamlit_version']}", flush=True)
        if _cfg.get("nav_trace"):
            print(f"    nav               : {'; '.join(_cfg['nav_trace'])}", flush=True)
        for _phase in ("initial", "after_nav", "after_reset"):
            _snap = _cfg.get(_phase)
            if _snap:
                print(f"    {_phase:<17} : weights={_snap.get('weights')} "
                      f"pill={_snap.get('pill')}", flush=True)
        if _cfg.get("after_reset_error"):
            print(f"    reset             : {_cfg['after_reset_error']}", flush=True)
        if _cfg.get("first_weight_slider_html"):
            print(f"    1M markup         : {_cfg['first_weight_slider_html']}",
                  flush=True)
    for _pn, _pr in (report.get("page_times") or {}).items():
        _flag = (" OVER, and on the run before" if _pr["over"] and _pr["previous_over"]
                 else " over (once: a warning)" if _pr["over"] else "")
        print(f"page time [{_pn:<10}] {_pr['seconds']}s of {_pr['budget']:g}s "
              f"(before: {_pr['previous']}){_flag}", flush=True)
    print(f"5xx responses         : {len(bad_responses)}", flush=True)
    for f in failures:
        print(f"  [{f['kind']}] {f['detail']}", flush=True)
    if not failures:
        print("  no failures", flush=True)
    print("======================================================", flush=True)

    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
