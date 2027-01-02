"""Every file the pages read: how it is dated, the rule it keeps and the job that writes it (S248).

Owner, 1 Dec 2026: "ensure such sync issues never arise for price, market cap or index or anything".
GitHub drops scheduled runs outright: on 23 Nov the Screener sync and both daily-sync slots never
started; on 30 Nov the index closes' slot and both FII/DII slots did not either. NSE keeps no history
of its FII/DII report, so a session left uncollected by the next evening is lost for good.

One list, read by two things:

  - the Configuration page's "Files the pages read" table (the rows marked `page`, S164), against the
    page's rule `lag`: how many sessions (or months) late a page may show the file and still be right;
  - `scripts/data_catchup.py`, run by `screener_catchup.yml` every 3 hours (nominal; GitHub starts them hours late, S252), against the
    source's rule `source_lag`: how many sessions behind the newest settled session the source itself
    publishes. A file behind that is collectable now, so its writer is dispatched (when that is safe)
    or an issue names it.

`tests/test_datasets.py` holds the list to `src/loaders/app_pack.FILES` (every file the pages read is
here) and to the workflows (each writer exists and names the file or the script that writes it).

Settle time: one for all, 22:30 IST (`scripts/screener_catchup.target_session`); only the prices may settle earlier, on
a proof of their own (S413, off: market_time.EARLY_SETTLE_FROM). Every daily source
here posts its session before it (NSE's index closes about 19:40 IST, its FII/DII report about 20:00,
NSDL's FPI report the same evening), so one time serves; a source that posts later would need
`source_lag=1`.
"""

from __future__ import annotations

import json
from dataclasses import dataclass

import pandas as pd

DAILY, MONTHLY, WEEKLY, REFERENCE = "daily", "monthly", "weekly", "reference"


@dataclass(frozen=True)
class Writer:
    """A workflow that writes files the pages read."""

    dispatch: bool                  # may the catch-up start it?
    why: str = ""                   # why not, when it may not
    then: tuple[str, ...] = ()      # workflows it starts when it finishes (workflow_run)
    perishable: bool = False        # the source keeps no history: retried every slot while behind, even after a
                                    # green run (a retry costs a minute; waiting loses the session for good)
    inputs: tuple[tuple[str, str], ...] = ()   # workflow_dispatch inputs the catch-up passes
    evening: bool = False           # asked again once the session has settled, though its file already has the day's
                                    # date: GitHub starts last evening's slot in the morning (S362)


@dataclass(frozen=True)
class Dataset:
    file: str                       # repository-relative, as in app_pack.FILES
    name: str
    how: str                        # how its last date is read (read_date); "" for an undated reference list
    kind: str                       # DAILY, MONTHLY, WEEKLY or REFERENCE
    writer: str                     # the workflow file that writes it
    script: str = ""                # the script that writes it, when the workflow names only that
    lag: int = 0                    # the page's rule: sessions (daily), months (monthly) or days (weekly) late
    source_lag: int = 0             # sessions behind the newest settled session its source publishes (daily)
    readers: str = ""               # the pages that read it (given for the page's rows)
    why: str = ""                   # the page's rule in words
    page: bool = False              # a row of the Configuration page's "Files the pages read" table
    in_git: bool = True             # False: published elsewhere, not in the checkout the catch-up reads
    extra: tuple[str, ...] = ()     # other workflows that also write it
    frozen_into: str = ""           # the parquet file a freeze moves its rows into, dated by the same column:
                                    # its date is the later of the two (S294: a freeze leaves this file empty)


# When each writer runs, in a reader's words and in the order they run (the Data page's file list, S325).
UPDATES: dict[str, str] = {
    "nse_indices.yml": "Each evening", "fii_dii.yml": "Each evening", "nsdl_fpi.yml": "Each evening",
    "results_calendar.yml": "Each evening",
    "screener_sync.yml": "Each night", "daily_sync.yml": "Each night", "nse_long_prices.yml": "Each night",
    "backtest_reference.yml": "Each Sunday",
    "monthly_track_record.yml": "1st to 5th of the month", "momentum_health.yml": "2nd to 6th of the month",
}
_KIND_ORDER = (DAILY, WEEKLY, MONTHLY)


