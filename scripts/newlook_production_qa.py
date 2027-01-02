"""Production QA of the new look (S388). production_qa.py and portfolio_production_qa.py ask `shows_new_look` first and,
when the live site shows it, check that one with `main` / `portfolio_main` here; with the switch off (or "owner", whose
key QA does not have) they go on as before.

Checked: the Dashboard's first screen in time, a share's link and Back, addresses that name a part, every page of
app.py opens, Configuration's old address among them: the Screener (the built ones in their new form, found from static/newlook/pages; the others as
today's), no error text, every new page states one date of the prices and it is not older than the site's own market
caps, the record's months on Portfolio are the figures of data/track_record.json (ten or more), the legal words stand at
the foot, and the served revision is the expected one. Not checked here, unlike today's look: the other pages'
load budgets, the Configuration controls, the data loaders' telemetry dates.
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December")
LEGAL = ("Not investment advice", "I am not registered with SEBI", "past returns do not promise")
MIN_FIGURES = 10
PAGE_S = 240
MAX_AGE_DAYS = 7
# Backtest ends on the last session of a finished month and is counted again by hand; the page itself calls it late after this many days.
OWN_DATE_DAYS = {"backtest": 75}
# The Dashboard's first screen in a fresh browser, on a server that has drawn it before: twice today's budget for the
# page (production_qa.PAGE_BUDGETS_S), since the cloud's wrapper stands around it. UMIYA_FIRST_SCREEN_S overrides.
FIRST_SCREEN_S = 12.0
# Addresses that name a part, as links and bookmarks do: (page, part).
DEEP_LINKS = (("portfolio", "months"), ("market", "stuck"), ("guide", "made"), ("actions", "tonight"),
              ("configuration", "f-order"))
BROKEN = re.compile(r"Traceback \(most recent|\bNaN\b|\bundefined\b|\[object Object\]")

# What one frame shows: null until it holds the app; then which look, and for today's whether its run is over.
_LOOK_JS = """() => {
  if (document.querySelector('#nl')) return 'new';
  const app = document.querySelector('[data-testid="stApp"]');
  if (!app) return null;
  const main = document.querySelector('[data-testid="stMainBlockContainer"]');
  const done = app.getAttribute('data-test-script-state') === 'notRunning' && main && main.innerText.trim().length > 150;
  return done ? 'today' : null;
}"""
_WHOLE_JS = """() => {
  if (document.querySelector('#ld-line.bad')) return true;
  const n = document.querySelector('#nl'), S = window.__newlook && window.__newlook.S;
  return !!n && !n.className && !!S && !!S.drawn && S.drawn === S.key
    && performance.getEntriesByName('newlook-whole').length > 0;
}"""

# A page made here for the first time shows its first part at once; the line under the bar stands until the rest has come (frame.js).
_REST_JS = """() => {
  const line = document.querySelector('#ld-line');
  return !line || line.hidden || !/^The rest (of this page|has not)/.test(line.innerText.trim());
}"""


def app_paths(app: str | None = None) -> list[str]:
    """The addresses of app.py's pages; the default page is ""."""
    text = app if app is not None else (ROOT / "app.py").read_text(encoding="utf-8")
    block = re.search(r"^_PAGES = \[([\s\S]*?)^\]", text, re.M)
    out = []
    for args in re.findall(r"st\.Page\(([^)]*)\)", block.group(1) if block else ""):
        found = re.search(r'url_path="([^"]+)"', args)
        out.append("" if "default=True" in args or not found else found.group(1))
    return out


def built() -> set[str]:
    """The new pages with an address of their own, and Configuration's, which opens the Screener (S366); the stock page opens at any page's ?stock=
    and is looked at by its link."""
    have = {"" if p.parent.name == "dashboard" else p.parent.name
            for p in (ROOT / "static" / "newlook" / "pages").glob("*/page.json") if p.parent.name != "stock"}
    return have | ({"configuration"} if "screener" in have else set())


def asked() -> list[str]:
    """What is opened: the app's pages, and the stock page for one share when it is built (its address is not in the menu)."""
    return [*app_paths(), *(["stock?stock=ITC"] if "stock" in built() else [])]


