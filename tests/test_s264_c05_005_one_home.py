"""S264 C05-005 and C14-014: one home for "a year" and for volatility.

The audit found the return and risk formulas re-typed in eight modules and thirteen research scripts. Earlier rounds
moved the backtest's (C05-004), the hit rate (C05-003), the part-year rule (C04-023) and the research Sharpe grid
(C12-026) into `src/engine/metrics.py`. Round 29 (4 Dec 2026) moves the copies left, with no figure changed:

- `book_risk` and `portfolio_report` take their volatility from `metrics.annual_volatility`;
- `portfolio_report`'s "A year, since start" and `after_tax.cagr` take theirs from `metrics.cagr`;
- nine research scripts that compound over 365.25-day years take `metrics.calendar_years` and `metrics.cagr`, and
  three take `metrics.annual_volatility`.

Measured on 4 Dec against the code before the move: 200 synthetic books gave the Portfolio page's period and risk
rows bit for bit; `after_tax.cagr` moved by 1.2e-14 points at most, and 500 research figures by 2.1e-14 at most,
equal at two decimals. What stays apart is the owner's: the record's month-count "a year" (12/n, C04-005) and the
research scripts that follow it; the score's "Sharpe", which is the window's and not annualised by the owner's
rule (STOCK_REQUIREMENTS row 15).
"""
from __future__ import annotations

import io
import tokenize
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from src.core.config import DAYS_PER_YEAR, SESSIONS_PER_YEAR
from src.engine import after_tax, metrics, portfolio_report

ROOT = Path(__file__).resolve().parents[1]
CALENDAR_SCRIPTS = ("backtest_mockup_numbers", "cost_and_index_tax", "exit_universes", "fixed_buys", "let_winners_run",
                    "loose_exit_checks", "rebalance_rules_after_tax", "rs_supertrend", "special_dividend_line")


def _code(path: Path) -> str:
    """The file's code with comments and strings taken out."""
    keep = []
    for tok in tokenize.generate_tokens(io.StringIO(path.read_text(encoding="utf-8")).readline):
        if tok.type not in (tokenize.COMMENT, tokenize.STRING) and tok.type != getattr(tokenize, "FSTRING_MIDDLE", -1):
            keep.append(tok.string)
    return " ".join(keep)


@pytest.mark.parametrize("module", ["src/engine/book_risk.py", "src/engine/portfolio_report.py"])
def test_the_pages_volatility_is_metrics(module):
    code = _code(ROOT / module)
    assert "std ( ddof = 0 ) * np . sqrt" not in code, f"{module} re-types the annual volatility"
    assert "annual_volatility" in code


def test_after_tax_a_year_is_metrics_cagr():
    for v0, v1, yrs in ((1e7, 3.4e7, 16.2), (1e7, 0.8e7, 2.5), (1e7, 1e7, 1.0)):
        assert after_tax.cagr(v0, v1, yrs) == pytest.approx(metrics.cagr(v1 / v0 - 1, yrs) * 100, rel=1e-12, abs=1e-12)
        assert after_tax.cagr(v0, v1, yrs) == pytest.approx(((v1 / v0) ** (1 / yrs) - 1) * 100, rel=1e-12, abs=1e-12)


def _book(seed: int, sessions: int) -> tuple[pd.Series, pd.Series]:
    rng = np.random.default_rng(seed)
    days = pd.bdate_range("2023-01-02", periods=sessions)
    book = pd.Series(1e6 * np.cumprod(1 + rng.normal(0.0006, 0.012, sessions)), index=days)
    market = pd.Series(2e4 * np.cumprod(1 + rng.normal(0.0004, 0.009, sessions)), index=days)
    return book, market


def test_portfolio_a_year_and_risk_read_metrics():
    book, market = _book(7, 700)
    rows = {r[0]: r for r in portfolio_report.periods(book, market, market, book.index[-1])}
    yrs = (book.index[-1] - book.index[0]).days / DAYS_PER_YEAR
    want = ((book.iloc[-1] / book.iloc[0]) ** (1 / yrs) - 1) * 100
    assert rows["A year, since start"][1] == pytest.approx(want, rel=1e-12)
    first = portfolio_report.risk(book, market)[0]
    x = pd.concat([book.pct_change(fill_method=None), market.pct_change(fill_method=None)], axis=1,
                  join="inner").dropna()       # "Since ...": the whole record
    assert len(x) == first.sessions
    assert first.vol == pytest.approx(float(x.iloc[:, 0].std(ddof=0) * np.sqrt(SESSIONS_PER_YEAR) * 100), rel=1e-12)


def test_a_part_year_is_not_scaled_up_on_portfolio():
    book, market = _book(3, 200)        # under a year of calendar time
    labels = [r[0] for r in portfolio_report.periods(book, market, market, book.index[-1])]
    assert "A year, since start" not in labels
    assert portfolio_report.MIN_YEARS_TO_ANNUALISE == metrics.MIN_YEARS_TO_ANNUALISE


@pytest.mark.parametrize("name", CALENDAR_SCRIPTS)
def test_research_compounds_through_metrics(name):
    code = _code(ROOT / "scripts" / "research" / f"{name}.py")
    assert "365.25" not in code, f"{name} types its own year"
    assert "np . sqrt ( 252 )" not in code, f"{name} types its own annualiser"
    assert "metrics . calendar_years" in code or "metrics . cagr" in code
