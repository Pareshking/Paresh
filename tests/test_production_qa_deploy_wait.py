"""The deploy-swap wait keeps to DEPLOY_WAIT_S (C12-005).

The loop checked its deadline only at the top of a pass, and each pass could then
spend READY_BUDGET_S (420 s) polling for readiness and METRICS_WAIT_S (180 s)
reading telemetry: about 10 minutes against a reported 300 s budget.
"""
import importlib
import sys
from pathlib import Path
from types import SimpleNamespace

_SCRIPTS = str(Path(__file__).resolve().parents[1] / "scripts")


def _qa(monkeypatch):
    monkeypatch.setenv("UMIYA_EXPECTED_SHA", "a" * 40)
    if _SCRIPTS not in sys.path:
        sys.path.insert(0, _SCRIPTS)
    import production_qa

    return importlib.reload(production_qa)


class _Clock:
    """perf_counter and sleep on a clock that only moves when told to."""

    def __init__(self):
        self.now = 1000.0

    def perf_counter(self):
        return self.now

    def sleep(self, s):
        assert s >= 0
        self.now += s


def _never_swaps(monkeypatch, qa, clock):
    """An app that never becomes ready again and keeps serving the old build."""
    monkeypatch.setattr(qa, "time", SimpleNamespace(perf_counter=clock.perf_counter, sleep=clock.sleep))
    monkeypatch.setattr(qa, "_serves_expected", lambda served: False)

    def read_state(page):
        clock.now += 1.0           # one DOM read
        return {"state": "loading"}

    monkeypatch.setattr(qa, "read_state", read_state)
    monkeypatch.setattr(qa, "read_telemetry", lambda page: None)   # telemetry never comes back
    return SimpleNamespace(reload=lambda **kw: setattr(clock, "now", clock.now + 5.0))


def test_the_wait_for_a_deploy_swap_ends_near_its_budget(monkeypatch):
    qa = _qa(monkeypatch)
    clock = _Clock()
    page = _never_swaps(monkeypatch, qa, clock)
    start = clock.now
    deadline = start + qa.DEPLOY_WAIT_S

    served, why = qa.wait_for_deploy(page, "b" * 7, "ok", deadline, start)

    # After the deadline only one pass's fixed steps may run: a reload (5 s here),
    # one state read (1 s) and one telemetry read (instant here).
    assert clock.now - start <= qa.DEPLOY_WAIT_S + 5.0 + 1.0
    assert (served, why) == (None, "no_telemetry_element")


def test_a_build_that_swaps_in_time_is_still_waited_for(monkeypatch):
    qa = _qa(monkeypatch)
    clock = _Clock()
    page = _never_swaps(monkeypatch, qa, clock)
    reads = iter([{"revision": "b" * 7}, {"revision": "a" * 7}])
    monkeypatch.setattr(qa, "read_telemetry", lambda page: next(reads))
    monkeypatch.setattr(qa, "_serves_expected", lambda served: served.startswith("a"))
    monkeypatch.setattr(qa, "read_state", lambda page: {"state": "ready"})
    start = clock.now

    served, why = qa.wait_for_deploy(page, "b" * 7, "ok", start + qa.DEPLOY_WAIT_S, start)

    # Two passes: the first reload still serves the old build, the second the new one.
    assert (served, why) == ("a" * 7, "ok")
    assert clock.now - start == 2 * (qa.POLL_S + 5.0)