def percent(value: float) -> str:
    """A return as the new pages write it: one decimal, a true minus, no sign on a zero."""
    shown = f"{abs(value) * 100:.1f}"
    return f"{shown}%" if shown == "0.0" else f"{'+' if value > 0 else '−'}{shown}%"


def record_figures(text: str, record: dict) -> tuple[int, list[str]]:
    """(months compared, what differs): the month table's "The list" against data/track_record.json."""
    shown = {}
    for m in re.finditer(rf"^({'|'.join(MONTHS)}) (20\d\d)\t([^\t\n]+)\t", text, re.M):
        shown.setdefault(f"{m.group(2)}-{MONTHS.index(m.group(1)) + 1:02d}", m.group(3).strip())
    compared, wrong = 0, []
    for month, row in sorted(record.get("months", {}).items()):
        if month not in shown:
            wrong.append(f"{month}: not on the page")
            continue
        compared += 1
        if shown[month] != percent(row["strategy"]):
            wrong.append(f"{month}: the page shows {shown[month]}, the record holds {percent(row['strategy'])}")
    return compared, wrong


def record_months(text: str) -> list[str]:
    """The months of the record's own table, as it stands. The figures behind a picture above it have the worked-out years before 2026 too."""
    table = re.search(r"^Month or quarter\t[^\n]*\n((?:[^\n]*\t[^\n]*\n?)+)", text, re.M)
    return [f"{m.group(1)} {m.group(2)}" for m in re.finditer(rf"^({'|'.join(MONTHS)}) (20\d\d)\t", table.group(1), re.M)] if table else []


def day_of(header: str) -> str:
    """2026-12-30 from a new page's header, "Prices to the close of Wed 30 Dec 2026" or "Tested on prices to 31 December 2026"; "" when it states none."""
    found = re.search(rf"(\d{{1,2}})\s({'|'.join(m[:3] for m in MONTHS)})[a-z]*\s(20\d\d)", header)
    if not found:
        return ""
    month = [m[:3] for m in MONTHS].index(found.group(2)) + 1
    return date(int(found.group(3)), month, int(found.group(1))).isoformat()


def app_frame(page, budget_s: float = PAGE_S):
    """(frame, "new" or "today"), or (main frame, "") when neither showed in time. Community Cloud holds the app in
    an inner frame."""
    end = time.perf_counter() + budget_s
    while time.perf_counter() < end:
        for frame in page.frames:
            try:
                look = frame.evaluate(_LOOK_JS)
            except Exception:  # noqa: BLE001 - a frame that is going away
                continue
            if look:
                return frame, look
        page.wait_for_timeout(1000)
    return page.main_frame, ""


def _browser(pw):
    import os

    exe = os.getenv("UMIYA_CHROMIUM_PATH")
    return pw.chromium.launch(args=["--no-sandbox"], **({"executable_path": exe} if exe else {}))


def shows_new_look(url: str) -> bool:
    """Which look the site shows a visitor without a key. Anything unclear is today's, whose own checks say why."""
    from playwright.sync_api import sync_playwright

    try:
        with sync_playwright() as pw:
            browser = _browser(pw)
            try:
                page = browser.new_page()
                page.goto(url, wait_until="domcontentloaded", timeout=120_000)
                _frame, look = app_frame(page, 420)
            finally:
                browser.close()
    except Exception as exc:  # noqa: BLE001
        print(f"Which look: could not be read ({type(exc).__name__}: {exc}); checking as today's.", flush=True)
        return False
    print(f"Which look: {look or 'not read'}", flush=True)
    return look == "new"


