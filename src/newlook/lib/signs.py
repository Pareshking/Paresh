"""The seven signs for strong shares where they stand now (Market, "Does any sign say what comes next?"): each reading three months ago, one month ago
and at the last close, whether the sign is there, and how it stands in its own past. The readings are those of the Dashboard of before (src/ui/views/
dashboard_home_view.py, `_signals`) by the same functions, all of the Nifty 500; foreign money alone is counted as Market counts it, by the day of the
trade and over 21 trading days. What each sign told of the past stands on the page and was ruled by the statistician: the first four are one reading.
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from src.core.logger import logger
from src.engine import dashboard_insights as di
from src.engine import market_questions as mq
from src.engine import signal_tests as st
from src.newlook.lib import version
from src.newlook.lib import market_figures as mf
from src.newlook.lib.book_figures import iso, number, whole_month

A_MONTH = 21                # trading days: about a month


def reading(series: pd.Series, day: pd.Timestamp, there, days: str = "days") -> dict | None:
    """One sign: {"was": [three months ago, one month ago, now], "there": 1, 0 or None, "lower": on how many of 100 days of its past the reading was
    lower than now, "of": "days" or "month ends", "since": year, "to": the day of the last reading when it is not `day`}. `there`: of the readings up to now."""
    s = series.dropna().sort_index()[:day]
    if s.empty or (day - s.index[-1]).days > 15:
        return None
    now = float(s.iloc[-1])
    yes = there(s)
    return {"was": [number(v, 4) for v in [di.value_at(s, d) for d in list(di.trail_dates(day).values())[:2]] + [now]], "there": None if yes is None else int(yes),
            "lower": number(di.percentile_of(s, now)[0], 4), "of": days, "since": s.index[0].year, "to": None if s.index[-1] == day else iso(s.index[-1])}


def rose_by(s: pd.Series) -> float | None:
    """The change since the last reading of the month before."""
    at = di.month_end_before(s.index, s.index[-1])
    return None if at is None else float(s.iloc[-1] - s[at])


def foreign_by_21_days(nsdl: pd.DataFrame, sessions: pd.DatetimeIndex) -> tuple[pd.Series, float]:
    """(what foreign investors bought less what they sold over 21 trading days, ₹ crore, at each of them; what a month in the highest quarter of all
    whole months begins with)."""
    f = mf.by_trading_day(nsdl, sessions)
    by = f.groupby("day")["equity_net"].sum()
    every = sessions[(sessions >= by.index[0]) & (sessions <= by.index[-1])]
    month = by.groupby(by.index.to_period("M")).sum()
    whole = month if whole_month(by.index[-1]) else month.iloc[:-1]
    return by.reindex(every).fillna(0.0).rolling(A_MONTH).sum().dropna(), float(whole.quantile(.75))


def passing(prices: pd.DataFrame, membership: dict, day: pd.Timestamp) -> dict[pd.Timestamp, float]:
    """{day: of 100 companies of the Nifty 500 how many pass the two filters of the buying rule}, on the three days: from the nightly file when it is of this
    evening, else counted here as the file is."""
    try:
        held = json.loads(version.held("qualified_now.json").read_text(encoding="utf-8"))
        if held["as_of"] == iso(day) and len(held["nifty500"]) == 3:
            return {pd.Timestamp(k): float(v) * 100 for k, v in held["nifty500"].items()}
    except (OSError, ValueError, KeyError, TypeError) as exc:
        logger.info("New look, Market: tonight's share that passes is counted here (%s).", type(exc).__name__)
    return counted(prices, membership, day)


def counted(prices: pd.DataFrame, membership: dict, day: pd.Timestamp) -> dict[pd.Timestamp, float]:
    from src.engine.index_universe import ever_members
    from src.engine.momentum_health import qualified_on
    if not membership:
        return {}                   # who was in the index is not known: nothing passes, and nothing fails
    px = prices[day - pd.DateOffset(months=27):day]
    px = px[[c for c in px.columns if c in ever_members(membership)]].dropna(axis=1, how="all").astype("float64")
    days = [di.on_or_before(px.index, d) for d in di.trail_dates(day).values()]
    return {k: v * 100 for k, v in qualified_on(px, days, membership).items()}


def seven(index: pd.Series, breadth: pd.DataFrame, nsdl: pd.DataFrame | None, health: pd.DataFrame | None, pass_now: dict, sessions: pd.DatetimeIndex,
          day: pd.Timestamp) -> dict:
    """{"rows": {sign: reading}, "on": the three days, "cut": where a sign begins}. `index`: the Nifty 500; `breadth`: of its companies how many stand
    above their averages, by day; `pass_now`: passing(). A sign whose readings are not here is left out."""
    rows, cut = {}, {"few": st.THIN_SHARE, "jump": st.JUMP_PTS, "up": st.REBOUND_JUMP_PTS, "near": st.REBOUND_WITHIN_PCT, "pass": None, "flow": None}
    rows["above200"] = reading(mq._ema_gap_series(index), day, lambda s: s.iloc[-1] > 0)
    at = index.index[-1]
    ten, past = mq.ten_month_today(index, at), mq._ten_month_series(index)
    past = past[past.index < at.to_period("M").start_time]
    if ten is not None and len(past) and (day - at).days <= 15:        # read on any day, and set beside the readings of the month ends before
        rows["above10"] = {"was": [number(v, 4) for v in [mq.ten_month_today(index, d) for d in list(di.trail_dates(day).values())[:2]] + [ten]], "there": int(ten > 0),
                           "lower": number(di.percentile_of(past, ten)[0], 4), "of": "month ends", "since": past.index[0].year, "to": None if at == day else iso(at)}
    rows["few200"] = reading(breadth["above_200"], day, lambda s: s.iloc[-1] <= st.THIN_SHARE)
    if health is not None and "qualified" in health and health["qualified"].notna().any() and len(pass_now) == 3:
        q = pd.Series(pd.to_numeric(health["qualified"], errors="coerce").to_numpy() * 100, index=pd.to_datetime(health["date"])).dropna().sort_index()
        cut["pass"] = number(st.qualify_cut(q), 4)
        now = list(pass_now.values())
        rows["fewpass"] = {"was": [number(v, 4) for v in now], "there": int(now[-1] <= st.qualify_cut(q)), "lower": number(di.percentile_of(q[q.index < day], now[-1])[0], 4),
                           "of": "month ends", "since": q.index[0].year, "to": None}
    if nsdl is not None and len(nsdl):
        flow, heavy = foreign_by_21_days(nsdl, sessions)
        cut["flow"] = number(heavy, 0)
        rows["foreign"] = reading(flow, day, lambda s: s.iloc[-1] >= heavy)
    rows["jump"] = reading(breadth["above_50"], day, lambda s: None if (v := rose_by(s)) is None else v >= st.JUMP_PTS)
    rows["rebound"] = reading(mq._from_high_series(index), day, lambda s: None if (v := rose_by(s)) is None else v >= st.REBOUND_JUMP_PTS and s.iloc[-1] >= -st.REBOUND_WITHIN_PCT)
    return {"rows": {k: v for k, v in rows.items() if v is not None and np.isfinite(v["was"][2])}, "on": [iso(di.on_or_before(index.index, d)) for d in di.trail_dates(day).values()], "cut": cut}
