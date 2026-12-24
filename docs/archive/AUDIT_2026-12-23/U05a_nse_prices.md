# U05a_nse_prices: NSE closes, corporate-action factors, long file, BSE fill, calendar

Reviewer U05a_nse_prices, 23 Dec 2026, read at HEAD 0667d53. Read-only: no tracked file was edited, `git status
--porcelain` was clean after every run (every Python command ran with `PYTHONDONTWRITEBYTECODE=1`; only Streamlit's
"no runtime" cache warning printed). Scratch scripts are under
`scratch:work/U05a_nse_prices/` (t1_classify.py, t2_factors.py, t3_merge.py,
t4_infibeam.py). No NSE/BSE/Screener/R2 call, no workflow, no test suite run.

Severity count: **S1 0 · S2 3 · S3 1 · Note 3** (U05a_nse_prices-07 answers the coordinator's lead; its code belongs
to the corporate-actions owner, see §4).

## 1. Coverage

| File | Lines | Read | Diff since 20701ae reviewed |
|---|---|---|---|
| .github/workflows/bse_daily.yml | 138 | read 1-138 | +2 -1 |
| .github/workflows/nse_collect.yml | 172 | read 1-172 | +10 -6 |
| .github/workflows/nse_history_import.yml | 108 | read 1-108 | +10 -0 |
| .github/workflows/nse_long_prices.yml | 428 | read 1-428 | +143 -39 |
| .github/workflows/nse_prices_backfill.yml | 96 | read 1-96 | +15 -20 |
| scripts/bse_bhavcopy.py | 266 | read 1-266 | +92 -5 |
| scripts/build_isin_history.py | 80 | read 1-80 | none |
| scripts/build_nse_long_prices.py | 309 | read 1-309 | +23 -18 |
| scripts/build_trading_sessions.py | 63 | read 1-63 | none |
| scripts/fetch_nse_bhavcopy.py | 111 | read 1-111 | +24 -12 |
| scripts/fetch_nse_closes.py | 41 | read 1-41 | none |
| scripts/import_nse_history.py | 182 | read 1-182 | +6 -2 |
| scripts/nse_collect.py | 481 | read 1-481 | +119 -31 |
| scripts/nse_full_extra.py | 132 | read 1-132 | +132 -0 (new) |
| scripts/publish_nse_closes.sh | 31 | read 1-31 | +6 -3 |
| scripts/rights_face_values.py | 55 | read 1-55 | none |
| scripts/sync_nse_holidays.py | 153 | read 1-153 | +3 -2 |
| scripts/sync_nse_prices.py | 609 | read 1-609 | +132 -21 |
| src/engine/reconcile.py | 525 | read 1-525 | +55 -15 |
| src/engine/source_check.py | 105 | read 1-105 | +29 -24 |
| src/loaders/bse_fill.py | 308 | read 1-308 | +7 -2 |
| src/loaders/nse_adjusted.py | 571 | read 1-571 | +69 -13 |
| src/loaders/nse_backfill.py | 203 | read 1-203 | +5 -7 |
| src/loaders/nse_bundle.py | 588 | read 1-588 | +182 -15 |
| src/loaders/nse_calendar.py | 112 | read 1-112 | +11 -4 |
| src/loaders/nse_history.py | 226 | read 1-226 | +49 -17 |
| src/loaders/nse_identity.py | 249 | read 1-249 | +79 -20 |
| src/loaders/nse_long.py | 298 | read 1-298 | +23 -7 |
| src/loaders/nse_prices.py | 810 | read 1-810 | +17 -10 |
| src/loaders/nse_value.py | 16 | read 1-16 | +16 -0 (new) |
| src/loaders/ss_prices.py | 292 | read 1-292 | +20 -0 |
| src/loaders/trading_days.py | 203 | read 1-203 | +16 -19 |

Read for context (callers/callees, not in my list): `monthly_track_record.yml` 70-140; `scripts/update_track_record.py`
420-500; `scripts/nse_history_audit.py` (read_history, read_bc_rows, read_actions); `scripts/check_long_publish.py`
(whole); `src/storage/publish.py` 45-80; `scripts/r2_publish.py`; `daily_sync.yml` 140-160, 395-450;
`screener_sync.yml` 140-160, 300-325; `scripts/check_corporate_actions.py` 1-340; `src/engine/corporate_actions.py`
40-345; `scripts/sync_data.py` 129-152. Docs read: PRICE_PIPELINE, NSE_PRICE_BASIS, DATA_CORRECTNESS §2a/4/5/6.

