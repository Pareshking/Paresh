# S252: when GitHub really starts the scheduled jobs, and the times chosen from it (1 Dec 2026)

Owner, 1 Dec 2026, choosing to stay on GitHub's own timer: "Option B: keep GitHub's timer and accept that the data
lands midday ... Check last one month update time and let's reschedule our trigger time accordingly". The target is
the owner's of 19 Nov: the previous day's prices on the site by 06:00 IST.

## How it was measured

`python scripts/schedule_delays.py --since 2026-11-01 --until 2026-12-01`, read-only. It reads every `schedule` run
of every workflow through GitHub's REST API, and maps each run onto the earliest unclaimed slot of its cron lines,
within 18 h. Slots before GitHub registered the workflow are not counted. Times are GitHub's `created_at` for the
run (when it was queued; it starts within a minute).

## What it shows

**Every scheduled job starts hours late.** The medians are 4-9 h, and even the earliest tenth of runs is 3-7 h late.
Data jobs, 1 Nov - 1 Dec (delay in hours):

| Workflow | Cron (UTC) | Nominal IST | Slots | Never | p10 | Median | p90 | Worst | Started (IST) |
|---|---|---|---|---|---|---|---|---|---|
| nse_collect | 41 12 * * 1-5 | 18:11 | 20 | 0 | 7.2 | 8.6 | 10.0 | 11.6 | 00:01-05:48 |
| nsdl_fpi | 17 13 * * 1-5 | 18:47 | 15 | 0 | 7.2 | 8.5 | 9.7 | 11.5 | 01:40-06:18 |
| nse_indices | 10 14 * * * | 19:40 | 9 | 0 | 6.3 | 8.5 | 11.5 | 11.5 | 02:00-07:08 |
| fii_dii | 47 14 * * 1-5 | 20:17 | 15 | 0 | 6.2 | 7.9 | 8.9 | 11.1 | 02:29-07:24 |
| nse_collect | 11 16 * * 1-5 | 21:41 | 20 | 5 | 5.8 | 7.3 | 8.4 | 10.7 | 03:16-08:23 |
| results_calendar | 23 16 * * * | 21:53 | 22 | 0 | 4.7 | 6.4 | 8.3 | 10.6 | 02:06-08:26 |
| **screener_sync** | **7 17 * * *** | **22:37** | 29 | 0 | 5.3 | 6.7 | 8.7 | 10.2 | **03:39-08:47** |
| daily_sync | 30 17 * * 1-5 | 23:00 | 20 | 0 | 4.9 | 6.2 | 8.0 | 9.9 | 03:42-08:53 |
| fii_dii | 47 17 * * 1-5 | 23:17 | 15 | 0 | 5.1 | 6.2 | 7.9 | 9.7 | 04:03-08:59 |
| monthly_track_record | 0 19 1-5 * * | 00:30 | 5 | 0 | 3.5 | 4.9 | 6.4 | 6.4 | 03:59-06:52 |
| bse_daily | 30 20 * * 5 | 02:00 | 4 | 0 | 3.7 | 5.1 | 6.3 | 6.3 | 05:40-08:19 |
| **screener_catchup** | **37 23 * * *** | **05:07** | 6 | 0 | 4.3 | 5.7 | 6.0 | 6.0 | **09:24-11:08** |
| **screener_catchup** | **37 1 * * *** | **07:07** | 6 | 0 | 7.8 | 8.5 | 8.9 | 8.9 | **14:53-16:03** |
| nse_reference_sync | 45 2 * * * | 08:15 | 30 | 0 | 7.0 | 7.6 | 9.0 | 10.2 | 14:46-18:27 |

The morning jobs are similar: `nse_collect` 03:41 UTC has a median of 8.4 h; `schedule_watchdog` 8.8 h; Production
QA 4.0 h. The full table is the script's output.

**The runs keep their cron order.** On 27 Nov, the evening crons and the UTC times GitHub started them were:

| Cron (UTC) | 12:41 | 13:17 | 14:10 | 14:41 | 14:47 | 16:11 | 16:23 | 17:07 | 17:47 | 23:23 | 23:37 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Started | 21:36 | 21:56 | 22:40 | 22:55 | 22:57 | 00:00 | 00:06 | 00:29 | 00:42 | 04:46 | 04:54 |

Every day of the fortnight looks like this. Two nights were worse (23 and 30 Nov, both Mondays), when the whole queue
slipped 3-6 h more. This has two consequences:
- **An earlier cron starts earlier, but by less than the shift.** Moving from 17:07 to 12:41 UTC (4.4 h) gained about
  3 h of start on 27 Nov.
- **A backup slot after a job in cron order also starts after it.** So it cannot rescue a night on which the whole queue
  is late. It can only rescue a job that was dropped. A `workflow_dispatch`, by contrast, starts within seconds.

**From the Screener sync's start to prices on the site: about 45 minutes.** The sync takes 39-44 min, and the
chained daily sync about 3. On the 12 scheduled nights from 19 to 30 Nov, the prices reached the site after 06:00 IST
on 7 of them (06:45-07:38, and 10:15 on 24 Nov). 30 Nov's scheduled run started at 13:11 IST on 1 Dec, 14.6 h late and
in market hours. A catch-up run started by hand at 05:42 IST had already dispatched the sync, and its prices were
on the site by 06:30.

**"Never started" was, twice, "very late".**
- The 23 Nov Screener slot started at 08:47 IST on the 24th, 10 h late.
- On 30 Nov, `nse_indices` started at 10:10 IST on 1 Dec, 14.5 h late, and FII/DII's slots at 10:40 IST. At 09:30 IST
  none had started.

## What was chosen

| Job | Before | After | Expected start, on November's delays |
|---|---|---|---|
| `screener_sync.yml` | 17:07 UTC (22:37 IST) | **13:07 UTC (18:37 IST)** | median ~03:05 IST, p90 ~04:20, worst ~06:05 (from the 13:17 UTC slot); prices on the site ~45 min later: ~03:50, ~05:05, ~06:50 |
| `screener_catchup.yml` slot 1 | 23:37 UTC (05:07 IST) | **17:37 UTC (23:07 IST)** | ~05:20 IST median, ~07:05 p90 (from daily_sync 17:30 and fii_dii 17:47) |
| `screener_catchup.yml` slot 2, which escalates | 01:37 UTC (07:07 IST) | **20:37 UTC (02:07 IST)** | ~06:30-08:30 IST (from bse_daily 20:30 and the 20:15 Sunday bootstrap; few data points) |

**Why the new times are safe.**
- **A punctual night is still right.** The Screener sync now keeps a bar only once it is final
  (`sync_screener._drop_unsettled` uses `session_is_downloadable`, 22:30 IST). This matters because a stored bar is
  never overwritten (the intraday-trap test). So the clock no longer guards the close; the code does. If GitHub
  starts the sync at 18:37, it keeps every earlier session and leaves today's bar alone. The catch-up's 23:07 slot,
  also on time that night, finds the store a session short and dispatches it once the close is final
  (`tests/test_screener_catchup.py::test_a_night_github_runs_on_time_still_gets_its_close`).
- **Queue order is kept.** The sync stays after `nse_collect`'s 12:41 UTC slot, which collects the day's NSE bundle
  that the chained daily sync reads. Both catch-up slots come after the Screener sync and the daily sync's own slot.
  Neither starts before 22:30 IST (`tests/test_ss_sync_schedule.py`).

**Not changed.** The other jobs either have no deadline before the morning, or are bound by when their source posts:
FII/DII, NSDL, NSE's indices, the results calendar, the morning audits and Production QA. The track record's freeze
(19:00 UTC) is not moved.

## Not checked

- **No new slot has run yet.** The expected times come from other jobs at about the same queue position. The first
  week is the test: TODO S252 says how it will be judged.
- **Whether the lag is GitHub's load or this repository's.** About 29,800 Actions minutes a month (S142) may matter.
  It makes no difference to the choice.
- **Nights on which the whole queue slips (23 and 30 Nov).** No GitHub schedule fixes those. An outside timer would
  (Option A, declined 1 Dec).
