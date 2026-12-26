"""The Backtest page's questions about the rule itself, from one run of `run_backtest` (S329).

User, 24 Dec 2026: "Check few Backtest on web, may be we are missing many inputs or /and outputs required for in depth
back test to fix strategy", "You are free to upgrade our backtest page". What was missing and why:
docs/archive/S329_BACKTEST_GAPS_2026-12-24.md. Four questions, each answered by one group of functions here:

  - was each sale right (`sales`, `verdicts`, `extremes`)?
  - how did every 12-month, 3-year and 5-year period end (`rolling`, `rolling_line`)?
  - would another review day have changed it (`review_day`, `REVIEW_DAYS`; the runs are the weekly job's)?
  - how does another rule do on the same days (`books`, `pack`, `side_by_side`)?

Pure functions: no Streamlit, no files. The view (src/ui/views/backtest_rules_view.py) and the weekly reference
(scripts/build_backtest_reference.py) both read them. The same questions answered on a separate simulator:
scripts/research/strategy_lab_highs.py (`follow`, `verdicts`, `rolling`).
"""
from __future__ import annotations

import inspect
from collections.abc import Iterable
from contextlib import contextmanager
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from src.engine import backtest_page as bp
from src.engine import rebalance_calendar
from src.engine.metrics import max_drawdown
from src.engine.track_record import LATER_FROM, SHADOWS, TRACK_RECORD_CONFIG

# A month and three months after a sale, in sessions, as the simulator counts them.
AFTER = {"1M": 21, "3M": 63}
# Sales of one month move together, so a gap is read month by month; under two standard errors it can be chance.
CHANCE_T = 2.0

# ── Was each sale right? ──────────────────────────────────────────────────────


def sales(closed_trades: pd.DataFrame | None, sale_rules: dict | None, close: pd.DataFrame,
          bench: pd.Series, stopped: dict | None = None) -> pd.DataFrame:
    """Every sale of the run, one row each: the rules it had broken, the trade's own result, and over the month and the
    three months after the sale the return of the stock sold, of the stocks bought at the same fill in its place (the
    average of them) and of the index. Closes, before costs.

    Blank where the price file ends before the period does (`AFTER`), and where nothing was bought at that fill. A
    stock that stopped trading keeps its last price. Before 2010 the book sells such a stock for less than that (S334):
    `stopped` says when (early_history.period_rules), so that the markdown is not read as a fall after the sale."""
    cols = ["symbol", "rules", "bought", "buy_price", "sold", "sell_price", "ret", "instead"]
    cols += [f"{who}_{m}" for m in AFTER for who in ("sold", "new", "index")]
    if closed_trades is None or closed_trades.empty or "Entry Date" not in closed_trades:
        return pd.DataFrame(columns=cols)
    ct = closed_trades
    entry = pd.to_datetime(ct["Entry Date"], format="%d %b %Y", errors="coerce")
    done = ct[ct["Status"] == "Closed"]
    exits = pd.to_datetime(done["Exit Date"], format="%d %b %Y", errors="coerce")
    ok = exits.notna() & exits.isin(close.index) & done["Symbol"].isin(close.columns)
    done, exits, began = done[ok], exits[ok], entry[ct["Status"] == "Closed"][ok]
    if done.empty:
        return pd.DataFrame(columns=cols)
    bought = {d: list(g) for d, g in ct["Symbol"].groupby(entry)}
    names = sorted({*done["Symbol"], *(s for d in exits.unique() for s in bought.get(d, []))} & set(close.columns))
    px = close[names].ffill().to_numpy(dtype=float, copy=True)
    at = {s: i for i, s in enumerate(names)}
    for s in at.keys() & (stopped or {}).keys():
        for quiet_from, again in stopped[s]:
            i, j = close.index.searchsorted(quiet_from), len(px) if again is None else close.index.searchsorted(again)
            if 0 < i < j:
                px[i:j, at[s]] = px[i - 1, at[s]]
    level = bp.on_calendar(bench, close.index).to_numpy(dtype=float)
    row_of = {d: int(close.index.get_loc(d)) for d in exits.unique()}
    after: dict = {}                  # (fill row, period) -> every stock's return over it, or None when it is not over
    for t in row_of.values():
        for m, n in AFTER.items():
            with np.errstate(divide="ignore", invalid="ignore"):
                after[t, m] = None if t + n >= len(px) else px[t + n] / px[t] - 1
    out = []
    for r, d, b in zip(done.to_dict("records"), exits, began, strict=True):
        t, s = row_of[d], r["Symbol"]
        new = [x for x in bought.get(d, []) if x in at and x != s]
        row = {"symbol": s, "rules": tuple((sale_rules or {}).get((s, r["Exit Date"]), ())),
               "bought": b,
               "buy_price": float(r["Entry Price"]), "sold": pd.Timestamp(d), "sell_price": float(r["Exit Price"]),
               "ret": float(r["Return %"]), "instead": tuple(new)}
        for m, n in AFTER.items():
            go = after[t, m]
            if go is None:
                row |= {f"sold_{m}": np.nan, f"new_{m}": np.nan, f"index_{m}": np.nan}
                continue
            theirs = go[[at[x] for x in new]] if new else np.array([np.nan])
            theirs = theirs[np.isfinite(theirs)]
            row |= {f"sold_{m}": float(go[at[s]]), f"new_{m}": float(theirs.mean()) if len(theirs) else np.nan,
                    f"index_{m}": float(level[t + n] / level[t] - 1)}
        out.append(row)
    return pd.DataFrame(out, columns=cols)