def updates(d: Dataset) -> str:
    """When the file is brought up to date. A monthly file written by a nightly job gains its row after month-end."""
    said = UPDATES[d.writer]
    return "After each month-end" if d.kind == MONTHLY and said == "Each night" else said


def arrival(d: Dataset) -> tuple[int, int]:
    """Sort key: how often, then the order the jobs run in."""
    return _KIND_ORDER.index(d.kind), list(UPDATES).index(d.writer)


# Workflows that write the files below. The catch-up dispatches only those marked `dispatch`, and only the
# most upstream one that is behind: a dispatched Screener sync starts the daily sync, which starts the long
# file's nightly build, as on a normal night (a dispatched run starts these itself, S300).
WRITERS: dict[str, Writer] = {
    "screener_sync.yml": Writer(False, "the price step before this one decides it, from the published store (S221)",
                                then=("daily_sync.yml",)),
    "daily_sync.yml": Writer(True, then=("nse_long_prices.yml",)),
    "nse_indices.yml": Writer(True),
    "fii_dii.yml": Writer(True, perishable=True),   # NSE serves only its latest FII/DII report
    "nsdl_fpi.yml": Writer(True),   # no inputs: from the month of the file's last date, not Jan 2016 (48601598341)
    "results_calendar.yml": Writer(True, evening=True),   # companies tell their dates and results in the evening
    "momentum_health.yml": Writer(True),
    "backtest_reference.yml": Writer(True),
    "backtest_page.yml": Writer(False, "it counts for 25 minutes, and what it refused once it would refuse every three hours: a person looks; "
                                       "it tries again by itself each Sunday"),
    "screener_earnings.yml": Writer(True),
    "nse_reference_sync.yml": Writer(True),     # it runs each morning, so a file of it that is late is most often one its source has not put there
    # Started only as a nightly build (S247 (e), #741): it publishes nothing while nse_long_hold.json holds the
    # file and never lifts the hold; a plain dispatch is a manual build, which publishes past failed audits.
    "nse_long_prices.yml": Writer(True, inputs=(("nightly", "yes"),)),
    "monthly_track_record.yml": Writer(False, "it freezes the track record and the model book"),
}