## 2. Findings

### U05a_nse_prices-01  CCAVENUE (ex-INFIBEAM) rights of 26 Jun 2025 is priced x0.979 in the two-year NSE closes, and the notes.json correction that would fix it is thrown away
- Severity: S2
- Confidence: High (verified by execution on committed data)
- Where: `src/loaders/nse_adjusted.py:432-457` (`_settled_face_value`), `:370-404` (`_rights`);
  `src/loaders/nse_prices.py:420-445` (`uncovered`), call site `:515`; `data/nse_prices/notes.json` CCAVENUE 2025-06-26.
- What: S108 fixed INFIBEAM's rights face value (NSE's row says Rs 10; Re 1 since the 2017 split) by reading the
  stock's earlier non-rights rows. The two-year store's action file holds only three rows for the stock (the two
  rights rows and the Oct 2026 consolidation), so `prior.empty` keeps Rs 10, the issue is priced at Rs 19 not Rs 10,
  and the factor is 0.979 instead of 0.894. The notes.json correction (0.8933, evidence: MarketLens, Yahoo, source B
  flat) is then dropped by `uncovered()`, which discards a correction whenever *any* non-1 factor sits within 3 days,
  without comparing the two:
  ```python
  # nse_adjusted.py:448-452
  prior = earlier[(earlier["symbol"] == sym) & (earlier["_d"] < day)]
  if not (stated > 0) or prior.empty:
      continue
  # nse_prices.py:440-442
  if cols and (window[cols].fillna(1.0) != 1.0).to_numpy().any():
      skipped.append(f"{c['symbol']} {c['before']}")
  ```
- Evidence (t4_infibeam.py, verified by execution):
  ```
  CCAVENUE 2025-06-26  Rights 67:267 @ Premium Rs 9/-  rights  face_value 10.0
  INFIBEAM 2025-06-26  RIGHTS 67:267@PRM RS 9/-        rights  face_value NaN
  INFIBEAM closes 25 Jun 21.20 -> 26 Jun 17.49
  _rights: ratio 67:267 issue_price 19.0 ; factor 2025-06-26 0.979183 (verdict "rights")
  correct factor (Re 1 FV, issue Rs 10): 0.8940
  ```
  Adjusted step = 0.825/0.979 = -15.7% (MarketLens and SS: -7.6%; the long file after S108: -7.7%). The run's
  `corrections_superseded_by_an_action` (nse_prices.py:535) lists CCAVENUE with SHRIRAMFIN, UTKARSHBNK, JSLL; the other
  three match their applied factor (SHRIRAMFIN split 0.2 = 0.2; UTKARSHBNK rights 0.8489 vs 0.849; JSLL split 0.2 =
  0.2), CCAVENUE does not (0.979 vs 0.8933). The other 30 rights factors in the two-year span agree with today's face
  values.
- When it bites: the two-year NSE closes (published by `publish_nse_closes.sh`, read by the freeze's basis frame for
  NSE-only names, the per-stock NSE check and reconcile) carry CCAVENUE's pre-26-Jun-2025 history about 9.5% too high.
  CCAVENUE is in Screener's store and 26 Jun 2025 is outside every 12-month and 52-week window from the Dec 2026
  signals, so no current rank moves. The structural part is general: any future rights row with a wrong face value
  in the two-year span cannot be corrected by notes.json, the route DATA_CORRECTNESS prescribes. Launch-relevant: no.
- Prior: S108 (`docs/archive/TODO_DONE.md:109`, fixed and verified in the long file only); DATA_CORRECTNESS S108 text
  already noted "uncovered() skips a correction when a factor is already applied that day"; HANDOVER C02-024 mentions
  the move in the store. Not reported as open anywhere (grepped: CCAVENUE, INFIBEAM, uncovered, superseded).
