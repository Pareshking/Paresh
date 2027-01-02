"""
Central configuration for NSE Momentum Dashboard.
Pure Paper White Design Tokens, Data Paths, and Quantitative Model Parameters.
"""

from __future__ import annotations

import os
from typing import Final

from src.core import http_headers as _http_headers

IS_STREAMLIT_CLOUD: Final[bool] = bool(
    os.getenv("STREAMLIT_SHARING_MODE") == "enabled"
    or os.getenv("HOME", "").startswith("/home/appuser")
    or os.getenv("HOME", "").startswith("/home/adminuser")
    or os.path.exists("/mount/src")
)
BASE_DIR: Final[str] = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
# UMIYA_DATA_DIR moves the download cache: the test suite points it at a temporary
# directory (tests/conftest.py, S138 I7) so a run never reads or writes the working tree's cache.
DATA_DIR: Final[str] = os.getenv("UMIYA_DATA_DIR") or (
    "/tmp/data_cache" if IS_STREAMLIT_CLOUD else os.path.join(BASE_DIR, "data_cache"))
# Not created here: importing the settings used to make the folder in every script and test (S264
# C01-013). Each writer makes the folder it writes into.

# prices.parquet and market_caps.parquet were the Yahoo-era caches. Nothing has written
# them since Yahoo was retired on 2 Oct 2026: scripts/sync_data.py reads PRICES_FILE only
# for its folder, and Configuration lists MCAPS_FILE as "Not cached".
PRICES_FILE: Final[str] = os.path.join(DATA_DIR, "prices.parquet")
MCAPS_FILE: Final[str] = os.path.join(DATA_DIR, "market_caps.parquet")
MCAP_PR_FILE: Final[str] = os.path.join(DATA_DIR, "mcap_nse.parquet")

REPO_DATA_DIR: Final[str] = os.path.join(BASE_DIR, "data")
INDICES_DIR: Final[str] = os.path.join(REPO_DATA_DIR, "indices")
TV_CLASSIFICATION_FILE: Final[str] = os.path.join(REPO_DATA_DIR, "nse_tv_classification.csv")
# Every label change scripts/classify_missing.py makes in that file, with its date, so a replay caps each
# month under the labels in force at its signal (S264 C10-047). Written by the daily sync at the first change.
TV_CLASSIFICATION_CHANGES_FILE: Final[str] = os.path.join(REPO_DATA_DIR, "nse_tv_classification_changes.csv")
# Market caps committed to the repository by the daily sync. NSE blocks the
# production host's IP, so production cannot fetch the NSE PR archive itself;
# the sync runs on GitHub Actions, where NSE is reachable, and leaves the
# result here for production to read.
REPO_MCAP_FILE: Final[str] = os.path.join(REPO_DATA_DIR, "nse_market_caps.csv")
# All-time highs, computed from a long history by the daily sync job and read
# back instantly by production.
REPO_ATH_FILE: Final[str] = os.path.join(REPO_DATA_DIR, "nse_all_time_highs.csv")

# Dates NSE itself confirmed were trading days, by publishing a bhavcopy for
# them. The nightly sync already downloads those files for market caps; this is
# where what it learns gets written down instead of thrown away.
#
# It exists because counting how much of the universe has a price CANNOT tell a
# holiday from a vendor that has not finished publishing. Measured two days
# running on the same two dates:
#
#                        2026-09-16 (traded)   2026-09-14 (holiday)
#   during the sync              20%                   61%
#   a day later                  63%                   86%
#
# A single coverage threshold gets one of them wrong whichever value it takes,
# and on 2026-09-17 it would have taken the holiday and dropped the real
# session. Only the exchange's own record settles it.
REPO_TRADING_DAYS_FILE: Final[str] = os.path.join(REPO_DATA_DIR, "nse_trading_days.json")