@dataclass
class Verdict:
    """One row of the sale table. A figure is None where no sale in the row has it."""
    rules: tuple[str, ...]              # SELL_RULES broken at the signal; () for the row of all sales
    n: int
    share: float
    ret: float | None                   # the trade's own result, on average
    after: dict[str, dict]              # "1M" -> {n, sold, new, index, right}


def _mean(x: pd.Series) -> float | None:
    x = x.dropna()
    return float(x.mean()) if len(x) else None


def _verdict(rules: tuple, g: pd.DataFrame, total: int) -> Verdict:
    after = {}
    for m in AFTER:
        both = g.dropna(subset=[f"sold_{m}", f"new_{m}"])     # the same sales on every side of the row
        after[m] = {"n": len(both), "sold": _mean(both[f"sold_{m}"]), "new": _mean(both[f"new_{m}"]),
                    "index": _mean(both[f"index_{m}"]),
                    "right": float((both[f"new_{m}"] > both[f"sold_{m}"]).mean()) if len(both) else None}
    return Verdict(rules, len(g), len(g) / total, _mean(g["ret"]), after)


def verdicts(sold: pd.DataFrame) -> list[Verdict]:
    """One row for each combination of rules broken, the most frequent first, then all sales together. A sale was right
    when the stocks bought in its place did better than the stock sold."""
    if sold.empty:
        return []
    rows = [_verdict(k, g, len(sold)) for k, g in sold.groupby("rules", sort=False)]
    return sorted(rows, key=lambda v: (-v.n, v.rules)) + [_verdict((), sold, len(sold))]


def by_chance(sold: pd.DataFrame, period: str = "1M") -> bool | None:
    """Whether the average gap between the replacements and the stocks sold is small enough to be chance: each month's
    average gap is one reading, as the sales of one month move together. None with under 24 months."""
    gap = (sold[f"new_{period}"] - sold[f"sold_{period}"]).dropna()
    by = gap.groupby(sold.loc[gap.index, "sold"].dt.to_period("M")).mean()
    sd = float(by.std(ddof=0)) if len(by) >= 24 else 0.0     # over n - 1 below: the usual standard error of a mean
    return None if not sd else bool(abs(by.mean() / (sd / (len(by) - 1) ** 0.5)) < CHANCE_T)


