# U04_screener_prices: Screener store, price source, nightly sync chain, extra universe, former members

Reviewer U04_screener_prices, 23 Dec 2026, read at HEAD 0667d53 (shallow clone). Read-only: `git status --porcelain`
was clean before and after every run (ignored `__pycache__` directories in `src/` and `scripts/` exist; every Python
command here ran with `PYTHONDONTWRITEBYTECODE=1`). Scratch files are only under
`scratch:work/U04_screener_prices/`. Read-only `gh run list/view` was used to
read run logs; no workflow was started and no NSE/BSE/Screener/R2 call was made.

Severity count: **S1 0 · S2 5 · S3 3 · Note 1**.

## 1. Coverage

| File | Lines | Read | Diff since 20701ae reviewed |
|---|---|---|---|
| .github/workflows/daily_sync.yml | 525 | read 1-525 | +77 -52 |
| .github/workflows/screener_catchup.yml | 129 | read 1-129 | +31 -17 |
| .github/workflows/screener_sync.yml | 344 | read 1-344 | +68 -51 |
| scripts/build_daily_history.py | 69 | read 1-69 | +69 -0 (new) |
| scripts/build_extra_universe.py | 236 | read 1-236 | +134 -13 |
| scripts/build_ultra_nano_band.py | 127 | read 1-127 | +127 -0 (new) |
| scripts/build_weekly_fill_extra.py | 422 | read 1-422 | +90 -22 |
| scripts/check_screener_outvotes.py | 95 | read 1-95 | +14 -3 |
| scripts/data_catchup.py | 468 | read 1-468 | +111 -38 |
| scripts/r2_screener_history.py | 104 | read 1-104 | +4 -0 |
| scripts/screener_backfill.py | 259 | read 1-259 | none |
| scripts/screener_bootstrap_10y.py | 124 | read 1-124 | +32 -19 |
| scripts/screener_catchup.py | 131 | read 1-131 | +8 -12 |
| scripts/sync_former_member_prices.py | 319 | read 1-319 | +67 -7 |
| scripts/sync_screener.py | 620 | read 1-620 | +226 -10 |
| src/loaders/app_source.py | 148 | read 1-148 | +12 -7 |
| src/loaders/ath_loader.py | 198 | read 1-198 | +9 -7 |
| src/loaders/benchmark_store.py | 137 | read 1-137 | +9 -8 |
| src/loaders/daily_history_store.py | 165 | read 1-165 | +165 -0 (new) |
| src/loaders/extra_universe_loader.py | 350 | read 1-350 | +116 -36 |
| src/loaders/former_members.py | 171 | read 1-171 | +22 -6 |
| src/loaders/mcap_loader.py | 347 | read 1-347 | +34 -7 |
| src/loaders/price_loader.py | 150 | read 1-150 | +22 -255 |
| src/loaders/price_source.py | 866 | read 1-866 | +169 -31 |
| src/loaders/screener_cache.py | 113 | read 1-113 | +12 -2 |
| src/loaders/screener_loader.py | 348 | read 1-348 | +22 -9 |
| src/loaders/screener_restatement.py | 189 | read 1-189 | none |
| src/loaders/shared_prices.py | 133 | read 1-133 | +133 -0 (new) |
| src/loaders/total_market.py | 31 | read 1-31 | +31 -0 (new) |

Read for context (callers/callees, not in my list): `app.py` 600-1000 (`_price_inputs_key` 691-710,
`_resolved_prices_shared` 713-731, `_resolve_price_source` 734-779, `load_all_data`) and 200-255 (cache drops),
`src/core/disk_memo.py` (whole), `src/core/market_time.py` 37-47, 215-231, `src/core/datasets.py` (nanocap entry,
`months_allowed`), `src/engine/extra_universe.py` (`membership_day`, `effective_from`), `src/engine/ultra_nano.py`
(states), `src/engine/pipeline.py` 40, 257-295, `src/engine/model_record.py` 225-290,
`scripts/update_track_record.py` 440-500, `scripts/nse_collect.py` 236-275, 400-481, `scripts/alert_green_scan.py`
1-60, `scripts/rehearse_january.py` 1-160, `src/ui/views/track_record_view.py` 80-100,
`tests/test_screener_store_accumulates.py` 206-244. Tests run: `tests/test_shared_prices.py`,
`tests/test_screener_catchup.py` (13 passed, no repo change).