# ── Screener.in, kept deliberately apart from Yahoo (retired 2 Oct 2026) ─────
#
# Written while Yahoo was the other source: a SECOND source, never a merged one. The two do not share an adjustment
# basis, and the difference is invisible in the numbers themselves. HEG around
# its 2026-09-07 demerger, same sessions, both sources:
#
#     2026-09-04    screener  266.60    yahoo  728.25
#     2026-09-07    screener  272.20    yahoo  272.20
#
# Screener carries the adjustment back through the history; yfinance does not
# adjust demergers at all. Splice one into the other and a name acquires a
# 2.7x step in the middle of its own price series, silently, on exactly the
# names a corporate-action guard is supposed to protect. So they live in
# separate files and are chosen between, never combined.
#
# The screener frame is CLOSE AND VOLUME ONLY. The API serves Price, DMA50,
# DMA200 and Volume; every OHLC variant 404s. Anything needing a real intraday
# high -- a true 52-week high -- cannot be computed from this source, and
# the caller has to decide what that means rather than silently getting a
# close-based answer.
SCREENER_PRICES_FILE: Final[str] = os.path.join(DATA_DIR, "screener_prices.parquet")
SCREENER_IDS_FILE: Final[str] = os.path.join(REPO_DATA_DIR, "screener_company_ids.json")

# Daily resolution reaches back about a year and is downsampled to weekly
# beyond it (measured: 248 points at days=365, 522 at days=3650, 1121 at
# days=10000). Requesting more than the daily window therefore BUYS NOTHING
# and costs a bigger response, so the sync asks for the daily window only and
# grows its own history by accumulating each night.
SCREENER_DAYS: Final[int] = 365
# A symbol newly entering the authoritative NSE universe is a data-integrity
# event: acquire its available deep Screener history before allowing it into
# the normal current-universe store. Screener down-samples older observations
# to weekly, so 3650 days is the same deep-history horizon used by the one-time
# bootstrap and does not pretend to create daily observations that do not exist.
SCREENER_DEEP_HISTORY_DAYS: Final[int] = 3650
# Once every SCREENER_DEEP_CHECK_DAYS the nightly sync asks for that same deep
# (weekly) series for every symbol instead of the daily year, and compares it
# with the whole stored history. That is the only way to see a split, bonus or
# demerger Screener restated after its event had already left the daily
# window. Skipping one night's daily fetch loses nothing: the next night's
# rolling year covers it again. The date of the last deep check lives next to
# the store, in the same cache.
SCREENER_DEEP_CHECK_DAYS: Final[int] = 30
SCREENER_DEEP_CHECK_FILE: Final[str] = os.path.join(DATA_DIR, "screener_deep_check.json")

# One request per symbol per night, with a pause between them. 30 symbols
# measured at 1.74s each including this delay, which puts the full universe at
# roughly 22 minutes -- comfortably inside an overnight window, and gentle
# enough that the site sees less traffic from the whole job than one person
# browsing it.
SCREENER_DELAY_S: Final[float] = 1.2

# Plus a random 0-SCREENER_JITTER_S on every pause (owner, 2026-09-27: "sleep
# time increase, random sleep"), so the walk has no fixed rhythm. Averages
# +0.4 s a request: about 40 minutes a night for the 750 and the ~420-stock
# extra universe together. Scheduled 18:37 IST since 1 Dec 2026 (S252; 22:37 from 19 Nov, 00:15 before):
# GitHub starts it 5-9 h late, so it lands by about 05:15 IST on a normal night.
SCREENER_JITTER_S: Final[float] = 0.8

# Which source the RANKING is computed from. Only "screener" is served:
# price_source.preferred() logs and ignores any other value, such as an old
# UMIYA_PRICE_SOURCE=yahoo from before Yahoo was retired on 2 Oct 2026.
#
# Screener was chosen because it finishes a session. Yahoo published an Indian
# session over a day and a half and sometimes stalled outright: 2026-09-17
# reached 378 of 750 symbols and had not moved 44 hours later, while Screener
# had all 750 the next morning.
#
# The cost is stated plainly in SCREENER_PRICES_FILE: no intraday high or low.
# The engine already falls back to closes when high_df is absent, so the
# 52-week high becomes a high of CLOSES. That is a different quantity, not a
# worse estimate of the same one -- on the live universe, when the switch was
# made, it moved the "within 5% of the 52-week high" gate from 22 names to 50.
#
# When the Screener store is missing or does not reach far enough back, the
# ranking is built from NSE's adjusted closes alone (price_source.frames_from,
# source "nse"), so a failed collection night degrades instead of emptying the
# screener.
RANKING_PRICE_SOURCE: Final[str] = os.getenv("UMIYA_PRICE_SOURCE", "screener").strip().lower()

