"""Prices that reach back, and the studies of past prices the pages quote.

`daily` joins NSE's long daily file (src/loaders/nse_long.py, weekly, since 2008) to the site's own closes, so a reading "since
October 2021" counts sessions. `rule_on_past_prices` is what the site holds of the January 2027 rules run on past prices: the two numbers
of data/backtest_reference.json, and the way there from data/rule_on_past_prices.json, both written every Sunday by the job "Backtest
reference" (scripts/build_rule_past.py says what each part of the second file holds). `counted` gives one part of it.

A part that is missing or old brings "not here yet" back in its place. STUDIES names what no job counts yet.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from src.core.logger import logger

FILE = Path(__file__).resolve().parents[3] / "data" / "backtest_reference.json"
WEEKLY = FILE.with_name("rule_on_past_prices.json")
OLD = 45                # days the weekly file may end before the site's last evening
# How much more a share moves on its results day needs the hour a result was filed; shares back at an old high when the index is needs prices
# before 2008. Three more are counted here since 2010 or 2012 instead of 1998 (studies.py: bad_months, best_two, led_again).
STUDIES = ("jolt", "again")


def _held(path: Path) -> dict:
    from src.loaders import app_pack
    return json.loads(Path(app_pack.resolve(path)).read_text(encoding="utf-8"))


def counted(part: str, day: pd.Timestamp | None = None, path: Path | None = None) -> dict | None:
    """One part of what the rule did on past prices ("on_past_prices", "record_rule", "checks", "since_1999"); None when the file is missing,
    cannot be read or ends more than OLD days before `day`."""
    path = path or WEEKLY
    try:
        held = _held(path)
        if day is not None and (pd.Timestamp(day) - pd.Timestamp(held["prices_to"])).days > OLD:
            return None
        return dict(held[part]) if held.get(part) else None
    except FileNotFoundError:
        return None                     # the job has not written it yet
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        logger.warning("%s: %s could not be read (%s); the page says so.", path.name, part, type(exc).__name__)
        return None


def rule_on_past_prices(path: Path = FILE, day: pd.Timestamp | None = None) -> dict:
    """What the site holds of the rule on past prices: {"fell_pct", "index_fell_pct", "since", "to"}, and with the weekly file `way`: how it fell
    and came back. {} without the first file. The way is left out when it does not end in the same fall."""
    try:
        run = _held(path)["total_market_universe"]
        out = {"fell_pct": round(-run["rule"][1] * 100, 1), "index_fell_pct": round(-run["total_market"][1] * 100, 1), "since": run["from"], "to": run["to"]}
    except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
        logger.warning("%s: the rule on past prices could not be read (%s); the page says so.", path.name, type(exc).__name__)
        return {}
    way = counted("on_past_prices", day, path.with_name(WEEKLY.name))
    if way and abs(way["fall"]["pct"] + out["fell_pct"]) <= .2:
        out["way"] = way
        early = counted("since_1999", day, path.with_name(WEEKLY.name))
        if early:
            out["since_1999"] = {k: early[k] for k in ("pct", "from", "low", "back", "since", "to")}
    return out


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
