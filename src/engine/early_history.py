"""The Backtest before 2010: NSE's prices of 1997 to 2009 joined to the long file, by the period's own rules (S334).

User, 26 Dec 2026: "I want Backtest module to be updated and it goes live". The two files stay apart (nse_early.py and
nse_long.py read them) and are joined here only for a run that starts before 2010: a run from 2010 reads the long file
alone, as it did, so none of its figures move.

What differs before 2010, each rule from the plan approved on 26 Dec 2026 (docs/archive/S331_TEST_PLAN_2026-12-26.md):
- a share that did not trade on the fill day is not bought, nor one that has not traded in the last 5 sessions;
- nor one that went over 30 days without a trade in the year before: its 12-month return would cross the gap;
- a share silent for 20 sessions, on NSE and on BSE, is out: from the day after its last trade it is worth `stop_value` of its
  last price, so whoever holds it sells there. A holder could not know on the first day; nor could he have sold;
- one that left because it was merged, restructured or bought out is worth its last price: its holder was paid. Until 27 Dec 2026
  it was marked down too, and all 20 such sales of the plan's test were of these (docs/archive/S331_TEST_RESULTS_2026-12-26.md);
- one whose terms gave its holders nothing is worth nothing (Global Trust Bank, August 2004; user, 27 Dec 2026: "Zero");
- the cost of a trade is the period's (COSTS), not today's;
- an optional floor on the share of all trading, in millionths: a rupee amount means nothing across the years.

Pure functions: no Streamlit, no files but the lists' JSON.
"""
from __future__ import annotations

import json
import os
from collections.abc import Iterable
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

LISTS_FILE = Path(__file__).resolve().parents[2] / "data" / "reference" / "early_lists.json"
JOIN = pd.Timestamp("2010-01-01")           # from this day every price and list is the live history's
FIRST_MONTH = pd.Period("1999-07", "M")     # the Nifty 500's closes on file begin on 7 Jun 1999 (data/benchmarks.csv)
SILENT_OUT, SILENT_BUY, GAP_DAYS, GAP_BARS_FOR = 20, 5, 30, 365
STOP_SHOWN, LOOK_AFTER = 45, 70
NOTHING = 1e-4                              # of the last price: the engine reads a close of exactly 0 as no price
FLOOR_WINDOW, FLOOR_MIN = 60, 50
# A round trip in basis points from each date: twice the plan's cost a side (three published averages for liquid shares).
COSTS: tuple[tuple[str, float], ...] = (("1998-01-01", 300.0), ("2001-01-01", 120.0), ("2004-10-01", 100.0))


def lists(path: Path | str = LISTS_FILE) -> dict[str, Any] | None:
    """The indices' lists and the sectors before 2010 (nse_index_rebuild/pre2010/publish_files.py), or None.

    None also when the environment says UMIYA_EARLY_BACKTEST=0: the Backtest page is then as it was before S334, without a
    revert. In Streamlit Cloud: a line UMIYA_EARLY_BACKTEST = "0" in the app's secrets."""
    if os.environ.get("UMIYA_EARLY_BACKTEST", "1").strip().lower() in ("0", "false", "off", "no"):
        return None
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def join_membership(key: str, live: dict[str, Any], early: dict[str, Any]) -> dict[str, Any]:
    """One index's timeline from its first list on file to today, in the form membership.members_on reads.

    The last list before 2010 is the live timeline's first (checked when the file is written), so its baseline becomes
    no change at all. Nifty 100: the Nifty 50 and the Next 50 together, from the day both exist."""
    if key == "nifty_100":
        from src.engine.systems import combined_history

        a, b = (early["indices"].get(k) for k in ("nifty_50", "nifty_next_50"))
        if not a or not b:
            return live
        first = combined_history({**a, "aliases": {}}, {**b, "aliases": {}})
    else:
        first = early["indices"].get(key)
    if not first:
        return live
    baseline, changes = first["baseline"], list(first["changes"])
    members = set(baseline["symbols"])
    for c in changes:
        members = (members - set(c.get("removed") or [])) | set(c.get("added") or [])
    now = set(live["baseline"]["symbols"])
    if members != now:                      # never silent: the join itself becomes a dated change
        changes.append({"date": JOIN.date().isoformat(), "added": sorted(now - members), "removed": sorted(members - now)})
    return {**live, "baseline": baseline, "changes": changes + list(live["changes"])}