# Screener's store is daily for about its latest year and weekly before that.
# On (owner, 2026-10-07, TODO S23): the weekly stretch is filled with NSE's
# daily moves, anchored to each of Screener's own weekly closes
# (price_source.fill_weekly_from_nse). UMIYA_SCREENER_WEEKLY_FILL=0 turns it
# off. It is part of the ranking contract (pipeline._settings_digest), so a
# table precomputed with one setting is never served to an app on the other.
SCREENER_WEEKLY_NSE_FILL: Final[bool] = (
    os.getenv("UMIYA_SCREENER_WEEKLY_FILL", "1").strip().lower()
    not in ("0", "false", "off", "no")
)

# ── The two settings of S402 (docs/archive/S402_ONE_FILE_2027-01.md) ──
# Both stand here, and not only in the app's secrets, because the night's jobs must read them as the app does. To go back: set False in a
# commit. The environment (the app's secrets: UMIYA_ONE_PRICE_FILE = "0") is for the app alone and an emergency; the jobs do not see it.
def _switch(name: str, default: bool) -> bool:
    """`default`, unless the environment says otherwise."""
    told = os.getenv(name, "").strip().lower()
    return default if not told else told not in ("0", "false", "off", "no")


# One file of adjusted closes, August 1997 to date, behind everything that read the long file and the file before 2010
# (src/loaders/price_history.py). While it cannot be had, and when this is off, the two files are read as before.
ONE_PRICE_FILE: Final[bool] = _switch("UMIYA_ONE_PRICE_FILE", False)
# A payout of a tenth of the price or more is no fall in the ranking, and a company split off is valued as in the Backtest
# (price_source.as_the_backtest). Part of the ranking contract: a table made with one setting is never served to an app on the other.
RANKING_AS_BACKTEST: Final[bool] = _switch("UMIYA_RANKING_AS_BACKTEST", False)


INDICES_URLS: Final[dict[str, str]] = {
    "NIFTY 50": "https://niftyindices.com/IndexConstituent/ind_nifty50list.csv",
    "NIFTY NEXT 50": "https://niftyindices.com/IndexConstituent/ind_niftynext50list.csv",
    "NIFTY MIDCAP 150": "https://niftyindices.com/IndexConstituent/ind_niftymidcap150list.csv",
    "NIFTY SMALLCAP 250": "https://niftyindices.com/IndexConstituent/ind_niftysmallcap250list.csv",
    "NIFTY MICROCAP 250": "https://niftyindices.com/IndexConstituent/ind_niftymicrocap250_list.csv",
    "NIFTY TOTAL MARKET": "https://niftyindices.com/IndexConstituent/ind_niftytotalmarket_list.csv",
}

INDICES_LOCAL: Final[dict[str, str]] = {
    "NIFTY 50": os.path.join(INDICES_DIR, "ind_nifty50list.csv"),
    "NIFTY NEXT 50": os.path.join(INDICES_DIR, "ind_niftynext50list.csv"),
    "NIFTY MIDCAP 150": os.path.join(INDICES_DIR, "ind_niftymidcap150list.csv"),
    "NIFTY SMALLCAP 250": os.path.join(INDICES_DIR, "ind_niftysmallcap250list.csv"),
    "NIFTY MICROCAP 250": os.path.join(INDICES_DIR, "ind_niftymicrocap250_list.csv"),
    "NIFTY TOTAL MARKET": os.path.join(INDICES_DIR, "ind_niftytotalmarket_list.csv"),
}

# Downloaded every night and recorded in data/membership_history.json, but NOT
# ranked: nothing that reads INDICES_URLS sees these (the ranked universe is the
# union of INDICES_URLS). Nifty 1000 is the 750 plus 250 more, ~30 of which we
# hold no prices for yet (owner, 21 Nov 2026; TODO S175). Its membership is
# point in time only from the day we start recording it, so it starts now.
# The Nifty 500 (S290, 7 Dec 2026; owner: "may be we don't have full universe of indices, let's do it now") is the
# Backtest's default universe and the breadth history's. Its record was rebuilt from NSE's notices to the 30 Sep 2026
# freeze and kept by hand after, so it missed HEGRAPHITE, 27 Nov - 4 Dec 2026, which NSE's list held; recorded
# nightly from 8 Dec 2026, so the March 2027 review reaches it.
RECORDED_INDICES_URLS: Final[dict[str, str]] = {
    "NIFTY 1000": "https://niftyindices.com/IndexConstituent/ind_nifty1000_list.csv",
    "NIFTY 500": "https://niftyindices.com/IndexConstituent/ind_nifty500list.csv",
}

