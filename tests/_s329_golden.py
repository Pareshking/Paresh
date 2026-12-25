"""One small market run through the engine for the live record's rules and every shadow book's, hashed (S329).

Standing alone so the same file runs on the code before S329 (its digest there is the one the test pins):
`python tests/_s329_golden.py <repo root>` prints it.
"""
from __future__ import annotations

import hashlib
import sys

import pandas as pd

STOCKS, FROM, TO = 60, "2023-01-02", "2025-06-30"
# The books there were before S329. A later book is not in the digest: it cannot have been run on the old code.
BOOKS = ("recommendation", "high90", "breadth_long", "skip5", "loose_exit", "loose_exit_skip5", "mid25", "long20")


def _draws(seed: int):
    """Integers from a 64-bit LCG: the same on every platform, numpy and pandas version."""
    state = seed
    while True:
        state = (state * 6364136223846793005 + 1442695040888963407) % (1 << 64)
        yield state >> 33


def market() -> tuple[pd.DataFrame, pd.Series]:
    """Closes of STOCKS stocks and an index, in Python floats rounded to the paisa: bit-identical everywhere."""
    days = pd.bdate_range(FROM, TO)
    close = {}
    for i in range(STOCKS):
        draw, price, out = _draws(500 + i), 100.0 + i, []
        for d in range(len(days)):
            lean = ((i * 7 + d // 60) % 21 - 9) * 2          # the leaders change every 60 sessions
            price = round(price * (1 + (lean + next(draw) % 401 - 200) / 10000.0), 2)
            out.append(price)
        close[f"S{i:02d}"] = out
    draw, level, bench = _draws(77), 1000.0, []
    for _ in days:
        level = round(level * (1 + (4 + next(draw) % 161 - 80) / 10000.0), 2)
        bench.append(level)
    return pd.DataFrame(close, index=days), pd.Series(bench, index=days)


def members(close: pd.DataFrame) -> dict:
    """Fifty on the list, ten of them replaced halfway."""
    names = list(close.columns)
    return {"schema_version": 2, "index": "nifty_500", "baseline": {"date": FROM, "symbols": names[:50]},
            "changes": [{"date": "2024-09-30", "added": names[50:], "removed": names[:10]}], "aliases": {}}


def run(cfg: dict, key: str, months: int = 15, **extra) -> dict:
    from src.engine.backtester import run_backtest
    from src.engine.track_record import run_backtest_kwargs
    close, bench = market()
    return run_backtest(key, close, **run_backtest_kwargs(cfg), sector_map={}, _benchmark_close=bench,
                        backtest_months=months, _membership=members(close), _actions=[], **extra)


def text(result: dict) -> str:
    """The curve and every trade, rounded: what a changed book or price would move."""
    curve = result["equity_curve"]
    trades = result["tradebook"].copy()
    num = trades.select_dtypes("number").columns
    trades[num] = trades[num].astype(float).round(6) + 0.0
    return (curve.astype(float).round(6).to_csv(float_format="%.6f", header=False)
            + trades.to_csv(index=False, float_format="%.6f"))


def digest() -> tuple[str, dict[str, int]]:
    from src.engine.track_record import SHADOWS, TRACK_RECORD_CONFIG
    sha, trades = hashlib.sha256(), {}
    for name, cfg in {"live": TRACK_RECORD_CONFIG, **{k: SHADOWS[k].config for k in BOOKS}}.items():
        result = run(cfg, f"s329_golden_{name}")
        trades[name] = len(result["tradebook"])
        sha.update(f"{name}\n{text(result)}".encode())
    return sha.hexdigest()[:16], trades


if __name__ == "__main__":
    sys.path.insert(0, sys.argv[1])
    print(*digest())
