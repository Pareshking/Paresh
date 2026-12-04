"""Exit dates mix dates and words; parsing must not warn or change (production log, 7 Nov).

S264 T01-025: this used to assert pandas' own `to_datetime(format="mixed")` and no app code, so
a call site dropping `format="mixed"` (the production-log warning) passed. It now drives the app's
own readers of the "Exit Date" column with warnings raised as errors.
"""
import warnings

import pandas as pd

from src.engine import swap_evidence

EXITS = ["–", "06 Nov 2026", "Not exited (mark 06 Nov 2026)", "02 Mar 2026"]


def test_mixed_exit_dates_parse_without_a_warning_and_as_before(monkeypatch):
    """swap_evidence.from_record reads the sells from the record's closed trades."""
    seen = {}
    monkeypatch.setattr(swap_evidence, "evidence", lambda buys, sells, *a, **k: seen.update(sells=sells) or "ok")
    history = {
        "tradebook": pd.DataFrame({"Action": ["🟢 BUY"], "Symbol": ["AAA"],
                                   "Period": ["02 Feb 2026 → 27 Feb 2026"]}),
        "trades": pd.DataFrame({"Symbol": ["W", "X", "Y", "Z"], "Status": ["Closed"] * 4, "Exit Date": EXITS}),
    }
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        assert swap_evidence.from_record(history, pd.DataFrame(), pd.Series(dtype=float)) == "ok"
    # The words parse to nothing and drop out; the dates parse as before.
    assert seen["sells"] == [("X", pd.Timestamp("2026-11-06")), ("Z", pd.Timestamp("2026-03-02"))]


# ── model_record's two readers (S264 T01-025: src/engine/model_record.py:248 and :318) ─────────────────────────

def _closed(status=("Closed",) * 4):
    """Closed trades whose first exit is a word, so a reader without format="mixed" cannot infer one and warns."""
    return pd.DataFrame({"Symbol": ["W", "X", "Y", "Z"], "Status": list(status), "Exit Date": EXITS})


def test_the_record_run_drops_pre_inception_exits_without_a_warning(monkeypatch):
    """record_run_uncached keeps closed trades that exit on or after inception, or have no exit date."""
    from src.engine import model_record as mr

    idx = pd.bdate_range("2026-01-01", "2026-11-06")
    prices = pd.DataFrame({"AAA": 100.0}, index=idx)
    monkeypatch.setattr(mr, "inception", lambda system: pd.Period("2026-04", "M"))
    monkeypatch.setattr(mr, "load_events", lambda: [])
    monkeypatch.setattr(mr, "membership_for", lambda system: None)
    monkeypatch.setattr(mr.former_members, "with_former_members", lambda p, m: p)
    monkeypatch.setattr(mr, "record_sector_map", lambda cols, system=None: {})
    monkeypatch.setattr(mr, "run_backtest", lambda *_a, **_k: {"closed_trades": _closed()})
    monkeypatch.setattr(mr, "with_live_month", lambda r: r)       # :318 is the next test's
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        out = mr.record_run_uncached(prices, pd.Series(1.0, index=idx), system="nano")
    # "02 Mar 2026" is before April's inception and goes; the words parse to nothing and stay.
    assert out["closed_trades"]["Symbol"].tolist() == ["W", "X", "Y"]


def test_the_live_month_replaces_the_fill_days_exits_without_a_warning():
    """with_live_month drops the open rows and the exits on the fill day; the live month's sells take their place."""
    from src.engine import model_record as mr

    fill, as_of = pd.Timestamp("2026-11-06"), pd.Timestamp("2026-11-20")
    result = {
        "month_changes": pd.DataFrame({"Action": ["🔴 SOLD"], "Symbol": ["X"], "Entry Date": [pd.Timestamp("2026-10-01")],
                                       "Entry Price": [90.0], "Exit Price": [99.0], "Return %": [10.0],
                                       "Weight %": [5.0], "Reason": ["Trend Breakdown"]}),
        "live_meta": {"fill_date": fill, "as_of": as_of},
        "closed_trades": _closed(status=("Closed", "Closed", "Open", "Closed")),
        "tradebook": pd.DataFrame({"Period Start": [pd.Timestamp("2026-10-01")], "Symbol": ["X"]}),
    }
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        out = mr.with_live_month(result)["closed_trades"]
    # W ("–") and Z stay; X's 6 Nov exit is the fill day's and Y is open, so both go; the live sell of X comes in.
    assert out["Symbol"].tolist() == ["W", "Z", "X"]
    assert out["Exit Date"].tolist() == ["–", "02 Mar 2026", "06 Nov 2026"]