DATASETS: tuple[Dataset, ...] = (
    # The Configuration page's rows, in its order (S164).
    Dataset("data/benchmarks.csv", "Nifty 500 and Nifty 50", "date", DAILY, "daily_sync.yml",
            "scripts/build_benchmarks.py", lag=0, page=True,
            readers="Every page’s header; Dashboard, Actions, Portfolio, Market, Watchlist, Backtest",
            why="NSE’s close, collected by each night’s daily sync"),
    Dataset("data/benchmark_indices.csv", "NSE indices", "date", DAILY, "daily_sync.yml",
            "scripts/build_benchmark_indices.py", lag=1, page=True,
            readers="Dashboard, Portfolio, Market, Sectors",
            why="NSE’s index closes; a page names an index whose close is not in yet"),
    Dataset("data/nse_total_market.csv", "Nifty Total Market", "date", DAILY, "daily_sync.yml",
            "scripts/collect_nse_total_market.py", lag=0, page=True, readers="Market, Sectors",
            why="NSE’s close, collected by each night’s daily sync"),
    Dataset("data/nsdl_fpi_daily.csv", "Foreign flows", "date", DAILY, "nsdl_fpi.yml", lag=1, page=True,
            readers="Dashboard", why="NSDL’s daily report, the same evening; a morning run catches a late one"),
    Dataset("data/fii_dii_flows.csv", "Domestic institutions, all exchanges", "date", DAILY, "fii_dii.yml",
            lag=1, page=True, readers="Dashboard",
            why="NSE’s provisional report, collected each evening"),
    Dataset("data/nse_dii.csv", "Domestic institutions, on NSE", "dii_day", DAILY, "fii_dii.yml",
            "scripts/collect_nse_dii.py", lag=2, source_lag=2, page=True, readers="Dashboard",
            why="NSE posts its category workbook about two sessions late"),
    Dataset("data/breadth_history.csv", "Breadth history", "date", DAILY, "nse_long_prices.yml", lag=1, page=True,
            readers="Dashboard, Market",
            why="rebuilt each night after NSE’s long price file; the pages add the sessions since from "
                "today’s prices"),
    Dataset("data/qualified_now.json", "Stocks that qualify, today", "as_of", DAILY, "nse_long_prices.yml",
            lag=1, page=True, readers="Dashboard",
            why="written with the breadth history; the Dashboard works it out from today’s prices when it is older"),
    Dataset("data/momentum_health.csv", "Momentum’s record", "month", MONTHLY, "momentum_health.yml", lag=1,
            page=True, readers="Dashboard",
            why="a month’s lead needs the next month’s return; written on the 2nd to 6th"),
    Dataset("data/momentum_health_latest.json", "Stocks that qualify, month-end", "date", MONTHLY,
            "momentum_health.yml", lag=1, page=True, readers="Dashboard",
            why="the signal tests read month-ends; written on the 2nd to 6th"),
    Dataset("data/nse_prices/closes.parquet", "NSE closes for gaps", "parquet", MONTHLY, "monthly_track_record.yml",
            "scripts/sync_nse_prices.py", lag=1, page=True, in_git=False,
            readers="Screener (fills a gap in the prices)", why="extended on the 1st to 5th of each month"),

    # Dated files added to the page's table on 1 Dec 2026 (owner: "Yes, add the ... files to the Configuration
    # table"); readers as measured by S172's open() audit (26 Nov), updated from the imports since.
    Dataset("data/nse_indices_recent.csv", "NSE index closes, P/E and P/B", "date", DAILY, "nse_indices.yml",
            "scripts/export_nse_indices_compact.py", lag=0,
            page=True, readers="Dashboard, Indices, Sectors, Backtest",
            frozen_into="data/nse_indices_history.parquet",
            why="NSE’s file of every index, collected at 19:40 IST each evening; the night catch-up runs it when missed"),
    Dataset("data/nse_market_caps.csv", "Market caps", "AsOf", DAILY, "daily_sync.yml", "scripts/sync_data.py",
            lag=0,
            page=True, readers="Every page, at start",
            why="NSE’s daily market-cap file, collected by each night’s daily sync"),
    Dataset("data/nse_all_time_highs.csv", "All-time highs", "AsOf", DAILY, "daily_sync.yml", "scripts/sync_data.py",
            lag=0,
            page=True, readers="Every page, at start",
            why="rebuilt by each night’s daily sync"),
    Dataset("data/nse_trading_days.json", "NSE sessions", "trading_days", DAILY, "daily_sync.yml",
            "scripts/sync_data.py", lag=0,
            page=True, readers="Every page, at start",
            why="the sessions NSE dealt in, from its daily price file, updated by each night’s daily sync"),
    Dataset("data/indices_sync_meta.json", "Index member lists, last fetched", "timestamp", DAILY, "daily_sync.yml",
            "scripts/sync_data.py", lag=0,
            page=True, readers="Every page, at start",
            why="when the daily sync last fetched NSE’s index member lists"),
    Dataset("data/nse_fo_symbols.json", "F&O list", "as_of", DAILY, "daily_sync.yml", "scripts/sync_fo_symbols.py",
            lag=0,
            page=True, readers="Every page, at start",
            why="NSE’s list of stocks in futures and options, fetched by each night’s daily sync"),
    Dataset("data/corporate_actions_log.json", "Corporate actions, last checked", "last_checked", DAILY,
            "screener_sync.yml", "scripts/check_corporate_actions.py", lag=0, extra=("daily_sync.yml",),
            page=True, readers="Every page, at start",
            why="checked against the prices by each night’s Screener and daily syncs"),
    Dataset("data/results_calendar_meta.json", "Results calendar", "fetched_on", DAILY, "results_calendar.yml",
            "scripts/collect_results_calendar.py", lag=0,
            page=True, readers="Dashboard, Actions, Watchlist, stock page",
            why="companies’ results dates, collected each evening"),
    Dataset("data/momentum_health_750.csv", "Momentum’s record, Nifty 750", "month", MONTHLY,
            "momentum_health.yml", "scripts/build_momentum_health.py", lag=1,
            page=True, readers="Dashboard",
            why="as Momentum’s record, for the Nifty 750; written on the 2nd to 6th"),
    Dataset("data/momentum_health_1000.csv", "Momentum’s record, Nifty 1000", "month", MONTHLY,
            "momentum_health.yml", "scripts/build_momentum_health.py", lag=1,
            page=True, readers="Dashboard",
            why="as Momentum’s record, for the Nifty 1000; written on the 2nd to 6th"),
    Dataset("data/momentum_health_nano.csv", "Momentum’s record, Nano Cap", "month", MONTHLY,
            "momentum_health.yml", "scripts/build_momentum_health.py", lag=1,
            page=True, readers="Dashboard",
            why="as Momentum’s record, for Nano Cap; written on the 2nd to 6th"),
    Dataset("data/signal_tests.json", "Signal tests", "through", MONTHLY, "nse_long_prices.yml",
            "scripts/build_breadth_history.py", lag=1,
            page=True, readers="Dashboard",
            why="the tests read finished months; rebuilt each night with the breadth history"),
    Dataset("data/nanocap_membership.json", "Nano Cap members, by month-end", "months", MONTHLY, "daily_sync.yml",
            "scripts/build_extra_universe.py", lag=1,
            page=True, readers="Every page, at start",
            why="each month-end’s list, added once the month has ended"),
    # Dated by the fill of the last frozen book: 1 Oct until December's freeze adds 2 Nov. From the January 2027
    # book the fill is the previous month's last session (S245, 31 Dec 2026), so it is read as the book's month.
    Dataset("data/book_exposure.csv", "Model book’s exposure", "book_month", MONTHLY, "monthly_track_record.yml",
            "scripts/update_track_record.py", lag=1,
            page=True, readers="Portfolio, Actions",
            why="the last frozen book’s sectors and sizes, written by the month’s freeze on the 1st to 5th"),
    # Not in the app pack: the pages read the committed copy (Portfolio values a holding that left its list with it).
    # Rebuilt nightly when it falls behind the newest close (S250, #738), and by the month's freeze.
    Dataset("data/former_member_prices.parquet", "Prices of stocks that left a list", "parquet", DAILY, "daily_sync.yml",
            "scripts/sync_former_member_prices.py", lag=0, extra=("monthly_track_record.yml",),
            page=True, readers="Portfolio, Actions, Backtest",
            why="repriced by each night’s daily sync when they fall behind the newest close"),
    Dataset("data/backtest_reference.json", "Backtest reference", "built", WEEKLY, "backtest_reference.yml",
            "scripts/build_backtest_reference.py", lag=8,
            page=True, readers="Backtest",
            why="rebuilt each Sunday from the long price file"),

    # The new pages' files (S389 to S400), watched but not rows of the page's table. Read from the checkout, not the app
    # pack. Each is written by a step that may fail without turning its job's run red, so a green run proves nothing of it:
    # its own date does (S430). While the market is open the catch-up starts no job for these alone (data_catchup.plan).
    # A file that grows only when something happens (a result, a filing) is allowed the longest quiet time seen, and a
    # week more.
    Dataset("data/at_limit.csv", "Shares at a price limit", "date", DAILY, "nse_long_prices.yml",
            "scripts/build_price_limits.py", lag=1, readers="Dashboard, Actions, Portfolio, Screener, Watchlist",
            why="counted by each night’s build of NSE’s long price file"),
    Dataset("data/price_limits.json", "Price limits and numbers of shares", "as_of", DAILY, "nse_long_prices.yml",
            "scripts/build_price_limits.py", lag=1, readers="Dashboard, Actions, Portfolio, Screener, Watchlist",
            why="NSE’s evening files, read by each night’s build of its long price file"),
    Dataset("data/gold.csv", "Gold’s price in rupees", "date", DAILY, "nse_long_prices.yml", lag=1, readers="Market",
            why="a gold fund’s close, from each night’s build of NSE’s long price file"),
    Dataset("data/fear_bonds_cash.csv", "Fear index, bonds and overnight money", "date", DAILY, "nse_indices.yml",
            lag=1, readers="Dashboard, Market", why="written with the index closes each evening"),
    Dataset("data/closes_beside.csv", "Closes of shares outside the long file", "header", DAILY, "nse_long_prices.yml",
            "scripts/build_closes_beside.py", lag=1, readers="Screener, Watchlist, Data, Guide, stock page",
            why="written by each night’s build of NSE’s long price file"),
    # Counted anew once its last day is six days back (build_closes_beside.WEEK, build_price_limits.STUDY_DAYS): over the
    # holidays of 2027 never more than eight. The pages do without from the 45th.
    Dataset("data/highest_close.json", "Highest close ever", "to", WEEKLY, "nse_long_prices.yml",
            "scripts/build_closes_beside.py", lag=12, readers="Screener, Data, stock page",
            why="counted once a week by the build of NSE’s long price file"),
    Dataset("data/at_limit_study.json", "What became of shares stuck at a limit", "to", WEEKLY, "nse_long_prices.yml",
            "scripts/build_price_limits.py", lag=12, readers="Market, Guide, stock page",
            why="counted once a week by the build of NSE’s long price file"),
    # Companies change their number of shares all the time, and NSE enters many at each month's end (30 Dec 2026: a fifth).
    Dataset("data/share_changes.csv", "Changed numbers of shares", "date", WEEKLY, "nse_long_prices.yml",
            "scripts/build_price_limits.py", lag=40, readers="Every page with a price to profit",
            why="NSE enters new numbers at each month’s end at the latest"),
    Dataset("data/index_funds.json", "Funds on each index", "to", MONTHLY, "nse_long_prices.yml",
            "scripts/build_index_funds.py", lag=0, readers="Indices", why="read on the first evening of each month"),
    # Results: the longest time without one was 11 days by the meetings (28 Mar to 8 Apr 2026), 13 by the filings and 16
    # by the announcements since 2020.
    Dataset("data/results_days.csv", "Days the results came", "days", WEEKLY, "results_calendar.yml",
            "scripts/collect_results_days.py", lag=23, readers="Watchlist, Indices, stock page",
            why="some company reports in every two weeks of the year"),
    Dataset("data/results_told.csv", "Hours the results were told", "told", WEEKLY, "results_calendar.yml",
            "scripts/collect_results_told.py", lag=23, readers="Stock page",
            why="some company reports in every two weeks of the year"),
    Dataset("data/reference/nse_result_parts.csv", "Parts of each quarter’s profit", "filed", WEEKLY, "results_calendar.yml",
            "scripts/collect_result_parts.py", lag=23, readers="Every page with a price to profit",
            why="some company reports in every two weeks of the year"),
    Dataset("data/rule_on_past_prices.json", "The rule on past prices", "built", WEEKLY, "backtest_reference.yml",
            "scripts/build_rule_past.py", lag=8, readers="Dashboard, Guide, Portfolio, Actions",
            why="built each Sunday after the Backtest reference"),
    # Dated by its last week, which ends on its last day (S457).
    Dataset("data/backtest_page.json", "The Backtest page’s figures", "w", MONTHLY, "backtest_page.yml",
            "scripts/build_backtest_page_figures.py", lag=1, readers="Backtest, Dashboard, Guide, Portfolio",
            why="a finished month, counted on the first Sunday after its last session, which is the 6th at the latest"),
    Dataset("data/strong_by_size.csv", "The strongest shares inside each size", "month", MONTHLY, "momentum_health.yml",
            "scripts/build_strong_by_size.py", lag=1, readers="Market",
            why="a finished month’s row, written on the 2nd to 6th"),
    # Dated by the month's end it is of. The sheet of the next one is there within its first days; the pages do without from the 62nd day.
    Dataset("data/reference/nse/index_weights.csv", "Weights inside the indices", "date", WEEKLY, "nse_reference_sync.yml",
            "scripts/collect_index_weights.py", lag=45, readers="Dashboard, Indices, Market, Portfolio, Actions",
            why="the index company’s sheets of each month’s end, put there in the first days of the next"),
    # The exchange's levels with dividends, a step that may fail without a red run. A month behind, Indices and Market estimate the dividends again,
    # which was 2.8 points a year too high for one index (S461). The longest time without a session is five days.
    Dataset("data/reference/nse/index_total_return.csv", "Indices with dividends", "date", WEEKLY, "nse_reference_sync.yml",
            "scripts/sync_index_total_return.py", lag=10, readers="Backtest, Indices, Market",
            why="read each day from the index company’s own page"),
    Dataset("data/reference/nse/index_total_return_styles.csv", "Style indices with dividends", "date", WEEKLY, "nse_reference_sync.yml",
            "scripts/sync_index_total_return.py", lag=10, readers="Indices", why="read each day from the index company’s own page"),
    # Owners: every company files within 21 days of a quarter's end, and few do between two such times.
    Dataset("data/reference/nse/founders.csv", "Founders’ parts", "filed", WEEKLY, "nse_reference_sync.yml",
            "scripts/collect_founders_part.py", lag=100, readers="Sectors, Portfolio",
            why="every company files its owners after each quarter"),
    Dataset("data/reference/nse/owner_kinds.csv", "What kind of owner each company has", "filed", WEEKLY, "nse_reference_sync.yml",
            "scripts/build_owner_kinds.py", lag=100, readers="Stock page",
            why="every company files its owners after each quarter"),

    # Reference lists: no date of their own; they change when their source does.
    *(Dataset(f"data/indices/{n}", f"Index members ({n})", "", REFERENCE, "daily_sync.yml", "scripts/sync_data.py")
      for n in ("ind_nifty50list.csv", "ind_niftynext50list.csv", "ind_niftymidcap150list.csv",
                "ind_niftysmallcap250list.csv", "ind_niftymicrocap250_list.csv", "ind_niftytotalmarket_list.csv",
                "ind_nifty1000_list.csv")),
    Dataset("data/indices/ind_nanocap_list.csv", "Nano Cap members", "", REFERENCE, "daily_sync.yml",
            "scripts/build_extra_universe.py"),
    Dataset("data/membership_history.json", "Index membership history", "", REFERENCE, "daily_sync.yml",
            "scripts/build_membership_history.py"),
    Dataset("data/nse_tv_classification.csv", "Sectors and industries", "", REFERENCE, "daily_sync.yml",
            "scripts/classify_missing.py"),
    Dataset("data/screener_pending_history.json", "Screener stocks awaiting history", "", REFERENCE,
            "screener_sync.yml", "scripts/sync_screener.py"),
    Dataset("data/results_calendar.csv", "Results dates", "", REFERENCE, "results_calendar.yml"),
    Dataset("data/reference/screener_earnings.csv", "Earnings by index, by quarter", "", REFERENCE,
            "screener_earnings.yml", "scripts/screener_earnings.py"),
    # The stock page's results table (engine/earnings_review.QUARTERS_PATH), written with the file above. Undated like
    # it: a week with no new result writes neither. Read from the checkout, not the app pack (S311, audit U12).
    Dataset("data/reference/screener_quarters.csv", "Each company's quarterly results", "", REFERENCE,
            "screener_earnings.yml", "scripts/screener_earnings.py"),
)

