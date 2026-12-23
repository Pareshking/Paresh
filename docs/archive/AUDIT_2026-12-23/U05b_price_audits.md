# U05b_price_audits: the price audits and checks (read-only audit, 23 Dec 2026, HEAD 0667d53)

Work files: `scratch:work/U05b_price_audits/` (`py2/*.py` are the reproductions
quoted below; `rel/` holds the release's `screener_prices.parquet` and `nse_long_close.parquet` of 22 Dec and
`ss_manifest.json` of 18 Dec, fetched read-only through the GitHub REST API; `art1219/` is the Saturday 19 Dec
`nse_long_prices` artifact and `ss_1218.log`, `sc_1222.log`, `hist_1204.log` are run logs, from the first attempt and
this one). Nothing was written into the repository (`git status` clean; Python run with `PYTHONDONTWRITEBYTECODE=1`).

## 1. Coverage

| File | Lines | Read | Diff since 20701ae reviewed |
|---|---|---|---|
| .github/workflows/corporate_actions_log_check.yml | 38 | read 1-38 | +38 -0 (new file) |
| .github/workflows/investigate_raw.yml | 55 | read 1-55 | none |
| .github/workflows/nse_compare.yml | 62 | read 1-62 | +1 -1 |
| .github/workflows/nse_history_audit.yml | 69 | read 1-69 | none |
| .github/workflows/nse_sample_check.yml | 69 | read 1-69 | +1 -1 |
| .github/workflows/ss_sync.yml | 159 | read 1-159 | +9 -4 |
| scripts/audit_against_screener.py | 154 | read 1-154 | none |
| scripts/audit_gaps_against_bse.py | 152 | read 1-152 | +0 -1 |
| scripts/audit_limits.py | 299 | read 1-299 | +60 -6 |
| scripts/audit_long_prices.py | 291 | read 1-291 | +73 -6 |
| scripts/audit_raw_bars.py | 363 | read 1-363 | +162 -27 |
| scripts/build_tejhq_actions.py | 79 | read 1-79 | +11 -2 |
| scripts/check_corporate_actions.py | 340 | read 1-340 | +110 -12 |
| scripts/check_long_against_screener.py | 79 | read 1-79 | none |
| scripts/check_long_publish.py | 108 | read 1-108 | +37 -5 |
| scripts/check_observed_sessions.py | 100 | read 1-100 | +6 -1 |
| scripts/check_symbol_changes.py | 324 | read 1-324 | +21 -5 |
| scripts/investigate_raw.py | 83 | read 1-83 | +2 -13 |
| scripts/merge_actions_log.py | 90 | read 1-90 | +24 -2 |
| scripts/nse_compare.py | 299 | read 1-299 | +12 -5 |
| scripts/nse_history_audit.py | 317 | read 1-317 | +47 -33 |
| scripts/nse_sample_check.py | 365 | read 1-365 | +21 -26 |
| scripts/reconcile_report.py | 245 | read 1-245 | none |
| scripts/sync_ss.py | 317 | read 1-317 | +43 -1 |
| scripts/verify_bse_fill.py | 157 | read 1-157 | +18 -2 |

Callers and callees read where a finding depends on them: `nse_long_prices.yml` 1-330 (how the audits, limits, step
check, hold and publish chain), `screener_sync.yml` step list and 190-222, `daily_sync.yml` 400-436,
`monthly_track_record.yml` 70-130, `scheduled_failure_alert.yml`, `check_screener_outvotes.py` 1-95,
`src/engine/reconcile.py` 287-330, 412-512, `src/engine/corporate_actions.py` 30-110, `src/loaders/nse_prices.py`
130-215, 689-810, `sync_nse_prices.py` 55-66, 229-275, `build_nse_long_prices.py` 140-260, `build_extra_universe.py`
1-200, `sync_screener.py` 220-300, `extra_universe_loader.members`.

## 2. Findings