def open_page(page, url: str, is_new: bool) -> tuple[dict, list[str]]:
    """What one page shows, and what is wrong with it."""
    page.goto(url, wait_until="domcontentloaded", timeout=120_000)
    frame, look = app_frame(page)
    bad: list[str] = []
    if not look:
        return {"look": ""}, ["did not open"]
    if (look == "new") != is_new:
        return {"look": look}, [f"shows {look!r}, expected {'the new look' if is_new else 'the earlier form'}"]
    if is_new:
        try:
            frame.wait_for_function(_WHOLE_JS, timeout=PAGE_S * 1000)
        except Exception:  # noqa: BLE001
            bad.append("was not drawn whole in time")
        try:
            frame.wait_for_function(_REST_JS, timeout=PAGE_S * 1000)
        except Exception:  # noqa: BLE001
            bad.append("the rest of the page did not come in time")
        frame.evaluate("() => document.querySelectorAll('#nl details').forEach(d => { d.open = true })")
        page.wait_for_timeout(800)
        frame.evaluate("() => document.querySelectorAll('#nl button.figs[aria-expanded=\"false\"]').forEach(b => b.click())")
        page.wait_for_timeout(800)
    seen = frame.evaluate("""() => ({
      text: document.body.innerText,
      sorry: (document.querySelector('#ld-line.bad') || {}).innerText || '',
      exception: (document.querySelector('[data-testid="stException"]') || {}).innerText || '',
      foot: (document.querySelector('#nl footer') || {}).innerText || '',
      asof: (document.querySelector('#nl .asof') || {}).textContent || '',
      wide: document.documentElement.scrollWidth - document.documentElement.clientWidth})""")
    if seen["sorry"]:
        bad.append(f"says: {' '.join(seen['sorry'].split())[:160]}")
    if seen["exception"]:
        bad.append(f"error box: {seen['exception'][:160]}")
    if "Page not found" in seen["text"]:
        bad.append('"Page not found"')
    if is_new:
        broken = BROKEN.search(seen["text"])
        if broken:
            bad.append(f"error text on the page: {seen['text'][max(0, broken.start() - 40):broken.end() + 20]!r}")
        missing = [w for w in LEGAL if w not in seen["foot"]]
        if missing:
            bad.append(f"legal words missing at the foot: {', '.join(missing)}")
        if not day_of(seen["asof"]):
            bad.append("states no date of the prices")
    return {"look": look, "as_of": day_of(seen["asof"]) if is_new else "", "wide": seen["wide"], "text": seen["text"]}, bad


def first_screen(browser, url: str) -> tuple[float, list[str]]:
    """Seconds until a fresh browser has the Dashboard's figures on the screen."""
    import os

    budget = float(os.getenv("UMIYA_FIRST_SCREEN_S", str(FIRST_SCREEN_S)))
    page = browser.new_page(viewport={"width": 390, "height": 844})
    try:
        started = time.perf_counter()
        page.goto(url, wait_until="domcontentloaded", timeout=120_000)
        frame, look = app_frame(page)
        if look != "new":
            return 0.0, ["first screen: the new look did not come"]
        frame.wait_for_function("() => performance.getEntriesByName('newlook-drawn').length > 0",
                                timeout=PAGE_S * 1000)
        took = round(time.perf_counter() - started, 1)
        return took, [f"first screen: {took} s, over {budget:g} s"] if took > budget else []
    except Exception as exc:  # noqa: BLE001
        return 0.0, [f"first screen: {type(exc).__name__}: {str(exc)[:160]}"]
    finally:
        page.close()


def stock_link_and_back(page, url: str) -> tuple[dict, list[str]]:
    """A share's name on the Dashboard opens its page (the new one, or today's), and Back returns."""
    try:
        _seen, bad = open_page(page, url, True)
        frame, _look = app_frame(page)
        link = frame.locator('#nl a[href^="stock?"]:visible').first
        wanted = (link.get_attribute("href", timeout=10_000) or "").split("stock=")[-1]
        link.click(timeout=10_000)
        page.wait_for_timeout(2000)
        frame, look = app_frame(page)
        there = frame.evaluate("() => location.href")
        out = {"share": wanted, "opened": there.rsplit("/", 1)[-1], "look": look}
        if f"stock={wanted}" not in there or not look:
            bad.append(f"the link to {wanted} opened {out['opened']!r}")
        if frame.evaluate("""() => !!document.querySelector('[data-testid="stException"], #ld-line.bad')"""):
            bad.append(f"the page of {wanted} shows an error")
        page.go_back(timeout=60_000)
        page.wait_for_timeout(2000)
        frame, look = app_frame(page)
        if look != "new" or "stock=" in frame.evaluate("() => location.href"):
            bad.append("Back did not return to the Dashboard")
        else:
            frame.wait_for_function(_WHOLE_JS, timeout=PAGE_S * 1000)
    except Exception as exc:  # noqa: BLE001
        out, bad = {}, [f"{type(exc).__name__}: {str(exc)[:160]}"]
    return out, [f"stock link: {b}" for b in bad]


