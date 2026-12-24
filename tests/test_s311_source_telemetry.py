"""S311 F32: Production QA's "data loaded from" line on its first live run (51485245146, 24 Dec 2026) read "not read
(the app recorded no source)".

Two faults. QA read the telemetry one second after pressing Back, before the page (which emits it last) had: the
page saved minutes later carried it. And after a code reload the facts start empty while app_source.SOURCES does
not, and a loader whose cache or file is still held records nothing again, so that later page named the four
rankings only.
"""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]

RELOAD = r"""
import json, sys
sys.path.insert(0, sys.argv[1])
from src.loaders import app_source
from src.core import startup_metrics as metrics
app_source.record("nse_closes", "r2")
app_source.record("app_pack", "release")
before = metrics.snapshot()["facts"]
# A pull: app.py drops every src module (code_reload.reload_if_changed, its own drop) and imports them again.
for name in [n for n in sys.modules if n == "src" or n.startswith("src.")]:
    sys.modules.pop(name)
from src.core import startup_metrics as fresh
empty = dict(fresh.snapshot()["facts"])
from src.loaders import app_source as again
facts = fresh.public_snapshot()["facts"]
print("JSON" + json.dumps({"same_module": fresh is metrics, "empty": empty,
                           "sources": {k: v for k, v in facts.items() if k.startswith("source_")}}))
"""


def test_a_code_reload_keeps_the_sources_in_the_telemetry():
    done = subprocess.run([sys.executable, "-c", RELOAD, str(ROOT)], capture_output=True, text=True, cwd=ROOT, timeout=120)
    assert done.returncode == 0, done.stderr[-2000:]
    got = json.loads(next(ln for ln in done.stdout.splitlines() if ln.startswith("JSON"))[4:])
    assert got["same_module"] is False and got["empty"] == {}
    assert got["sources"] == {"source_nse_closes": "r2", "source_app_pack": "release"}


def test_the_store_read_from_r2_is_a_recorded_source(monkeypatch):
    from r2.consumers import r2_streamlit
    from src.core import startup_metrics as metrics
    from src.loaders import app_source, screener_cache

    class Pin:
        dataset, as_of, revision_sha256 = "prices/screener", "2026-12-23", "abc"

    monkeypatch.setattr(r2_streamlit, "enabled", lambda: True)
    monkeypatch.setattr(screener_cache, "_current_pin", lambda key: Pin)
    monkeypatch.setattr(screener_cache, "_read_revision", lambda *a: "frame")
    monkeypatch.setattr(app_source, "SOURCES", {})
    assert screener_cache.fetch_screener_store("k") == ("frame", "abc")
    assert app_source.SOURCES == {"screener_store": "r2"}
    try:
        # The served page never names the vendor; the source is still there.
        assert metrics.public_snapshot()["facts"]["source_store_store"] == "r2"
    finally:
        metrics.forget("source_screener_store")


@pytest.fixture(scope="module")
def qa():
    spec = importlib.util.spec_from_file_location("production_qa_s311", ROOT / "scripts/production_qa.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_qa_waits_for_the_telemetry_a_page_emits_last(qa, monkeypatch):
    reads = iter([None, None, {"facts": {"source_rankings": "r2"}}])
    monkeypatch.setattr(qa, "read_telemetry", lambda page: next(reads))
    monkeypatch.setattr(qa.time, "sleep", lambda s: None)
    assert qa.await_telemetry(object(), 30, poll_s=1) == {"facts": {"source_rankings": "r2"}}


def test_qa_tells_no_telemetry_from_no_source(qa, monkeypatch):
    monkeypatch.setattr(qa, "read_telemetry", lambda page: None)
    assert qa.await_telemetry(object(), 0) is None
    assert qa.judge_data_source(None) == ("not read (no telemetry on the page in 30 s)", [])
    assert qa.judge_data_source({}) == ("not read (the app recorded no source)", [])