def extremes(sold: pd.DataFrame, n: int = 5, period: str = "1M") -> tuple[pd.DataFrame, pd.DataFrame]:
    """The `n` sales that were most wrong and the `n` most right: the widest gaps between what the stock sold and the
    stocks bought in its place did over `period`. `gap` is the replacements' return less the sold stock's."""
    x = sold.assign(gap=sold[f"new_{period}"] - sold[f"sold_{period}"]).dropna(subset=["gap"])
    x["later_price"] = x["sell_price"] * (1 + x[f"sold_{period}"])
    wrong = x[x["gap"] < 0].nsmallest(n, "gap")
    return wrong, x[x["gap"] > 0].nlargest(n, "gap")


# ── Rolling returns ───────────────────────────────────────────────────────────

PERIODS = (1, 3, 5)                    # years


def _month_ends(s: pd.Series) -> pd.Series:
    s = s.dropna()
    s.index = pd.DatetimeIndex(s.index)
    return s.resample("ME").last().dropna()


def periods_of(level: pd.Series, years: int) -> pd.Series:
    """The return a year of every period of `years` years in `level`, one ending at each month's last close."""
    m = _month_ends(level)
    return ((m / m.shift(12 * years)) ** (1 / years) - 1).dropna()


@dataclass
class Rolling:
    years: int
    n: int                              # periods, one ending each month
    separate: int                       # how many of them do not overlap
    rule: dict                          # median, worst, worst_end, best, best_end, up
    index: dict | None
    ahead: float | None                 # share of the periods in which the rule beat the index


def _readings(w: pd.Series) -> dict:
    return {"median": float(w.median()), "worst": float(w.min()), "worst_end": pd.Timestamp(w.idxmin()),
            "best": float(w.max()), "best_end": pd.Timestamp(w.idxmax()), "up": float((w > 0).mean())}


def rolling(curve: pd.Series, bench: pd.Series, years: Iterable[int] = PERIODS) -> list[Rolling]:
    """Every 12-month, 3-year and 5-year period of the run; a length the run does not hold gives no row."""
    curve = curve.dropna()
    b = bp.on_calendar(bench, curve.index)
    out = []
    for y in years:
        w, i = periods_of(curve, y), periods_of(b, y)
        if w.empty:
            continue
        both = pd.concat([w, i], axis=1, keys=["w", "i"]).dropna()
        months = len(_month_ends(curve)) - 1
        out.append(Rolling(y, len(w), months // (12 * y), _readings(w), _readings(i) if len(i) else None,
                           float((both["w"] > both["i"]).mean()) if len(both) else None))
    return out


def rolling_line(curve: pd.Series, bench: pd.Series, years: int = 1) -> pd.DataFrame:
    """The chart: the rule's and the index's return over the `years` before each month's last close."""
    curve = curve.dropna()
    return pd.concat([periods_of(curve, years), periods_of(bp.on_calendar(bench, curve.index), years)],
                     axis=1, keys=["rule", "index"]).dropna(subset=["rule"])


# ── Another review day ────────────────────────────────────────────────────────

# Sessions before the site's own review day (scripts/research/combination_review.py and strategy_lab_runs.py use the same
# five). A month holds 18 to 23 sessions, so these spread over it.
REVIEW_DAYS = (0, 4, 8, 12, 16)


@contextmanager
def review_day(early: int):
    """Run the engine with every month's signal `early` sessions before the site's own, the fill still the session after
    it. For the weekly job and research, one run at a time: `signal_of` is one function for the whole process."""
    site = rebalance_calendar.signal_of
    if not early:
        yield
        return

    def earlier(month, sessions, rule_from=rebalance_calendar.LAST_SESSION_FILL_FROM):
        return sessions[max(sessions.index(site(month, sessions, rule_from)) - int(early), 0)]
    rebalance_calendar.signal_of = earlier
    try:
        yield
    finally:
        rebalance_calendar.signal_of = site


# ── Another rule on the same days ─────────────────────────────────────────────