def deep_link(page, url: str, part: str) -> list[str]:
    """An address with a part's name opens with that part on the screen, its fold open."""
    try:
        page.goto("about:blank")
        page.goto(f"{url}#{part}", wait_until="domcontentloaded", timeout=120_000)
        frame, look = app_frame(page)
        if look != "new":
            return [f"#{part}: the new look did not come"]
        frame.wait_for_function(_WHOLE_JS, timeout=PAGE_S * 1000)
        page.wait_for_timeout(2000)
        seen = frame.evaluate("""id => { const e = document.getElementById(id); if (!e) return 'no such part';
          const d = e.closest('details'), r = e.getBoundingClientRect();
          return d && !d.open ? 'its fold is shut' : r.top < innerHeight && r.bottom > 0 ? '' : 'it is off the screen'; }""",
                              part)
        return [f"#{part}: {seen}"] if seen else []
    except Exception as exc:  # noqa: BLE001
        return [f"#{part}: {type(exc).__name__}: {str(exc)[:160]}"]


def judge_dates(dates: dict[str, str], floor: str, today: date) -> list[str]:
    """One date on every page, not older than the market caps the served commit holds, nor than a week; a page of OWN_DATE_DAYS by its own measure."""
    own = [f"{page}: its prices end on {dates[page]}, more than {days} days ago" for page, days in OWN_DATE_DAYS.items()
           if dates.get(page) and (today - date.fromisoformat(dates[page])).days > days]
    dates = {page: d for page, d in dates.items() if page not in OWN_DATE_DAYS}
    shown = sorted({d for d in dates.values() if d})
    if not shown:
        return own
    bad = own + ([f"the pages disagree on the date of the prices: {dates}"] if len(shown) > 1 else [])
    if floor and shown[0] < floor:
        bad.append(f"the prices are of {shown[0]}, older than the site's market caps of {floor}")
    if (today - date.fromisoformat(shown[0])).days > MAX_AGE_DAYS:
        bad.append(f"the prices are of {shown[0]}, more than {MAX_AGE_DAYS} days old")
    return bad


def figures_from(page, url: str) -> dict[str, str]:
    """Where each page's figures came from, in the server's own notes: "of the night" or "made here". Read on one of today's pages, whose run
    always goes to its end, where the notes are written."""
    from production_qa import await_telemetry

    page.goto(url + "guide?look=today", wait_until="domcontentloaded", timeout=120_000)
    facts = (await_telemetry(page, 60) or {}).get("facts") or {}
    return {k.removeprefix("newlook_"): v for k, v in sorted(facts.items()) if k.startswith("newlook_") and isinstance(v, str)}


def told_of_the_night(came: dict[str, str], event: str) -> str:
    """The warning when the server makes pages itself: on the daily run only, for right after a merge the night's job is still at work."""
    here = [k for k, v in came.items() if v == "made here"]
    if event != "schedule" or not here:
        return ""
    return (f"::warning::the site made the figures of {', '.join(here)} itself since it started, and did not take the night's: "
            "a first reader waits up to a minute")


def _finish(report: dict, name: str) -> int:
    from production_qa import OUT

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2), flush=True)
    return 1 if report["failures"] else 0


def _revision(page, report: dict) -> None:
    from production_qa import EXPECTED_SHA, correspondence, read_revision

    served, _why = read_revision(page, wait_s=30)
    report["served_revision"] = (served or "unknown")[:7]
    if EXPECTED_SHA and served:
        report["deploy_correspondence"], failure, _note = correspondence(served)
        if failure:
            report["failures"].append(f"served {served[:7]}, expected {EXPECTED_SHA[:7]}: {failure['detail']}")