## 2. Findings

### U04_screener_prices-01  Nothing stops the January Ultra Nano book being ranked on November's list on 30 Dec
- Severity: S2
- Confidence: High (code path executed; the trigger, NSE's 30 Dec bundle missing from every 30 Dec run, not observed)
- Where: `.github/workflows/daily_sync.yml:199-207`; `scripts/build_extra_universe.py:155-166, 170-175, 189-198`;
  `scripts/nse_collect.py:248-262, 476-477`; `src/core/datasets.py:172-175, 290-292`; `scripts/data_catchup.py:137-143`
- What: S245 needs the 30 Dec Ultra Nano list built on the night of 30 Dec, before the precompute
  (`daily_sync.yml:301`) ranks the January Nano book. Every way that build can fail to happen leaves the run green:
  (a) if R2's market caps stop at 29 Dec (NSE's 30 Dec bundle not yet posted: `nse_collect` logs it as `absent` and
  returns 0, no warning, `nse_collect.py:248-262`), `membership_day` returns 2026-11-30 and the script prints
  "NANOCAP up to date" and returns 0, with no warning at all; (b) the script's own refusals (`::error::` + `return 1`:
  Nifty 1000 under 900 names, empty list, shrink guard) are turned into a warning by the step:
  ```
  run: python scripts/build_extra_universe.py || echo "::warning::Extra universe refresh failed; keeping the committed list."
  ```
  The precompute then ranks Nano at the 30 Dec close on November's list, which was built by the **old** rule
  (> ₹2,000 Cr outside the 750, 426 names, includes Nifty 1000 names Ultra Nano excludes). `rehearse_january.py:134-136`
  states the consequence: "Without it January's Nano book would be ranked on December's list". The catch-up does not
  notice: `nanocap_membership.json` is MONTHLY with `lag=1`, and `months_allowed` adds one month until the 6th, so the
  file ending Nov 2026 is "ok" until 7 Jan.
- Evidence (executed):
  ```
  membership_day(present caps through 2026-12-29, today 2026-12-30) -> 2026-11-30   (=> "NANOCAP up to date", rc 0)
  membership_day(caps through 2026-12-30, today 30 or 31 Dec)          -> 2026-12-30
  membership_day(caps through 2026-12-31 / 2027-01-01 / 2027-01-04)    -> 2026-12-30
  ultra_nano_rule: 2026-11-30 False; 2026-12-29/30/31 True
  data_catchup.check(nanocap_membership.json): 2026-12-31 ok; 2027-01-02 ok; 2027-01-06 ok;
    2027-01-07 behind - "ends Nov 2026, 2 months before Jan 2027 (its rule: 1)"
  ```
  30 of 30 daily-sync logs since 11 Dec print `NANOCAP up to date: list from 2026-11-30` (the normal month-middle
  path, which is the same branch that would run on 30 Dec without the 30 Dec caps).
- When it bites: the night of 30 Dec, if no daily-sync run that night reads NSE's 30 Dec bundle (NSE late or refusing
  the runner), or if the build refuses. Actions on 30-31 Dec shows a January Nano buy list from the wrong universe;
  it must be live before 15:30 IST on 31 Dec. It heals on the 31 Dec night only if the 30 Dec caps reach R2 by then
  (`--recent 3`). Launch-relevant: yes. Mitigation today: the S264 session's 30 Dec task (HANDOVER table, "January
  list live by ~23:40") and the green scan's warning issue (06:47 IST) for case (b) only; case (a) prints nothing.
- Prior: C10-026 (fixed: the shrink guard; its refusal is still downgraded by `|| echo`); S245, S278 (rehearsal
  covers the success path). None found for the gate (grepped: build_extra_universe, membership_day, nanocap_membership,
  "Extra universe refresh failed").
