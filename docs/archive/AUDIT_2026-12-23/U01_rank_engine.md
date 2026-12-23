# U01 rank engine: audit report

Reviewer U01_rank_engine. Repository `/home/user/Paresh` at 0667d53 (22 Dec 2026), read-only. Scratch scripts are in
`scratch:work/U01_rank_engine/` (e1 to e8). Every script was run from the repo
root with `PYTHONDONTWRITEBYTECODE=1`. `git status --short` was empty before and after, so nothing was written into
the repo. No test files were run.

Findings: S1 0, S2 2, S3 2, Note 1.

## 1. Coverage

Every file was read in full. The diff column is `git diff --numstat 20701ae..HEAD`. Every hunk in it was read.

| File | Lines | Read | Diff since 20701ae |
|---|---|---|---|
| .github/workflows/momentum_health.yml | 51 | read 1-51 | +13/-15 |
| scripts/audit_baseline.py | 342 | read 1-342 | +102/-18 |
| scripts/build_momentum_health.py | 240 | read 1-240 | +61/-23 |
| scripts/check_ranking_frames.py | 85 | read 1-85 | none |
| scripts/sync_data.py | 466 | read 1-466 | +115/-80 |
| src/core/config.py | 309 | read 1-309 | +53/-105 |
| src/core/tickers.py | 64 | read 1-64 | +20/-36 |
| src/core/ticks.py | 18 | read 1-18 | +18/-0 (new) |
| src/core/types.py | 36 | read 1-36 | +0/-7 |
| src/core/universe_reconciliation.py | 59 | read 1-59 | none |
| src/engine/calendar_momentum.py | 624 | read 1-624 | +126/-33 |
| src/engine/compute_gate.py | 90 | read 1-90 | +12/-1 |
| src/engine/index_universe.py | 115 | read 1-115 | +10/-2 |
| src/engine/liquidity.py | 66 | read 1-66 | +28/-9 |
| src/engine/metrics.py | 159 | read 1-159 | +122/-3 |
| src/engine/momentum.py | 631 | read 1-631 | +71/-151 |
| src/engine/momentum_health.py | 230 | read 1-230 | +39/-13 |
| src/engine/pipeline.py | 535 | read 1-535 | +82/-46 |
| src/engine/rank_history.py | 165 | read 1-165 | +16/-10 |
| src/engine/signal_tests.py | 149 | read 1-149 | +37/-7 |
| src/engine/system_momentum.py | 159 | read 1-159 | +15/-38 |
| src/loaders/ranking_store.py | 345 | read 1-345 | +59/-23 |

Call sites were also read: app.py 270-1265 and 1360-1380; scripts/precompute_systems.py (all); src/loaders/price_source.py
60-240, 380-500 and 799-867; indices_loader.py 520-652; extra_universe_loader.py 25-235; shared_prices.py 40-140;
core/disk_memo.py `code_fingerprint`; core/code_reload.py 1-66. In backtester.py: `_composite_z_score`,
`_rolling_high_at`, `_select_holdings`, `_signal_scores`, `_warmup_cutoff_rows`, `_legacy`, the signal loop 1528-1620
and the tradebook rows 1699-1906. Also ui/model_plan.py 16-76, ui/views/actions_page.py 555-660,
engine/exit_watch.py 54-80, engine/actions.py `plan_rebalance`, engine/rebalance_calendar.py 32-135,
engine/model_record.py 20-66 and 330-410, engine/breadth.py 23-43, scripts/canonical_parity_check.py 108-440,
ui/views/dashboard_home_view.py 236-292, 1360-1390 and 1560-1600, and scripts/update_track_record.py 380-560.

## 2. Findings

### U01-01  The precomputed-ranking contract does not see engine code or the gate constants, so a table from old code is accepted as a HIT
- Severity: S2
- Confidence: High on the mechanism (executed). Medium on when it happens: it needs an engine change merged between
  two nightly runs.
- Where: src/engine/pipeline.py:30-34, 50-99 and 102-104; src/loaders/ranking_store.py:153 and 177-185; app.py:553-597.
  Examples of numbers it cannot see: src/engine/calendar_momentum.py:55, src/engine/momentum.py:51-54 and 309-310.
