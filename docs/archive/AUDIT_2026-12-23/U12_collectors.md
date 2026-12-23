# U12_collectors: flow, calendar and earnings collectors (read at 0667d53, 23 Dec 2026)

## 1. Coverage

| File | Lines | Read | Diff since 20701ae reviewed |
|---|---|---|---|
| .github/workflows/fii_dii.yml | 80 | 1-80 | +34/-28 |
| .github/workflows/nsdl_fpi.yml | 82 | 1-82 | +32/-23 |
| .github/workflows/probe_runner_fetch.yml | 42 | 1-42 | +42/-0 (new) |
| .github/workflows/results_calendar.yml | 60 | 1-60 | +24/-24 |
| .github/workflows/screener_earnings.yml | 100 | 1-100 | +19/-25 |
| scripts/collect_fii_dii.py | 108 | 1-108 | none |
| scripts/collect_nse_dii.py | 243 | 1-243 | +113/-18 |
| scripts/collect_nse_total_market.py | 176 | 1-176 | +72/-17 |
| scripts/collect_results_calendar.py | 213 | 1-213 | +12/-9 |
| scripts/nsdl_fpi.py | 280 | 1-280 | +103/-13 |
| scripts/nse_earnings_review.py | 624 | 1-624 | +19/-7 |
| scripts/probe_runner_fetch.py | 214 | 1-214 | +214/-0 (new) |
| scripts/screener_earnings.py | 676 | 1-676 | +200/-54 |
| scripts/screener_earnings_measure.py | 184 | 1-184 | +20/-171 |
| src/engine/earnings_review.py | 255 | 1-255 | +19/-2 |
| src/engine/results_calendar.py | 90 | 1-90 | +3/-2 |
| src/loaders/screener_quarters.py | 212 | 1-212 | +92/-4 |

Every file was read in full. Callers and callees I also read: `src/core/datasets.py` (the writer and dataset entries for
these files), `scripts/data_catchup.py:120-210` (how the catch-up dates them), `src/engine/dashboard_insights.py:264-320`
(`flows_summary`), `src/ui/views/dashboard_home_view.py:1895-2000` (DII and FPI panels), `src/loaders/nse_calendar.py`,
`src/core/market_time.py:174-231`, `scripts/nse_classification.py:_get`, `src/loaders/app_pack.py` (FILES),
`scripts/commit_and_push.sh`. Work files are in `work/U12_collectors/` (t1-t8). Nothing tracked in the repository
changed (`git status --short` is empty). The bytecode caches I touched were already there (dated 01:38-01:40 UTC, before
this run).

Readers of each collector's output (so that no dataset goes unread):

| Output | Writer | Reader |
|---|---|---|
| data/fii_dii_flows.csv | fii_dii.yml / collect_fii_dii.py | Dashboard flows panel (`dashboard_home_view._all_exchange_months`, `_dii_provisional_after`) |
| data/nse_dii.csv | fii_dii.yml / collect_nse_dii.py | Dashboard DII tile and bars (`_dii_months`) |
| data/nsdl_fpi_daily.csv | nsdl_fpi.yml / nsdl_fpi.py | Dashboard FPI panel (`dashboard_insights.flows_summary`, `flow_evidence`, `_fpi_bars`), build_breadth_history |
| data/nse_total_market.csv | daily_sync.yml / collect_nse_total_market.py | Market, Sectors (`src/loaders/total_market.py`), build_breadth_history |
| data/results_calendar.csv, _meta.json | results_calendar.yml | Dashboard, Actions, Watchlist, Stock page (`src/engine/results_calendar.py`); `screener_earnings.pages_to_read` |
| data/reference/screener_quarters.csv | screener_earnings.yml | Stock page results table (`earnings_review.company`); next week's `pages_to_read` |
| data/reference/screener_earnings.csv | screener_earnings.yml | Indices page Earnings (`earnings_review.ours/partial/ours_history`) |
| R2 fundamentals/screener_quarters | screener_earnings.yml | the next weekly build (`read_store --from-r2`) |
| data/reference/nse_earnings_review.csv | by hand (nse_earnings_review.py) | only the weekly NSE check, which is a log line (`screener_earnings.earnings` -> `nse_figures`); `earnings_review.latest()` has no production caller |
| probe job summary | probe_runner_fetch.yml | the person who starts it (stated in the workflow) |

## 2. Findings

