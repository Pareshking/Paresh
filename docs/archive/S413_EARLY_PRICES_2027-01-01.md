# S413: prices up to four hours earlier, on a proof (1 Jan 2027)

**State: built and switched off.** `EARLY_SETTLE_FROM = None` in `src/core/market_time.py`. Until it is set every session settles at 22:30 IST and
the catch-up only writes in its summary what it would have decided (a log line `EARLY_LOOK {...}`).

## The rule (`src/core/early_settle.py`, pure; `market_time.session_is_downloadable` is the one answer)

Between 18:00 and 21:00 IST today's session is settled when both hold; otherwise at 22:30, as before.

1. **NSE's own file is out and complete.** Both daily files (full price file and bundle), written after 15:30 today and 15 minutes old, the same closes
   and volumes in both, prices, book closures and market caps inside, under 1% of our listed shares missing.
2. **Screener shows NSE's official close**, to the paisa, with at least NSE's volume, for 20 shares drawn by the date, 10 of them with futures.

Then the walk starts, and **every close it fetched is compared with NSE's file before one is kept**: one that is not final and today's row is dropped
for all. Twenty shares alone miss a fault in one share of twenty 36 times in 100. One early walk an evening; if it fails, 22:30.

The proof is one time, when NSE wrote its file. It goes look, catch-up, sync (input `early`), and is written in the published store, where the later
runs of the night read it.

## What can go wrong, and what stops it

| Risk | What stops it |
|---|---|
| Ex-date tomorrow (split, bonus, rights) | Screener restates in the night of the ex-date, after both 18:37 and 22:37: the last 3 in December were still not in walks ending 00:48 to 02:20 IST that day, and the 12 from October to 10 December were in by the same morning. If it restates sooner, the share is off NSE's price the day before too: kept as at 22:30, ten at most |
| A large dividend | Screener leaves every dividend in (F80), so nothing is restated; the walk sees NSE's close, before and after |
| Ex-date today; a demerger restated days late | Today's close is NSE's either way; the corporate-action step rule covers the history, as now |
| Share in two series; share without a trade | Not drawn. In the walk, any of its series' closes is right; no NSE row, not judged |
| Half-finished or provisional file | The checks of point 1, and never before 18:00 |
| Last traded price for the official close (closing auction, shares with futures) | Half the draw has futures; then every close of the walk |
| Volumes still changing | Screener's (both exchanges) must not be under NSE's own; ten in the walk may be |
| Muhurat, Saturday, Sunday, holiday, a year NSE's list lacks | Never early (`day_problem`); a holiday has no file |
| Month-end and December lock | A month's last three sessions are never early. The month-end list (`build_extra_universe.due_signal_day`) asks the same function without a proof, so 22:30. The record's freeze (`monthly_track_record.yml`, from 00:30 IST on the 2nd) reads no settle time: it waits for the next month's first session in the published prices and uses the month's own closes |
| Other sources (`data_catchup.py`, the benchmark's warning) | Stay at 22:30 on purpose: index closes, FII/DII, NSDL and the results dates post on their own clocks |
| Index closes read at 19:40, rewritten by NSE at 23:20 | 8 evenings when ours were read before that: 0 of about 119 closes a day changed |
| The catch-up; `settled_at` | Both take the proof; a refused or unconfirmed early walk is not repeated and does not count against the night's two |
| The long file's nightly build | Reads today only when the published store says it settled early |
| GitHub hours late or early | The code looks at the hour, not the cron. After 21:00 no early walk, so the 22:37 call never finds one running. A late slot reads the store's record and stops (S316) |
| A run begun before the decision | It has no proof: today's row waits |
| A run queued past 22:30 | Judged as now |
| Partial write | Cut short or unconfirmed: no row of today at all. The proof is written last |
| NSE or Screener refuses the look | No proof, exit 0, 22:30 |
| Watchdog, failure alert, Production QA | The watchdog reads cron times only. A look never fails or warns; an unconfirmed walk ends green with one warning, which the nightly green-run scan names. Data commits start no QA |

## Measured

| What | Result |
|---|---|
| NSE's two files last written, 148 sessions Jun-Dec 2026 | 16:32 to 17:52 IST, usually 16:36; two bundles again on a later day, the price file never |
| The rule on real files, 21 Oct to 31 Dec | NSE's file never lacked over 0.42% of that evening's lists (limit 1%) |
| The full check on the published prices as they stand now, 11 Nov to 31 Dec | 35 of 35 sessions pass. In October one very thin share (ELCIDIN, 2 to 6 shares traded, another exchange's close) would have stopped 3 |
| 1 Jan 2027, live | NSE's files of 16:45 and 16:47. Five looks from 17:29 to 18:55 IST: 180 closes of 99 shares read, none off NSE's, no volume under NSE's, and the first 20 shares' closes and volumes did not move. NSE's file had the same mark each time. The rule itself, run on the real sites at 18:00 and 18:52: settled, 20 of 20. Later than 18:55 not written here; the file after 22:30 is not yet compared |

## Not proven yet

- How often Screener differs early in the evening: past logs show it had the day's row at 16:52, 17:15 and 21:20, not its values. Hence the week.
- Demergers and consolidations: two seen, both restated days late. Nothing here makes them worse.
- NSE's 18 Aug bundle: a workflow note says it was missing at 22:29, its own time says 16:38.
- From about 19:40 to 19:50 a visitor may find prices newer than the made ranking and wait for it, as near midnight now, with more people on.

## Starting earlier: proposal, not done

One more Cloudflare trigger, `7 13,14,15 * * MON-FRI` (18:37, 19:37, 20:37 IST; the fourth of five free ones, no change to the Worker). Prices on the
site about 19:45 instead of 23:45. Cost: about 4 Actions minutes an evening, 85 a month (free, the repository is public); the walk moves, it is not added.
An early walk that fails its check costs about 75 minutes more that evening. Watching costs about a minute an evening and needs no trigger.

## Switching on, and back

On: after a week of looks, set `EARLY_SETTLE_FROM` to an ordinary mid-month day, then add the trigger. **Back to 22:30: `EARLY_SETTLE_FROM = None`.**
Every proof is then ignored, one already in the published store included; the extra calls find nothing to do. One week should show, each evening: the same
file mark at the first look and after 22:30, 20 of 20 closes and volumes, no refused look, and one evening before an ex-date.
