"""S310 F20 (audit 23 Dec 2026, U06-07): a benchmark file one to three sessions short is a warning, not silence.

The audit fails past STALE_SESSIONS (3). Under that, an NSE refusal and a failed Screener top-up printed plain lines
(build_benchmarks.nse_rows, the --update top-up), which the green-run alert does not read. The audit now warns, on
its own `::warning::` path, when a settled session is missing. Sessions are counted on NSE's holiday list
(data/reference/nse/holidays.csv: 24 Nov 2026 is a holiday).
"""

from __future__ import annotations

from datetime import datetime

import pandas as pd

from scripts import build_benchmarks as bb
from src.core.market_time import INDIA_TZ
from src.loaders import benchmark_store as bs

NIGHT = datetime(2026, 11, 26, 23, 15, tzinfo=INDIA_TZ)     # 26 Nov has settled (22:30 IST)


def _daily(end: str) -> pd.DataFrame:
    idx = pd.bdate_range("2009-01-01", end, name="date")
    return pd.DataFrame({"nifty500": 100.0, "nifty50": 100.0, "source": "nse"}, index=idx)


def test_a_file_short_of_a_settled_session_is_warned_of():
    line = bb.lag_warning(_daily("2026-11-25"), NIGHT)
    assert line.startswith("ends 25 Nov 2026, 1 NSE session short of 26 Nov 2026")
    assert "3 NSE sessions" in bb.lag_warning(_daily("2026-11-20"), NIGHT)      # 23, 25, 26 Nov (24th a holiday)
    assert bb.audit(_daily("2026-11-20"), NIGHT.date()) == []                   # the audit still passes it


def test_no_warning_when_current_before_the_settle_or_past_the_audits_limit():
    assert bb.lag_warning(_daily("2026-11-26"), NIGHT) is None
    # At 21:00 IST 26 Nov has not settled: 25 Nov is the session due.
    assert bb.lag_warning(_daily("2026-11-25"), NIGHT.replace(hour=21)) is None
    # Four short is the audit's own failure; one line, not two.
    assert bb.lag_warning(_daily("2026-11-19"), NIGHT) is None
    assert bb.audit(_daily("2026-11-19"), NIGHT.date())


def test_the_audit_run_prints_it_as_a_warning(monkeypatch, capsys):
    monkeypatch.setattr(bs, "read", lambda _path: _daily("2026-11-25"))
    monkeypatch.setattr(bb, "ist_now", lambda: NIGHT)
    assert bb.main(["--audit"]) == 0                                            # a warning, not a failure
    out = capsys.readouterr().out
    assert "::warning::benchmarks.csv: ends 25 Nov 2026, 1 NSE session short of 26 Nov 2026" in out
    assert "audit passed" in out
