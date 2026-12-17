# What we collect, from where, how often, and how long it takes (17 Dec 2026)

Measured from GitHub's own run records, 30 Nov to 17 Dec 2026 (`gh api .../actions/workflows/<file>/runs`). Times are IST.
"Run time" is the median of the job's successful runs. "Started late" is the median gap between the cron slot and the moment
GitHub actually started the job, scheduled runs only. For a job with several slots, this figure understates the delay.

## 1. The inventory

| Data | Source | Job | When (IST) | Run time | Started late | Kept in | Read by |
|---|---|---|---|---|---|---|---|
| Stock prices and volume, ~2,500 stocks (750, Nifty 1000, > ₹2,000 Cr, Ultra Nano band) | Screener.in, one request per stock, 1.2 s apart plus jitter | `screener_sync` | daily 18:37; also dispatched by the catch-up | **54 min** | **14.4 h** | R2 `prices/screener`, release | the ranking, every page |
| NSE's day in one bundle: bhavcopy (every security's OHLC, volume, value), corporate actions (Bc), market caps (MCAP) | NSE archives, `PRddmmyy.zip` | `nse_collect` | weekdays 18:11, 20:11, 21:41; daily 09:11 | 1.1 min | 4.2 h (4 slots) | R2 `nse/prices_daily`, `nse/corporate_actions`, `nse/market_caps`: one small file a day, back to 2010 | market caps, long file, checks; the app's NSE closes only once a month |
| Ranking, published files, benchmark closes | built from the two rows above | `daily_sync` | weekdays 23:00; usually started by the Screener job when it ends | 4.8 min | 13.5 h (scheduled slot) | git `data/`, R2 | every page |
| Long NSE price file, 2010 on, adjusted | built from the NSE bundle | `nse_long_prices` | after each daily sync; Sat 09:00 | 5.5 min | (chained) | release, R2 | Backtest |
| Every NSE index: close, P/E, P/B, yield | NSE `ind_close_all_DDMMYYYY.csv`, one file for all indices | `nse_indices` | daily 19:40 | 0.9 min | **13.9 h** | R2 (full history from 21 Feb 2012) plus a 2.4 MB copy in git | Indices, Valuation, Market |
| NSE reference: equity list, symbol and name changes, ISIN history, holidays | NSE archives | `nse_reference_sync` | daily 08:15 | 0.9 min | 12.8 h | git `data/reference` | renames, identity, holidays |
| FII/DII flows | NSE (`/api/fiidii`) | `fii_dii` | weekdays 20:17, 23:17 | 0.8 min | 12.0 h | git `data/fii_dii_flows.csv` | Market |
| FPI flows (official) | NSDL | `nsdl_fpi` | Mon-Sat 09:47; weekdays 18:47 | 0.3 min | 7.5 h | git `data/nsdl_fpi_daily.csv` | Market |
| Results calendar | NSE | `results_calendar` | daily 21:53 | 0.6 min | 13.4 h | git | Dashboard, stock page |
| SS prices (check source) | SS, 3 s apart (owner's friend's rule) | `ss_sync` | Fri 22:02 | 91 min | - | R2 `prices/ss` | weekly three-source check |
| BSE bhavcopy | BSE | `bse_daily` | Sat 02:00 | 1.4 min | - | R2 `bse/daily`, release | gap checks, halts |
| Quarterly earnings | Screener.in | `screener_earnings` | Sat 09:53 | 1.0 min | - | R2 | stock page |
| Sector and industry classification | NSE | `nse_classification` | 3rd of the month, 01:47 | 1.8 min | - | git | Sectors |
| Catch-up watchdog (dispatches the Screener job and the daily sync when prices are behind) | - | `screener_catchup` | every 3 h | 0.7 min | under 3 h by design | - | - |

## 2. Where a day's delay comes from

From a trading day's 18:30 to that day's Screener prices being published, 11 trading days, 30 Nov to 16 Dec:
**median 11.3 h, worst 27.6 h** (2 Dec). The work itself takes about 1 h: Screener 54 min, then the daily sync 5 min. The other
~10 h is GitHub starting scheduled jobs late. Runs started by a dispatch or by another job ending start within a minute or two.