# A record's configuration, in the names the Backtest page's settings use.
_SETTING = {"top_n": "top_n", "rebal_freq": "rebal_freq", "weight_method": "weight_method", "config_weights": "weights",
            "buffer_n": "buffer_n", "ema_period": "ema_period", "high_pct": "high_pct", "score_skip": "score_skip",
            "exit_ema_period": "exit_ema_period", "exit_high_pct": "exit_high_pct", "exit_ath_pct": "exit_ath_pct",
            "ath_pct": "ath_pct", "ath_min_years": "ath_min_years", "score_method": "score_method",
            "no_buy_index": "no_buy_index"}
# Both rules run on the list, the days, the cost and the caps of the run on the page.
_THE_RUNS_OWN = ("cost_bps", "stock_cap", "sector_cap")
_RESET = ("hold_cap", "hold_cap_from", "buy_size", "weight_reset_months")
# This page's names for two of the books; the list gives the record's own name beside each. The second is called
# "Recommendation" in its record, and this page does not present a rule as one (owner decision F, 21 Nov 2026).
_NAMES = {"loose_exit_skip5": "The live rule + skip 5 days", "recommendation": "30 holdings"}
LIVE = "live"
TO_DECEMBER = "to_december"
# The rule the live one replaced, by the name every page gives it, and what it sells by: the weekly test sets it beside the
# default run on five review days (S329).
TO_DECEMBER_NAME = f"rule to {LATER_FROM - 1:%B %Y}"
TO_DECEMBER_EXIT = {k: TRACK_RECORD_CONFIG.get(k) for k in ("exit_ema_period", "buffer_n")}


@dataclass
class Book:
    """One rule the page can set beside its own run. `record` is the name its forward record goes by on Portfolio.
    `settings` replace the page's; `extra` are run_backtest keywords the page has no setting for; `why_not` says why the
    engine here cannot run it, else it is ""."""
    key: str
    name: str
    record: str
    settings: dict = field(default_factory=dict)
    extra: dict = field(default_factory=dict)
    why_not: str = ""


def _book(key: str, name: str, record: str, cfg: dict, engine: Iterable[str]) -> Book:
    book = Book(key, name, record, {"exit_ema_period": None, "exit_high_pct": None, "exit_ath_pct": None, "ath_pct": None,
                                    "score_skip": 0, "score_method": "sharpe", "no_buy_index": None})
    engine = set(engine)
    for k, v in cfg.items():
        if k in _SETTING and (k != "no_buy_index" or k in engine):
            book.settings[_SETTING[k]] = tuple(v) if isinstance(v, list) else v
        elif k in _THE_RUNS_OWN or k in _RESET or v == TRACK_RECORD_CONFIG.get(k, object()):
            continue
        elif k in engine:
            book.extra[k] = v
        else:
            book.why_not = f"its rule “{k}” is not in this page’s engine"
    if cfg.get("hold_cap") is None:
        book.settings |= {"rule": "monthly"}
    elif all(cfg.get(k) == TRACK_RECORD_CONFIG.get(k) for k in _RESET if k != "hold_cap"):
        book.settings |= {"rule": LIVE, "hold_cap": float(cfg["hold_cap"])}
    else:
        book.why_not = "its way of resizing holdings is not in this page’s engine"
    return book


def books(engine_args: Iterable[str] | None = None, shadows: dict | None = None) -> list[Book]:
    """The live rule, the rule to December 2026, then every other book recorded beside the live one (track_record.SHADOWS).
    The list is read from that register, so a book added there joins it: a rule run_backtest takes as a keyword is passed
    on by name. A book the engine cannot run is kept, with the reason.

    A record kept on the live rule itself ("Loose exits", since the January 2027 book) is not a second entry: the live
    rule carries its name (S329)."""
    if engine_args is None:
        from src.engine.backtester import run_backtest
        engine_args = inspect.signature(inspect.unwrap(run_backtest)).parameters
    shadows = SHADOWS if shadows is None else shadows
    live = _book(LIVE, "The live rule", "", bp.DEFAULT_CONFIG, engine_args)
    out = [live, _book(TO_DECEMBER, "The " + TO_DECEMBER_NAME, "", TRACK_RECORD_CONFIG, engine_args)]
    for key, b in shadows.items():
        own = b.name.replace(" (shadow)", "")
        book = _book(key, _NAMES.get(key, own), own, b.config, engine_args)
        if b.breadth_rule is not None:
            book.why_not = "it keeps half its money in cash in some months, which this page’s engine does not do"
        if not book.why_not and (book.settings, book.extra) == (live.settings, live.extra):
            live.record = own
            continue
        out.append(book)
    return out