- Fix options:
  1. **Recommended.** On the month's signal session (S245), make the step fail when the list for that session is not
     on file: in `build_extra_universe.py`, when `ist_today()` is on or after the signal session of a month whose rule
     is Ultra Nano and `membership_day` is earlier, print `::error::` and return 2; in the workflow keep `|| echo` for
     rc 1 only (as the corporate-actions step separates rc 1 and 2). ~20 lines + a test. A red run alerts at once and
     the catch-up re-dispatches the daily sync. Gives up: a red run on a night NSE is only late.
  2. Make `nanocap_membership.json` due from the signal session's settle in `datasets.py`/`data_catchup.py`
     (S245-aware), so the 3-hourly catch-up re-dispatches the daily sync on 30-31 Dec. ~10 lines. Pairs with 1.
  3. Have the precompute refuse a Nano ranking dated on or after the signal session when the list's month is older
     (engine unit). Stronger, more code.
- Not checked: the 30 Dec scheduled task's prompt (what the S264 session checks); whether the freeze (1-5 Jan)
  recomputes the January book from the list then on file or keeps what Actions showed.

### U04_screener_prices-02  From the 31 Dec night the Ultra Nano members lose the per-stock NSE check (31 of the 37 BSE-close stocks move to the unchecked path)
- Severity: S2
- Confidence: High (code and committed list; recurrence of Screener serving BSE's close not predictable)
- Where: `scripts/sync_screener.py:211-225` (`extra_symbols`), `509-534` (extras fetch, no check), `256-269`
  (`band_symbols(skip)`), `563-577` (`collect_band(symbols + extras, ...)`); `screener_sync.yml:218-224` (the vote)
- What: `band_check` (Screener vs NSE, 21 days, 25%, a paisa) runs only inside `fold_band_store`/`collect_band`, i.e.
  only for band stocks **not** already in the 1000 or the extra list (`skip=symbols + extras`). From the 31 Dec night
  `extra_symbols` reads the new Ultra Nano list, so every eligible member is written by the extras path with no
  per-stock check; only the S92 three-source vote remains, which sees few of them (SS holds 72 of 321 band stocks)
  and, past 10 outvoted, refuses the **whole** store, the 750's prices included.
- Evidence: band file of 22 Dec (`data/indices/ind_ultra_nano_band.csv`): states eligible 468, priced 49, tracked 34.
  Of the 37 stocks DATA_CORRECTNESS:210 records as served BSE's close (23 Oct-4 Dec 2026), 36 are in the band, 31 of
  them `eligible` (so on the January list), none on today's Nano list (executed). 22 Dec log: "NSE check (S198 e):
  newest 21 days, 324 judged; held back 0" - after the switch about 80 (priced + tracked) remain judged.
  ```
  ids = collect_band(symbols + extras, ids, started, nse=nse)     # sync_screener.py:574
  ```
- When it bites: any night from 31 Dec on which Screener again serves BSE's close for list members. Up to 10
  outvoted: BSE closes enter Ultra Nano's ranks, Portfolio and freeze (basis NSE, S89). Over 10: the night's
  store is refused for every system, and the catch-up re-dispatches the full walk every slot (see -06).
  Launch-relevant: yes (live from the first Ultra Nano night).
- Prior: recorded only in `docs/archive/S198E_PLAN_2026-12-05.md:139-140` ("Follow-up for the owner's call, not
  built: from January the Ultra Nano members are fetched by the extras path, which has no per-stock NSE check, only
  the S92 vote"); not in TODO, HANDOVER "Found, not fixed" or DATA_CORRECTNESS §4/§5 (grepped: extras path, per-stock
  NSE check, S92 vote, band_check). New evidence: the 31 of 37 count above.
- Fix options:
  1. **Recommended (owner's call per the plan; record it in TODO first).** Read `band_nse_closes` before the main
     write and run `band_check` on the extras that are on the Ultra Nano list; a held stock keeps its stored rows
     tonight (as the band does). ~20-30 lines + test. Cost: the R2 read moves before the write (it is read nightly
     anyway). Gives up: a held member is carried on its last close (pipeline carry, at most 5).
  2. Lower the vote's reach instead: apply the vote per system so Ultra Nano outvotes do not refuse the 750's store.
     More code in reconcile; does not stop BSE closes under the limit.
  3. Accept and record it as a decided rule in DATA_CORRECTNESS §4 (zero code; the BSE-close risk stays).
- Not checked: how often Screener serves BSE's close outside the recorded episode; which of the 31 are SS-covered.

### U04_screener_prices-03  A walk cut short publishes a partial last session that the catch-up treats as current
- Severity: S2
- Confidence: Medium (mechanism executed; no partial walk in the last 25 runs)
- Where: `scripts/sync_screener.py:610-616`; `scripts/screener_catchup.py:65-78` (`store_last_session`), `94-109`
  (`decide`); ranking side `src/engine/pipeline.py:40, 261-295`
- What: when Screener stops the walk (403/429), the script keeps what arrived and returns 0 ("What arrived is kept; the
  rest is left for the next run"), and the store is published. `store_last_session` reads only the index maximum, so
  a store whose last row covers 10% of symbols counts as reaching the session; `decide` returns "none" (or "daily"),
  and nothing re-runs the walk before the next night's schedule. The ranking's coverage floor (1.00 of the best of the
  last 21 rows, at most 5 carried) then walks back to the previous session.
- Evidence (executed, synthetic store: 30 Dec covered for 10 of 100 symbols):
  ```
  store_last_session: 2026-12-30
  ('none', 'the store reaches 2026-12-30 and a daily sync has run since it was published: nothing to catch up')
  ```
  Frequency: 0 of 25 Screener runs (6-22 Dec) printed "the site asked us to stop"; Screener's limit is per address and
  short-window (DATA_CORRECTNESS:148), which a single runner at 1.2 s rarely reaches.
- When it bites: a partial walk on 30 Dec leaves the January book ranked at 29 Dec (or on carried prints) on the
  night its buy list must go live; on any other night the site ranks a session late for ~24 h. Launch-relevant: yes,
  low probability.
- Prior: none found (grepped: store_last_session, partial, asked us to stop, screener_run_complete).
- Fix options:
  1. **Recommended.** `store_last_session` returns the last date whose close coverage is at least ~95% of the
     previous row's (one extra column read: Close only). ~10 lines + test. A partial night is then "screener due" and
     the next slot (or outside clock) re-walks. Gives up: nothing material.
  2. Exit non-zero (after publishing) when `screener_run_complete == "no"` so the alert fires; the catch-up still
     does not re-run it unless 1 is done.
- Not checked: what Actions/model_plan shows when the signal session's row is partial (engine/UI unit).

### U04_screener_prices-04  Former-member NSE tail is dropped 120 days after a Screener series stops, silently re-opening S280 in replays
- Severity: S2
- Confidence: High (executed); impact Medium (no ledger holds an affected name today)
- Where: `scripts/sync_former_member_prices.py:159-181` (`fetch`), `202-228` (`refused`); consumers
  `src/engine/model_record.py:247, 268`, `scripts/update_track_record.py:488`, `src/ui/views/track_record_view.py:86-93`
- What: the rebuild rewrites the whole file and carries a Screener series on with NSE's closes only when it stopped
  within `TAIL_DAYS = 120` of the newest close:
  ```
  recent = pd.Timestamp(newest) - pd.Timedelta(days=TAIL_DAYS) if newest is not None else None
  stale = [s for s, k in source.items() if k == "screener" and newest is not None
           and recent <= out[s].dropna().index.max() < pd.Timestamp(newest)]
  ```
  The first rebuild after 120 days writes the column back ending at the last Screener print. `refused()` checks only
  names dropped and "Screener priced none", not a column that got shorter, so the committed tail is lost without a
  word. A replay that sells the leaver at the fill after it left then reads the last Screener close again: exactly the
  S280 error (PASHUPATI sold at 30 Nov 34.60 instead of 1 Dec 32.87, track_record_view.py:89-92).
- Evidence (executed, synthetic store; Screener stops 30 Dec, NSE goes on):
  ```
  2027-01-15 screener+nse | last 2027-01-15 | 31 Dec close: 100.826...
  2027-04-28 screener+nse | last 2027-04-28 | 31 Dec close: 100.826...
  2027-05-03 screener     | last 2026-12-30 | 31 Dec close: None
  ```
  Live: the 22 Dec run carried 4 names (BAYERCROP, ENNATURE, FAIRCHEMOR, TAJGVK; BAYERCROP's Screener series ends
  28 Sep 2026, so its tail goes at the first rebuild after ~26 Jan 2027). None of the 4 is in any committed ledger
  (`grep` of `data/track_record*.json`, `data/record_books.json`), so nothing moves today.
- When it bites: whenever a held stock leaves every list Screener walks (the 750/1000, the Ultra Nano list, the band
  from ₹800 Cr incl. tracked names) at a month-end, e.g. an Ultra Nano holding falling under ₹500 Cr. From S245 every
  such sale is priced from the tail, since the fill is the session after the list changes. 120 days on, Portfolio and
  Actions replays (`record_run`) and the parity replay read a different sale price; the parity gate may then refuse a
  later freeze. Launch-relevant: no (earliest late April 2027 for a 30 Dec leaver).
- Prior: S263 C-F1 (the tail itself), S280, C07-032 (fixed: `refused` for dropped names; this case is not covered).
  Grepped: TAIL_DAYS, former_member, C-F1.
- Fix options:
  1. **Recommended.** In the rebuild, when a column comes back shorter than the committed file's and the committed
     extra dates came from NSE, keep the committed values (`combine_first` with the old column). ~10 lines, no new
     reads; keeps the 120-day read bound.
  2. Add to `refused()`: refuse when a needed column would end earlier than in the committed file (cheap guard; turns
     the loss into a kept file + warning).
  3. Drop the 120-day filter for names the membership still needs (cost: reading NSE daily files back months).
- Not checked: whether the parity tolerance would absorb a one-day move for one of 20 names.

### U04_screener_prices-05  The 22:30 IST settle is judged when the walk ends, not when the closes were fetched
- Severity: S2
- Confidence: High for the mechanism (executed); Low for the size (Screener's pre-22:30 vs final close not measured)
- Where: `scripts/sync_screener.py:433, 547` (call), `50-62` (`_drop_unsettled`); `src/core/market_time.py:218-231`;
  `src/loaders/screener_loader.py:285`
- What: `frame, dropped = _drop_unsettled(frame)` passes no `now`, so today's row is kept if the **walk ends** after
  22:30 IST, although the symbols early in the walk were fetched before 22:30. A walk takes ~52 min, so any run
  started between ~21:38 and 22:30 IST keeps pre-settle values for the symbols fetched before 22:30, which is what S252
  dated the rule to prevent. The docstring's reason is also wrong: "A kept row is never overwritten" - the store
  merge is `fresh.combine_first(previous)` and the nightly window is 365 days, so the next night overwrites it; the
  error lasts one night (and that night's ranks and published store).
- Evidence (executed):
  ```
  walk starts 21:50 IST, judged then : ['2026-12-30']
  same walk judged at its end 22:42 : []
  merge_into_store night 1 kept 30 Dec = 101.0; night 2 Screener serves 99.0 -> store holds 99.0
  ```
  Runner clocks are UTC (22 Dec log: run created 19:53:31Z prints "[2026-12-22 20:46:57] Screener sync done"), so the
  naive `started` at line 433 must not be passed as `now` (`_ist` reads a naive time as IST). Frequency: 0 of 25 runs
  (6-22 Dec) started in the window; the 30/31 Dec dispatches at 22:35 IST are after it.
- When it bites: a run started by GitHub's late schedule or by a catch-up slot (store missing D-1) at ~21:40-22:30
  IST. Launch-relevant: only if such a run happens on 30/31 Dec before the 22:35 dispatch (its daily sync publishes
  first; the 22:35 run then overwrites).
- Prior: C12-033 (fixed: the bootstrap copy's drift; this call site's `now` not covered). Grepped: _drop_unsettled,
  DOWNLOAD_SETTLES, intraday trap.
- Fix options:
  1. **Recommended.** Take `started_ist = datetime.now(INDIA_TZ)` at run start and call
     `_drop_unsettled(frame, now=started_ist)`; correct the docstring and the test docstring
     (`test_screener_store_accumulates.py:209-214`). 2-5 lines + test. Gives up: a run straddling 22:30 leaves today's
     bar to the next slot.
  2. Record per-symbol fetch times and drop today only for symbols fetched before 22:30. Exact, ~25 lines.
- Not checked: whether Screener's value between ~16:00 and 22:30 ever differs from its settled close.

### U04_screener_prices-06  The catch-up re-walks Screener every slot while the store's publication is refused
- Severity: S3
- Confidence: High (by reading; no such episode in the logs read)
- Where: `scripts/screener_catchup.py:94-109`; `.github/workflows/screener_catchup.yml:40-41, 85-95`;
  `screener_sync.yml:218-224`
- What: `decide` looks only at the published store's last date; a recent failed Screener run counts only in the
  `assumed` (holiday) case. When the sync's store is refused (outvote > 10, ranking check, fewer rows), the store
  stays behind and every slot (7 + 1 GitHub slots, 3 outside-clock slots once deployed) dispatches another ~52-minute
  walk of ~1,560 symbols until the cause goes away. `data_catchup.py` re-dispatches a failing writer the same way.
- Evidence: `if store_last is None or store_last < target: ... return "screener", ...` with no failure count; the
  workflow checks only queued/in-progress runs (`screener_catchup.yml:89`). Bound: up to ~11 runs x ~52 min = ~9.5 h of
  runner time a day and 11x the nightly Screener requests, which risks Screener's per-address limit for the real walk.
- When it bites: any multi-day refusal, e.g. the BSE-close episode of -02 (lasted 6 weeks in Oct-Dec 2026).
  Launch-relevant: indirectly (it follows -02).
- Prior: none found (grepped: screener_catchup, decide, re-dispatch).
- Fix options:
  1. **Recommended.** Cap dispatches per target session: pass the count of bot-dispatched Screener runs since the
     target settled; after 2 failed ones return "none" with the reason (the 02:07 issue names it). ~15 lines + test.
  2. Back off by time since the last failed run (e.g. 6 h). Same size.

### U04_screener_prices-07  A second daily sync each night commits only timestamps, drops the site's caches and rebuilds the app pack
- Severity: S3
- Confidence: High (run list and commits read)
- Where: `.github/workflows/daily_sync.yml:29, 50-52` (schedule `30 17 * * 1-5` plus `workflow_run`), `476-488`;
  `src/loaders/app_pack.py:55` (`data/indices_sync_meta.json` in the pack); `app.py:221-253` (drop on pull / new pack)
- What: both the chained run and the 23:00 IST scheduled run execute in full most nights. The second finds nothing new
  but rewrites `data/indices_sync_meta.json` timestamps, so it makes a data commit, which the app sees as a new
  revision (every cache dropped), and `app_pack.yml` publishes a new pack (another drop trigger).
- Evidence: 22 Dec: chained run 51166448468 (20:50Z) and scheduled run 51183834701 (22:14:41-22:20:52Z, ~6 min);
  HEAD 0667d53 (22:20:41Z) changes only `data/indices_sync_meta.json` (15/15 lines, timestamps). 10 of 19 daily-sync
  data commits since 15 Dec changed only that file. Each such run also starts `app_pack.yml` and
  `canonical_parity.yml` (~1 min each); `nse_long_prices.yml` already skips it.
- When it bites: nightly: ~8 runner-minutes, one commit, one pack and one full cache drop on the site (S304
  measured 25.7 s / 17.3 s first visits after a night's commit), compounded by -08. Launch-relevant: no.
- Prior: none found (grepped: indices_sync_meta, duplicate, schedule). S304 (load times) is related.
- Fix options:
  1. **Recommended.** First step of a scheduled run: exit early when a daily sync succeeded after the store's
     publication (the check `screener_catchup` already does). ~10 lines of YAML. Keeps the slot as the backup when
     the Screener chain never ran.
  2. Do not rewrite `indices_sync_meta.json` when only times change (`scripts/sync_data.py`, other unit).

### U04_screener_prices-08  The S304 disk copy keeps 2 frames for 3-4 systems, so cyclic visits never hit; failed writes leave .part files
- Severity: S3
- Confidence: High (executed)
- Where: `src/core/disk_memo.py:28` (`KEEP = 2`), `93-125` (`get`), `128-137` (`clear`); `src/loaders/shared_prices.py:107-133`
- What: one memo name (`resolved_prices`) serves every system, each with its own key; eviction keeps the two newest by
  mtime. With 750, Nano, 1000 (and Combined until January) visited after each cache drop, LRU with 2 slots thrashes:
  each system's first visit rebuilds (~6.9 s, S304), so S304 A's saving is lost whenever three systems are used
  between drops. Separately, a write that fails (disk full, process killed) leaves its `.part` file, which neither
  eviction nor `clear()` removes (they glob `*.pkl`).
- Evidence (executed, `APP_DISK_MEMO_DIR` in the work dir):
  ```
  visits 750, nano, 1000; cache drop; visits 750, nano, 1000
  builds: ['750', 'nano', '1000', '750', 'nano', '1000']     left: ['key-1000.pkl', 'key-nano.pkl']
  failed write (ENOSPC after 10 MB): [('key-750.5519.140379653101376.part', 10000000)]
  clear() removed: 0 left: ['key-750.5519.140379653101376.part']
  ```
- When it bites: every cache drop (each data commit and new pack, see -07) on days more than two systems are viewed.
  Launch-relevant: no (speed).
- Prior: S304 A (done criterion met for one system on 17 Dec); C01-017 (fixed, a different defect). Grepped:
  disk_memo, KEEP, resolved_prices_disk.
- Fix options:
  1. **Recommended.** `KEEP` per name, 4 for `resolved_prices` (one per system); 2-line change. Cost: two more
     pickles on the instance's temp disk (size not measured).
  2. In `get`'s `except`, `tmp.unlink(missing_ok=True)`; in eviction and `clear`, also remove `*.part` older than an
     hour. ~5 lines.
- Not checked: pickle sizes on the live instance; Streamlit Cloud's temp-disk quota.

### U04_screener_prices-09  A failed release/R2 upload skips the whole data/ commit
- Severity: Note
- Confidence: High (by reading); 100 of 100 daily-sync runs since 11 Nov succeeded
- Where: `.github/workflows/daily_sync.yml:321` (release), `359-368` (`set -euo pipefail`, R2), `407-465` (actions,
  ticker changes, membership, Total Market, former members), `476-488` (commit, no `if: always()`)
- What: the commit of `data/` (lists, membership, Nano list, benchmarks, former members) and the five steps that build
  part of it run only if both uploads succeeded. A transient upload failure turns the night red and nothing is
  committed, although nothing committed depends on the upload; the catch-up re-dispatches within ~3 h.
- When it bites: R2 or the GitHub release API failing on 30 Dec delays the January list's commit by a catch-up cycle.
- Prior: none found (grepped: "Commit and Push", if: always, daily_sync.yml).
- Fix options: 1. **Recommended.** `if: always()` on the build steps from line 407 and on the commit (the
  ledger-vs-R2 step that follows still fails the run). 2. Move the commit before the two publishes.

## 3. Cross-unit leads
- `src/engine/pipeline.py:261-295`: the carry rule is all-or-nothing above 5 missing symbols. Illiquid Ultra Nano
  holding companies (KICL, MAHSCOOTER, NSIL, PILANIINVS, TVSHLTD had no close on 30 Oct 2026, DATA_CORRECTNESS §5 /
  S198_MEASURE, which says the engine's handling "was not checked") could make the 30 Dec Nano ranking walk back to
  29 Dec if more than 5 members do not trade that day.
- Freeze (`scripts/update_track_record.py`, `freeze_bundle.py`): whether the January book frozen 1-5 Jan is recomputed
  from the store then on file or must equal what Actions showed on 31 Dec (decides how bad -01/-03 can get; S185
  refuses a moved book).
- `.github/workflows/daily_sync.yml:199` vs `262/270`: the 30 Dec list is written before "Fill in missing sectors" and
  "NSE sectors for list stocks without one" run; on 22 Dec, 39 of 468 band-eligible stocks had no TradingView row and
  40 no NSE classification row. Check who reads the list's `Industry` column for the January book.
- `scripts/sync_data.py`: writes `data/indices_sync_meta.json` on every run even when no index changed (root of -07).
- `scripts/precompute_systems.py` / `daily_sync.yml:301`: confirm Combined stops being ranked nightly after its
  retirement (cost only).

## 4. What is solid
- `shared_prices.disk_key`: every watched file hashed by content plus code and library versions; `_unchanged`
  re-check keeps a frame built during an input change off disk. The in-memory key's known limits are in S304 notes.
- `extra_universe.membership_day` / `ultra_nano_rule` / `effective_from` for December 2026: right on every held/today
  combination executed, when the 30 Dec caps are in R2.
- `screener_loader.merge_into_store`: atomic write, shrink guard, `StoreUnreadable` refusal, rebase before merge.
- `price_source.fill_weekly_from_nse` ratio splice (basis cancels, 2% tolerance, 95% coverage floor) and
  `daily_history_store`'s full-content contract.
- `screener_catchup.decide` for the normal and holiday (`assumed`) cases (13 tests pass).