- Fix options:
  1. **Recommended.** `uncovered()` treats a correction as superseded only when the applied factor within the window
     matches it (|log ratio| < 0.02); otherwise the correction *replaces* the applied factor on that session (set the
     factor to 1, keep the correction) and is reported as "correction overrides action". ~10 lines + a test; keeps
     the SHRIRAMFIN double-count guard.
  2. Give the two-year build the long file's action history for `_settled_face_value` (`known` from the long actions
     pack). Fixes the cause for every stock; ~15 lines, needs the pack on the sync path.
  3. A `face_values` override in notes.json read by `_rights`. ~10 lines, one more data rule to maintain.
- Not checked: the published R2 copy of the two-year closes (no R2 here; the cache to 4 Dec was used); whether any
  page shows CCAVENUE's history on the NSE basis.

### U05a_nse_prices-02  The two-year store appends past a session R2 lacks, with no check, and a freeze in that window strikes on a frame without it
- Severity: S2
- Confidence: Medium (merge verified by execution; the freeze consequence by reading; no instance in two years)
- Where: `scripts/sync_nse_prices.py:229-248` (`merge_sessions`), `:259-304` (`update`); `scripts/nse_collect.py:236-262`;
  `scripts/update_track_record.py:455-478`; `src/loaders/nse_prices.py:689-787` (`basis_frame`; its index is the file's).
- What: `nse_collect` publishes day by day and, on a FETCH_ERROR / PARSE_ERROR / NO_PRICES day, records it as failed
  and `continue`s to the next day, which is published (daily_sync.yml:153 only warns). `update()` then reads R2 from
  14 days before the file's last session and `merge_sessions` combine_firsts whatever dates R2 holds. Nothing checks
  that every session between the file's last and the newest one is present. The freeze's basis frame takes its dates
  from this file, and `update_track_record` checks only that the file's *last* session is within 3 days of `as_of`.
- Evidence (t3_merge.py, verified by execution): file 28-29 Dec; R2 holds 30 Dec and 1 Jan, not 31 Dec ->
  `merged index [28, 29, 30 Dec, 1 Jan], added 2`, no message; a later update with 31 Dec on R2 adds it (inside the
  14-day lookback). Stored closes win over a re-read (S276 holds).
  ```python
  # update_track_record.py:476
  if pd.Timestamp(info["last_session_on_file"]) < as_of - pd.Timedelta(days=3):
  ```
- When it bites: one day's bundle failing while the next succeeds, then `monthly_track_record` (which runs
  `--update` itself) freezing before the missing day is re-collected. The month's last session missing (31 Dec)
  would put its move in the next month, and a frozen month is never rewritten. Against the calendar the two-year
  file has no missing session (only 15 and 20 Nov 2024, which are real holidays absent from holidays.csv), so the
  trigger has not happened yet. Launch-relevant: yes in principle (1-5 Jan freeze), probability unmeasured.
- Prior: none found (grepped: merge_sessions, gap, missing session, last_session_on_file).
- Fix options:
  1. **Recommended.** In `update()`, refuse (exit 1) when the first appended session's `prev_close` differs from the
     file's last close for most stocks (`nse_adjusted.gap_days` already measures this). Calendar-free, so it works in
     2027 before NSE's holiday list is in. ~10 lines + a test.
  2. Compare the appended dates with `nse_calendar.sessions()` / benchmarks.csv. Simple, but 2027 is not covered.
- Not checked: R2's real day list (no credentials); how `basis_frame` carries forward when the gap is the last day.