BY_FILE: dict[str, Dataset] = {d.file: d for d in DATASETS}


def _day(value) -> pd.Timestamp | None:
    """A normalised Timestamp, or None for a missing or blank date. NaT used to be returned as a
    date (an empty JSON value, a file with no day rows), and NaT compares False with every day, so
    a caller could read an empty file as current (S264 C01-016).

    A stamp with a zone gives the date on its own clock, without the zone: the index sync's
    `timestamp` is UTC with "+00:00" since S264 C01-020, and reads as the UTC date it read before,
    not as an aware Timestamp that every comparison with a session would refuse."""
    if value is None:
        return None
    ts = pd.Timestamp(value)
    if pd.isna(ts):
        return None
    return (ts.tz_localize(None) if ts.tzinfo is not None else ts).normalize()


def read_date(path: str, how: str, frozen: str | None = None):
    """The last date a file holds (a normalised Timestamp), or None when it is missing or unreadable.

    how: "parquet" (the index), "dii_day" (nse_dii.csv's day rows), "month" (a month column), "book_month"
    (a fill's book month: the `date` column, the last ten days of a month counting as the next), "header" (a CSV
    with a column a day), "days" (a CSV column of several days each, oldest first), a JSON key
    (a date, or a list or mapping of dates: the newest), or a CSV column of dates. A file that holds no
    date answers None, as a missing one does.

    frozen: the parquet file a freeze moves this file's rows into (`Dataset.frozen_into`), dated by the same
    column. The answer is the later of the two: on 8 Dec 2026 a freeze moved every row of
    data/nse_indices_recent.csv into data/nse_indices_history.parquet, through 7 Dec, and the file read as
    holding no date until the next session was collected (S294). A stale pair still reads stale."""
    last = _read_date(path, how)
    if not frozen:
        return last
    try:
        held = _day(pd.read_parquet(frozen, columns=[how])[how].max())
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        held = None
    found = [d for d in (last, held) if d is not None]
    return max(found) if found else None


