"""One download for a backtest: the rules it ran under, and every trade it made.

Owner, 2026-10-08: "download all trades history in back test ... one file showing
rules or constraints we used for entry, exit, periods etc, and second sheet with
all the trades with all the required columns". A CSV has no sheets, so the
download is a ZIP of two CSV files that open side by side in Excel:

  backtest_rules.csv    Section, Item, Value, Note: what ran, how names were chosen,
                        sized, sold and costed, and what the trade columns mean
  backtest_trades.csv   one row per position, closed or still open, in entry order: the
                        page's own trade table (portfolio_report.trades_table), its names

The rules are written from the settings of the run itself (and the engine's own
defaults for the two it does not expose), never from fixed text, so they cannot
describe a different run from the one the trades came from.
"""

from __future__ import annotations

import calendar
import inspect
import io
import re
import zipfile
from dataclasses import dataclass, field
from typing import Any

import numpy as np
import pandas as pd

from src.core.config import DEFAULT_SECTOR_CAP, DEFAULT_STOCK_CAP, MOMENTUM_WINDOWS
from src.engine import portfolio_report, rebalance_calendar
from src.engine.backtester import SESSIONS_PER_MONTH, run_backtest, sector_slots

# The trades file is the Backtest page's own trade table (portfolio_report.trades_table): its columns, in its order,
# under its names (S264 C04-020, owner 4 Dec 2026: "One builder, screen's names"), numbered and sorted by entry date.
# Two columns the page does not have: the trade's number, and the session an open trade is valued at.
TRADE_COLUMNS = ["Trade #", *portfolio_report.TRADE_FIELDS, "Mark date"]

# What each trades column is, written once so the rules file can carry it.
COLUMN_NOTES = {
    "Trade #": "1, 2, 3 ... in order of entry date, then symbol",
    "Symbol": "NSE trading symbol (today's ticker where the stock was renamed)",
    "Industry": "The industry the industry cap used for this stock (from the run's industry map where the trade "
                "has none); blank when none is on record",
    "Entry signal date": "Session T the stock was ranked on; every filter and score reads T and nothing later. "
                         "Where the trade has none, the session before the entry date",
    "Entry date": "Session T+1: the close the stock was bought at",
    "Entry price": "Close on the entry date, in the run's price basis",
    "Entry rank": "Rank by composite momentum score among the stocks that passed every filter on T (1 = best). "
                  "Where the trade has none, the rank on its buy line in the rebalance log",
    "Entry weight %": "Target weight of the book at entry, after the stock and industry caps. Where the trade has "
                      "none, the weight on its buy line in the rebalance log",
    "Exit signal date": "Session T the sale was decided on (closed trades only). Where the trade has none, the "
                        "session before the exit date",
    "Exit date": "Session T+1 after the exit signal: the close the stock was sold at (closed trades only)",
    "Exit price": "Closed trades: close on the exit date. Open trades: close on the mark date, where the position "
                  "is valued",
    "Exit rank": "Rank on the exit signal date; blank when the stock no longer passed a filter",
    "Return %": "Exit price over entry price, minus 1, in percent (for an open trade, to the mark date). Before "
                "trading costs, which are charged on the portfolio's turnover, not on a trade; no dividends unless "
                "the price basis says so",
    "Days held": "Calendar days from the entry date to the exit date (or the mark date)",
    "Exit rule": "Closed trades: the first rule that bound, in the order listed under Exit rules. Open trades: "
                 "Still held",
    "Status": "Closed = sold at an exit fill; Open = still held at the last session of the reported window",
    "Mark date": "Open trades: the last session of the reported window, where the position is valued",
}


