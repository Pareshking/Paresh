# U06_index_membership: index membership, breadth, benchmarks, classification

Reviewer U06, 23 Dec 2026, HEAD 0667d53 (22 Dec). Read-only; nothing in the repo was written (`git status` clean after
every run). Executed checks are in `scratch:work/U06_index_membership/`
(`t1_two_writers.py`, `t2_same_day.py`, `notes.md`). GitHub was read through the REST API only (commit times, issue #541).

## 1. Coverage

| file | lines | read | diff since 20701ae reviewed |
|---|---|---|---|
| .github/workflows/nse-index-membership-rebuild.yml | 48 | 1-48 | +2/-2 |
| .github/workflows/nse_classification.yml | 63 | 1-63 | +5/-25 |
| .github/workflows/nse_indices.yml | 112 | 1-112 | +38/-21 |
| .github/workflows/nse_reference_sync.yml | 85 | 1-85 | +27/-25 |
| nse_index_rebuild/.gitignore | 4 | 1-4 | 0 |
| nse_index_rebuild/blind_review_compare.py | 34 | outputs grepped only (one-off; writes nothing a job reads) | 0 |
| nse_index_rebuild/common.py | 53 | 1-53 | +53 |
| nse_index_rebuild/cross_check.py | 29 | outputs grepped only (one-off) | +5/-12 |
| nse_index_rebuild/crosscheck_inclexcl.py | 158 | outputs grepped only (CI check; writes nse_index_rebuild/reference only) | 0 |
| nse_index_rebuild/export_pit.py | 83 | 1-20, outputs (writes git-ignored pit_export.csv) | +9/-10 |
| nse_index_rebuild/freeze_history.py | 114 | 1-114, executed `--check` (passes) | 0 |
| nse_index_rebuild/gaps.py | 13 | outputs grepped only | 0 |
| nse_index_rebuild/gate_check.py | 37 | outputs grepped only (writes gate_status.json) | +16/-3 |
| nse_index_rebuild/merge_into_history.py | 94 | 1-80 (the merge; one-off) | +3/-13 |
| nse_index_rebuild/ocr_pdf.py | 25 | outputs grepped only | 0 |
| nse_index_rebuild/parse_events.py | 148 | outputs grepped only (CI step; writes events_raw.csv) | +2/-2 |
| nse_index_rebuild/reverse2.py | 83 | outputs grepped only (CI step) | +1/-1 |
| nse_index_rebuild/trace.py | 20 | outputs grepped only | 0 |
| nse_index_rebuild/validate_history.py | 37 | 1-37, executed (384 states, 0 mismatches) | +3/-12 |
| nse_index_rebuild/wayback_check.py | 62 | outputs grepped only (one-off, archive.org) | +4/-11 |
| scripts/build_benchmark_indices.py | 198 | 1-198 | +55/-13 |
| scripts/build_benchmarks.py | 404 | 1-404 | +127/-26 |
| scripts/build_breadth_history.py | 170 | 1-170 | +21/-13 |
| scripts/build_classification_history.py | 118 | 1-118 | +13/-7 |
| scripts/build_membership_history.py | 235 | 1-235, executed (t1) | +66/-27 |
| scripts/check_index_anchor.py | 128 | 1-128 | +13/-6 |
| scripts/check_nifty500_against_wayback.py | 146 | outputs grepped only (one-off CLI, no job runs it) | 0 |
| scripts/classify_missing.py | 248 | 1-248 | +33/-9 |
| scripts/collect_nse_indices.py | 265 | 1-265 | +117/-6 |
| scripts/export_nse_indices_compact.py | 50 | 1-50 | +11/-1 |
| scripts/extend_membership_from_notices.py | 349 | outputs grepped only (one-off CLI, no job runs it) | +25/-1 |
| scripts/index_symbol_map.py | 184 | not read beyond outputs (library/CLI; no job or page runs it) | +8/-10 |
| scripts/nifty1000_notices.py | 201 | 1-201, executed `--check` | +40/-10 |
| scripts/nse_classification.py | 413 | 1-413 | +80/-7 |
| scripts/parse_index_notices.py | 121 | 1-121 | +24/-4 |
| scripts/sync_fo_symbols.py | 73 | 1-73 | +4/-1 |
| scripts/sync_nse_reference.py | 264 | 1-60 and every def/raise/write (structure) | +46/-4 |
| scripts/update_membership_history.py | 270 | 1-270, executed (t1, t2) | +167/-9 |
| src/core/membership_history.py | 70 | 1-70 | -41 |
| src/engine/breadth.py | 302 | 1-302 | +77/-38 |
| src/engine/dashboard_insights.py | 595 | 1-595 | +51/-118 |
| src/engine/indices_page.py | 357 | 1-357 | +48/-22 |
| src/engine/market_questions.py | 790 | 1-790 | +74/-53 |
| src/engine/nifty1000_backfill.py | 104 | 1-104 | 0 |
| src/engine/peer_index.py | 173 | 1-173 | +97/-24 |
| src/engine/pit_breadth.py | 99 | 1-99 | +7/-3 |
| src/engine/sector_breadth.py | 140 | 1-140 | +41/-26 |
| src/engine/sectors_page.py | 375 | 1-375 | +28/-16 |
| src/loaders/benchmark_indices.py | 175 | 1-175 | +5/-12 |
| src/loaders/indices_loader.py | 651 | 1-651 | +166/-63 |
| src/loaders/nse_classification.py | 209 | 1-209 | +9/-10 |
| src/loaders/nse_indices.py | 496 | 1-496 | +140/-7 |
| src/loaders/tv_loader.py | 141 | 1-141 | +67/-13 |

Not read in full, and why: the one-off rebuild tools (the brief asks only what affects data a job or the app reads;
their outputs were grepped, and the two CI checks that guard `data/membership_history.json` were read and run),
`scripts/index_symbol_map.py`, `extend_membership_from_notices.py`, `check_nifty500_against_wayback.py` (hand-run
CLIs, no workflow calls them), and the body of `sync_nse_reference.py` past its guards (read its refusal rules and
writes only). Callers/callees read for context: `src/engine/membership.py`, `systems.membership_for`,
`index_universe._stored/index_history`, `rebalance_calendar.member_day`, `backtester._index_mask`,
`model_plan.off_list_sells`, `model_record.record_cap/_record_lists`, `backtest_page.industry_map`,
`scripts/sync_data.run_daily_sync`, `daily_sync.yml` step order, `ranking_store.matches`.

## 2. Findings

### U06-01  The Nifty 1000 list has not followed NSE's own notice for 12 days; the January Nifty 1000 and Ultra Nano lists inherit it
- Severity: S2
- Confidence: High that our list and NSE's notice disagree and that the warning has gone unanswered since 11 Dec;
  Medium on which is right (the notice PDF was not re-read: NSE may not be called from here).
- Where: `scripts/update_membership_history.py:170-223` (records whatever `data/indices/ind_nifty1000_list.csv` holds);
  `src/loaders/indices_loader.py:213-241` (`_sync_recorded_indices`, the download); `scripts/nifty1000_notices.py:161-172`
  (the check that sees it); readers: `systems.membership_for("1000")` (`systems.py:185-189`),
  `extra_universe_loader.nifty_1000_members` and `scripts/build_extra_universe.py:115` (Ultra Nano's "outside the Nifty 1000").
- What: NSE's notice `ind_prs03122026_1.pdf` ("Replacement in indices w.e.f. December 11, 2026"; our ledger reads its
  own "Nifty 1000" table: included MPIMANIPAL, excluded HINDWAREAP). Our history and NSE's niftyindices CSV both still
  hold HINDWAREAP and lack MPIMANIPAL on 22 Dec. NSE's Nifty 1000 CSV appears not to be maintained day to day:
  it never carried HEGRAPHITE (in the Total Market's CSV and our 750 history 27 Nov-5 Dec, though the 1000 is the 750
  plus 250), does not carry the Total Market's DUMMYINXGN row, and `data/indices/ind_nifty1000_list.csv` has not changed
  in any commit since the shallow root (1 Dec) while the Total Market's changed on 4, 7 and 12 Dec. The owner's S197
  rule makes the CSV the source and the notices a cross-check; the cross-check has flagged it every day and nothing
  acts on it.
- Evidence (executed):
  ```
  $ python scripts/nifty1000_notices.py --check
  ::warning::ind_prs03122026_1.pdf includes MPIMANIPAL from 2026-12-11; the history does not hold it
  ::warning::ind_prs03122026_1.pdf excludes HINDWAREAP from 2026-12-11; the history still holds it
  ```
  `anchor_checks.jsonl`, 22 Dec: `nifty_1000 history 1000, niftyindices 1000, agrees: true` (both hold HINDWAREAP).
  Issue #541 ("Scheduled workflow warning: NSE reference feeds sync") carries the two lines on 20, 21 and 22 Dec among
  routine warnings (holiday list, corporate actions). `git log -- data/indices/ind_nifty1000_list.csv`: one commit
  (b7f15945, 1 Dec). Total Market vs Nifty 1000 by `members_on`: 28 Nov, TM-1000 = {HEGRAPHITE}.
  `data/reference/nse/equity_l.csv`: MPIMANIPAL listed 17-SEP-2026 (about 70 sessions by 30 Dec, over the 63 a stock
  needs to be ranked). `data/indices/ind_ultra_nano_band.csv:83`: `MPIMANIPAL,EQ,6686.4,eligible,2026-12-22`.
- When it bites: the January books (signal 30 Dec). The Nifty 1000 system ranks HINDWAREAP and not MPIMANIPAL; Ultra
  Nano (key `nano`, "outside the Nifty 1000") ranks MPIMANIPAL, which NSE's notice puts inside the 1000, and drops
  HINDWAREAP. Whether either reaches a top-20 book was not measured (MPIMANIPAL has no closes in the local cache).
  Beyond January: every NSE replacement in the 1000's other 250, and the March 2027 review, reach our record only if
  NSE refreshes this CSV. Launch-relevant: yes (both systems' lists on 30 Dec).
- Prior: none found (grepped ALL_FINDINGS, HANDOVER, TODO, DATA_CORRECTNESS for MPIMANIPAL, HINDWAREAP,
  ind_prs03122026, nifty1000_notices). S196/S197 rows say the history agrees; it no longer does with the notices.
- Fix options:
  1. (recommended, before 30 Dec) The owner decides from the notice: if it stands, record the change with its evidence
     (an entry like `membership_accepted.json`, or `not_carried`-style notice rows for the 1000), and make
     `nifty1000_notices.py` apply a `mentions: true` notice's table once its effective date is GRACE_DAYS past and the
     CSV still disagrees, saying so. About 40 lines plus a test; gives up "the CSV alone" (S197) for the 1000 only.
  2. Build the 1000 as NSE defines it: the 750 history on each date plus the CSV's other names, with the notices'
     exclusions applied. Removes the HEGRAPHITE-type gap too; about 30 lines; a reconstruction rule, owner's call.
  3. Minimum: turn a due notice the history lacks for more than GRACE_DAYS into an `::error::` on a red run, so it is
     not one line among routine warnings. 5 lines.
- Not checked: the notice text itself (NSE not called); MPIMANIPAL's and HINDWAREAP's January ranks.

### U06-02  From the January book the record ranks on the list of the 1st, but the list it reads is dated by the night it was downloaded: a change NSE posts on the fill night moves the book after it was bought
- Severity: S2 (launch exposure needs an NSE change effective 31 Dec or 1 Jan; near-certain exposure at the April and
  October 2027 reviews)
- Confidence: Medium (mechanism certain from code and history; NSE's posting time against the 30 Dec run not known)
- Where: `src/engine/rebalance_calendar.py:106-117` (`member_day`: the book month's 1st when `last_session_fill`);
  `backtester._index_mask` (`members_on(membership, member_day, canonical=True)`), `model_plan.off_list_sells`
  (Actions' sells read the same); dates written by `scripts/update_membership_history.py:165` (`observed = india_today()`)
  and `build_membership_history.py:162` (`take(ist_today(), ...)`).
- What: `member_day`'s docstring: "NSE announces index changes about four weeks before they take effect, so the list
  the book will hold under is public on the signal day." It is public in NSE's notices, which no ranking reads; what
  the record reads is the history built from NSE's CSV, which flips only on the eve of the effective date, and each
  change is dated by the IST night the sync saw it. So on the signal night the record's January book is ranked on
  the history to 30 Dec, and every replay after the fill night ranks it on the history to 1 Jan. A change NSE posts
  after the 30 Dec run (effective 31 Dec) or on the 31 Dec night (effective 1 Jan) is in the replay's January book and
  not in the book Actions showed and the owner bought. The S185 store happens at the February freeze, so the replay's
  book is what gets frozen; nothing refuses.
  NSE's semi-annual reviews take effect on the month's last session, which from January is the S245 fill day, so the
  CSV flips on the S245 signal night itself.
- Evidence (executed): review dates in the history against NSE's calendar
  (`rebalance_calendar.month_sessions`): 2025-03-28, 2025-09-30, 2026-03-30, 2026-09-30 each = the month's last session
  (`review==last True` for all four; earlier years read the same by weekday). Commit times (GitHub API) show when the
  CSV flipped relative to our runs: Sept 2026 review in 3235a6c8 at 2026-09-29T21:32Z (03:02 IST on the effective day);
  IGLSPIRITS exit w.e.f. Mon 16 Nov in 83dabffe at 04:15 IST Sat 14 Nov; ENNATURE w.e.f. 17 Nov in b0c67d65 at 06:26 IST
  17 Nov; HEGRAPHITE exit w.e.f. Mon 7 Dec in 7e5ed280 at 01:55 IST Sat 5 Dec. Every nightly run in that record
  committed between 01:55 and 06:37 IST; the 30 Dec run is dispatched at 22:35 IST, earlier than any of them, so
  whether NSE has posted a 31 Dec change by then is untested. Two of the four month-ends Sep-Dec 2026 had a change
  dated on the month's last session (30 Sep, 53 names; 30 Oct, TRIVENIPT).
- When it bites: January: a Total Market or Nifty 1000 change effective 31 Dec or 1 Jan touching a name at or near the
  top 20. The ledger lists `ind_prs11122026.pdf` "Revision in criteria and replacements in indices", effective
  2026-12-31, `mentions: false` for the Nifty 1000 only; a Total Market replacement by a name already in the 1000 would
  read exactly so. April 2027: the March review (about 55 Total Market names, joiners skewed to recent winners) takes
  effect on the fill day; if NSE posts after the signal run, the April book recorded differs from the one bought.
  Launch-relevant: yes, conditionally.
- Prior: none found (grepped member_day, "four weeks", S245 rows). U01's lead (rank_history reads the signal day's
  list) and the S245 fill-month findings are different defects.
- Fix options:
  1. (recommended) Pin the list the signal run ranked on: write each system's members for the book month at the
     signal (beside the S185 bundle, e.g. `data/record_members.json`), and have `_member_day`/`_index_mask` read it for
     books that have one. About 60-100 lines plus tests; the record then equals what Actions showed; a change NSE posts
     later reaches the next book.
  2. `member_day` = the signal day for S245 books (1 line; January is not frozen, so no forward-dating). Gives up
     S245's intent: at a review the book could buy a name that leaves on the fill day.
  3. Minimum for 30 Dec: read the notices ledger at the signal run and print an `::error::` naming any Total Market or
     Nifty 1000 change effective on the fill day or the 1st (about 20 lines on `parse_index_notices`), so the owner
     knows the book can move.
- Not checked: `ind_prs11122026.pdf`'s tables (read it before 30 Dec); NSE's posting time for the CSV.

### U06-03  The 750's track record reads the copy of the Total Market timeline that none of the membership guards protect
- Severity: S3 (latent; no difference today)
- Confidence: High (executed)
- Where: `systems.py:180-184` (`membership_for("750")` returns the whole file; `members_on` reads its top-level
  `baseline`/`changes`); top-level keys written by `scripts/build_membership_history.py` (daily_sync step "Record index
  membership", `daily_sync.yml:442-443`); `indices.nifty_total_market` written by `update_membership_history.py`
  (step at `daily_sync.yml:290-295`).
- What: two writers keep two copies of the Total Market timeline. The nested copy has the S295 bound (20%, 150
  names), `held_back`, the `membership_accepted.json` acceptance path, the freeze hash (`freeze_history.frozen_view`
  reads `history["indices"]` only), `validate_history.py`, the anchor check and `test_membership_matches_nse_lists`.
  The flat copy, which the 750's record, Actions' sells and Portfolio read, has only the C10-030 15% refusal and none
  of the rest. `merge_into_history.py`'s docstring states the two "stay identical"; nothing checks it.
- Evidence (executed): flat and nested agree today on every date (0 differing dates). `t1_two_writers.py`: a swap of
  113, 120 or 150 names is recorded by the nested writer and refused by the flat one ("adds 113 and removes 113 of 750
  members (15%, more than 15%)"). In-memory check: a change appended to the nested copy only →
  `membership_for('750')` does not hold it, `index_history('nifty_total_market')` does.
- When it bites: a Total Market change over 112 names (largest on file 59), or any held-back change a person accepts
  through `membership_accepted.json` (S295's documented path): the nested copy records it; the CSV keeps the new list,
  so tonight's ranking uses it; the flat copy refuses it every night ("Membership history was NOT recorded today")
  until someone runs `--force`, and the 750's record ranks on the old list meanwhile. Launch-relevant: no.
- Prior: C10-030 and C07-037 (each added one of the two bounds); S295. Not reported as a divergence.
- Fix options: (recommended) one writer: `update_membership_history.py` copies `indices.nifty_total_market` to the
  top-level keys after recording, and `build_membership_history.py` drops its own nightly append (about 10 lines, and a
  test that the two are equal). Or point `membership_for("750")` at `index_history("nifty_total_market")` (1 line,
  but every reader of the flat keys must be checked).
- Not checked: other readers of the top-level keys outside `systems.py` and `index_universe.all_ever_members`.

### U06-04  A held-back Total Market list is still ranked that night: the 750's precompute runs before the list is put back
- Severity: S3
- Confidence: High (by reading the step order)
- Where: `daily_sync.yml:290-295` (`python scripts/sync_data.py` then `python scripts/update_membership_history.py`);
  `scripts/sync_data.py:277` (`universe_df = fetch_indices_data(["NIFTY TOTAL MARKET"], prefer_local=False)`) and
  `:453` (`_precompute_rankings(symbols, universe_df, ...)`); `update_membership_history.py:212` (`put_back`).
- What: S295's rule ("A held-back change keeps the history and today's ranking on the list before it", DATA_CORRECTNESS
  §4) holds for the app, which reads the restored CSV and rejects the table (`ranking_store.matches`: "universe
  differs") and ranks live, but `rankings.parquet` is ranked on the refused list and published to the release and to
  R2 `snapshots/rankings` (immutable) before the put-back takes effect. Steps 3-4 of `run_daily_sync` (TradingView
  reconcile, market caps) also read the refused list.
- When it bites: any night S295 refuses the Total Market: a slow cold start for every app session that night (the live
  ranking, about 30 s of an 89 s cold start, per the comment at `sync_data.py:442-445`), and an R2 snapshot of a ranking on a list the history refused.
- Prior: S295 (the put-back); none on the order.
- Fix options: (recommended) call `update_membership_history.main()` inside `run_daily_sync` between steps 1 and 2 and
  reload `universe_df` after it (about 8 lines); or move the precompute after it in the workflow.
- Not checked: other readers of the R2 ranking snapshot by date.

### U06-05  Two runs on one IST date can record a stock as out of the index on a day it was in
- Severity: Note
- Confidence: High (executed)
- Where: `update_membership_history.py:214-220` (a second run the same IST date unions into the day's event);
  `membership.py:209-214` (`members |= added; members -= removed`).
- Evidence: `t2_same_day.py`: run 1 sees X missing, run 2 (same date) sees X back → event `{'added': ['X'],
  'removed': ['X']}`; `members_on(..., 2026-12-30)` = {A, B} though both lists that day held X; the next night re-adds X.
- When it bites: a catch-up or hand run on the night of a transient short list. Rare; on 30/31 Dec two runs a night
  are planned (scheduled task plus GitHub's own). Fix: on a same-date merge, replace the event with the net change
  from the state before it (5 lines).

### U06-06  `nifty1000_notices.py` takes the first "w.e.f." date in a notice's body, which is not always the notice's
- Severity: Note
- Confidence: High (from the committed ledger)
- Where: `nifty1000_notices.py:75-76` (`eff[0]`), `parse_index_notices.effective_dates`.
- Evidence: ledger rows "Exclusion of IGL Spirits Ltd. w.e.f. November 16, 2026" → `effective: 2026-09-02`;
  "Exclusion of HEG Ltd. ... w.e.f. December 07, 2026" → `2026-09-07`. Harmless while they do not name the 1000; a
  single-company notice that does would be checked against a date months off (GRACE_DAYS 7), giving false alarms in
  the check U06-01 relies on. Fix: prefer the date in the notice's title (the listing gives it), 3 lines.

### U06-07  The benchmark files can fall up to three sessions behind with no warning
- Severity: S3 (feeds the known "freeze skips a month on a lagging benchmark"; not re-reported)
- Confidence: Medium (by reading)
- Where: `scripts/build_benchmarks.py:122` (`log(f"NSE refused ({exc}); stopping ...")`, `log=print`), `:124-126`
  (any other error printed by type), `:389-390` (`print(f"Screener top-up skipped: ...")`); audit threshold
  `STALE_SESSIONS = 3` (`:247`, warns only when more than 3 sessions behind).
- What: when NSE refuses the bundle (it refused runners 3-4 Dec, S268) and Screener's chart call raises, the run writes
  no new row and prints plain lines, not `::warning::`, so the green-run alert does not see it; the audit is silent until
  the fourth session. On 1-5 Jan that is exactly the window the freeze needs 31 Dec's Nifty 500 close.
- Fix: print both as `::warning::` naming the last row's date, and in the first five days of a month warn when the
  previous month's last session is missing (5 lines).
- Not checked: how the S268 fallback (curl_cffi/Chrome) applies to `nse_bundle.fetch_bundle` in this job.

### U06-08  Ultra Nano's January sector cap: 40 of 468 eligible names have no NSE sector, 39 of them no TradingView row either
- Severity: Note (decided rules; measured for the owner)
- Confidence: High (executed on `data/indices/ind_ultra_nano_band.csv`, 22 Dec)
- Where: `model_record.record_cap:99-121` (`nse = {s: sectors[s.upper()] if s in known else now.get(s, "Other")}`);
  `backtest_page.industry_map:84-85` (a name nothing places is `Unlabelled · SYM`, its own group).
- What: such a name is never held to the 40% cap (its own group). The nightly `nse_classification.py --lists-missing
  --limit 60` will ask them on 30 Dec once the January list is written (40 < 60), so most may be filled before the
  ranking. NSE sector labels carry no dates (unlike TradingView's, `tv_loader.labels_as_of`), so a sector found for
  one of them after 30 Dec moves it into a group in every later replay of January; measured churn is small (0 sector
  changes in `nse_classification.csv` between 1 Dec, 5 Dec and HEAD; 7 rows added).
  Missing now: AGL, ARDEE, ARMEE, ATOMBERG, BAJAJNIV, BELDING, BLSPOLY, BLUECLOUDS, DEEPA, ENCUBE, ... (40).
- Suggestion: date NSE-sector additions as `tv_loader.record_changes` does, so the January replay reads the 30 Dec
  labels (about 20 lines). Owner to weigh against the low churn.

## 3. Cross-unit leads
- `scripts/sync_data.py:453` with `daily_sync.yml:290-295`: step order (U06-04); belongs to the daily-sync unit too.
- `src/engine/systems.py:180-189`: `membership_for("1000")` reads the CSV-only Nifty 1000 history, while the 1000
  system's live universe (`extra_universe_loader.system_universe`) adds the 750's rows; the two differ whenever the
  CSV lags the 750 (HEGRAPHITE 27 Nov-5 Dec). Unit owning systems/extra_universe.
- `src/engine/market_questions.py:410-413` / `:450-452`: `ten_month_gap` treats a month as unfinished while its last
  session is before the calendar month end (e.g. on Fri 30 Oct, with 31 Oct a Saturday, it reads September's month-end).
  Display only ("At the 30 Sep month-end it read ..."); low value.
- `scripts/collect_nse_indices.py:231-248`: a re-read short session whose close NSE restated by more than a paisa makes
  `ni.merge` refuse the whole night, every night, until a person acts (no case seen; S269 found equal closes).

## 4. What is solid
- `nse_indices.py` / `collect_nse_indices.py` implement DATA_CORRECTNESS §5's file rules as written: three date forms
  checked against the session, every calendar day asked, expected-session gaps refused, short sessions re-read over
  ten sessions with stored closes immutable, derived rows idempotent.
- `indices_loader._list_problem` (90% of the replaced file, row floors) and S295's bound/held-back/put-back logic
  behave as documented for the nested history; the rebuild's CI checks pass on HEAD.
- `build_benchmarks.settled_only` and `build_benchmark_indices.complete_only` drop unsettled Screener rows on every
  run; NSE rows win; `write_guarded` refuses a run that loses a stored date.
- Breadth (`pit_breadth.member_mask`, `build_breadth_history`) counts members of each date, leavers included; windows
  use `peer_index.on_or_before` and the 365-day `rolling_year`; small counts are blanked by `_enough`.
- `tv_loader.labels_as_of` and `classify_missing`'s dated changes are point in time as described.
