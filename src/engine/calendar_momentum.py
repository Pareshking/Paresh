"""Calendar-period momentum calculations.

The screener's 1M/3M/6M/9M/12M horizons are calendar periods, not fixed
trading-row windows. For each observation date, the start target is that date
minus the requested calendar period and the actual start observation is the
last market date on or before that target (S211; before 5 Dec 2026 the first
on or after, which a replay of a month struck under it still uses).
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from pandas.api.indexers import BaseIndexer

from src.core.config import MOMENTUM_MONTHS


def latest_as_of_date(index: pd.DatetimeIndex) -> pd.Timestamp:
    """The date every lookback window is counted back from: the last price.

    It used to be TODAY's India date whenever the data was under a week old,
    so one unchanged price file ranked differently on Saturday and Sunday --
    a 6-month window opened on 20 Mar one day and 21 Mar the next -- and the
    nightly precomputed table could disagree with a live recompute of the same
    file after midnight. The answer is now a function of the data alone.
    """
    return pd.Timestamp(index[-1]).normalize()


def calendar_start_positions(
    index: pd.DatetimeIndex,
    months: int,
    *,
    latest_as_of: pd.Timestamp | None = None,
) -> np.ndarray:
    """Each window's opening session: the last session ON OR BEFORE the same date `months` back.

    One rule for every window on the site (S211, owner 23 Nov 2026: "on or before, everywhere, the
    ranking engine included"; "Ensure we are doing what entire industry does"). A month-end price is
    the month's last session, as index providers read it; the former first-session-on-or-after rule
    opened a window from 30 Sep on 1 Jul when 30 Jun was a Sunday. Targets before the data clamp to 0,
    as before; the callers' own guards report those windows unavailable."""
    idx = pd.DatetimeIndex(index)
    if idx.empty:
        return np.array([], dtype=int)

    as_of = idx.normalize().to_series(index=np.arange(len(idx)))
    as_of.iloc[-1] = (
        pd.Timestamp(latest_as_of).normalize()
        if latest_as_of is not None
        else latest_as_of_date(idx)
    )
    targets = pd.DatetimeIndex(as_of.to_numpy()) - pd.DateOffset(months=months)
    return np.maximum(np.searchsorted(idx.values, targets.values, side="right") - 1, 0)


def year_window_start(index: pd.DatetimeIndex, end_pos: int, months: int = 12) -> int:
    """The position opening the 52-week window that ends at `end_pos`: the last session on or before the
    same date a year back (0 when the data starts later). One 52-week high on every page and in the engine
    (owner, 24 Nov 2026: "Use calendar date everywhere"; it was the last 252 rows in the ranking, the
    Backtest, rank history and breadth). On or before is the rule S211 decided for every window."""
    idx = pd.DatetimeIndex(index)
    if idx.empty or end_pos < 0:
        return 0
    target = pd.Timestamp(idx[end_pos]).normalize() - pd.DateOffset(months=months)
    return max(int(np.searchsorted(idx.values[: end_pos + 1], np.datetime64(target), side="right")) - 1, 0)


def year_window_starts(index: pd.DatetimeIndex, months: int = 12) -> np.ndarray:
    """`year_window_start` for every position at once."""
    idx = pd.DatetimeIndex(index)
    if idx.empty:
        return np.array([], dtype=int)
    targets = idx.normalize() - pd.DateOffset(months=months)
    return np.maximum(np.searchsorted(idx.values, targets.values, side="right") - 1, 0)


class _YearWindows(BaseIndexer):
    """Each row's window for `rolling`: from its `year_window_start` to the row itself."""

    def get_window_bounds(self, num_values=0, min_periods=None, center=None, closed=None, step=None):
        return np.asarray(self.starts, dtype=np.int64), np.arange(1, num_values + 1, dtype=np.int64)


def rolling_year(frame: pd.DataFrame | pd.Series, min_periods: int):
    """`frame.rolling` over each session's 52-week window: from the last session on or before the same date a year
    back (`year_window_start`) to the session itself. `.max()` is the 52-week high the engine, the stock pages and
    Market all read (S264 C05-017: Market's question panels read a 365-day rolling window, which left out the session a
    year back). `min_periods` counts finite prints, as pandas does (+-inf count as missing). `frame` is in date
    order."""
    return frame.rolling(_YearWindows(starts=year_window_starts(frame.index)), min_periods=min_periods)


def rank_history_position(
    index: pd.DatetimeIndex,
    months: int,
    *,
    latest_as_of: pd.Timestamp | None = None,
) -> int:
    """Where a rank "N months ago" is read: the last session on or before the
    same date N months back; -1 when the index does not reach back that far.

    One date for every page (S154, owner 21 Nov 2026, Screener decision A): the
    Dashboard, Portfolio and Actions rank trails read the session on or before
    (`dashboard_insights.on_or_before`); the ranking's own past ranks read the
    first session on or after, so the Screener said "a month ago" was 21 Oct
    while the Dashboard said 19 Oct. Since S211 every return window opens on the
    same session (`calendar_start_positions`).
    """
    idx = pd.DatetimeIndex(index)
    if idx.empty:
        return -1
    as_of = pd.Timestamp(latest_as_of).normalize() if latest_as_of is not None else latest_as_of_date(idx)
    target = as_of - pd.DateOffset(months=months)
    return int(np.searchsorted(idx.values, np.datetime64(target), side="right")) - 1


# How stale a window's opening price may be. Five sessions is one trading
# week: long enough to bridge a source's holes (set for Yahoo's, the source
# until 2 Oct 2026), short enough that a genuinely suspended stock still scores
# NaN instead of a stale number.
ANCHOR_STALENESS_LIMIT: int = 5


def _calendar_period_metrics(
    prices: pd.DataFrame,
    log_returns: pd.DataFrame,
    months: int,
    *,
    latest_as_of: pd.Timestamp | None = None,
) -> tuple[pd.DataFrame, pd.Series, pd.DataFrame, np.ndarray]:
    """Calculate V1 System-1 metrics over a calendar-defined rolling window.

    The approved V1 period-scale Sharpe is preserved. Only the economic
    horizon and observation count are calendar-defined; the volatility math
    remains unchanged.
    """
    prices = prices.sort_index()
    log_returns = log_returns.reindex(index=prices.index, columns=prices.columns)
    index = pd.DatetimeIndex(prices.index)
    n_rows, n_cols = prices.shape
    starts = calendar_start_positions(index, months, latest_as_of=latest_as_of)

    # The window's OPENING price is looked up on one exact session, and a
    # source can hole sessions: Yahoo, the source until 2 Oct 2026, holed a
    # median of 33 symbols per session in its published snapshot, and 135 on
    # 2026-07-21. When the anchor lands on a
    # holed session the whole horizon goes NaN for those symbols even though
    # they have a full price history, which is why the 1M column showed "–"
    # for 18% of the universe while 3M and 6M were complete: those two happen
    # to anchor on clean days.
    #
    # So the anchor uses each symbol's last real close on or before the start
    # date, capped at ANCHOR_STALENESS_LIMIT sessions. Nothing is synthesised:
    # a suspended stock with no print for a week still scores NaN, which is
    # the honest answer. The closing price stays a real observation.
    prices_anchor = prices.ffill(limit=ANCHOR_STALENESS_LIMIT)

    r = log_returns.to_numpy(dtype=float)
    valid_r = np.isfinite(r)
    cs_r = np.vstack([np.zeros((1, n_cols)), np.nancumsum(np.where(valid_r, r, 0.0), axis=0)])
    cs_ = np.vstack([np.zeros((1, n_cols)), np.nancumsum(np.where(valid_r, r * r, 0.0), axis=0)])
    cs_n = np.vstack([np.zeros((1, n_cols)), np.cumsum(valid_r.astype(float), axis=0)])

    sharpe = np.full((n_rows, n_cols), np.nan)
    # Pre-extract both DataFrames to raw numpy before the loop. Each
    # DataFrame.iloc[] call dispatches through Python and pandas bookkeeping
    # (~2 µs each); 500 iterations × 2 calls × 5 windows = 5 000 dispatches.
    # Plain numpy row indexing costs ~20 ns — ~100× less per access.
    anchor_arr = prices_anchor.to_numpy(dtype=float)
    prices_arr = prices.to_numpy(dtype=float)

    for end in range(n_rows):
        start = int(starts[end])
        if start >= end:
            continue

        p0 = anchor_arr[start]
        p1 = prices_arr[end]
        valid_price = np.isfinite(p0) & np.isfinite(p1) & (p0 != 0)

        rs = cs_r[end + 1] - cs_r[start + 1]
        rs2 = cs_[end + 1] - cs_[start + 1]
        rn = cs_n[end + 1] - cs_n[start + 1]
        mean_r = rs / np.where(rn > 0, rn, np.nan)
        population_var = (rs2 / np.where(rn > 0, rn, np.nan)) - (mean_r * mean_r)
        daily_sd = np.sqrt(np.maximum(population_var, 0.0))
        period_vol = daily_sd * np.sqrt(rn)

        log_return = np.full(n_cols, np.nan)
        log_return[valid_price] = np.log(np.maximum(p1[valid_price] / p0[valid_price], 0.001))
        sharpe[end] = log_return / np.where(period_vol > 0, period_vol, np.nan)

    # The window must actually FIT in the data. searchsorted clamps to 0, so a
    # frame shorter than the horizon silently scored "12-month momentum" from
    # whatever few sessions existed -- on 170 sessions of real tape the row path
    # returned NaN for all 750 symbols and this one returned a number for all
    # 750. The guard existed only in period_sharpe_at, whose comment explains
    # exactly why it is needed.
    first_date = index[0].normalize() if n_rows else None
    last_window_fits = True
    if first_date is not None:
        as_of_row = index.normalize().to_numpy().copy()
        if n_rows:
            as_of_row[-1] = np.datetime64(
                pd.Timestamp(latest_as_of).normalize() if latest_as_of is not None
                 else latest_as_of_date(index)
            )
        targets = pd.DatetimeIndex(as_of_row) - pd.DateOffset(months=months)
        does_not_fit = np.asarray(targets < first_date)
        sharpe[does_not_fit, :] = np.nan
        last_window_fits = not bool(does_not_fit[-1])

    # Only the final row's simple return is stored in period_metrics — building
    # a full 500×750 returns matrix and discarding 499 rows wastes 3 MB per window.
    # Same fit rule as the Sharpe above: when the frame is shorter than the
    # horizon, searchsorted clamps the start to row 0 and this would publish a
    # "12M Return" measured over however few months the frame holds.
    last_ret_arr = np.full(n_cols, np.nan)
    if n_rows > 0 and last_window_fits:
        end_last = n_rows - 1
        start_last = int(starts[end_last])
        if start_last < end_last:
            lp0 = anchor_arr[start_last]
            lp1 = prices_arr[end_last]
            lv = np.isfinite(lp0) & np.isfinite(lp1) & (lp0 != 0)
            last_ret_arr[lv] = lp1[lv] / lp0[lv] - 1.0
    last_ret = pd.Series(last_ret_arr, index=prices.columns)

    sharpe_df = pd.DataFrame(sharpe, index=prices.index, columns=prices.columns)
    return (sharpe_df, last_ret, sharpe_df, starts)


def anchor_frame(prices: pd.DataFrame) -> pd.DataFrame:
    """Prices with each symbol's last real close carried at most 5 sessions.

    Hoisted out of ``period_sharpe_at`` because it is loop-invariant and the
    frame is not small: a backtest calls the scorer five times per rebalance,
    so computing this inside it re-ffilled a 750x500 frame 35 times per run and
    cost 336 ms of the 815 ms total. Compute it once per price frame and pass
    it down.
    """
    return prices.ffill(limit=ANCHOR_STALENESS_LIMIT)


# S264 C04-031 (owner, 4 Dec 2026: "rankings from then on"): from a signal on or after this date the Sharpe's
# volatility reads the move across a hole, as its numerator does. Earlier signals keep the old returns, so every
# frozen month replays unchanged (the record's last frozen signal is 30 Nov 2026; MEMBERS_ONLY_SCORING_FROM's rule).
GAP_RETURNS_FROM = "2026-12-01"


def daily_log_returns(prices: pd.DataFrame) -> pd.DataFrame:
    """Each session's log return on the session before it. A holed session is NaN, and so is the session after it:
    the move across the hole is in no return. The returns every signal before GAP_RETURNS_FROM scored on."""
    return np.log(prices / prices.shift(1).replace(0, np.nan))


def gap_log_returns(prices: pd.DataFrame) -> pd.DataFrame:
    """Each real close's log return on the last real close before it, at most ANCHOR_STALENESS_LIMIT sessions back.

    The Sharpe's numerator already spans a hole: its opening price is carried up to five sessions (anchor_frame).
    With daily_log_returns the volatility lost both sessions at the hole, so the move across it was in the return and
    missing from the risk, and a holed stock's Sharpe read too large (S264 C04-031). Here a hole of up to five
    sessions gives one return, on the next real close, over the whole gap; the holed sessions are not observations.
    A longer hole stays NaN on both sides, as the anchor does."""
    filled = prices.ffill(limit=ANCHOR_STALENESS_LIMIT)
    return np.log(filled / filled.shift(1).replace(0, np.nan)).where(prices.notna())


def rank_by_score(score: pd.Series) -> pd.Series:
    """Ranks 1, 2, 3 ... by score, highest first; NaN where there is no score.

    One rank per stock: two equal scores are ordered by symbol, so a tie gets two ranks in a fixed order on
    every run. The Screener gave a tie one shared rank (method="min") and the rank history two in the
    order its sort happened to leave them (S264 C05-014; owner, 4 Dec 2026, after the freeze). Today's
    rankings hold no tie in any system (4 Dec, all four), so no rank shown moves.
    """
    s = pd.to_numeric(pd.Series(score), errors="coerce")
    values = s.to_numpy(dtype=float)
    have = np.flatnonzero(~np.isnan(values))
    best = have[np.argsort(-values[have], kind="stable")]
    if (values[best][1:] != values[best][:-1]).all():            # no tie, as on every day so far: no name is asked
        out = np.full(len(s), np.nan)
        out[best] = np.arange(1, len(best) + 1, dtype=float)
        return pd.Series(out, index=s.index)
    order = pd.DataFrame({"neg": -s.to_numpy(dtype=float), "key": s.index.astype(str), "pos": np.arange(len(s))})
    order = order[s.notna().to_numpy()].sort_values(["neg", "key", "pos"], kind="mergesort")
    out = np.full(len(s), np.nan)
    out[order["pos"].to_numpy()] = np.arange(1, len(order) + 1, dtype=float)
    return pd.Series(out, index=s.index)


def score_log_returns(prices: pd.DataFrame, on, gap_from: str | None = GAP_RETURNS_FROM) -> pd.DataFrame:
    """The returns a signal on `on` scores with: gap_log_returns from `gap_from`, daily_log_returns before it."""
    if gap_from and pd.Timestamp(on).normalize() >= pd.Timestamp(gap_from):
        return gap_log_returns(prices)
    return daily_log_returns(prices)


def window_at(dates: pd.DatetimeIndex, end_idx: int, months: int, latest_as_of: pd.Timestamp | None = None,
              legacy_start: bool = False) -> tuple[int, bool]:
    """(the row on which the window of `months` that ends at row `end_idx` opens, whether the dates reach back that far)."""
    # F6: the matrix path takes the FINAL row's as-of date from
    # `latest_as_of_date()` (at the time, today's calendar date whenever the
    # data was under a week old) and this path always used the last observation
    # date. On the shipped 750x501 tape that shifted every window by a day and
    # made 750 of 750 symbols disagree at 3M (max |diff| 1.0159), while the
    # docstring claimed the two "cannot drift". Apply the same rule.
    if end_idx == len(dates) - 1:
        as_of = (
            pd.Timestamp(latest_as_of).normalize()
            if latest_as_of is not None
            else latest_as_of_date(dates)
        )
    else:
        as_of = pd.Timestamp(dates[end_idx]).normalize()
    target = as_of - pd.DateOffset(months=months)
    if legacy_start:   # the pre-S211 rule, for replaying months struck under it
        start_idx = int(dates.searchsorted(target, side="left"))
    else:              # on or before (S211)
        start_idx = max(int(dates.searchsorted(target, side="right")) - 1, 0)
    # Where the data does not reach back far enough to cover the window,
    # searchsorted clamps to 0, which would score a "12-month" return over
    # however few sessions exist. Report it unavailable instead; the
    # composite renormalises over the windows it actually has.
    return start_idx, start_idx < end_idx and target >= pd.Timestamp(dates[0]).normalize()


def period_sharpe_at(
    prices: pd.DataFrame,
    log_returns: pd.DataFrame,
    end_idx: int,
    months: int,
    *,
    prices_anchor: pd.DataFrame | None = None,
    latest_as_of: pd.Timestamp | None = None,
    metric: str = "sharpe",
    legacy_start: bool = False,
) -> tuple[pd.Series, int]:
    """The canonical System-1 period Sharpe for ONE as-of row.

    ``legacy_start=True`` opens the window on the first session ON OR AFTER the
    date back, the rule before S211. Only a replay of a live month signalled
    before the rule's go-live (``TRACK_RECORD_CONFIG["window_rule_from"]``) uses
    it, so frozen months replay as they were struck.

    ``metric="return"`` gives the same window's plain log return instead: same
    as-of date, same opening anchor, same availability rule, only without the
    division by the window's volatility. The Backtest page offers it as an
    alternative score (owner, 9 Oct 2026); the screener and the live system
    always use "sharpe".

    This is the single definition of the statistic. The screener evaluates it
    for every row at once (``_calendar_period_metrics``, which shares the
    arithmetic below via cumulative sums); the backtester needs exactly one row
    per rebalance and used to carry its own copy. The two copies agreed on the
    fixture that tested them and disagreed on real data, because only one of
    them carried the stale-anchor rule: a single holed session on the window's
    opening date scored the stock NaN in the backtest and 1.74 in the screener.

    Returns the cross-section and the row the window opened on.
    """
    # F9: the matrix path sorts; this one did not, and `run_backtest` never
    # sorts `_adj_close` before calling it. An unsorted frame gave two different
    # answers from one "single definition".
    if not prices.index.is_monotonic_increasing:
        # `end_idx` is a POSITION in the caller's frame. Sorting moves the row
        # it names, so resolve it to a label first and look it up again after --
        # otherwise the function silently answers about a different date, and
        # the `start_idx` it returns is a position in a frame the caller does
        # not have.
        wanted = prices.index[end_idx]
        order = prices.index.argsort()
        prices = prices.iloc[order]
        log_returns = log_returns.reindex(prices.index)
        if prices_anchor is not None:
            prices_anchor = prices_anchor.reindex(prices.index)
        end_idx = int(pd.Index(prices.index).get_loc(wanted))

    dates = pd.DatetimeIndex(prices.index)
    start_idx, known = window_at(dates, end_idx, months, latest_as_of, legacy_start)
    if not known:
        return pd.Series(np.nan, index=prices.columns), start_idx

    # Same anchor rule as the matrix path: the window's opening price is each
    # symbol's last real close on or before the start date, at most
    # ANCHOR_STALENESS_LIMIT sessions stale. Nothing is synthesised -- a stock
    # with no print for a trading week still scores NaN.
    if prices_anchor is None:
        prices_anchor = anchor_frame(prices)
    p0 = prices_anchor.iloc[start_idx].to_numpy(dtype=float)
    p1 = prices.iloc[end_idx].to_numpy(dtype=float)
    window_lr = log_returns.iloc[start_idx + 1 : end_idx + 1]
    if (window_lr.dtypes == np.float64).all():
        scores = _window_scores(p0, p1, *_observed(window_lr.to_numpy().T), metric)
        return pd.Series(scores, index=prices.columns, dtype=float), start_idx
    # Returns in a narrower type keep pandas' own std, which rounds to that type.
    # A non-finite log return (log of a zero close is -inf) is not an observation, as the matrix
    # path's `valid_r = np.isfinite(r)` has it; counted here, it made pandas' std NaN and the stock
    # scored NaN in the backtest and a real Sharpe on the Screener (S264 C04-030). Only an infinity
    # is masked, so a window of finite returns reaches std and the count untouched.
    if np.isinf(window_lr.to_numpy(dtype=float)).any():
        window_lr = window_lr.where(np.isfinite(window_lr))
    n = window_lr.notna().sum().to_numpy()
    scores = _of_the_window(p0, p1, n, lambda: window_lr.std(ddof=0).to_numpy(dtype=float), metric)
    return pd.Series(scores, index=prices.columns, dtype=float), start_idx


def _observed(returns: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """(the returns with nought where there is none, where there is one). In rows, as pandas copies them before it adds them up: a sum along
    another order of the same numbers ends in another last bit."""
    good = np.isfinite(returns)
    values = np.zeros(returns.shape)
    np.copyto(values, returns, where=good)
    return values, good


def _window_scores(p0: np.ndarray, p1: np.ndarray, values: np.ndarray, good: np.ndarray, metric: str = "sharpe") -> np.ndarray:
    """One window's score of every stock. `values`, `good` (_observed): its daily log returns, a row a stock and a column a session; a missing or a
    non-finite one is not an observation (S264 C04-030).

    The same operations on the same float64 values in the same order as pandas' own std(ddof=0), so the same bits: tables of 250 sessions
    went through pandas five times for each of the 400 days the Screener and the Guide look back at (S393)."""
    n = good.sum(axis=1)

    def sd() -> np.ndarray:
        count = np.where(n > 0, n, np.nan)
        off = np.expand_dims(values.sum(axis=1) / count, 1) - values
        off *= off
        off *= good             # nought where there is no return
        return np.sqrt(off.sum(axis=1) / count)
    return _of_the_window(p0, p1, n, sd, metric)


def _of_the_window(p0: np.ndarray, p1: np.ndarray, n: np.ndarray, daily_sd, metric: str) -> np.ndarray:
    """The window's log return, `p0` its opening price and `p1` its last, over its volatility; `n`: how many returns it has.

    The arithmetic is on arrays aligned to prices.columns. Boolean-mask
    assignment into a pandas Series cost ~3 s of a 36 s default Backtest run,
    five calls per rebalance (S204, 23 Nov 2026); the same operations on the
    same float64 values give the same bits."""
    if metric not in ("sharpe", "return"):
        raise ValueError(f"metric must be 'sharpe' or 'return', not {metric!r}")
    valid_price = np.isfinite(p0) & np.isfinite(p1) & (p0 != 0)
    ratio = np.full(len(p1), np.nan)
    ratio[valid_price] = np.maximum(p1[valid_price] / p0[valid_price], 0.001)
    score = np.log(ratio)
    if metric == "sharpe":
        # Population SD (ddof=0), matching the matrix path. Sample SD would rescale
        # each stock by sqrt(n/(n-1)), and because n differs per stock that is not
        # a uniform rescaling.
        period_vol = daily_sd() * np.sqrt(n.astype(float))
        with np.errstate(divide="ignore", invalid="ignore"):
            score = score / np.where(period_vol == 0, np.nan, period_vol)
    score[n <= 1] = np.nan
    return score


def composite_at(prices: np.ndarray, anchor: np.ndarray, returns: np.ndarray, who: np.ndarray, dates: pd.DatetimeIndex, end_idx: int,
                 windows, weights) -> np.ndarray:
    """The composite score (backtester._composite_z_score) at one row of the stocks `who`, for a caller that asks for hundreds of rows of one frame
    (rank_history.snapshots). The three frames come as arrays, a row a stock and a column a session, and only what the day's windows hold is
    read of them. The window, its score and the z-score are the functions the frames go through, so there is one definition of each."""
    composite, available = np.zeros(len(who)), np.zeros(len(who))
    spans = [(window_at(dates, end_idx, int(w)), cw) for w, cw in zip(windows, weights, strict=True) if cw > 0]
    low = min((start for (start, known), _ in spans if known), default=end_idx) + 1
    values, good = _observed(returns[who, low : end_idx + 1])
    for (start, known), cw in spans:
        if not known:
            continue
        cut = slice(start + 1 - low, None)
        raw = _window_scores(anchor[who, start], prices[who, end_idx], values[:, cut], good[:, cut])
        z = _winsorise_z_matrix(raw.reshape(1, -1))[0]
        there = ~np.isnan(z)
        composite += np.where(there, z, 0.0) * cw
        available += there.astype(float) * cw
    return composite / np.where(available == 0.0, np.nan, available)


def _winsorise_z_matrix(A: np.ndarray) -> np.ndarray:
    """Winsorise each row at +-3 sigma, z-score the winsorised row, clamp to +-3.

    The numpy core, shared by the matrix path (every date at once, for the
    screener) and the row path (one rebalance, for the backtester), so the two
    cannot drift the way the two Sharpe implementations did. A row needs three
    real observations and non-zero spread to mean anything; below that it is
    NaN.
    """
    valid = np.isfinite(A)
    n = valid.sum(axis=1)
    z = np.full(A.shape, np.nan, dtype=A.dtype if np.issubdtype(A.dtype, np.floating) else float)

    # A date with no observations at all is normal (the warmup rows) and is
    # NaN. Only the other rows are computed: nanmean/nanstd warn on an empty
    # row, and the warnings.catch_warnings() that silenced them changed the
    # process-wide filters, which is not safe with Streamlit's session threads
    # (S264 C04-032).
    rows = n >= 1
    if rows.any():
        # In A's own memory order: a row's sums then add in the same order as on
        # the whole matrix, so every z is the same to the last bit.
        B = A[rows]
        if A.flags.f_contiguous and not A.flags.c_contiguous:
            B = np.asfortranarray(B)
        with np.errstate(invalid="ignore", divide="ignore"):
            mean = np.nanmean(B, axis=1, keepdims=True)
            sd = np.nanstd(B, axis=1, ddof=0, keepdims=True)
            clipped = np.clip(B, mean - 3.0 * sd, mean + 3.0 * sd)
            c_mean = np.nanmean(clipped, axis=1, keepdims=True)
            c_sd = np.nanstd(clipped, axis=1, ddof=0, keepdims=True)
            zb = (clipped - c_mean) / (c_sd + 1e-12)
        # Guard against both the pre-clip and post-clip standard deviations being
        # zero. z-scores are computed from c_sd (post-clip); a guard on sd alone
        # misses the case where sd > 0 but winsorization collapses c_sd to 0.
        zb[(n[rows] < 3) | (sd.ravel() == 0.0) | (c_sd.ravel() == 0.0), :] = np.nan
        z[rows] = zb
    # Winsorisation shifts the post-clip mean/std, so z-scores can slightly
    # exceed +-3 even after the +-3 sigma input clip. Clamp the final result.
    return z.clip(-3.0, 3.0)


def winsorised_z(raw: pd.Series) -> pd.Series:
    """Canonical cross-sectional normalisation for one date's raw factor.

    The documented pipeline is winsorise at +-3 sigma, THEN z-score the
    winsorised data, THEN clamp. The backtester used to z-score first and clip
    afterwards, which is not the same transform: winsorising first shrinks the
    dispersion the z-score divides by, so every ordinary name's score is larger.
    Measured on a 200-name cross-section with five momentum outliers, 149 names
    moved by more than 0.05 and two of the top twenty changed.

    Rank within a single window is unaffected -- both maps are monotone -- but
    the COMPOSITE sums five of them, so a window whose tails are fat carried
    less than its configured weight in the backtest and its configured weight
    in the screener. That is why the two disagreed about which stocks to hold.
    """
    A = np.asarray(raw.to_numpy(dtype=float)).reshape(1, -1)
    # Straight to the kernel and back into the caller's own index. Round-tripping
    # through a 1-row DataFrame rebuilt a 750-label Index twice per call, 35
    # times per backtest -- 613 ms of a 1.57 s profiled run.
    return pd.Series(_winsorise_z_matrix(A)[0], index=raw.index)


def _winsorised_cross_section_z(score: pd.DataFrame) -> pd.DataFrame:
    """Winsorise each date's cross-section at ±3σ, then z-score it.

    One matrix pass, not one pass per row. This ran as a Python loop over every
    date, building a Series per row to dropna/clip/reindex -- 500 dates x 5
    windows = 2,500 iterations, and the single hottest path in the engine at
    5.21s of 7.14s total compute.

    Verified against the loop on the real 750-symbol universe: identical cells
    populated, maximum absolute difference 4.0e-15, equal to 1e-12, and 12x
    faster -- roughly 3.7s off every ranking.

    The arithmetic lives in _winsorise_z_matrix, which the backtester's row path
    also calls, so the screener and the backtest cannot normalise differently.
    """
    return pd.DataFrame(
        _winsorise_z_matrix(score.to_numpy(dtype=float)),
        index=score.index,
        columns=score.columns,
    )


def _compute_period_z_scores(calc) -> None:
    """Compute per-period Sharpe z-scores and populate period_metrics/dates.

    Weight-independent step. Stores results in calc._period_z_scores so
    _apply_weight_composite can combine them cheaply when only weights change —
    avoiding the expensive 5×_calendar_period_metrics re-run on every slider tick.
    """
    calc.period_metrics = {}
    calc.period_dates = {}
    if calc.prices.empty:
        calc._period_z_scores = {}
        return

    as_of = latest_as_of_date(pd.DatetimeIndex(calc.prices.index))
    z_scores: dict[int, pd.DataFrame] = {}

    for months in MOMENTUM_MONTHS:
        score, last_ret, sharpe, starts = _calendar_period_metrics(
            calc.prices, calc.score_ret, months, latest_as_of=as_of
        )
        z_score = _winsorised_cross_section_z(score)
        z_scores[months] = z_score

        end = len(calc.prices) - 1
        start = int(starts[end])
        target = as_of - pd.DateOffset(months=months)
        calc.period_dates[months] = {
            "months": months,
            "target_start": target,
            "actual_start": (
                pd.Timestamp(calc.prices.index[start])
                if start < len(calc.prices)
                else pd.NaT
            ),
            "end": pd.Timestamp(calc.prices.index[end]),
            "as_of": as_of,
            "return_observations": end - start,
        }
        calc.period_metrics[months] = {
            "return": last_ret,
            "sharpe": sharpe.iloc[end],
            "score": z_score.iloc[end] if not z_score.empty else pd.Series(dtype=float),
        }

    calc._period_z_scores = z_scores


def _apply_weight_composite(calc, weights: list[float]) -> pd.DataFrame:
    """Apply weights to pre-computed z-scores and set calc.momentum_scores.

    O(n×m) weighted sum over the five z-score matrices that
    _compute_period_z_scores already built. Separated from z-score computation
    so weight-slider changes in the UI skip the expensive Sharpe pass and take
    ~10 ms instead of ~800 ms.
    """
    z_scores: dict[int, pd.DataFrame] | None = getattr(calc, "_period_z_scores", None)
    if not z_scores or calc.prices.empty:
        calc.momentum_scores = pd.DataFrame()
        return pd.DataFrame()

    composite = pd.DataFrame(0.0, index=calc.prices.index, columns=calc.prices.columns)
    available_weight = pd.DataFrame(0.0, index=calc.prices.index, columns=calc.prices.columns)

    # strict: see run_backtest. A weight list shorter than MOMENTUM_MONTHS
    # would drop the tail horizons from the composite without a word.
    for months, weight in zip(MOMENTUM_MONTHS, weights, strict=True):
        z_score = z_scores.get(months)
        if z_score is None:
            continue
        composite = composite.add(z_score.fillna(0.0) * weight)
        available_weight = available_weight.add(z_score.notna().astype(float) * weight)

    calc.momentum_scores = composite.div(available_weight.replace(0.0, np.nan))
    return calc.momentum_scores


def horizons_scored(calc) -> pd.Series:
    """How many of the MOMENTUM_MONTHS horizons actually scored each stock.

    The composite is renormalised over whatever horizons are available
    (`_apply_weight_composite` divides by the weight that carried a score, not
    by the full weight), which is the right thing to do -- but it means a
    stock listed four months ago is ranked on 1M and 3M alone and still lands
    on the same 0-centred scale as a name with all five. Nothing on screen
    said so. A 2-of-5 composite is an average over fewer, noisier terms, so
    its rank moves more between sessions for reasons that have nothing to do
    with the stock.

    This counts the horizons that produced a finite z-score on the as-of row,
    which is exactly the set the composite renormalised over. It is
    weight-independent by construction: a horizon the user has weighted to
    zero was still evaluated, and still says something about how much history
    is behind the number.

    Related to but not the same as "Short History", which thresholds raw
    observation count at 126 sessions. A stock can clear that and still be
    missing the 12M horizon.
    """
    columns = calc.prices.columns if getattr(calc, "prices", None) is not None else pd.Index([])
    counts = pd.Series(0, index=columns, dtype="int64")

    frames = getattr(calc, "_period_z_scores", None) or {}
    metrics = getattr(calc, "period_metrics", None) or {}
    for months in MOMENTUM_MONTHS:
        z_score = frames.get(months)
        if isinstance(z_score, pd.DataFrame) and not z_score.empty:
            row = z_score.iloc[-1]
        else:
            # Legacy callers that populated period_metrics without keeping the
            # full z-score matrices. Same row, same numbers.
            row = (metrics.get(months) or {}).get("score")
        if not isinstance(row, pd.Series) or row.empty:
            continue
        counts += row.reindex(columns).notna().astype("int64")

    return counts


def apply_calendar_momentum(calc) -> pd.DataFrame:
    """Apply the canonical 1M/3M/6M/9M/12M System-1 horizons."""
    _compute_period_z_scores(calc)
    return _apply_weight_composite(calc, calc.weights)