@dataclass(frozen=True)
class RunSpec:
    """What the run was, as the Backtest tab set it."""

    mode: str                    # "History from 2010" or "Live"
    universe: str                # e.g. "Nifty 500", "Nifty Total Market"
    benchmark: str
    first_fill: pd.Timestamp | None
    last_session: pd.Timestamp | None
    top_n: int
    rebal_freq: int
    buffer_n: int
    weight_method: str
    cost_bps: float
    stock_cap: float
    sector_cap: float
    weights: tuple[float, ...]
    liquidity_floor_cr: float
    price_basis: str
    has_industry_map: bool
    ema_period: int | None = None   # None: the engine's own default
    high_pct: float | None = None   # None: the engine's own default
    ath_pct: float | None = None    # None: no all-time-high rule
    ath_min_years: float = 3.0
    exit_ema_period: int | None = None   # None: the buy rule
    exit_high_pct: float | None = None
    exit_ath_pct: float | None = None
    score_method: str = "sharpe"
    no_buy_name: str = ""                # an index whose stocks were not bought (run_backtest's no_buy_index, S329)
    score_skip: int = 0                  # sessions the score is read before the signal day (S219-6)
    hold_cap: float | None = None        # a kept holding cut back only above this (the live rule)
    # The live rule's buys and resets (run_backtest's buy_size and weight_reset_months): each new
    # buy a fixed share of the account, and every holding back to its target at a signal in one of
    # these months. None and () are the monthly reset (S264 C04-019).
    buy_size: float | None = None
    weight_reset_months: tuple[int, ...] = ()
    # The first book month filled at the month's last session (S245). The Backtest applies
    # it throughout; the record's rule starts with the January 2027 book (S264 C08-016).
    fill_rule_from: str = rebalance_calendar.THROUGHOUT
    # What the run did before 2010 (S334): {"stop", "floor", "costs"}, or None for a run that starts later.
    early: dict[str, Any] | None = None
    stats: dict[str, Any] = field(default_factory=dict)
    generated: str = ""          # IST time stamp, supplied by the caller


def _engine_default(name: str):
    """A run_backtest default the tab does not set, read from the engine itself."""
    return inspect.signature(run_backtest).parameters[name].default


def research_kwargs() -> dict[str, Any]:
    """A research run's settings: the record's (track_record.run_backtest_kwargs) with the research caps, which the
    Backtest reads from Configuration (risk_settings). scripts/canonical_parity_check.py's check 6 runs on them,
    scripts/audit_baseline.py on BASELINE_SETTINGS of them (S264 C10-039: both typed them). RECORD_CONFIG, so check 6 sells
    as the record does from the January 2027 book (S329): on the old rule it failed from January's freeze on."""
    from src.engine.track_record import RECORD_CONFIG, run_backtest_kwargs
    return {**run_backtest_kwargs(RECORD_CONFIG), "stock_cap": DEFAULT_STOCK_CAP, "sector_cap": DEFAULT_SECTOR_CAP}


# The settings scripts/audit_baseline.py's fixed run was first recorded with; the rest stay at the engine's defaults.
BASELINE_SETTINGS = ("top_n", "rebal_freq", "weight_method", "config_weights", "stock_cap", "sector_cap", "cost_bps",
                     "buffer_n")


def _pct(x: float, digits: int = 0) -> str:
    return f"{x * 100:.{digits}f}%"


def _clean(text: Any) -> str:
    """Drop a status mark (an emoji) in front of a reason, so the file is plain text."""
    return re.sub(r"^[^\w(#]+", "", str(text)).strip() if pd.notna(text) else ""


def _iso(x: Any) -> str:
    """A date as YYYY-MM-DD text, "" for none (portfolio_report._date reads one into a Timestamp)."""
    stamp = pd.to_datetime(x, errors="coerce")
    return "" if pd.isna(stamp) else f"{stamp:%Y-%m-%d}"


def trades_file(table: pd.DataFrame) -> pd.DataFrame:
    """The trades file from the page's trade table (portfolio_report.trades_table's output): the same rows and
    values, numbered in order of entry date, then symbol, with dates as YYYY-MM-DD, prices to 4 places, weights to 3
    and returns to 2. Nothing here builds a row (S264 C04-020)."""
    if table is None or table.empty:
        return pd.DataFrame(columns=TRADE_COLUMNS)
    t = table.copy()
    entry = pd.to_datetime(t["Entry date"], errors="coerce")
    held = pd.to_numeric(t["Days held"], errors="coerce")
    # An open trade's days held run to the session it is valued at (the engine counts them so), so that is its mark.
    mark = (entry + pd.to_timedelta(held, unit="D")).where(t["Status"].eq("Open"))
    t["Industry"] = t["Industry"].fillna("").astype(str)
    for col in ("Entry signal date", "Entry date", "Exit signal date", "Exit date"):
        t[col] = t[col].map(_iso)
    for col, places in (("Entry price", 4), ("Entry weight %", 3), ("Exit price", 4), ("Return %", 2)):
        t[col] = pd.to_numeric(t[col], errors="coerce").round(places)
    for col in ("Entry rank", "Exit rank"):
        t[col] = pd.to_numeric(t[col], errors="coerce").astype("Int64")
    t["Days held"] = held.astype("Int64")
    t["Exit rule"] = t["Exit rule"].map(_clean)
    t["Mark date"] = mark.map(_iso)
    t["_e"] = entry
    t = t.sort_values(["_e", "Symbol"], kind="stable").drop(columns="_e").reset_index(drop=True)
    t.insert(0, "Trade #", np.arange(1, len(t) + 1))
    return t[TRADE_COLUMNS]


