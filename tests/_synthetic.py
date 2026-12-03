"""Made-up prices for the engine and backtest tests, and the BSE-gap fixtures (S264 T01-015, T01-018).

Thirteen test files each typed their own random walk, and two the same BSE-gap frames; here there is one of each, and a
file states only what makes its frame its own (seed, size, drift, dates). The draws are the ones the files made before,
frame for frame.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def walk(n: int, cols: int, seed: int, *, end: str | None = None, start: str | None = None, drift=0.0006,
         vol: float = 0.02, width: int = 0, additive: bool = False, by_stock: bool = False) -> pd.DataFrame:
    """`n` business days of `cols` stocks named S0, S1, ... (S00, S01, ... with `width` 2), ending on `end` or starting
    on `start`. Each day's step is `rng.normal(drift, vol)`, `drift` a number or one per stock; the price is 100
    compounded by the steps, or 100 plus their sum with `additive`. `by_stock` draws a stock's whole history before
    the next stock's, as a frame built column by column does."""
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range(start, periods=n) if start is not None else pd.bdate_range(end=end, periods=n)
    if by_stock:
        steps = rng.normal(np.asarray(drift, dtype=float).reshape(-1, 1), vol, (cols, n)).T
    else:
        steps = rng.normal(drift, vol, (n, cols))
    level = 100 + np.cumsum(steps, axis=0) if additive else 100 * np.exp(np.cumsum(steps, axis=0))
    return pd.DataFrame(level, index=idx, columns=[f"S{i:0{width}d}" if width else f"S{i}" for i in range(cols)])


def mixed_walk(n_days: int = 700, n: int = 40, seed: int = 5) -> pd.DataFrame:
    """`n` stocks from 3 Jan 2022, each with its own drift and volatility drawn first (the research-options and
    freeze-bundle tests' frame)."""
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("2022-01-03", periods=n_days)
    drift = rng.normal(0.0004, 0.0006, n)
    vol = rng.uniform(0.008, 0.03, n)
    lr = rng.normal(drift, vol, (n_days, n))
    return pd.DataFrame(100 * np.exp(np.cumsum(lr, axis=0)), index=idx, columns=[f"S{i:02d}" for i in range(n)])


# ── An NSE-only gap and BSE's rows for it (tests/test_bse_fill.py, tests/test_audit_gaps_against_bse.py) ─────────

DAYS = pd.bdate_range("2023-10-02", "2023-11-24")       # 40 sessions
GAP = DAYS[10:25]                                        # NSE has no row for these 15


def nse_close(level: float = 100.0, step: float = 1.01) -> pd.Series:
    """NSE's closes over DAYS, rising by `step` a session, empty on the GAP."""
    s = pd.Series(level * step ** np.arange(len(DAYS)), index=DAYS)
    s[GAP] = np.nan
    return s


def bse_rows(code: int = 500001, close: pd.Series | None = None, isin=None, offset: float = 1.0,
             shares: float = 100.0, days=DAYS, after_offset: float | None = None, gap_shares: float | None = None,
             name: str | None = None) -> pd.DataFrame:
    """BSE rows for one code: NSE's level (or `close`) x `offset` every session, BSE also trading NSE's days;
    `after_offset` from the gap's last day on, `gap_shares` on the gap's days. Named "CO<code>" unless `name`."""
    full = pd.Series(100.0 * 1.01 ** np.arange(len(DAYS)), index=DAYS) if close is None else close
    rows = []
    for d in days:
        f = offset if after_offset is None or d < GAP[-1] else after_offset
        rows.append({"date": d, "code": code, "name": f"CO{code}" if name is None else name,
                     "close": round(float(full[d]) * f, 4),
                     "shares": gap_shares if gap_shares is not None and d in GAP else shares, "isin": isin})
    return pd.DataFrame(rows)