### U05b-01  The nightly Screener vote has no NSE voice for the 750 and the Nifty 1000 after the month's first days: the 30 Dec signal and 31 Dec fill stores are judged by NSE only up to 4 Dec
- Severity: S2 (on the launch path)
- Confidence: High (mechanism executed on synthetic input; the production logs show it)
- Where: `scripts/reconcile_report.py:64-71` (`load_nse`), `:103-123` (`complete_nse`); callers
  `scripts/check_screener_outvotes.py:73-76, 82-84` (the pre-publish vote, `screener_sync.yml:190`) and
  `reconcile_report.main:226-231` (ss_sync's weekly report); `src/engine/reconcile.py:300-322` (`vote`); the two-year
  file is extended only by `monthly_track_record.yml:100` (`sync_nse_prices.py --update`, 1st-5th of the month).
- What: the vote's NSE voice is `nse_prices.middle_close`, the two-year closes (`nse/closes_2y`), which are appended
  once a month. `complete_nse` reads R2's raw daily rows for every security but uses them only for stocks the
  two-year file does not hold:
  ```
  have = set(nse.columns) if nse is not None else set()
  missing = [s for s in symbols if s not in have]          # reconcile_report.py:111-112
  ...
  extra, _report = nse_prices.adjusted_close(raw, acts, missing)
  ```
  For a stock the file holds, every session after its last append stays NaN. `vote` outvotes only with three voices
  (`if len(have) >= 3:` reconcile.py:306; `outvoted_names` counts only `verdict == "majority"`), so on those sessions
  Screener cannot be outvoted: SS and Screener alone give "unresolved", and after SS's last Friday only Screener speaks.
  The two-year file holds all 750 and all Nifty 1000 members (measured: 750/750, 1000/1000) and 170 of the 468 Ultra
  Nano eligible stocks; the other 298 Ultra Nano names get NSE from R2 every session, so the hole is exactly on the
  systems the record is struck for.
- Evidence (executed): `py2/vote_stale_nse.py` builds two stocks with identical prices, one in a "two-year file" ending
  4 Dec, one not, R2 rows for both to 30 Dec, SS to 25 Dec, and a Screener level 3% off from 8 Dec:
  ```
  NSE voice, last session per stock: {'IN2Y': '2026-12-04', 'NOT2Y': '2026-12-30'}
  IN2Y    unresolved    1
  NOT2Y   majority      1
  outvoted: ['NOT2Y']
  ```
  Real data: the cached two-year file (`data_cache/nse_prices_closes.parquet`) ends 2026-12-04 for 1,203 of 1,251
  columns. Screener sync run 51154507591 (22 Dec), the vote step: `NSE closes: revision 24cb32aa5b4e5647 from r2 (as of
  2026-12-04)` then `Vote 2026-11-07 → 2026-12-22: 1564 stocks from SS, 1603 in the store, NSE for 1564; Screener
  outvoted on 1 stock(s) (limit 10): HINDWAREAP` ("NSE for 1564" counts columns, most of which stop at 4 Dec). ss_sync
  run 50384694691 (18 Dec) report: `SPAL | 2026-12-08 | +400.35% | +0.08% | —` and `2026-12-09 | -80.26% | -1.30% | —`:
  NSE "—" for SPAL, a stock the two-year file holds (last 4 Dec); whether NSE's file has SPAL on 8-9 Dec was not
  checked (no R2 or NSE file read).
- When it bites: any night from the 6th to the next month's append on which Screener serves wrong closes for a 750 or
  Nifty 1000 stock on recent sessions (the case S92 exists for: BSE's closes for ~43 stocks 26 Oct-5 Nov, S89; for 37
  band stocks 23 Oct-4 Dec, DATA_CORRECTNESS:210). On the 30 Dec signal night the vote's window (15 Nov-30 Dec) has an
  NSE voice on 15 sessions (16 Nov-4 Dec) and none on the 17 newest (7-30 Dec); the January book is ranked on those
  closes and bought at the 31 Dec close the next night, and December's month-end closes go into the 1-5 Jan freeze
  (basis `screener_primary`). For the 170 two-year Ultra Nano members, U04-02 (no `band_check` from 31 Dec) and this
  together leave no NSE check of any kind until the 1 Jan append. `ss_sync.yml:7-10` states the opposite ("on the
  newest sessions after it the vote has two voices (Screener, NSE)"). Launch-relevant: yes.
- Prior: none found (grepped ALL_FINDINGS and docs for complete_nse, load_nse, middle_close, "two voices",
  "three-source", closes_2y with vote). C02-020 is the action reader, not this; S92 is the decided vote, this is its reach.
- Fix options:
  1. **Recommended.** In `complete_nse`, extend every held column past its last session with R2's rows (already read,
     `r2[0]`), chained at the junction so the moves are R2's: compute `extra` for all symbols, then for a held column
     `nse[d] = nse[last] * extra[d] / extra[last]` for `d > last`. ~15 lines and a test; no new read; changes no stored
     price (the vote and the weekly report only). An action between the append and tonight is in `extra`'s factors.
  2. Make the gap visible: print each voice's last session in the vote line and warn when NSE's ends more than 5
     sessions before the store's for the 750. ~5 lines; restores honesty, not the guard.
  3. Append the two-year file nightly (`sync_nse_prices --update` in the daily sync): moves the app's ranking input
     and the precompute fingerprint every night; owner's call, larger.
- Not checked: which of the 1 Jan screener_sync vote and the 1 Jan append runs first; whether Screener served any
  wrong 750 close in December (no Screener/BSE file was fetched); option 1 on the real stores (no SS store here).

### U05b-02  After 1 Oct 2026 the long file has one live check, and it cannot see a missed bonus of 1:2 or smaller
- Severity: S2
- Confidence: High (executed on the published long file and Screener store of 22 Dec and the 19 Dec audit artifact)
- Where: `scripts/check_long_against_screener.py:31, 45` (the nightly step check, `nse_long_prices.yml:239-245`);
  `scripts/audit_limits.py:168-172` (big-move limits), `:178-179`; `nse_long_prices.yml:196, 199-205` (the Saturday
  references and `--screener refs/screener_max_history.parquet`).
- What: every Saturday reference ends by 1 Oct 2026 (the release's `ref_*` assets and `screener_max_history.parquet`
  are dated 2 Oct), so the Saturday audits (levels, breaks, big-move vote, Screener points and steps, BSE-fill
  verification) compare nothing after 1 Oct: each big move since is `unverified`, and no limit reads `unverified`
  (`LONG_LIMITS` holds only `down/up fake` and `down/up disputed`). The only check of the long file against a live
  source is the nightly step check, which flags a day only when a move is 50%+ in one series:
  ```
  BAND = np.log(1.5)          # a one-day move this large (either way) is a corporate action's size
  hit = both & ((ml.abs() > BAND) | (ms.abs() > BAND)) & ((ml - ms).abs() > BAND)
  ```
  So a 1:1 bonus missed by the parser is caught, but a 1:2 (x0.667), 1:3 (x0.75), 1:4, 1:5, 1:10 bonus, a 2:5 or 5:7
  bonus, or a consolidation under 3:2 is caught by nothing, nightly or Saturday. Since 1 Oct NSE listed GOLDIAM 1:3,
  OLIL 1:2, ANLON 2:5, RMDRIP 5:7, CUB 1:3 (Dec) among others; the long file applied them (checked: CUB, GOLDIAM moves
  ~1.0 on the ex-date), but a parser miss like CCAVENUE's "CNSLDATNRE1 TO RS10" (S213) on any of them would publish.
- Evidence (executed):
  - 19 Dec artifact `levels.csv`: last common day per reference: eod2 2026-09-25, all others 2026-10-01. `big_moves.csv`
    since 1 Oct: 12 moves, all `unverified`; `audit_limits.py long` on that artifact: "every audit limit holds".
  - `py2/missed_bonus.py`: CUB's December bonus left unapplied in the 22 Dec long file, against the live store:
    ```
    CUB missed x0.7500: (a) nightly step check flags: False; (b) big move verdict: ['unverified'];
                        (c) frozen 3 Oct copy: no session after 2 Oct; (d) live-store step check: [[2026-12-07, 0.75, 'ours']]
    CUB missed x0.6667: (a) False; (b) ['unverified']; (d) [[2026-12-07, 0.6667, 'ours']]
    CUB missed x0.5000: (a) True;  (b) ['unverified']; (d) [[2026-12-07, 0.5, 'ours']]
    ```
  - A tighter check is cheap. `py2/band_alt.py`, long file vs live Screener store, 1,220 stocks: last 60 sessions, one
    pair over 5% (VERANDA's demerger, 8.7%); 240 sessions of 2026, pairs over 8%: 4, all explained by NSE's list
    (JAGRAN, PTC, FMGOETZE dividends of 10%+ that the long file takes out; VERANDA's demerger). `py2/live_levels.py`:
    `audit_against_screener.level_shifts` on the live store since 1 Jan 2026: 289,631 intervals, 100.0% within 2%,
    4 lasting steps (the same four, all "screener moved"). On the frozen copy the same audit carries 260 "ours moved"
    steps against a limit of 265. The 12 unverified moves since 1 Oct all equal the live store's move to 4 decimals.
- When it bites: a parser miss or a wrong `notes.json` factor between x0.67 and x1.5 after 1 Oct publishes nightly
  and passes Saturday; it reaches the Backtest (history from 2010), breadth history and signal tests, and Market's and
  Sectors' daily history. The two-year closes share the parser (Ultra Nano names Screener lacks, the weekly fill).
  Launch-relevant: indirectly (breadth and Market at the year turn; not the January book, which Screener ranks).
- Prior: none found (grepped ALL_FINDINGS for check_long_against_screener, BAND, unverified; docs for the 50% band).
  Known and not repeated: the references end 1 Oct (DATA_CORRECTNESS:154; the script's docstring). New: the measured
  blind band and the measured near-zero baseline of a live comparison.
- Fix options:
  1. **Recommended.** On Saturday run `audit_against_screener.py` a second time on the live store the job already
     downloads (`screener_ref.parquet`), daily part only, and hold its steps to a named list (as `RENAMES_NOT_JOINED`)
     of the four above. ~15 lines (workflow + one `Limit`); baseline 4, all named; catches any missed action of 5%+.
  2. Nightly: lower `BAND` to log(1.08) and skip the (symbol, ex-date) pairs the build itself priced as a dividend or
     demerger (its report). Measured 0 unexplained hits in 2026; costs a held publish if Screener ever restates late
     (the corporate-actions log shows no Screener step since 24 Sep, so it restates the same night today).
  3. Add the live store as a confirming reference in the big-move vote (turns the 12 `unverified` into `confirmed`)
     and limit `unverified` after the references' end. Cheapest, weakest (21% moves only).
- Not checked: a real parser miss (none found in the window); MarketLens and TejHQ after 1 Oct (not on the release).

### U05b-03  January's ranked set (1,471) is larger than the Friday SS run (1,400): the S279 promise "every ranked stock every Friday" ends on 1 Jan
- Severity: S3
- Confidence: High (counted on committed lists and the 18 Dec manifest)
- Where: `scripts/sync_ss.py:50-71` (`ranked_names`), `:74-87` (`weekly_order`); `.github/workflows/ss_sync.yml:67-68,
  110-115` (35 rounds of 40).
- What: `ranked_names` is the 750, the Nifty 1000 and `xl.members()` (`ind_nanocap_list.csv`), which becomes the Ultra
  Nano list on the 30 Dec build (`build_extra_universe.ultra_nano_rule`). Counted on 22 Dec's lists: today
  751 + 1000 + 426 -> 1,232 stocks (+2 indices); from January 1,000 + 468 eligible -> 1,469 (+2) = 1,471, above the run's
  1,400. Each Friday about 71 ranked stocks are not fetched (the most recently served), and the rest of the universe
  (former members, the band's 49 priced and 34 tracked) gets no slot at all, where today it gets ~166.
- Evidence: counts executed on `data/indices/*.csv`; 18 Dec run (ss_1218.log): 35 rounds, `SS fetched=` 40 a round,
  `SYMBOLS SAVED: 1598`. Manifest of 18 Dec: SS holds 411 of the 468 Ultra Nano eligible, 325 fetched that night; 5
  fail in SS (IGLSPIRITS, NRL, BAFNAPH, MACPOWER, TRIVENIPT).
- When it bites: every Friday from 1 Jan. A ranked stock's SS voice is then up to two weeks old, so the S92 vote has
  two voices on its newest week (and none other than Screener's for the 750 with U05b-01). Launch-relevant: yes, from
  the first January Friday.
- Prior: S279 (done 13 Dec: "1,230 of 1,233 ranked fetched"); HANDOVER:387 leaves "more rounds for a weekly turn of
  the rest" to the owner. New: the ranked set alone now exceeds the run.
- Fix options:
  1. **Recommended (owner's call per HANDOVER:387).** `ROUNDS` 35 -> 38 (1,520): +3 rounds at ~2.5 min = ~7.5 min a
     week; same pace (3 s) SS's owner set.
  2. Keep 35 and accept a two-week turn for ~5% of ranked names; say so in `weekly_order`'s docstring and ss_sync.yml.
- Not checked: the size of the 30 Dec Ultra Nano list itself (counted from the 22 Dec band).

### U05b-04  The long-file calendar audit finds a session R2 lacks, and no limit reads it
- Severity: S3
- Confidence: High (executed)
- Where: `scripts/audit_raw_bars.py:303-308` (`calendar_sync` readings); `scripts/audit_limits.py:185` (the only
  calendar limit).
- What: `calendar_sync` names three readings, but `LONG_LIMITS` reads only "dropped by the build (a holiday copy?)". A
  session the Nifty 50 history has and R2 lacks ("a session NSE traded that R2 lacks") is in `raw_summary.json` and
  breaks nothing, so the Saturday file publishes without that session (a two-day move shown as one; the build itself
  checks only sessions R2 lists, `build_nse_long_prices.py:244-251`). The monthly history audit counts R2's missing
  weekdays, but only once settled (7 days) and only on the 3rd; its own `calendar_flags` (27 on 4 Dec) has no limit.
- Evidence (executed, `py2/calendar_limit.py`):
  ```
  2026-12-07  Monday  long_file False  raw_pack False  nifty50 True  a session NSE traded that R2 lacks
  raw_summary limits broken: none
  limits reading 'calendar': [('calendar', 'dropped by the build (a holiday copy?)')]
  ```
  19 Dec artifact: the reading's count is 0 today, so a limit of 0 holds now.
- When it bites: a session nse_collect could not store (NSE refusing runners, S268) when Saturday's build runs; it
  heals when R2 gets the session and the next build reads it. Launch-relevant: no.
- Prior: none found (grepped ALL_FINDINGS for calendar_sync, "R2 lacks"; U05a-02 is the two-year store's append, not
  this audit's limit).
- Fix options: **recommended** one line, `Limit("raw_summary.json", ("calendar", "a session NSE traded that R2
  lacks"), 0)`; optionally `HISTORY_CALENDAR_FLAGS = 27` for the history audit.
- Not checked: whether `benchmarks.csv` carries the Nifty 50 for a day NSE refused (the reading needs it).

### U05b-05  Note: the log audit guards three of the owner's seven "real price move" verdicts
- Severity: Note
- Confidence: High (executed)
- Where: `scripts/check_corporate_actions.py:170, 197-200` (`OWNER_PRICE_MOVES`, `log_problems`), run by the PR check
  `corporate_actions_log_check.yml` and nightly.
- What: the docstring says the audit checks that "the owner's real-price-move verdicts are still there", but the set is
  POLICYBZR, PATANJALI, IDEA. The log holds seven `price_move` verdicts, each an owner check with BSE evidence; EMBDL
  2017, CCAVENUE 2018, ALOKINDS 2020 and ZEEL 2021 are unguarded.
- Evidence (`py/verdicts.py`, first attempt, re-run): dropping each verdict from a copy of the log:
  `ALOKINDS/EMBDL/CCAVENUE: log_problems: none; now applied by load_events: [...]`; `POLICYBZR: "the owner's verdict
  (a real price move) is gone"`.
- When it bites: a hand edit that drops one passes the PR check and `adjust_prices` then neutralises a real move
  (ALOKINDS x4.1, CCAVENUE -71%). All four are years old, so ranks do not move; long Screener-based charts would.
- Fix: read the guarded set from the log's own `price_move` verdicts at the base commit, or list all seven (1 line).

### U05b-06  Note: S264 C10-046 (b) is still not applied: the nightly ticker check gets no `--screener`
- Severity: Note
- Confidence: High (read)
- Where: `.github/workflows/daily_sync.yml:436`; `scripts/check_symbol_changes.py:210-217, 264-273`.
- What: C10-046 is marked "fixed on main"; its part (b), passing `--screener`, was "a workflow edit after the freeze"
  and the call is still `check_symbol_changes.py --fail-on-new`, so the run prints "the Screener store was not given,
  so its twins are not checked". Impact is small: the ID-twin check on the committed id map covers the root cause
  (MAHSCOOTER/BAJAJNIV and TAJGVK/KRISHNAGVK, renamed 8 and 17 Dec, share ids 1967 and 3341 there). The UNJOINED and
  TWINS checks read the two-year closes, so they see a rename only after the monthly append.
- Fix: pass `--screener` (the store the job holds), or close C10-046 (b) as covered by the ID-twin check.

### U05b-07  Note: three checks report "clean" on inputs that stopped in October, or on nothing
- Severity: Note
- Confidence: High (read; asset dates from the release API)
- (a) `check_long_against_screener.py:36-39, 69-71`: with no common symbols or under two common sessions it returns
  an empty frame and prints "long file and Screener agree on every 50%+ move over the last 60 sessions", exit 0. Fix:
  print the counts compared and fail under a floor (e.g. 1,000 symbols, 60 sessions), as C10-012 did for the
  references. ~4 lines.
- (b) `audit_raw_bars.py` large dividends read `ref_nse_action_list_api_2008_2026.zip` (release asset of 2 Oct), so
  `large_dividends.csv` lists none after ~2 Oct and will list none in 2027. Report only.
- (c) `nse_sample_check.yml` passes `prices_full.parquet` (release asset of 1 Oct) as the calendar, so section 1
  reports "Missing, not a known holiday: none" for any session after 1 Oct. Manual diagnostic only.

## 3. Cross-unit leads
- `scripts/check_screener_outvotes.py:83` (U04): "NSE for {nse.shape[1]}" counts columns, not sessions with an NSE
  close; it is the line that hides U05b-01.
- `scripts/sync_nse_prices.py:242` (U05a): the monthly append starts a column only for `needed()` (the 750, former
  members, renames), so an Ultra Nano rename's new ticker never enters the two-year file: MAHSCOOTER is there (last
  4 Dec), BAJAJNIV (eligible, ₹14,576 Cr, renamed 8 Dec) is not; KRISHNAGVK likewise.
- Long file membership (U05a/U02): the 22 Dec long file holds 196 of the 468 Ultra Nano eligible stocks, so any
  long-file view of that system (and the nightly step check) covers under half of it.
- U04-02 and U05b-01 compound for the 170 Ultra Nano members that are in the two-year file.

## 4. What is solid
- `audit_limits.check`: a missing summary, a missing key, NaN and the per-reference compared floors (C10-012) all
  break; on the 19 Dec artifact every limit holds, as the run said.
- `check_long_publish.py`: requires all four published files and compares shape; fail-closed (C10-043 fix right).
- `nse_history_audit.py`: unread sessions are counted apart and exit 1 (C11-034 fix right); 4 Dec run within limits.
- `merge_actions_log.mains_verdict` (C11-025): main's verdict wins, a cleared hand verdict is not revived; read.
- The 12 big moves of Oct-Dec that the Saturday audit leaves `unverified` all equal Screener's move to 4 decimals.
