"""The breadth file is never built on a stand-in benchmark or without a universe (scripts/build_breadth_history.py,
S264 C10-023).

Nifty Total Market's series empty used to measure the 750's "ahead of the market" readings against the Nifty 500
with no word; a universe with no membership timeline used to be left out of a file rewritten whole, dropping every
row the Market page's charts read. Either now stops the build with the committed files kept.
"""
from __future__ import annotations

import pandas as pd

from scripts import build_breadth_history as bbh

COMMITTED = "date,universe,above_200\n2026-12-01,total_market,50.00\n2026-12-01,nifty500,40.00\n"
TIMELINE = {"baseline": {"date": "2021-10-29", "members": ["AAA"]}, "changes": []}
TOTAL_MARKET = pd.Series([14000.0, 14100.0], index=pd.to_datetime(["2026-12-01", "2026-12-02"]))


def _run(monkeypatch, tmp_path, *, total_market, histories):
    """main() on stand-ins; every file it writes goes to tmp_path. Returns (exit code, file kept, benches read)."""
    out = tmp_path / "breadth_history.csv"
    out.write_text(COMMITTED)
    monkeypatch.setattr(bbh, "OUT", out)
    monkeypatch.setattr(bbh, "TESTS", tmp_path / "signal_tests.json")
    monkeypatch.setattr(bbh, "QUALIFIED", tmp_path / "qualified_now.json")
    close = pd.DataFrame({"AAA": [1.0, 1.1]}, index=pd.to_datetime(["2026-12-01", "2026-12-02"]))
    monkeypatch.setattr(bbh.nse_long, "load", lambda with_value=False: (close,))
    import src.ui.views.market_questions_view as mqv
    monkeypatch.setattr(mqv, "total_market", lambda: total_market)
    monkeypatch.setattr(bbh, "index_history", lambda key, full=None: histories.get(key))
    read = {}

    def readings(px, history, bench):
        read[len(read)] = bench
        return pd.DataFrame({"above_200": [55.0]}, index=pd.DatetimeIndex(["2026-12-02"]))

    monkeypatch.setattr(bbh, "readings", readings)
    monkeypatch.setattr(bbh, "chart_readings", lambda px, history: pd.DataFrame(index=pd.DatetimeIndex(["2026-12-02"])))
    monkeypatch.setattr(bbh, "write_qualified", lambda px, history: None)
    monkeypatch.setattr(bbh.signal_tests, "all_tests", lambda *a, **k: {"tests": {}})
    code = bbh.main()
    return code, out.read_text() == COMMITTED, list(read.values())


def test_no_total_market_series_is_not_replaced_by_the_nifty_500(monkeypatch, tmp_path):
    both = {"nifty_total_market": TIMELINE, "nifty_500": TIMELINE}
    code, kept, benches = _run(monkeypatch, tmp_path, total_market=pd.Series(dtype=float), histories=both)
    assert (code, kept, benches) == (1, True, [])


def test_a_universe_without_its_timeline_keeps_the_committed_file(monkeypatch, tmp_path):
    code, kept, _ = _run(monkeypatch, tmp_path, total_market=TOTAL_MARKET,
                         histories={"nifty_total_market": TIMELINE})
    assert (code, kept) == (1, True)
    assert "nifty500" in (tmp_path / "breadth_history.csv").read_text()


def test_with_both_the_750_is_measured_against_total_market(monkeypatch, tmp_path):
    both = {"nifty_total_market": TIMELINE, "nifty_500": TIMELINE}
    code, kept, benches = _run(monkeypatch, tmp_path, total_market=TOTAL_MARKET, histories=both)
    assert code == 0 and not kept
    assert benches[0] is TOTAL_MARKET and benches[1].index.max() >= pd.Timestamp("2026-12-01")
    written = pd.read_csv(tmp_path / "breadth_history.csv")
    assert sorted(written["universe"].unique()) == ["nifty500", "total_market"]