### U05a_nse_prices-03  The nightly long-file build fails open on its two guards: no BSE table and an unreadable hold
- Severity: S3
- Confidence: Medium (by reading; the fill count is from the build's own report)
- Where: `.github/workflows/nse_long_prices.yml:129-136`, `:273-283`, `:309`; `scripts/check_long_publish.py:51-88`.
- What: (a) a failed `gh release download ... bse_daily.parquet` is `|| echo "::warning::..."`; the build fills
  nothing, and the nightly (workflow_run) runs no audits (`limits` is `if: env.NIGHTLY != 'yes'`), while
  `check_long_publish` compares sessions, symbols and row counts, not filled cells, so the build publishes a file
  without the BSE-filled gaps (GOODYEAR, NOVARTIND etc., 26 Oct 2023 - 17 Apr 2026, DATA_CORRECTNESS:260). (b) The
  hold check treats any `gh release download` failure (API error, rate limit) as "no hold" (`else held=no`), so a
  nightly can publish over a Saturday hold.
- When it bites: one night of a GitHub release API failure; the next successful build restores both. S276 measured
  the BSE fill's effect on the backtest as nil (0 of 203 months differ). Launch-relevant: no.
- Prior: none found (grepped: bse_daily.parquet, held=no, fail open).
- Fix options: **recommended** (one change, ~10 lines): fail the nightly publish when the build report's BSE status
  is not "BSE table read", and distinguish "asset not found" from other `gh` errors in the hold step (treat the
  latter as held). Optionally count non-null close cells in `check_long_publish` (~5 lines).
- Not checked: how often `gh release download` has failed in recent runs.

### U05a_nse_prices-04  Note: corporate-action factor edge cases that no committed row reaches today
- Severity: Note
- Confidence: High (synthetic, verified by execution, t2_factors.py and t1_classify.py)
- Where: `src/loaders/nse_adjusted.py:176-316` (`action_factors`), `:328-348` (`_dividends`), `:370-429`;
  `src/loaders/nse_backfill.py` (`classify_purpose`, `fill_ex_dates`).
- What and evidence:
  - Split/bonus/demerger and a >=10% dividend on the same day: the dividend factor uses the raw move (0.5946 instead
    of 0.88 on a 10:2 split + Rs 120 dividend), adjusted ex-day +48%.
  - Two dividends on one ex-date in separate rows: `_dividends` takes the max, not the sum (0.8667 vs 0.78). Real
    pairs exist (NESTLEIND 10 Jul 2026, PATANJALI, RECLTD), all under 10%, so not applied. REIT distribution texts are
    double-counted (BIRET 10.5 vs 5.25, EMBASSY, BAGMANE), also under 10%.
  - A pre-2023 row with only a record date: `fill_ex_dates` assumes T+1 settlement; a 1:1 bonus then reads "no move"
    and is not applied (a 1:10 one is applied a session late).
  - "RIGHTS 1:5 ... /BONUS 2:1" in one text reads as a bonus 1:5; a combined split+bonus row together with separate
    Bc rows multiplies to 0.01 and is refused ("no move").
  - Applied on committed data: applied 125, rights 30, demerger 19, no price 7, no move 4, large dividend 3, small
    applied 1; none of the cases above occurs. Classification against TejHQ (1,353 rows): only 2010 Bc abbreviations
    miss (KRBL, STLTECH, SUPRAJIT, ENGINERSIN), which the TejHQ gap-fill covers.
- When it bites: only on a new wording or a same-day combination; the price-confirmation band refuses most wrong
  factors. Launch-relevant: no.
- Fix options: sum distinct dividend rows per (symbol, ex-date) after de-duplicating identical amounts (~5 lines);
  compute the dividend factor after the other same-day factors (~5 lines). Low priority.

### U05a_nse_prices-05  Note: `read_csv`'s row rejoin (meant for Bc PURPOSE) silently shifts Pd, full-bhavcopy and mcap rows
- Severity: Note
- Confidence: High (verified by execution on a synthetic Pd file)
- Where: `src/loaders/nse_bundle.py:95-130` (`read_csv`, `_rejoin` at :106), used for every bundle CSV.
- What: a comma inside a security name in a Pd file is rejoined as if it were a Bc PURPOSE; the row's fields shift:
  synthetic row XYZ came out prev_close NaN, open 100, high 101, low 110, close 95 (the low), volume 1000 (the value).
- When it bites: a name with a comma in a Pd/full/mcap file. The raw-bar audit (close outside high-low) would flag it;
  history today shows 240 such closes, all T0 rows. Launch-relevant: no.
- Fix options: apply the rejoin only to the Bc file (~3 lines), and drop a row whose field count is wrong elsewhere.

### U05a_nse_prices-06  Note: each year's NSE action list is published under several versions and all are read
- Severity: Note
- Confidence: Low (by reading; R2 not readable here)
- Where: `src/storage/publish.py:45-80` (as_of = max of the "date" column); `scripts/nse_history_audit.py`
  `read_actions`; `src/loaders/nse_history.py` `read_r2`.
- What: the yearly list is published with as_of = its latest ex-date, and the current year is re-imported monthly,
  so each year has several versions; readers concatenate all and de-duplicate on (symbol, ex_date, purpose). A row
  NSE revises (purpose wording, ex-date) survives in both versions. `_one_row_per_issue` and the price confirmation
  catch most, but a rights row re-dated by more than 45 days, a demerger or a small bonus could be applied twice.
- Fix options: read only the newest version per year (~10 lines). Not checked: whether any revised row exists.

### U05a_nse_prices-07  Coordinator lead (daily_sync.yml:422): a compound split+bonus on an F&O stock is not neutralised until Screener restates; BOSCHLTD goes ex today (23 Dec)
- Severity: S2 (for the corporate-actions owner's files)
- Confidence: High for the mechanism (executed); Medium for the impact (depends on Screener's restatement lag)
- Where: `src/engine/corporate_actions.py:51-74` (`IMPLAUSIBLE_MOVE`, `COMMON_ACTIONS`, `RATIO_TOLERANCE`), `:77-96`
  (`classify_ratio`), `:158-222` (`detect`, Kind at :204), `:271-283` (`needs_confirmation`), `:285-325` (`load_events`); `scripts/check_corporate_actions.py:258`;
  `.github/workflows/daily_sync.yml:407-422`.
- The lead, answered: a missed corporate action is **not** silent in effect. `check_corporate_actions.py` appends each
  new >35% step to `data/corporate_actions_log.json` and exits 1 (the warning). The same check runs earlier in
  `screener_sync.yml:151` and its log is committed there (~:311, `--merge-actions-log`) before daily_sync starts; the
  log is read by `adjust_ohlc` in the precompute (`scripts/sync_data.py:129-152`) and by the app (app pack), so a
  flagged split/bonus is neutralised that night without anyone reading the warning; the warning reaches the 8-hourly
  green-run scan (S116) as a comment. Next night the key is already logged, so the check exits 0 and warns no more;
  `confirm_restated` marks an F&O event a corporate action once Screener's series no longer shows the step, and
  `adjust_prices` re-verifies every event against the prices in hand. Exit 2 ("did not run") logs nothing that night
  and is retried the next; that case is U08's lead (16 Dec, run 49922646842).
- The gaps found while settling it:
  1. Row steps are classified only against single ratios. A split and a bonus on one ex-date multiply
     (Bosch: split Rs 10 to Rs 2 = 0.2, bonus 3:1 = 0.25, together 0.05). That reads "unmatched", Kind
     "unclassified"; for an F&O stock `needs_confirmation` keeps it out of `load_events`, so the -95% step stays in
     the ranking's prices until Screener restates. NSE's own action file is consulted only for steps across a hole
     (`_hole_steps`), and the committed `data/nse_prices/actions.parquet` ends 11 Dec, so it does not hold Bosch's rows.
  2. `IMPLAUSIBLE_MOVE = 0.35` means a 1:2 bonus (-33.3%) or 1:3 bonus (-25%) is never flagged, so the 0.6667 and 0.75
     entries in `COMMON_ACTIONS` are dead; those steps stay until Screener restates, F&O or not.
- Evidence (verified by execution):
  ```
  classify_ratio(0.05)   -> ('unmatched — possible demerger or spin-off', 0.5)
  classify_ratio(0.6667) -> ('3:2 (1:2 bonus)', 0.0)       # but never reached: |move| 0.333 < 0.35
  detect(): BOSCHLTD 2026-12-23 -0.9497 unclassified ; SBCL -0.666 split/bonus ; X (1:2 bonus, -33.4%) not flagged
  BOSCHLTD F&O needs_confirmation: True ; SBCL not F&O needs_confirmation: False
  data/reference/nse/corporate_actions_recent.json: BOSCHLTD EQ exDate 23-Dec-2026 "Face Value Split ... From Rs 10/-
  Per Share To Rs 2/- Per Share" and "Bonus 3:1"
  ```
  BOSCHLTD is in `data/nse_fo_symbols.json` and in the Total Market / Nifty 500 lists (`membership_history.json`).
  DATA_CORRECTNESS:219 (18 Dec launch check) simulated "BOSCHLTD ÷5" only; the 3:1 bonus was not in it.
- When it bites: from tonight (23 Dec) until Screener restates Bosch: the ranking, Dashboard and stock pages read a
  -95% day for BOSCHLTD (1-day, 1-month, 12-month returns, rank). It reaches the January book only if Screener has not
  restated by the 30 Dec signal night (SPAL's split was restated within 4-6 days, DATA_CORRECTNESS:219). BOSCHLTD is
  not held in December (same row), so no held weight moves. Launch-relevant: yes (the window overlaps launch week).
- Prior: owner rule of 25 Sep 2026 (F&O unmatched moves real until restated) is the decided rule; this gap is that the
  rule cannot tell a compound action NSE has announced from a crash. U08 lead covers only the exit-2 warning. None
  found for the compound case (grepped: compound, BOSCHLTD, COMMON_ACTIONS, 0.6667, needs_confirmation).
- Fix options:
  1. **Recommended.** In `detect`, call a row step "split/bonus" when NSE's announced actions
     (`corporate_actions_recent.json`, current to the night, plus `actions.parquet`) list a split, bonus or
     consolidation for that stock on that date and the step is nearer the product of their factors than 1 (the rule
     `_hole_steps` already uses). ~20 lines + a test; fixes the F&O case and the 1:2/1:3 bonus case if the threshold
     for NSE-confirmed steps is lowered to ~0.2.
  2. Add products of two `COMMON_ACTIONS` to the table. ~5 lines, but widens matches for real crashes on F&O names.
  3. For tonight only: an owner `corporate_action` verdict on the BOSCHLTD 2026-12-23 log key once it appears.
- Not checked: whether Screener has already restated Bosch (no store or network here); Bosch's rank on the 30 Dec
  signal without the step.

## 3. Cross-unit leads

- `src/engine/corporate_actions.py` / `scripts/check_corporate_actions.py` (U02/U04 owners): U05a_nse_prices-07
  above, BOSCHLTD ex 23 Dec 2026; also SBCL 2:1 bonus ex 24 Dec (0.333, matched), CHOICEIN 1:1 18 Dec (0.5, matched).
- 2027 calendar: callers that do not check `nse_calendar.covers()` read Good Friday 26 Mar 2027 and other 2027
  holidays as sessions until NSE's list is synced: `src/engine/extra_universe.py:176`, `src/core/datasets.py:281`,
  `src/ui/views/dashboard_home_view.py:1950`, `src/engine/momentum_health.py:53`, `src/engine/index_universe.py:25`
  (executed: `not_a_session("2027-03-26")` -> "", `sessions(Jan-Mar 2027)` = 63). S137 tracks the list itself.
  In my unit, `nse_collect.py:250-261` records a 2027 day with no bundle after 7 days as closed for good.
- `scripts/update_track_record.py:476` with `nse_prices.py:545-561` (`_carry_forward`): a file up to 3 days behind
  `as_of` passes, and NSE-only names read NaN on carried days (U03 owner; related to U03_record-02).
- `daily_sync.yml:153`: `nse_collect` failure is `|| echo ::warning::` (feeds U05a_nse_prices-02's trigger).

## 4. What is solid

- `nse_identity`: 1,094 rename rows, no ticker renamed twice, no conflicts, one reused ticker (DTIL to DPTL 2010,
  DPTL unlisted); self-maps are skipped by `chain`. Renames and the continuity check are right.
- `classify_purpose` on real wordings: consolidation variants (CNSLDATNRE1 TO RS10 -> 10), split+bonus combos,
  dividend amounts; `action_factors` date-swap retry and rights out of the money are right.
- `merge_sessions`: stored closes win (S276) regardless of order; `bse_fill` ISIN mapping, 2% junctions and fills in
  raw space are right.
- `nse_collect`: the K01-021 `held()` re-check before publish and the 404-versus-failure split are right;
  `bse_bhavcopy.lost_sessions` uses benchmarks.csv first, so 2027 is not misread.