def pack(res: dict, bench: pd.Series) -> dict:
    """What one side of the comparison needs from a run, small and plain (JSON), so the stored default page keeps its own
    side and only the other rule has to run."""
    eq = pd.Series(res["equity_curve"]).dropna()
    b = bp.on_calendar(bench, eq.index)
    ts = bp.trade_stats(res.get("closed_trades"))
    turn = (res.get("stats") or {}).get("avg_turnover")
    return {"dates": [f"{d:%Y-%m-%d}" for d in eq.index], "rule": [float(v) for v in eq],
            "index": [None if pd.isna(v) else float(v) for v in b],
            "turnover": None if turn is None or not np.isfinite(turn) else float(turn),
            "trades": {k: ts.get(k) for k in ("closed", "won", "avg_loss", "avg_win", "median_days")}}


def _series(side: dict, name: str) -> pd.Series:
    return pd.Series(side[name], index=pd.DatetimeIndex(side["dates"]), dtype=float).dropna()


def _figures(curve: pd.Series, index: pd.Series, split: pd.Timestamp | None, side: dict | None) -> dict:
    years = bp.years_table(curve, {})
    whole = years[years["months"] == 12].set_index("year")["rule"]
    first, second = (None, None) if split is None else (curve[curve.index < split], curve[curve.index >= split])
    # The second half opens at the first one's last close, so the halves chain to the whole.
    if first is not None and len(first):
        second = pd.concat([first.iloc[-1:], second])
    out = {"a_year": bp.a_year(curve), "first": None if first is None else bp.a_year(first),
           "second": None if second is None else bp.a_year(second), "max_dd": max_drawdown(curve),
           "years": {int(y): float(v) for y, v in years.set_index("year")["rule"].items()},
           "best": None if whole.empty else (int(whole.idxmax()), float(whole.max())),
           "worst": None if whole.empty else (int(whole.idxmin()), float(whole.min()))}
    for y in (1, 3):
        w = pd.concat([periods_of(curve, y), periods_of(index, y)], axis=1, keys=["w", "i"]).dropna()
        out[f"ahead_{y}"] = float((w["w"] > w["i"]).mean()) if len(w) and side is not None else None
    if side is not None:
        out |= {"turnover": side["turnover"], **side["trades"]}
    return out


def side_by_side(mine: dict, other: dict) -> dict | None:
    """Two runs over the days both hold: each one's figures, the index's, and how often the other rule was ahead of the
    run on the page. None when they share under two sessions."""
    a, b, index = _series(mine, "rule"), _series(other, "rule"), _series(mine, "index")
    days = a.index.intersection(b.index)
    if len(days) < 2:
        return None
    a, b = a.loc[days], b.loc[days]
    index = index.reindex(days).ffill()
    split = bp.summary(a, index).split
    # The first session of the second half's first month.
    at = None if split is None else pd.Timestamp(split).to_period("M").start_time
    out = {"from": days[0], "to": days[-1], "split": at, "mine": _figures(a, index, at, mine),
           "other": _figures(b, index, at, other), "index": _figures(index.dropna(), index.dropna(), at, None),
           "curves": {"mine": a, "other": b, "index": index}}
    for y in (1, 3):
        w = pd.concat([periods_of(b, y), periods_of(a, y)], axis=1, keys=["o", "m"]).dropna()
        out[f"other_ahead_{y}"] = float((w["o"] > w["m"]).mean()) if len(w) else None
    whole = [y for y in bp.years_table(a, {}).query("months == 12")["year"]]
    lead = [out["other"]["years"][y] - out["mine"]["years"][y] for y in whole]
    out["whole_years"], out["years_ahead"] = len(whole), sum(1 for v in lead if v > 0)
    return out