def _member_words(spec: RunSpec) -> str:
    """Whose index list a book is ranked on, as the engine reads it (backtester._member_day). It said "on the signal
    date" for every run, while a monthly run reads the first day of the month the book holds (S311, audit U02-09)."""
    if spec.rebal_freq != SESSIONS_PER_MONTH:
        return "Membership on the signal date"
    new = "Membership on the first day of the month the book holds (NSE announces index changes about four weeks ahead)"
    if spec.fill_rule_from == rebalance_calendar.THROUGHOUT:
        return new
    before = f"{(pd.Period(spec.fill_rule_from, 'M') - 1):%B %Y}"
    return f"{new}; to the {before} book, on the signal date"


def rules_table(spec: RunSpec, trades: pd.DataFrame) -> pd.DataFrame:
    """Section, Item, Value, Note: the run's rules in the order a reader asks about them."""
    ema = int(spec.ema_period if spec.ema_period is not None else _engine_default("ema_period"))
    high = float(spec.high_pct if spec.high_pct is not None else _engine_default("high_pct"))
    # Keep rules: blank keeps the buy rule, as on the settings form.
    x_ema = int(spec.exit_ema_period) if spec.exit_ema_period is not None else ema
    x_high = float(spec.exit_high_pct) if spec.exit_high_pct is not None else high
    x_ath = spec.exit_ath_pct if spec.exit_ath_pct is not None else spec.ath_pct
    s = spec.stats or {}
    horizons = list(MOMENTUM_WINDOWS)
    wsum = sum(spec.weights) or 1.0
    weights_txt = ", ".join(f"{m}M {_pct(w / wsum)}" for m, w in zip(horizons, spec.weights))
    monthly = spec.rebal_freq == SESSIONS_PER_MONTH
    rows: list[tuple[str, str, str, str]] = []

    def add(section: str, item: str, value: Any, note: str = "") -> None:
        rows.append((section, item, str(value), note))

    n_closed = int((trades["Status"] == "Closed").sum()) if len(trades) else 0
    n_open = int((trades["Status"] == "Open").sum()) if len(trades) else 0

    add("Run", "Strategy", "Momentum: composite score, top holdings, buffer zone",
        "The same engine as the Screener's ranking and the Portfolio page")
    add("Run", "Mode", spec.mode)
    add("Run", "Universe", spec.universe)
    add("Run", "Benchmark", spec.benchmark)
    add("Run", "First fill date", _iso(spec.first_fill))
    add("Run", "Last session reported", _iso(spec.last_session),
        "Only completed calendar months are reported; the month in progress is left out")
    add("Run", "Trades in trades file", f"{len(trades)}", f"{n_closed} closed, {n_open} still open")
    add("Run", "Generated (IST)", spec.generated)

    add("Timing", "Rebalance",
        "Monthly" if monthly else f"Every {spec.rebal_freq} trading sessions",
        (rebalance_calendar.TIMING[0].upper() + rebalance_calendar.TIMING[1:]
         + ("" if spec.fill_rule_from == rebalance_calendar.THROUGHOUT else
            f" (to the {(pd.Period(spec.fill_rule_from, 'M') - 1):%B %Y} book: {rebalance_calendar.TIMING_BEFORE})"))
        if monthly else
        "Signal on every Nth trading session")
    add("Timing", "Signal date (T)", "The signal session",
        "Every filter and score reads T and nothing later: no look-ahead")
    add("Timing", "Fill date", "T+1 close",
        "Buys and sells are both struck at the close of the session after the signal")
    add("Timing", "First day a position earns", "T+2",
        "It was bought at the T+1 close, so the T+1 session itself belongs to the previous holder")
    add("Timing", "Open positions", "Valued at the last reported session",
        "Not at today's price; they are the book the run ends with")

    pit, cur = int(s.get("pit_periods", 0) or 0), int(s.get("current_universe_periods", 0) or 0)
    if pit and not cur:
        add("Entry rules", "1. In the index", f"{spec.universe}, point in time",
            f"{_member_words(spec)}, not today's list, for every rebalance")
    elif pit:
        add("Entry rules", "1. In the index", f"{spec.universe}, point in time where on record",
            f"{cur} of {pit + cur} rebalances used today's list instead (see Data)")
    elif cur:
        add("Entry rules", "1. In the index", f"{spec.universe}, today's list",
            "The membership history did not reach back, so no month was scored on the index as it stood (see Data)")
    else:
        add("Entry rules", "1. In the index", spec.universe, _member_words(spec))
    add("Entry rules", "2. Trend filter", f"Close above its {ema}-session EMA", "Evaluated on T")
    add("Entry rules", "3. 52-week-high filter", f"Close at least {_pct(high)} of the 52-week high (the last 12 months of closes)", "Evaluated on T")
    if spec.ath_pct is not None:
        add("Entry rules", "All-time-high filter", f"Close at least {_pct(spec.ath_pct)} of the highest close on file",
            f"Applied once a stock has {spec.ath_min_years:g} years of prices on file")
    add("Entry rules", "4. Liquidity floor",
        f"20-day average traded value of Rs {spec.liquidity_floor_cr:g} Cr or more" if spec.liquidity_floor_cr else "None",
        "On the value known at T" if spec.liquidity_floor_cr else "Switched off for this run")
    add("Entry rules", "5. Rank", "Composite momentum score, best first",
        ("Z-scored Sharpe ratios" if spec.score_method == "sharpe" else "Z-scored plain returns")
        + f" over {', '.join(str(m) + 'M' for m in horizons)} blended with weights {weights_txt}"
        + (", each stock scored against that date's index members only" if pit else ""))
    if spec.no_buy_name:
        add("Entry rules", "Not bought", f"A stock on the {spec.no_buy_name}'s list of the day",
            "A stock already held may stay when it joins the list")
    if spec.score_skip:
        add("Entry rules", "Score read early", f"{spec.score_skip} sessions before T",
            "The filters, the membership and the fill stay on T")
    add("Entry rules", "6. Select", f"Top {spec.top_n} by rank",
        "A stock already held keeps its place while it ranks inside the buffer (next row)")
    add("Entry rules", "Buffer zone", f"Top {spec.buffer_n} ({spec.buffer_n / spec.top_n:.1f}x holdings)",
        "Stops a rank wobble from selling and re-buying the same stock")
    if spec.has_industry_map:
        add("Entry rules", "Industry cap on names",
            f"At most {sector_slots(spec.top_n, spec.stock_cap, spec.sector_cap)} names per industry",
            f"What a {_pct(spec.sector_cap)} industry cap allows at {_pct(spec.stock_cap)} a stock; "
            "a full industry is skipped for the next-ranked name")
    add("Entry rules", "Two share lines of one company", "One slot",
        "A line already held keeps it; otherwise the better-ranked line takes it")

    add("Exit rules", "When", "At the next rebalance fill",
        "There is no stop-loss, profit target or intra-period exit in this backtest")
    add("Exit rules", "Reason: Rank Dropped", f"Ranked outside the top {spec.buffer_n}",
        "Still passes every filter, but has fallen past the buffer")
    add("Exit rules", "Reason: Trend Breakdown", f"Closed below its {x_ema}-session EMA on T")
    add("Exit rules", "Reason: Failed 52W High Filter", f"Closed below {_pct(x_high)} of its 52-week high on T")
    if x_ath is not None:
        add("Exit rules", "Reason: Failed ATH Filter", f"Closed below {_pct(x_ath)} of its highest close on file, on T")
    add("Exit rules", "Reason: Not in the index", "No longer in the index on T",
        "The row names the date")
    add("Exit rules", "Reason: Below the liquidity floor", "20-day average traded value under the floor on T"
        if spec.liquidity_floor_cr else "Not applicable: no floor in this run")
    add("Exit rules", "Reason: Rebalance Exit", "Any other change to the book",
        "Used only when none of the reasons above explains the sale")

    add("Sizing", "Weighting", spec.weight_method)
    add("Sizing", "Stock cap", _pct(spec.stock_cap, 1), "A hard limit: never raised")
    if spec.hold_cap is not None:
        add("Sizing", "Holding cap", _pct(spec.hold_cap, 1),
            "A kept holding keeps its drifted weight and is cut back only above this")
    if spec.weight_reset_months:
        months = " and ".join(calendar.month_name[int(m)] for m in sorted(spec.weight_reset_months))
        add("Sizing", "Weight reset", f"At the {months} signals",
            "Every holding goes back to its target weight")
    if spec.buy_size is not None:
        add("Sizing", "New buys",
            f"{_pct(spec.buy_size, 1)} of the account at the last "
            + ("reset (or the first fill)" if spec.weight_reset_months else "31 March (or the first fill)"),
            "A fixed amount between resets, paid from cash; when cash is short the buys share it. "
            "A kept holding is never sold to fund a buy")
    add("Sizing", "Industry cap", _pct(spec.sector_cap, 1) if spec.has_industry_map else "Not applied",
        "A hard limit: never raised" if spec.has_industry_map else "No industry map for this run")
    cash = float(s.get("cap_cash_max", 0.0) or 0.0)
    add("Sizing", "Cash", f"Up to {_pct(cash, 1)} of the book" if cash > 1e-6 else "None",
        "Weight the caps cannot place is held as cash at 0%")

    add("Costs", "Trading cost", f"{spec.cost_bps:g} bps a round trip, on one-way turnover",
        "Turnover is half the sum of the weight changes at a rebalance, so establishing a book costs half of this")
    if spec.early:
        from src.engine import early_history as eh
        if spec.early.get("costs"):
            for (since, bps), until in zip(eh.COSTS, [d for d, _ in eh.COSTS[1:]] + [f"{eh.JOIN:%Y-%m-%d}"]):
                add("Before 2010", f"Trading cost from {since} until {until}", f"{bps:g} bps a round trip",
                    "Three published averages for liquid shares; a small account paid more")
        add("Before 2010", "A share with no trade on NSE or BSE for 20 sessions", f"Sold at {spec.early['stop']:g}% of its last price",
            "At the whole of it where the share was merged, restructured or bought out")
        add("Before 2010", "Not bought", "A share not traded on the fill day, or for over 30 days in the year before")
        add("Before 2010", "Smallest share of all trading, NSE and BSE",
            f"{spec.early['floor']:g} millionths, median of 60 sessions" if spec.early.get("floor") else "Off")
    add("Costs", "Where it is charged", "On the portfolio return at each rebalance, not per trade",
        "Return % in the trades file is before costs")
    add("Costs", "Closing book", "Not liquidated", "Its exit leg is never charged")

    add("Data", "Price basis", spec.price_basis)
    if s:
        add("Data", "Rebalances on point-in-time membership", f"{pit} of {pit + cur}",
            f"Point-in-time membership begins {s.get('pit_from')}" if cur and s.get("pit_from") else
            "Every rebalance used the index as it stood" if not cur else "")
        if cur:
            add("Data", "Rebalances on today's list", f"{cur} of {pit + cur}",
                "Index additions skew toward recent winners, so these months flatter the result by an amount this run cannot measure")
    for col in TRADE_COLUMNS:
        add("Columns in the trades file", col, COLUMN_NOTES[col])
    return pd.DataFrame(rows, columns=["Section", "Item", "Value", "Note"])


def export_zip(rules: pd.DataFrame, trades: pd.DataFrame) -> bytes:
    """The two CSV files in one ZIP. UTF-8 with a byte-order mark so Excel reads it."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("backtest_rules.csv", rules.to_csv(index=False).encode("utf-8-sig"))
        z.writestr("backtest_trades.csv", trades.to_csv(index=False).encode("utf-8-sig"))
    return buffer.getvalue()