| Day | Screener started | Prices published | After 18:30 |
|---|---|---|---|
| Tue 1 Dec | 1 Dec 22:34 | 1 Dec 23:22 | 4.9 h |
| Wed 2 Dec | 3 Dec 16:52 | 3 Dec 22:08 | 27.6 h |
| Mon 7 Dec | 8 Dec 01:36 | 8 Dec 02:36 | 8.1 h |
| Fri 11 Dec | 12 Dec 09:59 | 12 Dec 10:58 | 16.5 h |
| Tue 15 Dec | 16 Dec 11:18 | 16 Dec 12:19 | 17.8 h |
| Wed 16 Dec | 17 Dec 00:36 | 17 Dec 01:37 | 7.1 h |

## 3. Facts behind the owner's questions

- **Is NSE's bhavcopy already adjusted?** Yes, in the long NSE file (`nse_long_close.parquet`). Each night, every close before an
  action is scaled by that action's factor: splits, bonuses, consolidations, demergers, rights issues, and dividends of 10% or more.
  The factors come from NSE's daily corporate-action file, TejHQ where NSE lists none, and `notes.json` (owner, 3 Oct 2026).
- **Are corporate actions applied daily?** In the long file, yes: rebuilt every night after the daily sync. **In the NSE closes
  the app uses beside Screener, no: once a month**, at the month's freeze. `data/nse_prices/actions.parquet` last changed on 5 Dec,
  and `nse/closes_2y` is extended only by `monthly_track_record.yml`. Screener adjusts its own prices for splits, bonuses and
  usually rights.
- **Is there one NSE file that updates everything?** For stocks, yes, and we already use it: `PRddmmyy.zip` carries the bhavcopy,
  the corporate actions and every company's market cap, in a 1-minute run. NSE had the 4 Nov bundle up by 17:48. For indices,
  `ind_close_all` is one file for every index. Both are kept in R2 back to 2010 and 2012, so each night fetches only the latest day.
  Only Screener re-reads each stock.
- **The app can already rank on a session NSE has and Screener does not.** `price_source.fill_from_backup` adds a newer session
  from NSE's daily moves when NSE has it for at least 98% of the stocks. It never does so today, because the NSE closes it reads
  are extended once a month.
- **Owner rule in force:** "keep Screener as the app's source for now" (2 Oct 2026, `docs/PRICE_PIPELINE.md`).

## 4. Not checked

- When Screener and NSE's index file have each day's data up. Only the bundle's 17:48 on 4 Nov is recorded.
- How often an NSE-only close would differ from Screener's later one. `nse_compare`'s weekly report holds this and was not read today.

## 5. What was built (owner, 17 Dec 2026: "No, build the Cloudflare clock"; TODO S307)

The outside clock: a Cloudflare Worker (`cloudflare/clock/`) asks GitHub to start the price catch-up at 22:37, 00:07 and
02:07 IST on weekdays. A dispatched run starts within a minute or two, so the night's prices should be live by about
23:45 IST instead of a median 11.3 h after 18:30.

- **Why not earlier in the evening:** the catch-up and the Screener sync take a session only after 22:30 IST
  (`DOWNLOAD_SETTLES`, `src/core/market_time.py`); before that they fetch the session before. A call at 18:15-20:00 IST,
  as first proposed in the conversation, would have started nothing new. Moving 22:30 earlier needs a dated reading of
  when Screener's close for the day is final (not measured).
- **Cloudflare free plan:** 5 Cron Triggers per account (the clock uses 3), 10 ms CPU per run, crons in UTC, day of
  week by name (Cloudflare counts 1 = Sunday). [Cloudflare Workers limits](https://developers.cloudflare.com/workers/platform/limits/),
  [Cron Triggers](https://developers.cloudflare.com/workers/configuration/cron-triggers/).
- **NSE-first evening ranking** (rank on NSE's bundle at ~19:00 IST, Screener as the next-day check) would gain a
  further ~4 h but changes the owner's 2 Oct rule "keep Screener as the app's source for now": TODO S308, the owner's.
- **Screener on alternate days:** not recommended. The ranking would read a day-old Screener close on the off days,
  or NSE's, which is S308 by another name; and Screener is 54 min of a ~1 h night, not the source of the delay.