RECORDED_INDICES_LOCAL: Final[dict[str, str]] = {
    "NIFTY 1000": os.path.join(INDICES_DIR, "ind_nifty1000_list.csv"),
    "NIFTY 500": os.path.join(INDICES_DIR, "ind_nifty500list.csv"),
}

SHORT_FORMS: Final[dict[str, str]] = {
    "NIFTY 50": "N50", "NIFTY NEXT 50": "NN50", "NIFTY MIDCAP 150": "MID150",
    "NIFTY SMALLCAP 250": "SMALL250", "NIFTY MICROCAP 250": "MICRO250", "NIFTY TOTAL MARKET": "",
}

# NSE's files (the daily bundle, the PR zip, the index lists): the shared browser set (S264 X00-001).
# It no longer offers "br": requests decodes Brotli only when a Brotli package is installed.
HTTP_HEADERS: Final[dict[str, str]] = _http_headers.NSE

# Single research benchmark used wherever V1 requires a market benchmark.
BENCHMARK_SYMBOL: Final[str] = "^CRSLDX"
# The Nifty 50, offered beside it on the RRG and the Backtest tab. Named here
# for the same reason: the symbol was retyped at every call site, so a test
# could not tell a deliberate benchmark from a typo.
BENCHMARK_SYMBOL_N50: Final[str] = "^NSEI"

# Canonical System-1 economic horizons. These are calendar months, not
# fixed trading-row windows. Session-based windows are defined only by the
# portfolio/risk component that intentionally needs them.
MOMENTUM_MONTHS: Final[list[int]] = [1, 3, 6, 9, 12]
# Backward-compatible engine name. The momentum engine consumes these same
# canonical calendar-month horizons; keeping the alias prevents an import
# contract break while the rest of the codebase migrates to MOMENTUM_MONTHS.
MOMENTUM_WINDOWS: Final[list[int]] = MOMENTUM_MONTHS
DEFAULT_LOOKBACK_WEIGHTS: Final[list[float]] = [0.10, 0.30, 0.30, 0.20, 0.10]
DEFAULT_SECTOR_CAP: Final[float] = 0.40  # hard; owner 2026-10-02
DEFAULT_STOCK_CAP: Final[float] = 0.05
DEFAULT_TRANSACTION_COST_BPS: Final[float] = 30.0
# The statutory part of a round trip, as the Backtest and the Guide quote it ("about 22 bps": STT 0.1% each
# side and stamp duty 0.015% on the buy, with exchange and SEBI fees and GST; docs/BACKTEST_REQUIREMENTS.md,
# S123). One definition for the pages that quote it (S264 C08-022).
STATUTORY_COST_BPS: Final[int] = 22
# The model book's capital: Portfolio's fixed ₹1 crore (owner, 7 Nov; was ₹20
# lakh: returns are unchanged, rupee figures are 5x), and the Kite basket's
# starting capital on Actions, so the two pages size the same book alike.
MODEL_BOOK_CAPITAL: Final[float] = 10_000_000.0
# Rupees in one crore, the unit of every ₹ Cr figure; imported, never retyped (S264 X00-002).
CRORE: Final[float] = 1e7

# Risk-free rate used as the excess-return hurdle in Sharpe and Sortino.
# It was a bare 0.065 inline in the backtester, which meant the number every
# ratio on the Backtest tab is measured against could not be found, changed or
# even seen from anywhere the user looks. A fixed assumption for every year, not a
# dated rate: MSCI's momentum method uses a short rate (3-month NSE MIBOR), which
# moves year to year (S223 (b), 24 Nov 2026). The page says "a fixed 6.5%".
RISK_FREE_RATE: Final[float] = 0.065