- What: the published table is checked against `pipeline_version`, the prices, the symbols, the weights, the universe,
  the corporate actions and `price_as_of`. `pipeline_version` is a hand tag plus an md5 of chosen constants. Engine
  code is not in it, and neither are several constants that decide ranks and gates. The code's own docstring
  (pipeline.py:52-53) names the danger: "A hand-maintained version string only invalidates the artifact when someone
  remembers to bump it, and the case where they forget is the dangerous one." That case has already happened once.
  S211 (#812, dcf726f, 5 Dec) changed the session every window opens on:
  ```
  calendar_momentum.py:55   return np.maximum(np.searchsorted(idx.values, targets.values, side="right") - 1, 0)
  ```
  (`side="left"` before), and `_PIPELINE_TAG` was not bumped. `git log -- src/engine/pipeline.py` shows no commit from
  #812, and the version is still `v4_calendar_periods_1ba6b09b`. Not in `_settings_digest` (pipeline.py:74-84):
  `NEAR_HIGH_GAP_PCT` (from `TRACK_RECORD_CONFIG["high_pct"]`, momentum.py:51), `EMA_MIN_PRINTS` (through
  `breadth.ema_warmup`, momentum.py:309-310), `ATH_NEAR_PCT`, `GAP_FLAG_PCT`, the `VOLUME_*` settings and
  `CARRY_MAX_AGE`/`MAX_CARRIED_SYMBOLS` (pipeline.py:261-262).
- Evidence (verified by execution):
  - E1 (`e1_contract_blind.py`): NSE two-year closes, the 750 list, cut at 30 Nov 2026. Run A uses today's code. Run B
    patches `calendar_start_positions` back to the pre-S211 `side="left"`.
    ```
    as of 2026-11-30 frame (537, 750) pipeline v4_calendar_periods_1ba6b09b
    contract of run B accepted by a reader running A: True ok
    stocks ranked: 748 748 | score differs (>1e-9): 747 max |dScore| 0.2479
    Rank differs: 715
    top 20 by Rank: in A not B ['CPPLUS', 'SHADOWFAX'] in B not A ['NEOGEN', 'PNB']
    Rank (-3M): 714 differ | Rank (-6M): 689 differ | 3M Return: 747 | 6M Return: 743 | 12M Return: 715
    qualified: 291 291 | top 20 qualified differ: ['CPPLUS', 'NEOGEN', 'PNB', 'SHADOWFAX']
      3M A 2026-08-28  B 2026-08-31 | 6M A 2026-05-29 B 2026-06-01 | 9M A 2026-02-27 B 2026-03-02 | 12M A 2025-11-28 B 2025-12-01
    ```
    The same contract carries two rankings that differ for 715 of 748 stocks and by four names in the qualified top 20.
    As of 4 Dec, Score and Rank agree, but `Rank (-1M)` differs for 661 of 748.
  - Gate constants, run inline: `NEAR_HIGH_GAP_PCT=10`, `high_pct=0.90`, `ATH_NEAR_PCT=1` and `GAP_FLAG_PCT=1` give
    `before v4_calendar_periods_1ba6b09b` and `after v4_calendar_periods_1ba6b09b`. Earlier, on the same frame,
    `NEAR_HIGH_GAP_PCT=10` with `EMA_MIN_PRINTS=45` moved the qualified count from 268 to 170 with no change to the version.
  - #812 was not served stale by chance. TODO_DONE S211 records "precompute miss on the fingerprint until Monday's
    sync": the price fingerprint moved for another reason that day. Production QA counts "precompute hit" as healthy,
    so a stale hit would pass.
- When it bites: an engine change (a window rule, a gate constant, the EMA warm-up, carry) merged in the daytime.
  The app reloads the code (code_reload, cache drop at app.py:220-232) but keeps accepting last night's table until
  the next nightly writes a new one. GitHub runs 4 to 22 hours late (S252). Until then the Screener ranks, the
  Dashboard and the Actions "Model book" plan all come from the old engine. The plan is drawn from rank_df
  (model_plan.py:47 `plan = plan_rebalance(ranked, ...)`, actions_page.py:587). The record replays on the new code, so
  Actions and the record can disagree. Launch-relevant: yes, but only if an engine fix is merged on 29-31 Dec after
  that night's precompute. The 24 Dec code freeze makes that less likely, and a hotfix in the launch window is exactly
  when it would happen.
- Prior: none found (grepped ALL_FINDINGS for `pipeline_version`, `_PIPELINE_TAG`, `settings_digest`,
  `PIPELINE_VERSION`). S211's TODO_DONE row does not mention the version.
- Fix options:
  1. **(Recommended)** A golden-output test: rank a small committed synthetic frame, hash the rounded
     Rank/Score/gate columns, and assert the pair (`hash`, `PIPELINE_VERSION`) against a committed value. Any change
     in output fails CI until both are updated together. About 40 lines plus one fixture. No runtime cost. The tag
     stays manual, but CI now forces the bump. It gives up nothing at run time. It catches only changes the fixture
     exercises, so the fixture needs a hole, a straggler, a new listing and a month end on a weekend.
  2. Add `NEAR_HIGH_GAP_PCT`, `EMA_MIN_PRINTS`, `ATH_NEAR_PCT`, `GAP_FLAG_PCT`, `CARRY_MAX_AGE` and
     `MAX_CARRIED_SYMBOLS` to `_settings_digest`. About 6 lines. Low risk: one night of misses after the deploy. It
     does not cover code changes such as S211. Worth doing with option 1.
  3. Put a hash of the engine modules' source (calendar_momentum, momentum, pipeline, metrics) in the version,
     with a restricted `disk_memo.code_fingerprint`. About 15 lines. It catches everything, but every edit to those
     files, comments included, misses until the next nightly. With the 750's live rank as the fallback, that costs
     time, not correctness.
- Not checked: production behaviour on a real engine-merge day, and the exact length of the window on the Streamlit
  Cloud pull schedule.

### U01-02  The Actions plan ranks a stock with no close on the signal session on its last print; the record treats it as unrankable
- Severity: S2
- Confidence: High on the mechanism (executed). Medium on how often: it needs a straggler that passes both gates on a
  signal day.
- Where: src/engine/pipeline.py:261-277 (`carried_symbols`) and :317 (`ranking_as_of` counts the carried names as
  covered). Plan: src/ui/model_plan.py:46-50 and src/ui/views/actions_page.py:587. Record: src/engine/backtester.py:1547-1553 and 1608.
- What: the live ranking (owner decision 2B, 25 Sep 2026) ranks up to `MAX_CARRIED_SYMBOLS = 5` names with no close on
  the newest session on their last print, within `CARRY_MAX_AGE = 5`, marked ⏸. The Actions "Model book" plan comes
  from that rank_df. The record's scorer reads the raw row:
  ```
  backtester.py:1547   _p = prices.iloc[start_idx]
  backtester.py:1553   valid = above_ema & near_high & (_p > 0)
  backtester.py:1608   score = composite_score[valid & composite_score.notna()]
  ```
  A NaN `_p` fails both gates, so the record cannot buy or hold that name, while the plan can. There are three cases.
  (a) A top-ranked straggler is "To be bought" on Actions, but the record buys the next name instead. (b) A held
  straggler is HOLD on Actions, but the record sells it (the backtester drops a held name that "fails a filter and
  drops out of `full_ranked` entirely", backtester.py:338, `_select_holdings` docstring). (c) With six or more stragglers, `ranking_as_of` walks
  the ranking and plan back a session, while the record ranks the signal day. The ⏸ mark (S272) explains the price
  shown. It does not say that the record will not trade the name.
- Evidence (verified by execution):
  - E7 (`e7_carried_qualified.py`): 750 list, NSE closes cut at 30 Nov 2026. The live qualified #5 (ABDL) has its
    30 Nov close blanked:
    ```
    blank ABDL on 2026-11-30 | carried: ['ABDL'] | ranking_as_of: 2026-11-30
    LIVE: ABDL Rank 6 qualified rank 6 | Above EMA True | Near high True
    RECORD: ABDL in record's qualified list: False
    top 20 qualified: live only ['ABDL'] | record only ['CUPID']
    ```
  - E5 (`e5_carry_vs_record.py`): a real case, nano list on 30 Oct 2026. TVSHLTD, MAHSCOOTER and PILANIINVS had no
    close and were carried (live ranks 234, 198, 231, all failing both gates). The record scorer gave `valid False`
    and `score NaN` for all three. The qualified top 40 was the same both ways (38 vs 38), so there was no effect that
    day. With 6 missing names, `ranking_as_of` walks back to 29 Oct.
  - How often there are stragglers (NSE closes, 471 sessions): the nano list (312 names) had at least one straggler on
    87 sessions and never six or more. It had stragglers at 7 of the last 12 month-ends: RELINFRA on 31 Dec 2025,
    30 Jan, 30 Apr, 29 May, 30 Jun and 31 Jul 2026, and the three holding companies on 30 Oct 2026. The 750 and 1000
    had 12 sessions each and one month-end (30 Apr 2026, EMBDL). The S198 measure doc says: "How the engine treats a
    stock with no close on the rebalance day was not checked here".
  - The gate that would catch it is too narrow. canonical_parity_check.py:258 runs `current_book(deep, bench,
    SYSTEM_750)` (the 750 only), and check 5 is skipped when the ranking's as_of is not the latest signal (:429). No
    gate compares the Nano or 1000 plan with the book the record strikes.
- When it bites: a stock with no Screener/NSE close by the 30 Dec sync (a halt, a thin nano-cap name, or a late vendor
  print) that passes both gates, or that is held. Actions then lists a trade the January book does not make, or the
  other way round, and Portfolio (the record's pinned replay) shows a different book from 31 Dec. If its close arrives
  before the record's run, the record ranks it on the real close while the plan used the stale one, which is a second
  way for them to differ. Launch-relevant: yes. Signal night is 30 Dec, and Ultra Nano, new with the January book, is
  the most exposed list.
- Prior: none found for the plan-against-record difference (grepped ALL_FINDINGS, TODO, HANDOVER and DATA_CORRECTNESS
  for `carried`, `MAX_CARRIED`, `CARRY_MAX`, `⏸`, `straggler`, `S272`). S272 (TODO:86, HANDOVER:343) decided the ⏸
  mark and its wording. It left "money in the model book" unchanged, and it does not cover the plan. The carry itself
  is owner decision 2B and is not questioned here.
- Fix options:
  1. **(Recommended)** Make the plan follow the record. In `model_plan` (or `plan_rebalance` when it is given the
     record's rule), treat a ⏸ name as not qualified for BUY and as SELL if held, with the reason "no close on the
     signal day: the record cannot trade it". About 5-10 lines plus a test. The record does not change. The Screener
     ranking keeps the carry. It gives up the plan showing what a stale close would rank, which the record would
     never do anyway.
  2. Change the record to carry, forward-dated with `window_rule_from` style. This is the owner's decision and moves
     money in the model book (CLAUDE.md: not taken alone). It is not recommended before the launch.
  3. Wording only: Actions says beside a ⏸ name that the record will not trade it. About 3 lines. Pages stay
     inconsistent, but say so.
  Also cheap: extend check 5 of canonical parity to nano and 1000 (about 10 lines in canonical_parity_check.py).
- Not checked: the real Screener store on 30 Dec (unknowable now); whether the record's own frame on the freeze night
  will have the straggler's close (it depends on when the vendor prints); the 1000 list's straggler history before
  30 Oct 2026.

### U01-03  `rank_history.month_books` keys each book by its fill month; from the 31 Dec fill the January book overwrites December's
- Severity: S3. The visible effect is small and bounded, but it is a wrong label and a lost entry rather than a cost.
  It certainly happens from 31 Dec.
- Confidence: High (executed).
- Where: src/engine/rank_history.py:161-164. Readers: src/ui/views/dashboard_home_view.py:1572-1574 (`churn_line`,
  :1366-1381) and scripts/canonical_parity_check.py:404-421 (check 4, hard caps).
- What:
  ```
  rank_history.py:161   key = f"{pd.Timestamp(s):%Y-%m}"
  rank_history.py:162   out[key] = pd.DataFrame(recs)
  ```
  `s` is "Period Start", the fill date (backtester.py:1699 `p_start_dt = prices.index[fwd_start]`; model_record.py:395
  `"Period Start": fill`). Under S245 the January book fills on 31 Dec, so its key is "2026-12". December's book
  (fill 1 Dec) has the same key and is overwritten. Every later book is keyed a month early.
  `rebalance_calendar.fill_book` (rebalance_calendar.py:119-125) already maps a fill to its book month under both
  rules, and update_track_record.py uses it.
- Evidence (verified by execution, synthetic tradebook with fills on 2 Nov, 1 Dec and 31 Dec):
  ```
  keys: ['2026-11', '2026-12'] | '2026-12' attrs: {'start': '2026-12-30', 'end': '2026-12-31', 'in_progress': True}
  first symbol of '2026-12': S5 (December book starts S2, January book S5)
  fill_book: ['2026-11-01', '2026-12-01', '2027-01-01']
  ```
- When it bites: from the 31 Dec fill onward, on every system. (a) The Dashboard's churn line ("N of 20 holdings would
  change, against X in an average month since ...", or "against X at the December rebalance" when there are only one
  or two books, as for the 1000) leaves December's buys out and labels January's as December. (b) Check 4 of canonical
  parity (the stock, sector and invested caps) no longer checks December's book. It did check it on each December
  night. (c) The month_books rank columns are not shown on any page today. Launch-relevant: yes, by date (31 Dec), but
  not for the book or the freeze.
- Prior: none found (grepped `month_books`; C05-011 is about the cache key of `_month_books`, a different defect).
- Fix options:
  1. **(Recommended)** `key = f"{rebalance_calendar.fill_book(s):%Y-%m}"`. One line plus a test with a 31 Dec fill.
     No risk to frozen data, because month_books is computed and not stored. It gives up nothing.
  2. Key by the signal date's book month (`rebalance_calendar.book_month(sig[s])`). Also one line, but it depends on
     the signal mapping and not on the fill.
- Not checked: how the churn sentence reads on the live 750 after 31 Dec (it needs the real tradebook).

### U01-04  `monthly_spreads` compares the list's first governing month with formation dates, so each system's own momentum record loses its first month
- Severity: S3. A missing month on a page, small and bounded. The 1000's record stays empty for a month longer than its
  own code expects.
- Confidence: High (executed).
- Where: src/engine/system_momentum.py:61; src/engine/momentum_health.py:89 and :141; src/engine/index_universe.py:84-90.
- What:
  ```
  index_universe.py:90   return month if start.day == 1 else month + 1   # a list from the 31st serves the next month
  system_momentum.py:61  return monthly_spreads(close[cols].astype("float64"), hist, first_month=iu.first_month(hist))
  momentum_health.py:89  ends = [d for d in ends if pd.Period(d, freq="M") >= first_month]
  ```
  `first_month` is the first month a list governs, so it is a holding month. `monthly_spreads` uses it to filter
  `ends`, which are formation month-ends. A list dated 30 Oct is valid at the 30 Oct formation and governs November.
  The filter drops 30 Oct, so the first row is formed on 30 Nov (December). system_momentum.py:152-153 expects the
  other behaviour: "the 1000's list starts 30 Oct 2026, so its first row is November".
- Evidence (verified by execution, `e8_first_month.py`, NSE closes to 4 Dec):
  ```
  1000: baseline 2026-10-30 first_month 2026-11 | as built: 0 rows [] | with first_month-1: 1 rows [{'month': '2026-11', 'date': 2026-10-30, 'n': 999, 'top': 4.839, 'ew': 6.105}]
  nano: baseline 2026-08-31 first_month 2026-09 | as built: 2 rows ['2026-10', '2026-11'] | with first_month-1: 3 rows [{'month': '2026-09', 'date': 2026-08-31, 'n': 337, ...}]
  750 committed file first rows: [{'month': '2021-12', 'date': '2021-11-30'}]   (baseline 2021-10-29: Nov 2021 missing)
  ```
- When it bites: the Dashboard's tiles, streak and `record_note` for each system (dashboard_home_view.py:1584-1588).
  The 1000 shows "This system's own record begins with its first finished month" (no rows) until the December row
  exists after 31 Dec, when it could show November now. The 750 record is one month short (Nov 2021), and the Nano
  (Sep 2026) likewise. The Nifty 500's `momentum_health.csv` gets the same rule (baseline 31 Dec 2009 → first month
  Feb 2010), but MOMENTUM_HEALTH.md:41 and :88 already describe that start, so it is the documented behaviour.
  Launch-relevant: slightly. The 1000's first month appears one month later than intended; no book or freeze is affected.
- Prior: none found (grepped `first_month`, `system_momentum`, `index_universe.py`; C04-047 is about back-dating a
  list that starts on the 1st, not this).
- Fix options:
  1. **(Recommended)** Pass `first_month=iu.first_month(hist) - 1` in `system_momentum.build` only (one line plus a
     test), or add a `first_formation` helper in index_universe. The three systems gain their first month. The Nifty
     500 file and its documented Feb 2010 start do not change. It gives up nothing.
  2. Filter on the return month inside `monthly_spreads` (about 3 lines). One rule for all files, but
     momentum_health.csv would gain January 2010, and the signal tests read that file, so this is the owner's decision.
- Not checked: the committed 1000 file (none exists yet: `sm.read("1000")` is None); the 750's November 2021 value on
  the long file.

### U01-05  rank_history's docstring says "a rank here is the rank the book was struck on", which is not true for books signalled before 30 Dec 2026
- Severity: Note
- Confidence: High (executed).
- Where: src/engine/rank_history.py:7-10; `snapshots` never passes `legacy_start`. Compare backtester.py:1606
  `legacy_start=_legacy(start_idx)`.
- What: the record scores signals before `window_rule_from` (2026-12-30) on the old "on or after" windows, and from the
  30 Nov 2026 signal on members only. rank_history re-scores every past signal with today's windows, so its "Rank at
  start/end" for frozen months are not the struck ranks. E4 (`e4_rank_history_window.py`), 30 Nov 2026 signal: 270 of
  291 qualified ranks differ; PNB 16→22, NEOGEN 18→23, ICIL 19→12. No page reads these columns today (the Dashboard
  counts only `Action == "Bought"`; canonical parity reads only `Weight %`), so nothing on the site is wrong now.
- Fix options: pass `legacy_start=pd.Timestamp(day) < window_rule_from` per signal (about 4 lines), or correct the
  docstring (1 line). I recommend the docstring now, and the code before any page shows these ranks.
- Prior: none found (grepped `rank_history`; T03-011 and C05-023 are different).

## 3. Cross-unit leads

- .github/workflows/daily_sync.yml:294-295: `sync_data.py` precomputes the 750 on the freshly downloaded list before
  `update_membership_history.py` may put back the committed list (S295). That night's 750 table can then miss on
  `symbols_fingerprint`. Safe, because the app ranks live, but slow on the night it happens.
- scripts/canonical_parity_check.py:258 and :429: check 5 (Actions planner against the executed rebalance) covers the
  750 only, and is skipped when the ranking's as_of is not the latest signal. Nano and 1000 have no plan-against-book
  gate (it matters for U01-02).
- src/engine/rank_history.py `snapshots`: `_index_mask(..., day)` reads the list on the signal day, while the record
  from the January book reads `rebalance_calendar.member_day` (1 Jan). The two `in_index` flags can differ from
  January. Display only today.
- src/ui/site_notice.py: a long-history stock dropped as a non-carried straggler (six or more missing, or missing for
  more than 5 sessions) would be described as having "under 3 months of prices". By reading only.
- src/ui/model_plan.py / src/engine/actions.py: the owner of U01-02's fix.

## 4. What is solid

- Matrix and row paths agree. `_calendar_period_metrics` and `period_sharpe_at` match to 1.7e-14 with 0 NaN mismatches
  on a frame with holes, a 6-session hole, a zero close, a rename, a new listing and a weekly trader across 1 Dec. The
  live composite matches backtester `_composite_z_score` to about 2e-15 on 30 Nov, 1 Dec and 31 Dec (E2).
- The nightly job and the app match. precompute_systems/sync_data and the app pass the same arguments. After the
  parquet round trip the contract still matches `(True, 'ok')`, and the weights, columns, dtypes, values, qualified
  ranks and the ⏸ mark are identical (E6).
- `ranking_as_of`, `carried_symbols` and S265's ranked-session fallback behave as designed on real NSE closes over the
  last 60 sessions for 750, 1000 and nano: 0 walk-backs, 0 dropped names, carry on 30 Oct (E3).
- momentum_health, signal_tests and system_momentum have no look-ahead (`held_return`, `_complete`, the year turn) and
  use point-in-time membership.
- config.py: no duplicate copy of a constant elsewhere disagrees (grepped 0.065, 365.25, 63, 126 and the lookback weights).