def _read_date(path: str, how: str):
    try:
        if how == "parquet":
            idx = pd.read_parquet(path, columns=[]).index
            return _day(idx.max()) if len(idx) else None
        if str(path).endswith(".json"):
            with open(path, encoding="utf-8") as fh:
                value = json.load(fh)[how]
            if isinstance(value, (list, dict)):
                value = max(value) if value else None
            return _day(value)
        if how == "dii_day":
            d = pd.read_csv(path, usecols=["kind", "period"])
            return _day(pd.to_datetime(d.loc[d["kind"] == "day", "period"]).max())
        if how == "book_month":
            # The month a fill buys for: its own, or the next for a fill in a month's last ten days (S245).
            last = pd.to_datetime(pd.read_csv(path, usecols=["date"])["date"], errors="coerce").max()
            return None if pd.isna(last) else (last + pd.Timedelta(days=10)).normalize()
        if how == "header":
            days = pd.to_datetime(pd.Series(pd.read_csv(path, nrows=0).columns), format="%Y-%m-%d", errors="coerce").max()
            return None if pd.isna(days) else days
        if how == "days":
            last = pd.to_datetime(pd.read_csv(path, usecols=[how])[how].str.split().str[-1], errors="coerce").max()
            return None if pd.isna(last) else last.normalize()
        if how == "month":
            months = pd.read_csv(path, usecols=["month"], dtype=str)["month"].dropna()
            return pd.Period(months.max(), "M").end_time.normalize() if len(months) else None
        last = pd.to_datetime(pd.read_csv(path, usecols=[how])[how], errors="coerce").max()
        return None if pd.isna(last) else last.normalize()
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None


def sessions_between(start, end) -> int:
    """NSE sessions after `start` up to `end` (`nse_calendar.sessions`): 0 when `start` is on or after `end`."""
    from src.loaders.nse_calendar import sessions

    start, end = pd.Timestamp(start).normalize(), pd.Timestamp(end).normalize()
    if start >= end:
        return 0
    return len(sessions(start + pd.Timedelta(days=1), end))


def months_allowed(lag: int, day) -> int:
    """Finished months a monthly file may trail `day`'s month: one more until the month's job has run (the 6th)."""
    return lag + (1 if pd.Timestamp(day).day <= 6 else 0)
