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
