"""The real app on its Configuration page, for the AppTest tests of its settings (S264 T01-001).

The page draws all five sections on every run (`render_config_view`), so no widget of it skips a run
of the page. What evicts their state now is a run of ANOTHER page: `st.navigation` draws one page per
run, and Streamlit drops the state of every widget a run did not draw. The three probe apps this
replaces drew one section per run, chosen by a session key, which modelled a left-nav the page no
longer has.

These helpers run app.py itself, on the synthetic market of conftest's `offline_market_data` (pass the
fixture to the test), and move it between pages as AppTest.switch_page does, by the page's hash:
app.py's pages are functions, which switch_page does not take (tests/test_navigation_is_visible.py).
"""
from __future__ import annotations

import sys
from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parents[1] / "app.py")
WEIGHT_KEYS = [f"cfg_w{i}" for i in range(1, 6)]
WINDOWS = ["1M", "3M", "6M", "9M", "12M"]


def go(at: AppTest, page: str) -> AppTest:
    """Run `at` on the page whose url path is `page` ("configuration", "guide")."""
    hashes = [h for h, info in at._registered_pages.items() if info.get("url_pathname") == page]
    assert len(hashes) == 1, at._registered_pages
    at._page_hash = hashes[0]
    at.run()
    assert not at.exception, [e.value[:300] for e in at.exception]
    return at


def open_config(state: dict | None = None) -> AppTest:
    """app.py with `state` in session state: its first run (the Dashboard), then the Configuration page."""
    at = AppTest.from_file(APP, default_timeout=120)
    for key, value in (state or {}).items():
        at.session_state[key] = value
    at.run()
    assert not at.exception, [e.value[:300] for e in at.exception]
    return go(at, "configuration")


def away_and_back(at: AppTest, keys=WEIGHT_KEYS) -> AppTest:
    """To the Guide and back. The run of the Guide must have evicted `keys`, or the test proves nothing."""
    go(at, "guide")
    kept = [k for k in keys if k in at.session_state]
    assert not kept, f"Streamlit did not evict {kept}: the test no longer exercises eviction"
    return go(at, "configuration")


def sliders(at: AppTest) -> dict:
    return {s.label: s.value for s in at.slider}


def weights_shown(at: AppTest) -> list[float]:
    shown = sliders(at)
    return [shown[w] for w in WINDOWS]


def engine_weights() -> list[float]:
    """The normalised vector app.py handed the engine on the last run (startup_metrics "ranking_weights").

    Read from the module app.py imported on that run: when resident memory passes the guard, app.py
    drops every src.* module and imports afresh (tests/test_zeroed_weight_session_recovers.py)."""
    from src.core import startup_metrics

    live = sys.modules.get("src.core.startup_metrics", startup_metrics)
    return live.snapshot()["facts"]["ranking_weights"]


def normalised(ws) -> list[float]:
    return [round(w / sum(ws), 6) for w in ws]


def html_text(at: AppTest) -> str:
    """Every st.html block's body, joined (kit.note, kit.kv_line, the weight bar)."""
    return " ".join(b for b in (getattr(getattr(e, "proto", None), "body", "") for e in at.get("html")) if b)


def said(at: AppTest) -> str:
    """Every warning and note on the run: st.warning, and kit.note's st.html blocks."""
    return " ".join([w.value for w in at.warning] + [html_text(at)])
