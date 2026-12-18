"""QA's deep link probe reads a page once it has drawn, not when its menu first shows.

read_state calls the app "ready" when its menu is on screen; the menu draws before the page under it. The
probe read the body at that moment, so a stock link could read "no stock page" a second before the stock
page arrived (QA 49219024374, 14 Dec 2026; 50204886556, 18 Dec). The mounted form of that check fails QA,
so the same race could fail a healthy deploy.
"""
import importlib.util
import pathlib

_spec = importlib.util.spec_from_file_location(
    "production_qa", pathlib.Path(__file__).resolve().parents[1] / "scripts" / "production_qa.py"
)
production_qa = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(production_qa)

MENU = "Dashboard Actions Screener Portfolio Universe: 750 NIFTY"
STOCK = MENU + " ← Back to screener WELCORP Welspun Corp"


class _Locator:
    def __init__(self, frame): self._frame = frame
    def count(self): return 1
    def inner_text(self, timeout=None): return self._frame.read_body()


class _Frame:
    """A frame whose body and run state move on by one step at each read of the body."""
    url = "https://paresh.streamlit.app/~/+/"

    def __init__(self, steps):
        self._steps, self.reads = steps, 0

    def read_body(self):
        body = self._steps[min(self.reads, len(self._steps) - 1)][0]
        self.reads += 1
        return body

    def locator(self, selector): return _Locator(self)

    def get_attribute(self, selector, name, timeout=None):
        return self._steps[min(self.reads, len(self._steps)) - 1][1]


class _Page:
    def __init__(self, frame): self.frames = [frame]; self.main_frame = frame
    def wait_for_timeout(self, ms): pass


def test_a_stock_page_that_draws_after_the_menu_is_read():
    frame = _Frame([(MENU, "running"), (MENU, "running"), (STOCK, "notRunning")])
    body = production_qa.body_once_drawn(_Page(frame), "Back to screener")
    assert "Back to screener" in body
    assert frame.reads == 3


def test_a_page_without_the_text_returns_once_the_run_has_finished_and_stayed_finished():
    """Configuration never shows "Back to screener": the probe stops after the run is quiet, not at its budget."""
    frame = _Frame([(MENU, "running"), (MENU, "notRunning")])
    body = production_qa.body_once_drawn(_Page(frame), "Back to screener", budget_s=60)
    assert body == MENU
    assert frame.reads == 5   # one read while running, then four quiet reads


def test_a_short_gap_between_two_runs_does_not_end_the_wait():
    frame = _Frame([(MENU, "notRunning"), (MENU, "notRunning"), (MENU, "running"), (STOCK, "notRunning")])
    assert "Back to screener" in production_qa.body_once_drawn(_Page(frame), "Back to screener")


def test_a_run_that_never_finishes_returns_at_the_budget():
    frame = _Frame([(MENU, "running")])
    assert production_qa.body_once_drawn(_Page(frame), "Back to screener", budget_s=0.05) == MENU


def test_the_deep_link_audit_reads_the_drawn_page(monkeypatch):
    seen = []

    class _NavPage:
        url = "https://paresh.streamlit.app/~/+/screener?stock=WELCORP"
        frames: list = []
        def goto(self, target, **kw): seen.append(target)
        def wait_for_timeout(self, ms): pass

    monkeypatch.setattr(production_qa, "read_state", lambda page: {"state": "ready"})
    monkeypatch.setattr(production_qa, "body_once_drawn", lambda page, wanted: STOCK)
    out = production_qa.audit_deep_links(_NavPage())
    assert len(seen) == 4
    assert out["mounted_query"]["reached_stock_page"] is True
    assert out["short_query"]["symbol_shown"] is True
