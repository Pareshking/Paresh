"""Every number of the site's rule that a page says in a sentence, from the record's own configuration (track_record.live_config_at): typed in one place
only, there (S447). Guide, Screener, Stock and Watchlist read it as `rn`; Actions and Dashboard read
their few in `rules`, from the same place."""
from __future__ import annotations

import pandas as pd

from src.engine.track_record import LATER_SIGNAL, live_config_at


def rule_figures(day: pd.Timestamp) -> dict:
    """Every number of the rules the next check applies, and of those until December 2026."""
    from src.core.config import DEFAULT_TRANSACTION_COST_BPS, HIGH_52W_MIN_OBSERVATIONS, STATUTORY_COST_BPS
    from src.engine.backtester import EMA_MIN_PRINTS
    from src.engine.momentum import MIN_OBSERVATIONS
    from src.engine.rebalance_calendar import next_rebalance
    now, old = live_config_at(max(next_rebalance(day)[0], pd.Timestamp(LATER_SIGNAL))), live_config_at(pd.Timestamp(LATER_SIGNAL) - pd.Timedelta(days=1))
    pc = lambda v: round(v * 100)  # noqa: E731
    return {"n": int(now["top_n"]), "line": int(now["buffer_n"]), "high": pc(1 - now["high_pct"]), "sector": pc(now["sector_cap"]),
            "cost": DEFAULT_TRANSACTION_COST_BPS / 100, "fixed": STATUTORY_COST_BPS / 100, "side": DEFAULT_TRANSACTION_COST_BPS / 200, "parts": [pc(w) for w in now["config_weights"]],
            "top": pc(now["hold_cap"]), "each": pc(now["buy_size"]), "back": list(now["weight_reset_months"]), "since": LATER_SIGNAL,
            "buy": int(now["ema_period"]), "keep": int(now["exit_ema_period"]), "old": {"line": int(old["buffer_n"]), "keep": int(old["ema_period"])},
            "first": int(EMA_MIN_PRINTS), "minrank": int(MIN_OBSERVATIONS), "minhigh": int(HIGH_52W_MIN_OBSERVATIONS)}
