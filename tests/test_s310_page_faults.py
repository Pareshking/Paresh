"""S310 (audit 23 Dec, PR 5): page faults F14, F15, F16, F24 and F25."""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import pandas as pd

from src.engine import systems
from src.engine.extra_universe import (SYSTEM_750, SYSTEM_1000, SYSTEM_COMBINED, SYSTEM_NAMES, SYSTEM_NANO,
                                       UNIVERSE_SHORT)

ROOT = Path(__file__).resolve().parents[1]


def _body(src: str, name: str) -> str:
    body = src[src.index(f"def {name}"):]
    return body[:body.index("\ndef ", 1)]


# ── F14: after a fallback to the 750, the pages follow the served system ─────


def test_f14_app_passes_the_served_system_to_portfolio_screener_and_market():
    app = (ROOT / "app.py").read_text(encoding="utf-8")
    assert "render_portfolio_view(prices=deep_adj_close, rank_df=rank_df, system=system)" in _body(app, "_page_portfolio")
    assert "system=system" in _body(app, "_page_screener")
    assert "system=system" in _body(app, "_page_market")


def test_f14_screener_universe_names_the_served_system_not_the_address(monkeypatch):
    from src.ui import system_param
    from src.ui.views import ranking_view as rv
    monkeypatch.setattr(system_param, "current", lambda: SYSTEM_NANO)   # the address still says Nano
    assert rv.screener_universe(SYSTEM_750) == UNIVERSE_SHORT[SYSTEM_750]
    assert rv.screener_universe() == UNIVERSE_SHORT[SYSTEM_NANO]


def test_f14_portfolio_replays_the_served_system(monkeypatch):
    """The page's record runs on the system app.py served, not on system_param.current()."""
    import src.ui.canonical_book as cb
    from src.ui import system_param
    from src.ui.views import portfolio_page as pp
    seen = []

    class Stop(Exception):
        pass

    def fake_book(prices, bench, system):
        seen.append(system)
        raise Stop

    monkeypatch.setattr(system_param, "current", lambda: SYSTEM_NANO)
    monkeypatch.setattr(cb, "current_book", fake_book)
    monkeypatch.setattr("src.loaders.price_loader.fetch_benchmark_history", lambda period="5y": pd.Series(dtype=float))
    try:
        pp.render(pd.DataFrame(), pd.DataFrame(), SYSTEM_750)
    except Stop:
        pass
    assert seen == [SYSTEM_750]


# ── F15: a system whose month so far cannot be read is marked, not cut short ──


def _rows(monkeypatch, frame_for):
    import src.engine.track_record as tr
    import src.ui.views.track_record_view as trv
    from src.ui.views import portfolio_page as pp
    as_of = "2026-12-10"
    span = lambda lo, hi: [str(m) for m in pd.period_range(lo, hi, freq="M")]   # noqa: E731
    months = {SYSTEM_750: span(systems.inception(SYSTEM_750), "2026-11"), SYSTEM_1000: span("2026-11", "2026-11"),
              SYSTEM_NANO: span("2026-10", "2026-11"), SYSTEM_COMBINED: span("2026-10", "2026-11")}
    monkeypatch.setattr(systems, "ledger_path", lambda sid: sid)
    monkeypatch.setattr(tr, "load_ledger", lambda path, inception: {"months": {m: {"strategy": 0.01} for m in months.get(path, ())}})
    monkeypatch.setattr(trv, "comparison_price_frame", lambda sid, system, prices: frame_for(sid))
    monkeypatch.setattr(trv, "record_mtd", lambda frame, bench, sid: {"mtd_period": "2026-12", "strategy_mtd": 0.03})
    market = pd.Series(100.0, index=pd.bdate_range("2026-09-01", as_of))
    prices = pd.DataFrame({"X": [1.0]}, index=[pd.Timestamp(as_of)])
    return pp, pp._systems(prices, None, SYSTEM_750, market, pd.Timestamp(as_of))


