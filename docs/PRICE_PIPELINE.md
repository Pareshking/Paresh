# Price pipeline: sources, the nightly run, and the rules

How prices reach the app and the rules that keep every adjustment automatic (owner, 2 Oct 2026: "all the adjustment should be
automatic and no manual work"). Rules only: the measurements, examples and owner quotes behind them are in
[`archive/PRICE_PIPELINE_2026-12-24.md`](archive/PRICE_PIPELINE_2026-12-24.md), under the same headings; search it, do not read it whole.

_Last updated: 24 Dec 2026 (S312)_

## Sources

- **The app ranks on Screener first, NSE for what Screener lacks** (`src/loaders/price_source.ranking_frames`), Screener's weekly stretch
  filled with NSE's daily moves. Owner, 2 Oct 2026: keep Screener as the app's source for now. The liquidity floor uses Screener's
  volume, which is NSE + BSE.
- **SS** is collected and checked on Fridays, never ranked on. Requests at least 3 s apart, no rests. It is called "SS" everywhere.
- **NSE's own record** (bundle, bhavcopy, action lists, identity lists) judges the others. **Yahoo** is a reference only.

## The nightly run

`screener_sync.yml` (18:37 IST) -> `daily_sync.yml` (rankings, benchmark, membership) -> `nse_long_prices.yml`.

- **A bar is kept only once the session settles, 22:30 IST.** `screener_catchup.yml` looks every 3 hours and dispatches only what is
  behind (S221, S252). The outside clock (S307) asks for it at 22:37, 00:07 and 02:07 IST.
- **Earlier on a proof, switched off** (S413, [the rule and its risks](archive/S413_EARLY_PRICES_2027-01-01.md)): from 18:00 to 21:00 IST a session
  settles once NSE's own file is complete and Screener shows NSE's close for 20 shares drawn by the date; the walk then checks every close it
  fetched before it keeps one. The switch is `market_time.EARLY_SETTLE_FROM` (None: 22:30 for all). Until it is set the catch-up only writes in its
  summary what it would have decided. Never early: a special session, a month's last three, and every other source (`scripts/data_catchup.py`).
- **A fetch already done is not made again** (S316). GitHub's own slots start hours after the clock's run; each of the two jobs first looks
  (`scripts/fetch_done.py`) and stops, green, with the session it found in its summary. It always runs when asked for, on weekend slots, for the
  last three sessions of a month, for a newcomer on a ranked list, and when the look cannot tell. A newcomer only in the price band waits a night.
- **The results dates join the evening** (S362): the first catch-up after 22:30 IST starts `results_calendar.yml` once; GitHub's late slot follows.
- **Gated universe** (`sync_screener.gated_universe`): the 750, then the Nifty 1000's other 250. A member that had history and lost it
  stops the night (exit 3). A new member Screener cannot serve goes to `data/screener_pending_history.json`: everything else is published,
  then the run fails at its last step so an alert opens.
- **Extras** (`extra_symbols`: the > ₹2,000 Cr / Ultra Nano list and its price band) come after, best effort; they never fail the night.
  From the 1 Jan 2027 session an extra with no Screener close that night, or another exchange's (S310), gets NSE's close as printed,
  except over an announced split, bonus, demerger, rights or scheme, an NSE move over 35%, or a stored close not on NSE's level (S324, `fill_extras_from_nse`).
- **Prices are behind** when a session is missing at 09:00 IST the next day (`market_time.last_due_session`); the header then says which.
- **A month closing on the 2nd or 3rd is the retry working**, not a fault. Five days without a close is.

**Friday, `ss_sync.yml` (22:02 IST):** SS, then the three-source check (`scripts/reconcile_report.py`) over 45 days. It reports; it never changes a
stored price. A 403 or 429 stops the run and keeps what was fetched.

## The rules

### Corporate actions

- **Splits, bonuses, consolidations:** from NSE's file, applied only where the price moved by the factor (`src/loaders/nse_adjusted.py`). A
  factor of 0.7 or more is applied on NSE's word (`SMALL_FACTOR`). No ex-date: the record date is used (`nse_bundle.fill_ex_dates`).
- **One action, once:** the daily file and the yearly list are merged on symbol, ex-date, kind and factor (`nse_adjusted._parsed`).
- **Rights:** the theoretical ex-rights price, (held x P + new x S) / ((held + new) x P), S = face value + premium; applied only when S is
  under the last close (`rights_factor`). In the three-source check, SS's own adjustment is detected first so it is not applied twice.
- **Demergers:** priced at the ex-date's own fall. Sources differ legitimately; a level shift on that date is tagged, not flagged.
- **Dividends:** 10% of the last close or more is taken out of the NSE series, factor C / (C + D), where the price fell by at least half
  of it (`LARGE_DIVIDEND`). Smaller ones stay in, as in Screener: the strategy and its index are price-only.

### The vote (every stock, every session)

Moves within 0.5 percentage points agree. Two of three agree: theirs is used. All differ: NSE's. Two sources only: NSE's if it is one; without
NSE and over 20% apart, the smaller move, flagged.

### Renames (`src/loaders/nse_identity.py`)

From NSE's symbol-change list, then the same ISIN, then the ISIN's first 9 characters. Joined only where the two series meet (15 days, within
±25%). `data/nse_prices/notes.json` overrides, with evidence. Closes are joined raw and adjusted after. Series read best first: EQ, BE / RR / IV,
BZ, T0, SM / ST, SZ (`SERIES_RANK`).

## NSE history back to 2010 (R2)

`nse/prices_daily` (2008 on), `nse/corporate_actions` (Oct 2023 on), `nse/corporate_actions_history` (2008 on, with face values), `nse/closed_days`.

**Which days are sessions:** the importer refuses a file dated another day; a session repeating the one before for over 90% of stocks is
dropped (the mirror filed 73 holiday copies); `src/loaders/nse_calendar.py` allows a weekend only when NSE announced it and no session on a fixed or
published holiday. **Traded value:** the mirror's 2010-2018 files hold rupees where the column says lakhs; the builder scales them back.

## The long price file (backtests from 2010)

`scripts/build_nse_long_prices.py`: every stock an index ever listed, from 2008, adjusted by the rules above, renames joined. Read by
`src/loaders/nse_long.py`. Every factor is recomputed on every build; Saturdays also re-read every day from R2.

### The one price file, 1 August 1997 to date (S342 A; off until the owner's yes)

`scripts/build_price_history.py`, in the same job, after the closes are out: the long file's closes and the fixed file of the years before
2010 in `nse_history_close.parquet`, traded value in `nse_history_value.parquet`. Reader: the Backtest page (`src/loaders/price_history.py`) with
`UMIYA_ONE_PRICE_FILE=1` in the app's secrets; without it the page joins the two old files at run time, as before.

- **2008 and 2009 are in both.** Closes: the long file's, and on a day only the early file has (NSE did not deal, BSE did: 848 days of 36 companies),
  that one. Traded value: the early file's to 31 Dec 2009, both exchanges, as a run from before 2010 reads it.
- **An early price is scaled at build time** by the ratio of the two files at the next session both hold. The build writes nothing when a ratio moves by over 0.2%
  within the overlap, or when an early price is missing from the result. It names the companies with no session to scale by.
- **Two blocks of rows, split at 1 Jan 2008**, the long file's first session: the page's first month and its all-time highs are read from the first row
  it is given. Reading 2008 on, measured 27 Dec 2026 on the closes: two blocks 0.10 s and 102 MB (file 25.5 MB, footer 1.0 MB), a file of 2008 on alone 0.10 s and 98 MB (19.1 MB),
  a block a year 0.36 s and 138 MB (33.6 MB, footer 5.5 MB).
- Whole, each file is still downloaded and checked against its SHA-256: the blocks save reading and memory, not the download.
- `scripts/build_nse_long_prices.py --price-actions FOLDER` writes `price_actions.csv` (`src/loaders/price_actions.py`): one row an action, and each
  step of the file no row names. Not published: nothing reads it yet.

### Audit: how it is checked, and what fails it (S47)

| When (IST) | Workflow | What |
|---|---|---|
| 3rd of the month 02:43 | `nse_history_import.yml` | NSE's yearly action list, last year and this year |
| 4th 04:07 | `nse_history_audit.yml` | Missing days, unconfirmed actions, unexplained jumps, refused renames |
| Saturdays 09:00 | `nse_long_prices.yml` | Full build, audits, limits, then publish |

- **Limits** (`scripts/audit_limits.py`) are the counts of a named past run. Above a limit, or a missing summary, fails. A fix that lowers a
  count lowers its constant in the same change.
- **Saturday failure holds the file back** (S225): last week's stays live and `nse_long_hold.json` stops the nightly builds from publishing the
  same breach. The next clean build lifts it. A manual build may publish past an audit limit.
- **A 50% one-day step against Screener** within 60 sessions (`scripts/check_long_against_screener.py`) stops every publish; a manual build passes
  one only with a reason in `steps_override` (S264 K01-003).
- **Web check of the 50 largest trades** (3 Oct 2026): 49 real, the 50th a real fall that was mostly a dividend. An AI-written check that
  reproduced our own numbers was not counted as evidence.

### Gaps, and filling them from BSE (S38, S276)

The rules and what the checks found: `docs/DATA_CORRECTNESS.md` section 6. BSE's table is the release's `bse_daily.parquet`, extended on
Fridays by `bse_daily.yml`; without it the build fills nothing and says so. NSE's bundle can leave out a stock its full bhavcopy lists: the
collector adds such rows (mkt "F"), and the seven past ones are in `data/nse_prices/full_extra.parquet`.

### Screener's history is sparse before the latest year

Weekly or irregular closes before the latest year, so counting rows reaches further back than a year. Readings a year or more back use a daily
frame: `src/ui/daily_history.py` for pages, built nightly by `scripts/build_daily_history.py` (S304 B) and taken only when every fingerprint matches.

**The weekly stretch is filled with NSE's daily closes** (S23, S57; `price_source.fill_weekly_from_nse`):

- **By ratio, interval by interval.** Every Screener close stays; the sessions between two of them follow NSE's moves.
- An interval where the two disagree by more than 2% stays weekly (`WEEKLY_FILL_TOLERANCE`).
- Only before a stock's first run of 20 consecutive daily closes; never before its first Screener close.
- Sessions are added only when NSE covers 95% of the sparse stocks (`WEEKLY_FILL_MIN_COVERAGE`): the engine's returns are row to row, so an
  added session with no price deletes a stock's return across it.
- Sources: `nse_prices.middle_close`, then `data/reference/weekly_fill_extra.parquet` and `data/reference/weekly_fill_nano.parquet` (Nano, and the
  Ultra Nano band since 14 Dec; `scripts/build_weekly_fill_extra.py`).
- Switch: `UMIYA_SCREENER_WEEKLY_FILL`. The constants are part of the ranking contract.

### A new listing's first sessions (S218)

Listed on or after 12 Oct 2026 and on Screener within 5 sessions: NSE's first closes are chained back from Screener's first, if the first 10
common closes keep one ratio within 1% (`price_source.extend_new_listings`). Earlier listings are left alone.

## Running it by hand

```
python scripts/reconcile_report.py --ss data_cache/ss --start 2025-10-01   # the three-source check
python scripts/sync_ss.py --stale-hours 12 --limit 40                      # one gentle SS round
python scripts/import_nse_history.py --actions --from-year 2010
python scripts/nse_history_audit.py --since 2010-01-01                     # the history audit (read only)
```

On demand: `ss_sync.yml`, `nse_collect.yml`, `nse_history_import.yml`, `nse_history_audit.yml`, `nse_long_prices.yml` (`full=yes`),
`nse_prices_backfill.yml` (`--fill-holes`, gated by the parity check). Its `ultra_nano` box also adds the Ultra Nano band's stocks (S331, 27 Dec 2026). Each run keeps what it replaces (artifact `nse-closes-before`, 90 days); `nse_closes_restore.yml` with its ID puts that back. No hand dispatch without the owner (HANDOVER).
