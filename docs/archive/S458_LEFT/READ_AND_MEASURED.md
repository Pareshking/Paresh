# S458, group 2: seven rows read and measured (2 January 2027)

No product code changed, no job started. Worst first: S331, S163, S212, S247, S141, S332, S188.

| Row | Verdict |
|---|---|
| S331 | Waits: 2 of the 4 checks are met |
| S163 | Waits for the user's reading; R2 operations not counted; the restore drill was never run |
| S212 | Can close, saying plainly that the live pages are not faster yet |
| S247 | Can close; one stale sentence to mend |
| S141 | Can close |
| S332 | Waits for Sunday |
| S188 | Can close |

## S247: the Saturday build, run 53286112583 (scheduled, green, `647f2765`)

- "long price file: every audit limit holds". Long file against our Screener store: 1,228 shares agree on every move of 50% or more in the last 60 sessions.
- **Breaks by name:** the log lists the 195 TejHQ breaks that an NSE dividend explains. **Renames by name:** the 17 are in `nse_long_report.json` (in the run's artifact) and named in `audit_limits.RENAMES_NOT_JOINED`; the log prints only the count.
- **ONGC 21 Nov 2022:** once (`audit/breaks.csv`: one row, TejHQ, Rs 6.75, 4.8%).
- **MANGLMCEM 18 Jul 2013 and MPSLTD 22 Nov 2012:** now explained by NSE's dividend list (Rs 6, 4.9%; Rs 5, 5.0%), in `breaks.csv` and the log. `docs/DATA_FINDINGS.md` has no entry for either; no second source was read.
- **SS check:** 97.90% of days within 2%, limit 97.63% (`scripts/audit_limits.py`, 0.9813 less the allowance): margin 0.27 points. What moves it is written in `docs/DATA_CORRECTNESS.md`, "What moves the audit's narrow lines". The fall from 98.13% on 1 January was not traced share by share (S426 did so for the other three references).
- **Mend:** in that section, "195 of 216 breaks ... the limit is on the 21 others" is now 195 of 222, limit on 27 (`LONG_BREAKS_TEJHQ_UNEXPLAINED`, S426).
- **Seen, not part of the row:** warning "large dividends after 2026-10-09 are not checked": the action list the audit is given ends there.
- **Run 53238451336** (by hand, 02:53 UTC) failed at "Audit limits": nine limits still expected the prices from before that day's corrections. Mended by #929 (`88aec9d5`, S426), which also makes the job wait for the new file before breadth. The scheduled run is green and "Pushed breadth on attempt 1".

## S331: the four checks

| Check | Read | Met |
|---|---|---|
| `demergers_not_taken_out` empty | One entry, run 53286112583: "DALMIASUG 2025-10-31: Demerger". `S426_CORRECTIONS_LIVE_2027-01-02.md` section 4: worth about 0.09% of the price, no correction written (the file before had 34) | No |
| EXPLEOSOL named in the ranking's payouts | The payout rule is not on `main`: `RANKING_TAKES_OUT_PAYOUTS` is only on `claude/vibrant-shannon-i0iq0d` (HANDOVER: old and new figures first) | No |
| UNIONBANK's high 417.90 | `data/highest_close.json` on `main` (`20055408`): 417.9, 26 October 2010. The older fallback file `nse_all_time_highs.csv` still says 218.85 | Yes |
| HATSUN shows Sep 2026 | `data/reference/screener_quarters.csv`: 2026-09-30, sales 2,898, net profit 116 | Yes |

To close: the user's word on the payout rule (with S375 and S402), and either a sourced correction for DALMIASUG in `data/nse_prices/notes.json` or the check reworded to "empty but for DALMIASUG". The other steps in `S331_NEXT_STEPS_2026-12-27.md` were not read here.

## S141: minutes of `v1-full-validation`

**Method** (`scripts/actions_minutes.py`, the one used for 20-26 November): every completed run of the workflow created in the window, each counted as max(1, ceil(`updated_at` minus `run_started_at`)) minutes; skipped runs 0. Weeks are IST days (18:30 UTC to 18:30 UTC). "Push" is `event=push` (all on `main`). Read through the REST API on 2 January.

| Week | Push runs, all | Minutes | Green runs only | Minutes a push run | Pull-request runs, minutes |
|---|---|---|---|---|---|
| 20-26 November | 123 | 1,426 | 111, **1,381** | 11.6 | 315, 2,574 |
| 1-7 December | 69 | **395** | 65, 361 | 5.7 | 117, 1,408 |
| 20-26 December | 26 | **55** | 26, 55 | 2.1 | 55, 486 |

- The old 1,381 is the green runs only (the "121 runs" beside it also counts 10 failed ones). The same method gives the recorded 4,067 minutes and 445 runs for the whole workflow that week, exactly.
- Push minutes fell 72% by 1-7 December and 96% by 20-26 December. Part of the fall is fewer merges (123, 69, 26 runs); a run also fell from 11.6 to 2.1 minutes.

**The engine caches' hourly limit** is still `ttl=3600` in `app.py` (lines 477, 531, 850, 946 for the engine itself, 976). The new pages with the night's figures end the run in `src/newlook/route.py` before any price is read, so they never build the engine; it still matters for today's pages (until the opening) and for a visit made before the night's figures exist. **Why not changed:** nothing to gain after the opening, and the limit frees memory.

## S212, parts 2 and 3: before and after

| What | Then | Now | Source |
|---|---|---|---|
| Actions minutes, all workflows, a week | 6,953 (2,542 runs), 20-26 Nov | 2,246 (1,061), 20-26 Dec; 4,560 (1,232), 26 Dec-1 Jan | run 45946153157; the method above |
| Checks after a merge | about 11 min | 43 s | run 45951762983 |
| Backtest engine, default run | 17.7 s | 6.9 s, figures identical | S204, #630 |
| Code | | about 13,700 lines out, no figure changed | #640 |
| Live page times, today's pages, median of 3 QA runs, s (25 Nov, then 1-2 Jan): Dashboard, Portfolio, Actions | 2.9, 6.2, 2.5 | 3.8, 5.3, 3.2 | QA runs 45689168395, 45710210887, 45716825239; 53241838647, 53296426769, 53310791201 |
| Same: Sectors, Watchlist, Market | 1.7, 1.8, 6.2 | 2.8, 2.5, 4.9 | same |
| Same: Indices, Backtest, Guide, Stock | 2.2, 11.6, 1.4, 3.1 | 4.1, 15.6, 1.9, 4.1 | same |
| R2 | 1.68 GB, 27,025 objects (24 Nov) | 5.66 GB, 28,769 objects | runs 45396914100, 53278395298 |
| Release files | 855 MB (22 Nov) | 1,005 MB, 52 files | S195 report; API today |
| Actions artifacts | about 235 MB (22 Nov) | 586 MB | S195 report; API today |
| Memory | bench on one machine: peak 838-844 MB (22, 24 Nov) | live host: at most 2,189 MB (2 Jan), once 2,296 (31 Dec); new pages on a test app 1,492 | `S193_ITEM_L_2026-11-24.md`; `S388_BUILD/live_speed_31_dec.md` |

- **Gained:** Actions minutes and the Backtest's computing.
- **Not gained:** 8 of 10 live pages read slower than on 25 November (the readings swing widely: Backtest 1.9 to 25.3 s on 25 November alone); storage grew (the app now holds far more). Memory now and then is not one method, so no gain or loss is claimed. Repository size was not measured the same way twice.
- The new pages' speed on the live host with the night's figures is **not checked**; S393 and S424 already hold that read. The row can close on that understanding. (S195's report, the "then" figures, was `docs/RESOURCES.md`, removed in `3bf8ff3a`.)

## S163: what is left of the data audit

**R2** (inventory run 53278395298, 2 January): 5.66 GB in 28,769 objects, 57% of the free 10 GB (this bucket only: listing the account's buckets is refused). Largest: share-count documents 1.31 GB, BSE daily 0.71, NSE daily prices 0.54, NSE indices 0.47, the weekly repository copy 0.38.

**R2 operations:** not counted. The inventory log has no count; Cloudflare's R2 page (the user's login) shows it. Free each month: 1 million writes-and-lists, 10 million reads (`docs/MARKET_DATA_ARCHIVE_R2_SPEC.md`).

**Memory on the host:** today's pages hold 740-810 MB; at most 2,296 MB since a 6.5-day start (31 December), 2,189 MB on 2 January; limit about 2,700 MB. New pages on the real host without the night's figures: at most 1,492 MB, 1,294 at rest. With the night's figures on the live site: **not checked**.

**Section 3 of the plan:**

| Item | State |
|---|---|
| Restore drill: rebuild one page from R2 alone, timed | **Not done.** The 28 December test started the site from the repository copy, which is a different thing |
| Every outside address; licence and terms; reachability | Done 25 November (audit, sections 5, 5a, 5b). Sources added since, for example BSE's API (27 December), are not in that list |
| Date test in CI on every page; data dictionary | Done |
| First runs of the 21 November jobs | Done through S188 (the plan's box is still half ticked) |
| One benchmark (S165), industry practice (S166) | Own rows; not re-read |

**To close:** the user reads the audit and this; the user reads the operations figure off Cloudflare, or drops it; the restore drill is run or dropped with its reason.

## S188 (h): the second year in Portfolio's table of risk

**Seen on the live site** (`/portfolio`, read 2 January, today's pages):

| Window | Sessions | Volatility | Nifty Total Market | Beta | Tracking error |
|---|---|---|---|---|---|
| Since 1 Jan 2026 | 248 | 22.1% | 15.2% | 0.97 | 16.4% |
| Last 12 months | 247 | 22.1% | 15.3% | 0.97 | 16.4% |
| 2026 | 247 | 22.1% | 15.3% | 0.97 | 16.4% |

- Code: `src/engine/portfolio_report.py`, `risk()`: the two added rows come when the record spans a calendar year; a year has its own row once it has more than 21 points. Called with a made-up series from 31 December 2025: "2027, so far" appears with 21 sessions of 2027, about 1 February. So: yes from January's book for the 12 months and 2026; the 2027 row a month later.
- The new Portfolio page has no such table, by its approved design (`S353_PAGES/portfolio_5_table.md`: beta, tracking error and capture "rest for nine months"). No open row in TODO brings them back.

## S332: the first timed weekly copy

- `.github/workflows/repository_backup.yml`: `23 8 * * 0`, Sunday 3 January 08:23 UTC, 13:53 IST. GitHub has started timed runs hours late here (S252): late is not a fault until Monday.
- So far only runs by hand: 53158869690 green (copies of 28 December and 1 January; 51 branches, 841 pull-request versions, 27 tags).
- **Good** when the run's event is `schedule`, it is green, and its log shows three "saved and read back" lines under `backup/repository/2027-01-03/`, a "restores:" line, and "copies kept: 2026-12-28, 2027-01-01, 2027-01-03" (no deletion: 28 December is December's last). A failure raises the scheduled-failure alert.
