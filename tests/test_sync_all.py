"""Configuration's "Sync everything behind" starts the night catch-up, owner only, at most once in ten minutes (S249)."""
import inspect
from pathlib import Path

import yaml

from src.core import sync_all

ROOT = Path(__file__).resolve().parents[1]


class _Reply:
    def __init__(self, status, body=None):
        self.status_code, self._body = status, body or {}

    def json(self):
        return self._body


def test_it_dispatches_the_catch_up_on_main_with_page_true():
    sent = {}

    def post(url, **kw):
        sent.update(url=url, **kw)
        return _Reply(204)

    ok, said = sync_all.start("tok", "Pareshking/Paresh", post=post)
    assert ok and said.startswith("Each job whose files are behind runs in turn")
    assert sent["url"] == "https://api.github.com/repos/Pareshking/Paresh/actions/workflows/screener_catchup.yml/dispatches"
    assert sent["json"] == {"ref": "main", "inputs": {"page": "true"}}
    assert sent["headers"]["Authorization"] == "Bearer tok"


def test_it_says_what_went_wrong_and_never_raises():
    assert sync_all.start("", "o/r", post=lambda *a, **k: _Reply(204)) == (
        False, "Needs GITHUB_DISPATCH_TOKEN in the app's secrets (this repository, Actions read and write).")
    ok, said = sync_all.start("tok", "o/r", post=lambda *a, **k: _Reply(403, {"message": "Resource not accessible"}))
    assert not ok and "403: Resource not accessible" in said and "Actions write" in said

    def boom(*a, **k):
        raise ConnectionError("down")

    assert sync_all.start("tok", "o/r", post=boom) == (False, "GitHub could not be reached (ConnectionError).")


def test_one_press_in_ten_minutes_app_wide():
    sync_all._last[0] = float("-inf")
    assert sync_all.claim(now=1000.0) == 0.0
    assert sync_all.claim(now=1060.0) == sync_all.COOLDOWN_S - 60
    assert sync_all.claim(now=1000.0 + sync_all.COOLDOWN_S) == 0.0


def test_only_the_owner_sees_it():
    from src.ui.views import data_view
    src = inspect.getsource(data_view.render_data_view)
    assert "if cv.owner_mode():\n            cv._sync_all_row()" in src


def test_the_workflow_takes_the_page_input_and_retries_only_then():
    wf = yaml.safe_load((ROOT / ".github/workflows/screener_catchup.yml").read_text(encoding="utf-8"))
    on = wf.get(True) or wf["on"]
    assert on["workflow_dispatch"]["inputs"]["page"]["type"] == "boolean"
    step = next(s for s in wf["jobs"]["check"]["steps"] if s.get("name") == "Catch up every other file the pages read")
    assert "inputs.page" in step["env"]["RETRY"] and "!inputs.page" in step["env"]["ESCALATE"]
    assert '--retry "$RETRY"' in step["run"]
