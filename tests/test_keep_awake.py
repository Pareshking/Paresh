"""S202 (owner, 23 Nov 2026): the app is kept awake by a light visit every 4 hours; the full
Production QA runs on each push to main and once a day."""
from __future__ import annotations

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WF = ROOT / ".github" / "workflows"


def _wf(name):
    import yaml   # pinned in requirements.txt: a missing PyYAML fails here instead of skipping
    doc = yaml.safe_load((WF / name).read_text(encoding="utf-8"))
    return doc, doc.get("on", doc.get(True))


def test_the_keep_awake_visit_runs_well_inside_streamlits_12_hours():
    doc, on = _wf("keep_awake.yml")
    (cron,) = [c["cron"] for c in on["schedule"]]
    hours = cron.split()[1]
    assert hours == "*/4", cron        # three chances inside 12 h when GitHub skips a slot
    steps = doc["jobs"]["visit"]["steps"]
    assert any("keep_awake.py" in str(s.get("run", "")) for s in steps)
    assert not any("playwright install" in str(s.get("run", "")) for s in steps)   # the runner's Chrome


def test_production_qa_runs_on_push_and_once_a_day():
    _, on = _wf("v1-production-qa.yml")
    assert "push" in on
    (cron,) = [c["cron"] for c in on["schedule"]]
    minute, hour = cron.split()[:2]
    assert minute.isdigit() and hour.isdigit(), cron
    assert cron.split()[2:] == ["*", "*", "*"], cron       # every day, not a weekly or monthly slot


# ── The visit itself, through a stand-in browser (S264 T02-002: this was a grep of the script) ──

def _keep_awake(monkeypatch, *, wakes: bool):
    """scripts/keep_awake.py with Playwright replaced by a page that shows Streamlit's sleep screen
    until its wake button is pressed (and then renders the app if `wakes`), and a clock that moves
    3 s on each wait."""
    import importlib.util
    import sys
    import types

    monkeypatch.delenv("KEEP_AWAKE_CHANNEL", raising=False)
    seen = {"clicks": 0, "channel": None, "closed": False}

    class Page:
        awake = False

        @property
        def frames(self):
            app = self.awake
            return [types.SimpleNamespace(query_selector=lambda sel: object() if app and sel == ka.APP else None)]

        def goto(self, url, **_):
            seen["url"] = url

        def content(self):
            return "" if self.awake else "<p>This app has gone to sleep.</p><button>Yes, get this app back up!</button>"

        def get_by_role(self, role, name, exact):
            page = self

            def click():
                seen["clicks"] += 1
                page.awake = wakes
            button = types.SimpleNamespace(click=click)
            return types.SimpleNamespace(first=button) if role == "button" and name == "get this app back up" else None

    class Browser:
        def new_page(self):
            return Page()

        def close(self):
            seen["closed"] = True

    class Playwright:
        def __enter__(self):
            def launch(channel=None):
                seen["channel"] = channel
                return Browser()
            return types.SimpleNamespace(chromium=types.SimpleNamespace(launch=launch))

        def __exit__(self, *exc):
            return False

    fake = types.ModuleType("playwright.sync_api")
    fake.sync_playwright = Playwright
    monkeypatch.setitem(sys.modules, "playwright", types.ModuleType("playwright"))
    monkeypatch.setitem(sys.modules, "playwright.sync_api", fake)
    spec = importlib.util.spec_from_file_location("keep_awake_under_test", ROOT / "scripts" / "keep_awake.py")
    ka = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ka)
    clock = [0.0]
    monkeypatch.setattr(ka, "time", types.SimpleNamespace(monotonic=lambda: clock[0],
                                                        sleep=lambda s: clock.__setitem__(0, clock[0] + s)))
    return ka, seen


def test_the_visit_wakes_a_sleeping_app_and_fails_when_it_cannot(monkeypatch, capsys):
    ka, seen = _keep_awake(monkeypatch, wakes=True)
    assert ka.main() == 0
    assert seen["clicks"] == 1 and seen["channel"] == "chrome" and seen["closed"]
    assert "woken from sleep" in capsys.readouterr().out

    ka, seen = _keep_awake(monkeypatch, wakes=False)
    assert ka.main() == 1                                   # the scheduled-failure alert fires
    assert seen["clicks"] == 1, "the wake button is pressed once, not on every wait"
    assert "did not render" in capsys.readouterr().out