def main() -> int:
    from playwright.sync_api import sync_playwright

    from production_qa import EXPECTED_SHA, URL, committed_as_of

    report: dict = {"url": URL, "look": "new", "pages": {}, "failures": []}
    new, dates = built(), {}
    record = json.loads((ROOT / "data" / "track_record.json").read_text(encoding="utf-8"))
    with sync_playwright() as pw:
        browser = _browser(pw)
        page = browser.new_page(viewport={"width": 1400, "height": 900})
        errors: list[str] = []
        page.on("pageerror", lambda e: errors.append(str(e)[:200]))
        for path in asked():
            name = path.split("?")[0] or "dashboard"
            del errors[:]
            try:
                seen, bad = open_page(page, URL + path, path.split("?")[0] in new)
            except Exception as exc:  # noqa: BLE001
                seen, bad = {}, [f"{type(exc).__name__}: {str(exc)[:200]}"]
            bad += [f"script error: {e}" for e in errors]
            text = seen.pop("text", "")
            if name == "portfolio" and path in new:
                compared, wrong = record_figures(text, record)
                seen["record_months_compared"] = compared
                bad += wrong
                if compared < MIN_FIGURES:
                    bad.append(f"only {compared} of the record's months could be compared, {MIN_FIGURES} are asked")
            dates[name] = seen.get("as_of", "")
            report["pages"][name] = {**seen, "faults": bad}
            report["failures"] += [f"{name}: {f}" for f in bad]
            try:
                page.screenshot(path=str(_shot(f"newlook_{name}.png")))
            except Exception:  # noqa: BLE001 - evidence only
                pass
        if "" in new:
            report["first_screen_s"], bad = first_screen(browser, URL)
            report["failures"] += bad
            report["stock_link"], bad = stock_link_and_back(page, URL)
            report["failures"] += bad
        for name, part in DEEP_LINKS:
            if name in new:
                report["failures"] += [f"{name}: {f}" for f in deep_link(page, URL + name, part)]
        floor, where = committed_as_of("data/nse_market_caps.csv", EXPECTED_SHA)
        report["date_floor"] = {"market_caps": floor, "read_at": where}
        report["failures"] += judge_dates(dates, floor, date.today())
        page.goto(URL, wait_until="domcontentloaded", timeout=120_000)
        app_frame(page)
        _revision(page, report)
        try:
            report["figures_from"] = figures_from(page, URL)
        except Exception as exc:  # noqa: BLE001 - told, never a reason to fail the site
            report["figures_from"] = {"not read": f"{type(exc).__name__}: {str(exc)[:160]}"}
        browser.close()
    if warning := told_of_the_night(report["figures_from"], os.getenv("GITHUB_EVENT_NAME", "")):
        print(warning, flush=True)
    if "portfolio" not in new:
        report["not_checked"] = "Portfolio has no new form: the record's months were not compared"
    return _finish(report, "newlook_qa.json")


def _shot(name: str) -> Path:
    from production_qa import OUT

    OUT.mkdir(parents=True, exist_ok=True)
    return OUT / name


def portfolio_main() -> int:
    """portfolio_production_qa.py's part: the page at the desktop and the phone width, and where the record starts."""
    from playwright.sync_api import sync_playwright

    from production_qa import URL

    report: dict = {"url": URL, "look": "new", "viewports": {}, "failures": []}
    record = json.loads((ROOT / "data" / "track_record.json").read_text(encoding="utf-8"))
    year, month = record["inception"].split("-")
    first = f"{MONTHS[int(month) - 1]} {year}"
    if "portfolio" not in built():
        report["not_checked"] = "Portfolio has no new form"
        return _finish(report, "portfolio_visual_qa.json")
    with sync_playwright() as pw:
        browser = _browser(pw)
        for name, size in (("portfolio_desktop_1280x800", (1280, 800)), ("portfolio_mobile_390x844", (390, 844))):
            page = browser.new_page(viewport={"width": size[0], "height": size[1]})
            try:
                seen, bad = open_page(page, URL + "portfolio", True)
                text = seen.pop("text", "")
                months = record_months(text)
                if months[:1] != [first]:
                    bad.append(f"the record's months do not start at {first}: {months[:3] or 'no such table'}")
                if size[0] <= 600 and seen.get("wide", 0) > 24:
                    bad.append(f"horizontal overflow {seen['wide']}px")
                page.screenshot(path=str(_shot(f"{name}.png")), full_page=True)
            except Exception as exc:  # noqa: BLE001
                seen, bad = {}, [f"{type(exc).__name__}: {str(exc)[:200]}"]
            report["viewports"][name] = {**seen, "faults": bad}
            report["failures"] += [f"{name}: {f}" for f in bad]
            page.close()
        browser.close()
    return _finish(report, "portfolio_visual_qa.json")
