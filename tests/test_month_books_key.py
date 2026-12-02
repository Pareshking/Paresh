"""S264 C05-011: the month books' cache key holds the membership and the tradebook, not only the prices, so a
change to either with the same prices cannot serve the old books (as run_backtest's key, S233)."""
import pandas as pd

from src.engine import model_record as mr


def test_the_key_changes_with_the_tradebook_and_the_membership(monkeypatch):
    idx = pd.bdate_range("2026-09-01", "2026-11-30")
    prices = pd.DataFrame({"AAA": 100.0}, index=idx)
    keys = []
    monkeypatch.setattr(mr, "_month_books", lambda key, *_a: keys.append(key) or {})
    monkeypatch.setattr(mr, "run_backtest", lambda *_a, **_k: {"tradebook": tb})
    monkeypatch.setattr(mr, "with_live_month", lambda r: r)
    monkeypatch.setattr(mr, "inception", lambda system: pd.Period("2026-10", "M"))
    for members, symbol in (({"index": "a"}, "AAA"), ({"index": "a"}, "BBB"), ({"index": "b"}, "BBB")):
        tb = pd.DataFrame({"Symbol": [symbol], "Weight %": [5.0]})
        monkeypatch.setattr(mr, "membership_for", lambda system, m=members: m)
        mr.record_run_uncached(prices, pd.Series(1.0, index=idx), system="nano")
    assert len(set(keys)) == 3


def test_the_digest_reads_text_columns():
    a = pd.DataFrame({"Symbol": ["A", "B"], "Weight %": [5.0, 4.67]})
    b = a.copy()
    b.loc[1, "Symbol"] = "C"
    assert mr._frame_digest(a) != mr._frame_digest(b) and mr._frame_digest(a) == mr._frame_digest(a.copy())