### U12-01  NSDL's scheduled runs read only the Latest page, so a missed reporting date stays missing and nothing notices
- Severity: S2
- Confidence: High for the mechanism (executed); Medium for how often it happens (it has not happened since 6 Nov)
- Where: .github/workflows/nsdl_fpi.yml:62-64; scripts/nsdl_fpi.py:261-266, 196-208; scripts/data_catchup.py:120-133
  (catch-up date check); src/engine/dashboard_insights.py:272-300 (reader)
- What: the weekday schedule runs `python scripts/nsdl_fpi.py --latest` only:
  ```
  - name: Newest reporting dates
    if: github.event_name == 'schedule'
    run: python scripts/nsdl_fpi.py --latest
  ```
  Each reporting date reaches the file only through Latest.aspx, while that page still shows it. NSDL's Archive, which
  holds every date, is read only on a dispatch (`--catch-up --latest`, from the month of the file's **last** date) or on
  a pull request (no commit). `write()` merges by date (`old[r["date"]] = r`), and `problems()` checks only the
  arithmetic and repeated dates, never missing ones. The catch-up dates the file by its last row
  (`ds.read_date` -> `sessions_between(last, target) > source_lag`). Say a date's Latest window is missed: both slots
  fail, or GitHub starts them late (S252: 4-22 h), or NSDL resets the connections (10 Dec: 8 minutes of resets).
  If the next scheduled Latest run then succeeds, the file ends on the newer date, reads as current, and is never
  dispatched again. The hole is permanent. A later catch-up would not reach it either if it is in an earlier month
  than the last date. Since 6 Nov every row has `source=latest`. Each of the 16 data commits from 1 Dec added exactly
  one new date (`git show <sha> -- data/nsdl_fpi_daily.csv`).
- Evidence: verified by execution (`work/U12_collectors/t7_nsdl_hole.py`). It takes the committed file to 18 Dec, misses
  21 Dec, writes 22 Dec's Latest row, then asks the real catch-up check and the real Dashboard summary:
  ```
  problems: []
  file ends 2026-12-22 | has 2026-12-21: False
  catch-up check: behind = False | ends 22 Dec 2026
  Dashboard December month-to-date: full file 33,013.39 Cr; with the hole 22,586.72 Cr; difference 10,426.67 (21 Dec equity_net 10,426.67)
  ```
  No hole so far. The only weekdays missing in Nov-Dec 2026 are NSE holidays (10 Nov, 24 Nov), and NSDL also skips
  them in 2025 and 2026 (checked against `data/reference/nse/holidays.csv`).
- When it bites: after any night when NSDL or GitHub loses a reporting date's Latest window and a later Latest run
  succeeds first. The FPI panel then understates the month-to-date, the month's rank and "record" text, the 20-session
  sum and the monthly bars, and `flow_evidence` (the heavy-month threshold and its test) shifts. No warning is shown.
  Launch-relevant: indirectly. 31 Dec and 1 Jan fall in a holiday week, when GitHub runs late, and a lost date would sit
  in December's bar for good. No rank or book is affected.
- Prior: none found (grepped ALL_FINDINGS.tsv, HANDOVER, TODO, DATA_CORRECTNESS for nsdl, Latest, hole, gap,
  perishable). C11-028 (fixed) is about rows inside an Archive month. The FII/DII loss accepted by the owner (S268 "C",
  DATA_CORRECTNESS §4) is NSE's provisional report, not NSDL. NSDL's Archive keeps everything, so this loss is
  recoverable, not accepted.
- Fix options:
  1. **Recommended.** Run the scheduled step as `--catch-up --latest`. That adds one or two Archive POSTs a run (the
     month of the last date and the current one), so every run refills any hole back to the start of the last date's
     month. One line in nsdl_fpi.yml. Risk: a run whose Archive month NSDL refuses goes red, where today it would have
     written Latest. That is the loud behaviour the catch-up path already has.
  2. Add a hole warning: compare the last ~30 reporting dates with NSE's sessions, allowing for bank holidays. NSDL
     also skips 9 weekdays in 2025-26 that NSE traded (Shivaji Jayanti, 1 Apr closing, Buddha Purnima...). About 15
     lines, and it only warns.
  3. A weekly Archive sweep (`--catch-up` on the Saturday 04:17 slot). One cron line. A hole can last up to a week.
- Not checked: how many dates Latest.aspx shows at once, because NSDL refuses this session. The workflow says "newest
  reporting dates", plural. With more than one date per page, a hole needs a longer outage, but the mechanism is the
  same. GitHub run logs were not read.

### U12-02  The weekly earnings run reads almost every page each Saturday of the filing window, not "only the pages that can have something new"
- Severity: S3
- Confidence: High (executed on committed data)
- Where: scripts/screener_earnings.py:554-569 (`pages_to_read`), workflow header .github/workflows/screener_earnings.yml:5-10
- What: rule (3) "window, no calendar" is meant for a stock with no calendar entry. In the code, a calendar entry means
  a results meeting dated on or before today, and only within the 60 days `results_calendar.csv` holds:
  ```
  held = calendar[(calendar["results"] == 1) & (calendar["date"] <= today.isoformat())]
  ...
  elif latest.get(sym, "") < qe and sym not in meetings and today <= deadline:
      reason = "window, no calendar"
  ```
  Two consequences. A stock whose Q3 meeting NSE has already announced for a later date counts as "no calendar". And
  once the Q2 meetings (mid-Oct to 14 Nov) pass out of the 60-day window, nearly every stock counts as "no calendar".
  The window opens the day after the quarter ends, when no company can have filed yet. So from the first Saturday of
  January almost every page is read every week until 14 Feb, then all of them again for the deadline refresh.
- Evidence: verified by execution (`work/U12_collectors/t6_universe.py`). It uses the real universe (1,280 symbols),
  the committed `screener_quarters.csv` and `results_calendar.csv`, with the calendar cut to the 60 days it would hold
  on each date:
  ```
  2026-12-26    2 pages {'new': 1, 'results announced': 1, 'window, no calendar': 0, ...}
  2027-01-02  670 pages {'window, no calendar': 668, 'skipped': 610} | of these, 16 have a later results meeting announced
  2027-01-09 1065 pages {'window, no calendar': 1063, 'skipped': 215}
  2027-01-16 1276 pages {'window, no calendar': 1267, 'skipped': 4}
  ```
  The workflow puts a full read at "~1 h at ~2.5 s a page". 2 Jan is therefore about 28 min of reads that cannot find
  a December quarter (results start around 8-10 Jan), and 9 and 16 Jan are about 45-53 min each. The 9 and 16 Jan
  counts are upper bounds: they fall as companies report and as January's held meetings move stocks to rule (2).
- When it bites: every quarter, from the first Saturday after the quarter ends to the deadline. That is about 6
  Saturdays at near-full reads in place of the intended reads after each company's meeting: roughly 3-4 extra
  runner-hours a quarter, and the same extra load on Screener.in, which is also the ranking's first price source. The
  owner asked on 25 Nov: "keep our weekly run intelligent". No figure is wrong. Launch-relevant: no (the 2 Jan run
  costs time only).
- Prior: none found (grepped pages_to_read, "window, no calendar", S171, X00-012). TODO S171 does not cover it.
- Fix options:
  1. **Recommended.** Read a stock under rule (3) only when the calendar holds no results meeting for it dated after
     the quarter end, held or announced, and only from 21 days after the quarter end. Rule (2) catches the others on
     the Saturday after their meeting. About 5 lines plus a test. It gives up a company that files without appearing
     in NSE's calendar in the first three weeks: it is read one or two Saturdays later, and the deadline refresh still
     sweeps everything.
  2. Start the window 14 days after the quarter end. One line. It saves the first two Saturdays (about 1,700 reads)
     and leaves the rest as it is.
- Not checked: Screener's real page times (I used the workflow's 2.5 s); the January calendar as it will be (I used
  today's file cut to each date).

### U12-03  A delisted past member (TATAMTRDVR) is read as "new" every Saturday and decides how a quiet week ends
- Severity: Note
- Confidence: Medium (the due list was executed; the red or green outcome depends on Screener's page, not seen)
- Where: scripts/screener_earnings.py:561-563 (`seen is None` -> "new"), 666-671 (fetch exit), 462-482 (`_nothing_new`)
- What: TATAMTRDVR was a Nifty 500 and Total Market member on 30 Sep 2023, inside the 13-quarter window. It is not in
  NSE's equity list and has no stored row, so `pages_to_read` lists it as "new" every week. Its page answers but gives
  no row on or after `since`. It made up the whole due list on 19 Dec, and there is no 19 Dec data commit. In a small
  week its page decides the exit code: the fetch step needs `ok >= 0.9 * want`, and the build fails when "none of N
  page(s) parsed".
- Evidence: executed (`t8_quiet_week.py`, with the 12 Dec quarters file and the 18 Dec calendar):
  `19 Dec pages due: ['TATAMTRDVR']`, and `_nothing_new` on an unparsed page returns 1 (`::error::none of ... page(s)
  parsed`). For 12 Dec the due list was `['BAJAJNIV', 'CRYSTALCP', 'TATAMTRDVR']` and that run committed, so its page
  answered HTTP 200 (3 of 3 >= 2.7). Whether 19 Dec went red depends on whether the page has a quarters table with only
  pre-September-2023 columns (green, "quiet week") or none (red). Not seen.
- When it bites: weeks between seasons with few pages due. It was a member at every quarter end to 30 Jun 2024
  (executed: `members_on` lists it at 30 Sep 2023, 31 Dec 2023, 31 Mar 2024 and 30 Jun 2024, and not at 30 Sep 2024),
  so it stays in the universe until about October 2027. The cost is one request a week. The risk is a recurring false red
  on the scheduled-failure alert. Launch-relevant: no.
- Prior: none found (grepped TATAMTRDVR, _nothing_new, S263 B3).
- Fix options: count a symbol as "new" only while it is in NSE's equity list or one of the site's lists. Or record
  "read, nothing usable" with a date and treat it like any other read (2-5 lines).
- Not checked: Screener's TATAMTRDVR page; the 19 Dec run's log.

## 3. Cross-unit leads
- src/core/datasets.py:75 with scripts/data_catchup.py:196-207: `perishable=True` belongs to the writer `fii_dii.yml`,
  so a late `data/nse_dii.csv` (`source_lag=2`) also re-dispatches the whole FII/DII job at every catch-up slot. From the
  commit times, on 8, 9, 14, 17, 18, 21 and 22 Dec the file was 3 sessions behind from 22:30 IST until the evening run.
  Each time the same run was also due for `fii_dii_flows.csv`, so I could not show any wasted re-dispatch. It is worth
  a look if NSE ever posts at T+3 for a whole day.
- src/loaders/app_pack.py:39-75: the weekly earnings job writes two files. `screener_earnings.csv` (Indices) goes
  through the pack, while `screener_quarters.csv` (Stock page) is read from git and has no `DATASETS` entry, so its
  age is not checked. The two pages can show different weeks for a while after a run. Low.
- src/engine/earnings_review.py:1-6, 60-75: the docstring says the Indices page shows NSE's latest issue, but
  `latest()` has no production caller, since the page uses `ours()` and `partial()`. scripts/nse_earnings_review.py:94
  still lists Q2FY27 as "Not published yet" (25 Nov), and nothing watches for a new issue. The CSV now feeds only the
  weekly log check. Low (manual, no schedule).
- scripts/collect_fii_dii.py:15-18: the docstring still points to "the workflow's NSDL step", which was removed by
  K01-005. Text only.

## 4. What is solid
- collect_fii_dii.py: parse checks (buy - sell = net, both categories, no future date), the 16:00 IST settle rule
  (S251) through `market_time.session_is_complete`, which has no holiday dependency, so 2027 is safe. A split-date
  answer writes each category on its own day (t1, executed).
- collect_nse_dii.py: the archive-host fallback (S274), the workbook-date check, blank-total and month-gap refusals,
  and carried months. The committed file has no missing day session Oct-Dec, and November holds the 8 Nov Muhurat day
  (executed). The 45-day re-ask makes NSE's archive non-perishable.
- collect_results_calendar.py: `ist_today`, the "lost in no form" rule (S110), the refusal threshold (2,385 held in
  the window on 23 Dec against MIN_HELD 100), and the retry and cookie-refresh fix (C11-009).
- src/loaders/screener_quarters.py `parse_quarters` / `company_data` and screener_earnings `merge` / `current_rows` /
  `earnings` (unfiltered history from R2, so the Indices history does not shrink when `since` moves on 2 Jan) /
  `publishable`; `quarter_ends` gives 13 quarters across the January turn (executed for 26 Dec to 3 Apr).
- collect_nse_total_market.py: each missing session is asked again, the file date is checked against the session
  (S181), and exit 2 only when nothing was written. For 2027 days not yet held, `closed_by_record` cannot skip them.