def test_f15_an_unread_system_has_blank_since_cells_and_a_note(monkeypatch, caplog):
    ok = pd.DataFrame({"X": [1.0]})
    pp, rows = _rows(monkeypatch, lambda sid: pd.DataFrame() if sid == SYSTEM_NANO else ok)
    name = SYSTEM_NAMES[SYSTEM_NANO]
    by = {r[0]: r for r in rows[1:]}
    nano = by[name]
    assert nano[1] == pp.UNREAD and nano[2:5] == (None, None, None)
    others = [r for n, r in by.items() if n not in (name, "Nifty Total Market")]
    assert any(r[2] == 3.0 for r in others)                  # the systems that were read keep this month
    assert "prices not read" in caplog.text
    page = SimpleNamespace(systems=rows, as_of=pd.Timestamp("2026-12-10"))
    import html as _html
    text = _html.unescape("".join(pp.section_systems(page)))
    assert f"The figures so far in December could not be read just now for the {name}, so its row is left blank" in text
    assert f"too young ({name}" not in text and f"the {name})" not in text.split("could not be read")[0]


def test_f15_a_raise_is_logged_and_marked_too(monkeypatch, caplog):
    def boom(sid):
        if sid == SYSTEM_1000:
            raise KeyError("store")
        return pd.DataFrame({"X": [1.0]})
    pp, rows = _rows(monkeypatch, boom)
    mine = [r for r in rows[1:] if r[1] == pp.UNREAD]
    assert len(mine) == 1 and mine[0][3] is None
    assert "month so far not read" in caplog.text


def test_f15_nothing_changes_when_every_system_is_read(monkeypatch):
    pp, rows = _rows(monkeypatch, lambda sid: pd.DataFrame({"X": [1.0]}))
    assert not [r for r in rows[1:] if r[1] == pp.UNREAD]


# ── F16: a trade with no days held or no return does not stop the history ────


def test_f16_history_spec_takes_missing_days_and_returns():
    from src.ui.views.portfolio_page import history_spec
    trades = pd.DataFrame({
        "Symbol": ["A", "B"], "Industry": ["X", "Y"],
        "Entry signal date": [pd.Timestamp("2026-11-27"), None], "Entry date": [pd.Timestamp("2026-11-28"), None],
        "Entry price": [10.0, 20.0], "Entry rank": [3, float("nan")], "Entry weight %": [5.0, 5.0],
        "Exit signal date": [None, None], "Exit date": [None, None], "Exit price": [None, None],
        "Exit rank": [float("nan"), float("nan")], "Return %": [0.04, float("nan")],
        "Days held": [float("nan"), 61.0], "Exit rule": ["", ""], "Status": ["Open", "Closed"],
    })
    spec = history_spec(trades, None, [])
    assert spec["trades"][0][12] is None and spec["trades"][1][12] == 61
    assert spec["trades"][1][11] is None
    json.dumps(spec, allow_nan=False)                         # what dash_charts._json does


def test_f16_the_table_does_not_count_a_missing_return_as_a_loser():
    js = (ROOT / "static/dash_charts.js").read_text(encoding="utf-8")
    assert "!na(x[11]) && x[11] <= 0" in js
    assert "${na(x[12]) ? '–' : x[12]}" in js


# ── F24: the Sectors model is not pickled ─────────────────────────────────────


def test_f24_sectors_model_is_a_resource_cache():
    src = (ROOT / "src/ui/views/sector_view.py").read_text(encoding="utf-8")
    head = src[:src.index("def _model(")].rsplit("\n\n", 1)[-1]
    assert "@st.cache_resource" in head and "@st.cache_data" not in head


# ── F25: a held-back session's facts are cleared once it is ranked ────────────


def test_f25_forget_drops_the_deferred_facts():
    from src.core import startup_metrics as metrics
    metrics.note("price_deferred_as_of", "2026-12-22")
    metrics.note("price_deferred_coverage", "700/750")
    metrics.forget("price_deferred_as_of", "price_deferred_coverage", "never_set")
    assert "price_deferred_as_of" not in metrics._facts and "price_deferred_coverage" not in metrics._facts
    app = (ROOT / "app.py").read_text(encoding="utf-8")
    assert 'metrics.forget("price_deferred_as_of", "price_deferred_coverage")' in app