def join_close(early: pd.DataFrame, long: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    """(closes 1997 to date on today's basis, the shares whose two files share no session to scale by).

    A share in both files keeps the early file's days before 2010, multiplied by the ratio of the two at their last common
    session: what the long file has taken out since. One only in the long file (it joined an index later) keeps its own
    2008 and 2009; one only in the early file ends where it ended."""
    before = long.loc[long.index < JOIN]
    both = [c for c in early.columns if c in long.columns]
    ratio = before[both].reindex(early.index) / early[both]
    scale = ratio.ffill().iloc[-1]
    unscaled = sorted(scale.index[scale.isna()])
    old = early.loc[early.index < JOIN].mul(scale.reindex(early.columns).fillna(1.0), axis=1)
    return put_together(old, long), unscaled


def put_together(old: pd.DataFrame, long: pd.DataFrame) -> pd.DataFrame:
    """The closes before 2010 (`old`) with the long file's after, both on one basis already: nothing is scaled here.

    The two blocks of the one price file (src/loaders/price_history.py, S342), or join_close's once it has scaled the first."""
    before, after = long.loc[long.index < JOIN], long.loc[long.index >= JOIN]
    rest = [c for c in long.columns if c not in old.columns]
    old = pd.concat([old, before[rest].reindex(old.index)], axis=1)
    out = pd.concat([old, after.reindex(columns=old.columns)])
    del old
    return out.astype("float64")


def _silent(traded: np.ndarray) -> np.ndarray:
    """Sessions since each share's last trade, a row a session; a large number before its first."""
    rows = np.arange(len(traded), dtype="int32")[:, None]
    at = np.where(traded, rows, np.int32(-10 ** 6))
    return rows - np.maximum.accumulate(at, axis=0, out=at)


def period_rules(close: pd.DataFrame, share: pd.DataFrame | None = None, *, stop_value: float = 0.5,
                 floor: float = 0.0, paid: Iterable[str] = (),
                 nothing: Iterable[str] = ()) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """(the closes the engine reads, which shares may be bought at each signal, when each share was silent: symbol ->
    [(first day without a trade, the day it traded again or None)]), for closes joined by `join_close`.

    Closes: a day without a trade carries the last one for up to 20 sessions; a longer silence is worth `stop_value` of the
    last price from its first day, for 45 sessions or until the share trades again, so the next monthly review meets it.
    `paid`: the shares whose last silence is worth the whole of it (`lists()["paid"]`); an earlier one of theirs is not.
    `nothing`: the ones whose holders got nothing at the end (`lists()["nothing"]`).
    `share`: each share's part of the day's trading in millionths, read only with a `floor`: the median of the last
    60 sessions (50 at least) must reach it. From 2010 nothing is changed and everything may be bought, as in a run from
    2010. `close` is changed in place and returned: a second copy of 27 years is 90 MB on a small server.
    """
    old = int(close.index.searchsorted(JOIN))
    n = min(len(close), old + LOOK_AFTER)              # a silence that began in 2009 can run on into 2010
    part = close.iloc[:n]
    traded = part.notna().to_numpy()
    since = _silent(traded)
    until = _silent(traded[::-1])[::-1]                # sessions until the next trade, counted from the other end
    row = np.arange(n, dtype="int32")[:, None]
    began_old = (since < 10 ** 5) & (row - since < old)
    quiet = ~traded & began_old
    short = since + until - 1 < SILENT_OUT
    px = part.to_numpy(copy=True)
    carried = part.ffill().to_numpy()
    fill = quiet & short & (row < old)
    px[fill] = carried[fill]
    fill = quiet & ~short & (since <= STOP_SHOWN)
    last_silence = until > 10 ** 5                                   # it never trades again
    worth = np.where(close.columns.isin(list(paid)) & last_silence, 1.0, float(stop_value))
    worth = np.where(close.columns.isin(list(nothing)) & last_silence, NOTHING, worth)
    px[fill] = carried[fill] * worth[fill]
    stopped: dict[str, list] = {}
    for i, j in zip(*np.nonzero(fill & (since == 1)), strict=True):
        again = i + int(until[i, j])
        back = close.index[again] if again < n else close.iloc[n:, j].first_valid_index()
        stopped.setdefault(close.columns[j], []).append((close.index[i], back))
    del carried, fill, worth, last_silence, quiet, short, until
    close.iloc[:n] = px
    del px
    # What may be bought at the signal of row i, filled at row i + 1.
    day = (close.index[:n] - close.index[0]).days.to_numpy().astype("int32")
    before = np.clip(np.arange(-1, n - 1, dtype="int32")[:, None] - np.vstack([np.zeros((1, traded.shape[1]), "int32"), since[:-1]]), 0, None)
    gap = np.where(traded & (np.vstack([np.full((1, traded.shape[1]), 10 ** 6, "int32"), since[:-1]]) < 10 ** 5), day[:, None] - day[before], 0)
    ended = np.maximum.accumulate(np.where(gap > GAP_DAYS, day[:, None], np.int32(-10 ** 6)), axis=0)
    ok = np.ones(close.shape, bool)
    ok[:old] = ((since <= SILENT_BUY) & (day[:, None] - ended > GAP_BARS_FOR))[:old]
    last = min(old, n - 1)
    ok[:last] &= traded[1:last + 1]
    if floor and share is not None:
        part = share.reindex(index=close.index[:old], columns=close.columns).fillna(0.0).astype("float32")
        ok[:old] &= (part.rolling(FLOOR_WINDOW, min_periods=FLOOR_MIN).median() >= float(floor)).to_numpy()
    return close, pd.DataFrame(ok, index=close.index, columns=close.columns), stopped


def cost_schedule(cost_bps: float) -> tuple[tuple[str, float], ...]:
    """What run_backtest's `cost_from` takes: the period's costs, then the run's own from 2010."""
    return (*COSTS, (JOIN.date().isoformat(), float(cost_bps)))


def sectors(early: dict[str, Any], columns, current: dict[str, str], unlabelled_prefix: str = "Unlabelled") -> dict[str, str]:
    """`current` with NSE's own label of the time for each share it cannot place."""
    old = early.get("sectors") or {}
    return {**current, **{c: old[c] for c in columns if c in old and str(current.get(c, unlabelled_prefix)).startswith(unlabelled_prefix)}}


def join_value(early: pd.DataFrame, long: pd.DataFrame, columns) -> pd.DataFrame:
    """Traded value in Rs crore on every session of the joined closes: the early file's before 2010, the long file's after."""
    cols = list(columns)
    old = early.loc[early.index < JOIN].reindex(columns=cols)
    old = old.fillna(long.loc[long.index < JOIN].reindex(index=old.index, columns=cols))
    return pd.concat([old, long.loc[long.index >= JOIN].reindex(columns=cols)])


def first_month(membership: dict[str, Any]) -> pd.Period:
    """The first month a run may start in: the list's first whole month, never before the benchmark's closes."""
    start = pd.Timestamp(membership["baseline"]["date"])
    month = start.to_period("M")
    return max(month if start.day == 1 else month + 1, FIRST_MONTH)


def has(key: str, early: dict[str, Any] | None) -> bool:
    """Whether this index has a list before 2010."""
    held = (early or {}).get("indices") or {}
    return key in held or (key == "nifty_100" and {"nifty_50", "nifty_next_50"} <= set(held))
