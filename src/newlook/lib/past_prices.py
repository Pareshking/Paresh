"""Prices that reach back, and the studies of past prices the pages quote.

`daily` joins NSE's long daily file (src/loaders/nse_long.py, weekly, since 2008) to the site's own closes, so a reading "since
October 2021" counts sessions. `rule_on_past_prices` is what the site holds of the January 2027 rules run on past prices:
data/backtest_reference.json, written every Sunday by the job "Backtest reference". That job runs the rules on the Nifty Total Market since
October 2021 and keeps two numbers of each run; the pictures of the run need the run itself. Until the job keeps it, they are not here:

    "on_past_prices" in data/backtest_reference.json, about 10 KB more: the weekly distance from the high (deep), when it was back
    (back_on), the waits behind the index (waits), how many shares each list changed (change), how many months tell skill from luck
    (needed), what the best three made of a month (step_usual). Read by the Dashboard, the Portfolio and the Backtest.

Three more figures need what the site's server does not hold; `STUDIES` names them. The page says "not here yet" in their places.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from src.core.logger import logger
from src.newlook.lib.book_figures import number

FILE = Path(__file__).resolve().parents[3] / "data" / "backtest_reference.json"
# Counts that need the hour a result was filed (jolt: how much more a share moves on its results day), or prices before 2008 (again: shares
# back at an old high when the index is; since_1999: the rule since July 1999). Three more are counted here since 2010 or 2012 instead of
# 1998 (studies.py: bad_months, best_two, led_again).
STUDIES = ("deep", "back_on", "waits", "change", "needed", "step_usual", "jolt", "again", "since_1999")


def rule_on_past_prices(path: Path = FILE) -> dict:
    """What the site holds of the rule on past prices: {"fell_pct", "index_fell_pct", "since", "to"}, and the block "on_past_prices" when it
    is there. {} without the file."""
    from src.loaders import app_pack
    try:
        held = json.loads(Path(app_pack.resolve(path)).read_text(encoding="utf-8"))
        run = held["total_market_universe"]
        return {"fell_pct": number(-run["rule"][1] * 100, 4), "index_fell_pct": number(-run["total_market"][1] * 100, 4), "since": run["from"], "to": run["to"],
                **{k: v for k, v in (held.get("on_past_prices") or {}).items() if k in STUDIES}}
    except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
        logger.warning("%s: the rule on past prices could not be read (%s); the page says so.", path.name, type(exc).__name__)
        return {}


def one_block(frame: pd.DataFrame) -> pd.DataFrame:
    """The same closes in one piece of memory. Joined and re-indexed frames keep a piece for every company, and the ranking of a past day
    then takes seven times as long (1.1 s against 7.5 s for 14 days of the 750, 31 December 2026); the answers are the same."""
    return pd.DataFrame(frame.to_numpy("float64", copy=True), index=frame.index, columns=frame.columns)


def join(long: pd.DataFrame | None, own: pd.DataFrame) -> pd.DataFrame:
    """The long file's closes, then `own` after its last day. The two may stand on different splits, so each company's old part is
    put on `own`'s basis at the last day both have; a company the long file lacks keeps its own column."""
    if long is None or long.empty:
        return one_block(own)
    long = long[long.index <= own.index[-1]].astype("float64")
    after = own[own.index > long.index[-1]]
    both = [c for c in own.columns if c in long.columns]
    a, b = long[both], own[both].reindex(long.index)
    common = a.where(b.notna()).ffill().iloc[-1]
    scale = (b.where(a.notna()).ffill().iloc[-1] / common).where(lambda s: s > 0).fillna(1.0)
    old = long.copy()
    old[both] = a * scale
    extra = own[[c for c in own.columns if c not in long.columns]].reindex(long.index)
    return one_block(pd.concat([pd.concat([old, extra], axis=1), after.reindex(columns=[*old.columns, *extra.columns])]))


def daily(own: pd.DataFrame, wanted, since: str) -> tuple[pd.DataFrame, pd.Timestamp | None]:
    """(daily closes of `wanted` since `since`, the long file's last day). Without the long file, None and the site's own closes alone,
    which are daily for about the last year."""
    from src.loaders import nse_long
    wanted = sorted(set(wanted) | set(own.columns))
    long = nse_long.load_columns(wanted, start=pd.Timestamp(since))
    return join(long, own), None if long is None or long.empty else min(long.index[-1], own.index[-1])