# NSE sessions in a year, for annualising every volatility, Sharpe, Sortino and tracking error
# (DATA_CORRECTNESS §4; owner 24 Nov 2026, S211, #759). Imported, never retyped (S264 C05-033).
SESSIONS_PER_YEAR: Final[int] = 252

# Calendar days in a year, for compounding "a year" over calendar time (owner, 21 Nov 2026, Backtest
# decision D): the backtester's CAGR, the Backtest page's and Portfolio's. Imported, never retyped (S264 C04-005).
DAYS_PER_YEAR: Final[float] = 365.25

# Minimum real observations before a "52-week high" may be quoted at all.
# The backtester has always required this (rolling(252, min_periods=126)); the
# screener required nothing, so a stock listed 70 sessions ago got a 52-week
# high drawn from those 70 sessions, scored 0.0% below it, and passed the
# Near-52W-High gate that the backtest would have excluded it from. The gate
# was therefore easier to pass the LESS history a stock had — a bias pointing
# straight at recent listings, which a momentum screen already over-selects.
HIGH_52W_MIN_OBSERVATIONS: Final[int] = 126


# ── Release snapshots ────────────────────────────────────────────────────────
# The daily sync publishes snapshots (the precomputed rankings, among others) as
# assets of this repository's `data-latest` release; src/loaders/ranking_store.py
# reads them. The Yahoo-era price snapshot (prices.parquet, frozen 1 Oct 2026)
# that this block once pointed at is retired (owner, 22 Nov 2026, C6).
PRICE_SNAPSHOT_TAG: Final[str] = os.getenv("UMIYA_PRICE_SNAPSHOT_TAG", "data-latest")
# The repository whose release carries the published snapshots. This defaults
# to THIS repository, because this repository is the one whose daily sync
# publishes them ($GITHUB_REPOSITORY in the workflow).
#
# It used to default to a different repo of the same owner's. Both happened to
# be in sync, so nothing was visibly wrong -- but the app was reading from a
# repository nothing here publishes to. Renaming, archiving or deleting that one
# would not have failed loudly: the app would have downloaded 750 symbols from
# Yahoo on every cold start (Yahoo was retired on 2 Oct 2026).
#
# PRICE_SNAPSHOT_REPO is the env var to set; UMIYA_REPO is still honoured so an
# existing deployment override keeps working.
PRICE_SNAPSHOT_REPO: Final[str] = (
    os.getenv("PRICE_SNAPSHOT_REPO")
    or os.getenv("UMIYA_REPO")
    or "Pareshking/Paresh"
)

# The ranking the nightly job computed from the very snapshot above, so a cold
# start can read the answer instead of spending ~30 seconds deriving it while
# somebody watches a spinner. Published alongside the prices, on the same
# rolling tag, and used only when its embedded contract matches exactly --
# see src/loaders/ranking_store.py.
RANKINGS_SNAPSHOT_ASSET: Final[str] = "rankings.parquet"
# Overridable, like PRICE_SNAPSHOT_REPO above, so a fork, a staging deployment
# or an end-to-end test can point this at its own artifact without editing
# source. Unset, it resolves to this repository's rolling release asset.
RANKINGS_SNAPSHOT_URL: Final[str] = os.getenv("UMIYA_RANKINGS_URL") or (
    f"https://github.com/{PRICE_SNAPSHOT_REPO}/releases/download/"
    f"{PRICE_SNAPSHOT_TAG}/{RANKINGS_SNAPSHOT_ASSET}"
)

# The screener store, published by the same release as the price snapshot.
SCREENER_STORE_ASSET: Final[str] = "screener_prices.parquet"
SCREENER_STORE_URL: Final[str] = os.getenv("UMIYA_SCREENER_URL") or (
    f"https://github.com/{PRICE_SNAPSHOT_REPO}/releases/download/"
    f"{PRICE_SNAPSHOT_TAG}/{SCREENER_STORE_ASSET}"
)

# The long NSE price file for backtests from 2010 (scripts/build_nse_long_prices.py,
# weekly by nse_long_prices.yml): adjusted closes and traded value, 2008 to date.
NSE_LONG_BASE_URL: Final[str] = os.getenv("UMIYA_NSE_LONG_URL") or (
    f"https://github.com/{PRICE_SNAPSHOT_REPO}/releases/download/{PRICE_SNAPSHOT_TAG}"
)
