"""S259 / S211 (owner, 24 Nov 2026; DATA_CORRECTNESS §4): a year is 252 sessions wherever a daily figure is
annualised. Portfolio's risk table used 250 while the backtester used 252 (METHODS_REVIEW_2026-11-24 item 8)."""
import inspect
import re

from src.engine import backtester, portfolio_report


def test_portfolio_annualises_over_252_sessions_as_the_backtester():
    assert portfolio_report.YEAR == 252
    # Both read the one constant (S264 C05-033); no session count is typed into the backtester.
    src = inspect.getsource(backtester)
    assert re.findall(r"np\.sqrt\((\d+)\)", src) == []
    assert "np.sqrt(SESSIONS_PER_YEAR)" in src and portfolio_report.YEAR is backtester.SESSIONS_PER_YEAR
