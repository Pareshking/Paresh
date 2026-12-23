# U03_record: the track record, its freeze, the S185 gate and the year turn

Reviewer U03_record, 23 Dec 2026, HEAD 0667d53 (origin/main). Read-only: nothing tracked was written (`git status --short`
empty at the end; `src/engine/__pycache__`, `scripts/__pycache__` are gitignored). Scratch scripts are in
`scratch:work/U03_record/` (`yearturn.py`, `bench_lag.py`, `two_fills.py`,
`gitsim/`). Every execution below ran from the repo root with
`. (the audit venv)/bin/activate; PYTHONPATH=. PYTHONDONTWRITEBYTECODE=1 APP_PACK_OFF=1`.

Counts: S1 1, S2 3, S3 0, Note 6.

## 1. Coverage

| File | Lines | Read | Diff since 20701ae reviewed |
|---|---|---|---|
| .github/workflows/backtest_reference.yml | 62 | read 1-62 | +17/-15 |
| .github/workflows/canonical_parity.yml | 52 | read 1-52 | none |
| .github/workflows/monthly_track_record.yml | 311 | read 1-311 | +66/-38 |
| .github/workflows/s198_measure.yml | 82 | read 1-82 | +2/-5 |
| scripts/canonical_parity_check.py | 467 | read 1-467 | +106/-35 |
| scripts/precompute_systems.py | 78 | read 1-78 | +5/-5 |
| scripts/rehearse_ci.py | 138 | read 1-138 | new (+138) |
| scripts/rehearse_january.py | 887 | read 1-887 | new (+887) |
| scripts/replay_frozen_month.py | 219 | read 1-219 | +100/-28 |
| scripts/s198_measure.py | 655 | read 1-655 | +18/-5 |
| scripts/s226_measure.py | 290 | read 1-290 | +12/-11 |
| scripts/track_record_r2_copy.py | 92 | read 1-92 | +3/-6 |
| scripts/update_track_record.py | 707 | read 1-707 | +209/-54 |
| src/engine/extra_universe.py | 221 | read 1-221 | +80/-27 |
| src/engine/freeze_bundle.py | 530 | read 1-530 | +238/-10 |
| src/engine/membership.py | 277 | read 1-277 | +56/-4 |
| src/engine/model_record.py | 444 | read 1-444 | +126/-14 |
| src/engine/parity_audit.py | 197 | read 1-197 | +34/-0 |
| src/engine/portfolio_history.py | 56 | read 1-56 | +7/-12 |
| src/engine/systems.py | 231 | read 1-231 | +83/-7 |
| src/engine/track_record.py | 847 | read 1-847 | +165/-34 |
| src/engine/ultra_nano.py | 195 | read 1-195 | +2/-1 |
| src/ui/book_series.py | 120 | read 1-120 | +58/-5 |
| src/ui/canonical_book.py | 91 | read 1-91 | none |
| src/ui/holdings_store.py | 42 | read 1-42 | +19/-66 |
| src/ui/model_plan.py | 85 | read 1-85 | +56/-8 |
| src/ui/record_line.py | 130 | read 1-130 | +24/-6 |

Read for context (callers/callees, not in the unit): `src/engine/rebalance_calendar.py` (all),
`src/engine/backtester.py` 530-630, 1178-1232, 1306-1404, 1408-1490, 1900-1945, 1990-2075, 2380-2480,
`src/loaders/nse_prices.py` (`basis_frame`, `blend_screener`), `scripts/commit_and_push.sh`,
`scripts/resolve_rebase_conflict.sh`, `src/engine/rank_history.py` (`month_books`), `src/ui/views/portfolio_page.py`
(tradebook uses, `_systems` 240-300), `src/loaders/price_loader.py` 26-41, `src/loaders/benchmark_store.py`,
`.github/workflows/daily_sync.yml` (cron, benchmark steps), `tests/test_shadow_books.py`, the brief's docs and TODO rows.

## 2. Findings

### U03_record-01  On 31 Dec 2026 the December rebalance drops out of Portfolio's trade history (two pending fills, only the later one added)
- Severity: S1
- Confidence: High for the mechanism (engine + `with_live_month` executed); Medium for exactly what each Portfolio
  section shows (page code read, page not rendered).
- Where: `src/engine/model_record.py:372-409` (`with_live_month`), called at `src/engine/model_record.py:354`;
  window from `model_record.py:276` (`months = months_to_cover(prices.index[-1], start)`); consumers
  `src/ui/views/portfolio_page.py:157` (sizes from the tradebook for non-750 systems), `:1168` (per-rebalance
  bought/sold/held counts), `:1433-1440` (Trade history expander and its CSV); `closed_trades` (exit statistics).
- What: the record's backtest window ends at the last completed month; `with_live_month` adds to `tradebook` and
  `closed_trades` the changes of **one** pending fill, `live_meta["fill_date"]`. On the S245 transition night there
  are two fills outside the window: the December book (old rule, filled 1 Dec, outside the November window) and the
  January book (new rule, filled at the 31 Dec close). Only the 31 Dec fill is added, so the December book's period
  and the trades of 1 Dec (its buys, and the November book's exits) vanish; the 31 Dec rows then sell names the history
  never shows being bought.
- Evidence:
  ```python
  # model_record.py:380-407
  changes = result.get("month_changes")
  meta = result.get("live_meta") or {}
  fill = meta.get("fill_date")
  ...
  for r in changes.to_dict("records"):
      ...
          "Period Start": fill,
  ...
  book = book.loc[pd.to_datetime(book["Period Start"], errors="coerce") != fill]
  result["tradebook"] = pd.concat([book, live], ignore_index=True)
  ```
  Verified by execution (`work/U03_record/two_fills.py`: synthetic 60 names, `TRACK_RECORD_CONFIG` through
  `run_backtest_kwargs`, `stateful_history=True`, `history_start` 1 Oct 2026, `months = months_to_cover(...)` as the
  record counts it, then `with_live_month`):
  ```
  data to 2026-12-30: live fill 01 Dec, signal 30 Nov; tradebook periods ['01 Oct 2026', '02 Nov 2026', '01 Dec 2026']; closed-trade exits ['02 Nov 2026', '01 Dec 2026']
  data to 2026-12-31: live fill 31 Dec, signal 30 Dec; tradebook periods ['01 Oct 2026', '02 Nov 2026', '31 Dec 2026']; closed-trade exits ['02 Nov 2026', '31 Dec 2026']
  data to 2027-01-04: live fill 31 Dec, signal 30 Dec; tradebook periods ['01 Oct 2026', '02 Nov 2026', '01 Dec 2026', '31 Dec 2026']; closed-trade exits ['02 Nov 2026', '01 Dec 2026', '31 Dec 2026']
  ```
- When it bites: from the moment the 31 Dec closes are on file (the 22:35 IST sync of 31 Dec, S278) until the
  1 Jan closes land (evening of 1 Jan): the whole of launch day. Portfolio for every system: "Trade history: every
  trade and every rebalance line" and its CSV lose the 1 Dec rebalance; per-rebalance counts lose a row; exit
  statistics lose the 1 Dec exits; for Nano, the 1000 and Combined the size history read from the tradebook loses
  December. One-time: from January each book fills at the last session of the month before, inside the completed
  window, so only one fill is ever pending again (reasoned from the calendar; with data to 29 Jan the run shows all
  four periods). If 1 Jan 2027 were an NSE holiday (the 2027 list is missing, S137) it would last to 4 Jan.
  Launch-relevant: yes. Rehearsal 1 read Portfolio on the 31 Dec sandbox for the month figure, value and sizes, not
  the trade history (`docs/archive/S278_REHEARSAL_1_2026-12-15.md:39-43`).
- Prior: S264 C04-004 and D2-004 (second pending fill's cost and sizing, fixed 11 Dec) cover the engine's money, not
  the history tables; `tests/test_s264_c04_004_d2_004_second_pending_fill.py` checks the later tradebook only. None
  found for the history tables (grepped ALL_FINDINGS, HANDOVER, TODO for `with_live_month`, `pending fill`,
  `month_changes`, `two fills`).
- Fix options:
  1. (Recommended) Have the backtester keep each pending fill's change rows (`live_meta["pending"]` as a list of
     `{fill_date, signal_date, changes}`) and let `with_live_month` add every one, each with its own `Period Start`
     and label ending at the next fill. ~30-40 lines + one test on the 30/31 Dec/4 Jan dates above. Risk: low; the
     Actions planner reads `month_changes` and is untouched.
  2. For this one night only: when two fills are pending, extend `months` by one in `record_run_uncached` so the
     1 Dec fill falls inside the window. ~5 lines; but the window would then include an incomplete month, which the
     record's curve and `awaiting_freeze` assume never happens; not recommended.
  3. Accept it and say so: a line under Trade history on 31 Dec/1 Jan. Zero engineering, but a launch-day page shows
     sells of names it never bought.
- Not checked: the rendered Portfolio page on a 31 Dec sandbox; whether the 750's `book_exposure.csv` (written by the
  freeze, not the page) is affected (it is written from the freeze's own window, so probably not).

### U03_record-02  A benchmark file one session behind the price frame makes the freeze skip December silently, on a green run
- Severity: S2
- Confidence: High (executed on synthetic data; code path read to the exit)
- Where: `scripts/update_track_record.py:417-421` (benchmark checked only for `.empty`), `:476-479` (`as_of` and
  `months` from the NSE frame), `src/engine/backtester.py:1310-1316` (frame cut to the benchmark's end),
  `scripts/update_track_record.py:693-695` (exit 0 when nothing was added), `.github/workflows/monthly_track_record.yml`
  (no benchmark step; `data/benchmarks.csv` is the checkout's copy, written only by `daily_sync.yml:159-166`).
- What: the freeze counts `months` from the NSE frame's last session (extended from R2 inside this job), but
  `run_backtest` silently cuts the frame to the benchmark's last date. When `data/benchmarks.csv` in the checkout ends
  before the frame (December's last session on file, January's first not yet), the window shifts back a month, the
  run sees October and November only, both already frozen, so `added` is empty, the parity refusal is ignored
  (`if refusal and added ...`), and the script prints "no new closed months; file untouched" and exits 0. The fail
  step (`not_frozen.txt`) is fed only by a non-zero exit, so the run is green and no alert fires.
- Evidence:
  ```python
  # update_track_record.py:417-421, 476-479
  benchmark = fetch_benchmark_history(period=args.period)
  if benchmark.empty:
      ...
      return 1
  ...
  as_of = pd.Timestamp(nse.index[-1])
  months = months_to_cover(as_of, start)
  # backtester.py:1314-1316
  common_as_of = min(pd.Timestamp(prices.index.max()), pd.Timestamp(benchmark_input.index.max()))
  prices = prices.loc[:common_as_of]
  benchmark_input = benchmark_input.loc[:common_as_of]
  ```
  Verified by execution (`work/U03_record/bench_lag.py`: prices to 4 Jan 2027, inception 2026-10, `finalize_months`
  on an empty ledger):
  ```
  benchmark to 4 Jan: backtest_months=3; curve 01 Oct 2026 -> 31 Dec 2026; added ['2026-10', '2026-11', '2026-12']
  benchmark to 31 Dec: backtest_months=3; curve 01 Sep 2026 -> 30 Nov 2026; added ['2026-10', '2026-11']
  ```
  With October and November in the ledger the second case adds nothing. Timing: the freeze's cron is 19:00 UTC on
  the 1st-5th; the daily sync's cron is 17:30 UTC and its benchmark commits landed at 20:55, 21:27 and 19:06 UTC on
  22, 21 and 18 Dec (`git log -- data/benchmarks.csv`); the benchmark step only warns on failure
  (`daily_sync.yml:166`: `|| echo "::warning::Benchmark update failed; the committed file is used."`).
- When it bites: any freeze night where the freeze checks out a commit whose `benchmarks.csv` lacks the frame's last
  session: a freeze that starts before that night's daily-sync commit, or a night the benchmark step failed. Each later
  day of 1-5 Jan retries, so a one-night lag only delays December; a lag that lasts to the 5th leaves December
  unfrozen until February with every run green (Portfolio keeps reading December off the curve, S286, so nothing on
  the page says the freeze did not happen). It applies to every system and shadow. The same cut shifts the parity
  replay's window, which is why the refusal would also have fired had anything been added. Launch-relevant: yes (the
  1-5 Jan freeze is a launch criterion: "the 1-5 Jan freeze green on all three"). Rehearsal never meets it:
  `rehearse_january.py prepare` extends the benchmarks before each night.
- Prior: none found (grepped ALL_FINDINGS, HANDOVER, TODO, DATA_CORRECTNESS for `benchmark` + `lag|behind|common_as_of`,
  `no new closed months`). C09-016 (fixed) is the page-side cousin (a lagging price file re-computing a frozen month).
- Fix options:
  1. (Recommended) Refuse in the freeze when the benchmark's last session is before `as_of`
     (`if benchmark.index.max() < as_of: print("✗ benchmark ends ..."); return 1`), so the system lands in
     `not_frozen.txt` and the run fails loudly; the next day retries. ~5 lines + one test. Gives up nothing.
  2. Also add a "Extend the benchmark closes" step (`build_benchmarks.py --update`) to `monthly_track_record.yml`
     before the freeze, so the job does not depend on the daily sync's timing. ~6 lines of YAML; one more NSE fetch per
     run (five a month).
  3. Have `finalize_months` (or the script) fail when `months_to_cover(as_of)` would close a month the curve does not
     reach. Catches every cause of a short curve, not just the benchmark; ~10 lines; risk of refusing a legitimate
     first-month case, needs care.
- Not checked: the real GitHub start times of the 1-5 Dec freeze runs against that night's daily-sync commit (whether
  this already happened once); whether the R2 NSE closes for day D can be on R2 before `benchmarks.csv` for day D is
  committed (same daily sync, so the window may be narrow on a normal night).

### U03_record-03  A queued or overlapping freeze run checks out its trigger commit: it can re-freeze a frozen month and, on a conflict, its copy of the ledgers and `record_books.json` replaces main's
- Severity: S2
- Confidence: High for the mechanism (local git simulation with the repo's own scripts); Medium for frequency.
- Where: `.github/workflows/monthly_track_record.yml:28-32` (concurrency: queue, not cancel), `:44-45`
  (`actions/checkout@v7` with no `ref`, so `github.sha` of the trigger), `:255-265` (commit with this run's copy
  winning), `:276` (`REPLAY_SINCE: ${{ inputs.replay_since || github.sha }}`); `scripts/resolve_rebase_conflict.sh:53-58`
  (`--theirs`, "this run's copy"); `src/engine/freeze_bundle.py:426-432` (`fetch` returns R2's **current** revision).
- What: a run created while another freeze run is running (a dispatch by the catch-up or by hand during a scheduled
  run; GitHub creates scheduled runs 5-25 h late) waits in the queue with the commit it was created on. Its checkout
  lacks the first run's freeze, so it freezes the same month again, on later data, and publishes its own bundles
  (which become R2's current revision, the one the S185 gate and the replay read next month, not the ledger's
  `freeze_revision`). At the push, a conflict on `data/track_record*.json` or `data/record_books.json` is resolved to
  this run's copy: the 750's frozen month is rewritten with the second run's numbers, and `record_books.json` loses
  the stored books of any system the second run did not freeze. A conflict on a file outside the PATHSPEC
  (`book_exposure.csv`, `nse_prices/actions.parquet`, `notes.json`) aborts the push instead.
- Evidence:
  ```yaml
  # monthly_track_record.yml:28-32, 44-45
  concurrency:
    group: track-record
    cancel-in-progress: false
  ...
      - name: Checkout Repository
        uses: actions/checkout@v7
  # :263-265
  bash scripts/commit_and_push.sh -m "chore(track-record): freeze closed month(s) [skip ci]" \
    --what "the track record" \
    'data/track_record*.json' data/record_books.json data/former_member_prices.parquet data/former_member_prices.json
  ```
  Verified by execution (`work/U03_record/gitsim/`: a local bare origin and two clones at the same commit, copies of
  `commit_and_push.sh` and `resolve_rebase_conflict.sh`; run 1 freezes the 750 December as RUN1 and Nano December;
  run 2, from the older commit, freezes the 750 December as RUN2 and Nano refuses):
  ```
  ::warning::Rebase conflict on data/record_books.json: kept this run's copy.
  ::warning::Rebase conflict on data/track_record.json: kept this run's copy.
  Pushed the track record on attempt 2.
  ```
  Result on origin: the 750's December holds RUN2's numbers; Nano's ledger keeps RUN1's December, but
  `record_books.json["nano"]` holds only `['2026-11']`. The replay step (`REPLAY_SINCE` = the stale `github.sha`)
  then fails Nano ("no stored book"), so that half is loud; the rewritten 750 month is not, because its replay
  compares RUN2's bundle with RUN2's row.
- When it bites: two freeze runs within one run's length (4-7 min measured: `gh run list` shows the November
  freeze dispatch 46785452489 took 6 min), the second created before the first pushes. Month-turn nights are when
  dispatches happen (1-2 Dec: three manual dispatches, two failed). On identical data the rewrite is byte-identical
  except `as_of`/revision fields; on data that moved in between (a restated close, a later session, a benchmark that
  caught up, U03_record-02) a frozen month changes, against the append-only rule. Launch-relevant: yes, the 1-5 Jan
  freeze nights.
- Prior: S264 K01-002/K01-013 (fixed 4 Dec) chose "this run's copy wins" for conflicts, reasoning that the ledger is
  append-only; neither considered a run whose checkout predates the other run's freeze. None found for the stale
  checkout (grepped ALL_FINDINGS, HANDOVER for `github.sha`, `stale checkout`, `queued`, `concurrency`,
  `freeze_revision`).
- Fix options:
  1. (Recommended) Check out the branch head, not the trigger commit: `with: ref: main` (or `ref: ${{ github.ref }}`)
     in the checkout step, and set `REPLAY_SINCE` to `git rev-parse HEAD` taken right after checkout when no input is
     given. A queued run then sees the first run's months and adds nothing. ~3 lines of YAML. Gives up: a dispatch can
     no longer freeze from an older commit (no use case found).
  2. Make the conflict month-wise: merge the two ledgers / `record_books.json` by month with main's months winning and
     only new months taken from this run (a small Python resolver for those two files). ~40 lines + tests; also
     protects against any other writer.
  3. In `_books_formed_then` and `replay_frozen_month`, read the bundle whose sha256 equals the ledger's
     `freeze_revision`, not R2's current one. ~15 lines; closes the gate half even if a second bundle is published.
- Not checked: GitHub's exact behaviour for a pending run's `GITHUB_SHA` when it waits in a concurrency queue (taken
  from GitHub's documented "commit at the time the run was triggered"; not re-verified on a live run); whether the
  catch-up (`data_catchup.py`) can dispatch while a scheduled freeze runs.

### U03_record-04  The Nifty 1000's "formed without N members" note never checks the live book's signal session
- Severity: S2
- Confidence: High (executed)
- Where: `src/engine/model_record.py:323-327` (`result["unpriced"] = unpriced_members(prices, membership, start, months)`),
  `src/engine/systems.py:197-230` (`for k in range(months): month = start + k; day = rc.signal_day(month - 1, idx)`),
  shown by `src/ui/canonical_book.py:73-91` on Actions (`src/ui/views/actions_page.py:767-768`).
- What: `months` is the number of completed months, so the check covers the books of completed months only (whose
  freeze already refuses on a gap), never the live book the page is showing. On 30 Dec (signal of the January book)
  and through January, a 1000 member with no 30 Dec close is silently left out of the January book's ranking, and
  Actions shows no note; the freeze will refuse the month only in early February. The same has been true of every
  live book since the 1000's first month.
- Evidence: the loop above; executed on a synthetic three-member list where member C has no close on 30 Dec:
  ```
  months as record_run counts them (1 on 30/31 Dec, 2 on 4 Jan) -> {}
  months=3 -> {'2026-12-30': ['C']}
  ```
  On today's data the note would be empty either way: every 1000 member has an NSE close on 30 Oct and 30 Nov, and
  since 1 Oct only ICICILIFE has missing sessions (14, its pre-rename history under ICICIPRULI, aliased).
- When it bites: a 1000 member not traded on 30 Dec (suspension, a new listing, a name NSE's file omits that day;
  CLAUDE.md: "NSE's files do not list a security on days NSE did not deal in it"): Actions on 30 Dec-31 Dec shows the
  January buys with no note that the book was formed from part of the index (S175/S194 F4 promise). Launch-relevant:
  yes (the January 1000 book is traded at the 31 Dec fill).
- Prior: S175 (the note) and S194 F4; none found for the window (grepped ALL_FINDINGS, TODO, HANDOVER for `unpriced`,
  `formed without`).
- Fix options:
  1. (Recommended) In `record_run_uncached`, check the live book's signal too: call
     `unpriced_members(..., months + 1)` (and `+ 2` on the transition night when two books are pending), or check
     `result["live_meta"]["signal_date"]` directly. ~5 lines + a test with a 30 Dec gap.
  2. Have the freeze's own check (`update_track_record.py:501`) also cover the live book, printing a warning (not a
     refusal) so the morning log names it. ~5 lines; log only, page still silent.
- Not checked: whether a February refusal on such a gap could deadlock against the pinned January book (a backfilled
  close moving the book against the stored one): reasoned, not executed.

### U03_record-05  Note: the breadth shadow's first month pays a 15 bps switch from an assumed 100% book
- Severity: Note (the behaviour is pinned by a test, so it reads as chosen; questioned here)
- Confidence: High (executed)
- Where: `scripts/update_track_record.py:115` (`prev = months.get(str(period - 1), {}).get("overlay", {}).get("exposure", 1.0)`),
  `src/engine/track_record.py:316-317`; pinned by `tests/test_shadow_books.py:96` (`overlay_month(curve, dec, 0.5, 1.0, ...)`).
- What: the first month (December 2026, `docs/TRACK_RECORD.md` section 10) has no previous exposure, so it defaults
  to 1.0 and the month pays `|0.5 - 1.0| x 30 bps`. The engine's own entry cost is already inside the daily path and
  scaled by the exposure (`growth = prod(1 + exposure * daily + ...)`), so a book that starts at 50% pays its entry
  twice in part. Breadth on 30 Nov was 49.29% (60% threshold), so December will be at 50%. Executed: first month at
  50%: prev 1.0 gives +1.231909%, prev 0.5 gives +1.383984%, a 0.152 pp difference written once into a frozen
  ledger. The 19 Nov dry run (TRACK_RECORD.md section 10) included the same charge.
- Suggestion: `prev = ... .get("exposure", exposure)` for the first month (one line, test line 96 changes). Owner's
  call: it changes a shadow record's first frozen figure before it is struck.

### U03_record-06  Note: `GAP_RETURNS_FROM` governs the record but is not in `TRACK_RECORD_CONFIG` or the fingerprint
- Severity: Note
- Where: `src/engine/calendar_momentum.py:250` (`GAP_RETURNS_FROM = "2026-12-01"`), `src/engine/backtester.py:1211`
  (`gap_returns_from: str | None = GAP_RETURNS_FROM`, a default), `src/engine/track_record.py:56-140`
  (`TRACK_RECORD_CONFIG`: `window_rule_from`, `fill_rule_from`, `nse_sector_cap_from`, no gap key).
- What: the rule that changed the Sharpe's volatility from the 1 Dec signal (S264 C04-031) reaches the record only
  through an engine default, so it is in no month's fingerprint; a later change of the default would move replays of
  December/January with no fingerprint change. This is the class D2-002 fixed for `fill_rule_from`. Bundles store
  the run kwargs (S185), so a bundle replay is protected; a page replay is not.
- Suggestion: add `"gap_returns_from": "2026-12-01"` as a FORWARD_DATED key and pass it through
  `run_backtest_kwargs`, before the December freeze; fingerprints of months before December do not change (the key
  is absent for them). ~4 lines.

### U03_record-07  Note: `window_rule_from` is keyed by signal date, so an unscheduled 30/31 Dec closure would split the January book from its fingerprint
- Severity: Note
- Where: `src/engine/track_record.py:93` (`"window_rule_from": "2026-12-30"`), `:498-505` (FORWARD_DATED_KEYS vs
  BOOK_MONTH_KEYS).
- What: the other January rules (`fill_rule_from`, `nse_sector_cap_from`) are book-month keys ("2027-01"); the window
  rule is a date. If NSE closed on 30 Dec (or the 2027 calendar moved the second-last session), the January book
  would be signalled on 29 Dec, before the key, and use the legacy window, while `config_for_month("2027-01")`
  includes the key. Executed: fingerprints 2026-12 `5970eb248f0e` (without the three keys), 2027-01 `838b028c72a0`
  (with them). Suggestion: make it a BOOK_MONTH key "2027-01" (identical result on the expected calendar). ~2 lines.

### U03_record-08  Note: canonical parity's `actions_plan` check almost never runs
- Severity: Note
- Where: `scripts/canonical_parity_check.py:421-429`.
- What: it compares only when the published ranking's date equals the live book's signal date; the ranking is
  published every session, the signal once a month, so the check is SKIP except on the signal night itself (30 Dec
  is one). It reads as coverage in the nightly report. Suggestion: compare the planner against the live book of the
  latest signal using the ranking of that date from rank history, or report the SKIP count so it is not read as a pass.

### U03_record-09  Note: the ledger's R2 copy leaves out the shadow ledgers and `record_books.json`, and names a reader that does not exist
- Severity: Note
- Where: `scripts/track_record_r2_copy.py:8` ("Read by: this check, and the app's backup path if git's copy is ever
  unavailable"), `:22-23` (four ledgers only).
- What: no code reads `record/ledger/` (grepped `src`, `scripts`, `.github`: only `r2_retention.py:163` keeps it), and
  the shadow ledgers plus `data/record_books.json` (the S185 stored books the pins and the gate read) are not copied.
  Either the docstring or the list is wrong. Suggestion: fix the docstring ("read by this check only") and add
  `record_books.json` if the copy is meant as a backup of the record's evidence. CLAUDE.md: "Nothing is written that
  nothing reads."

### U03_record-10  Note (focus question 6): the rehearsal runs the production Python, not the production workflow
- Severity: Note
- What: `scripts/rehearse_january.py` runs the real entry points (`update_track_record.py` with `--archive-dir`,
  `precompute_systems.py`, `sync_former_member_prices.py`, `build_extra_universe` behind mocks) and
  `scripts/rehearse_ci.py` reads its commands from `v1-full-validation.yml` (no drift). Not exercised: the R2 gate
  path (`--archive-dir` replaces `freeze_bundle.fetch`), the workflow's checkout SHA, concurrency and commit/conflict
  policy (U03_record-03), the replay step, the fail step, and a benchmark behind the prices (U03_record-02:
  `prepare` always extends the benchmark). `PRECOMPUTE_750` and `BOOKS` in the rehearsal are hand-written
  equivalents of the workflow's steps, so a change to the YAML does not reach the rehearsal.
- Suggestion: for rehearsal 2 (24 Dec), one night with `data/benchmarks.csv` cut a session short, and one with two
  freeze runs started from the same commit, both against a local bare origin as in `work/U03_record/gitsim/`.

## 3. Answers to the focus questions (short)
1. 1-5 Jan freeze: each night freezes what `finalize_months` finds closed; later nights add nothing. December can be
   skipped silently (U03_record-02) or re-frozen by a stale queued run (U03_record-03). It cannot be frozen on
   post-31-Dec prices by design (the curve's December ends at its last session; the 1 Jan session only marks it
   closed). Not frozen before 22:30 IST settle: the first cron is 00:30 IST on 2 Jan.
2. Year turn 2026-12 -> 2027-01: no arithmetic defect found. Executed (`yearturn.py`): signal(Dec) 30 Dec;
   member_day(30 Dec) 1 Jan 2027; fill_book(31 Dec) 2027-01; months_to_cover(1 Jan 2027, 2026-01) 12; finalize adds
   2026-12 on 4 Jan data, nothing on 31 Dec; `awaiting_freeze` returns 2026-12; string month keys sort correctly.
   Next rebalance after 31 Dec reads 28/29 Jan on the weekday fallback (S137, known).
3. January rules: fingerprints 2026-10/11 `4cc739e503d7` (match the ledgers), 2026-12 `5970eb248f0e`, 2027-01/02
   `838b028c72a0`; old months replay on their own rules (`AS_BEFORE_ADDED` for the November v1 bundles, 30 Nov signal
   on the legacy window, no gap returns). Gaps: U03_record-06 and -07.
4. S185 and parity gates: no pass-wrong or refuse-legit case found for 1-5 Jan beyond U03_record-03 (gate reads
   R2's current bundle, not the ledger's revision). New shadows (mid25, long20) have no prior, so nothing is compared
   until February; Ultra Nano's stored names absent from NSE closes are priced through Screener (as designed).
5. Pages: 30 Dec, Actions shows the January book checked at the 30 Dec close (Combined: "Nothing to sell or buy",
   S305). 31 Dec-1 Jan: trade history without the December rebalance (U03_record-01); the 1000 note silent on 30 Dec
   gaps (U03_record-04). 1-4 Jan: December read off the curve (S286) until the freeze.
6. See U03_record-10.

## 4. Cross-unit leads
- `src/engine/rank_history.py` (`month_books`): keyed by the fill month (`f"{pd.Timestamp(s):%Y-%m}"`); on and after
  31 Dec the January book (filled 31 Dec) takes key `2026-12` and the December book is dropped (executed:
  keys `['2026-10','2026-11','2026-12']`, `'2026-12'` starts 30 Dec). Readers: Dashboard churn line, parity
  `hard_caps`.
- `src/engine/model_record.py` / Combined: `record_run_uncached` applies no `systems.last_month` cut, so on 31 Dec
  Combined's live book may be a January book while its Actions says the record ends 31 Dec (S305). Not verified.
- `src/engine/backtester.py` (pending fills, `live_meta`): exposes only the last pending fill's `month_changes`; the
  fix for U03_record-01 belongs there.
- Membership changes dated 31 Dec / 1 Jan for the 750 and the 1000 against `member_day` = 1 Jan: the live 30 Dec book
  and the record may rank on different lists if a change is dated 31 Dec. Not verified.
- `scripts/build_benchmarks.py` year-turn robustness and its warning-only failure (feeds U03_record-02).

## 5. What is solid
- `config_for_month` / per-month fingerprints across the year turn, and `AS_BEFORE_ADDED` for November's v1 bundles.
- `rebalance_calendar` signal, fill, member and next-rebalance dates over 29 Dec-4 Jan (executed).
- `freeze_bundle` month_book / fill_book / held_books / pins, including aliases (HEG->HEGAM, ICICIPRULI->ICICILIFE,
  SHUKRAPHAR->SHUKRAMED).
- First-month shadow freezes (no prior, not compared) and mid25/long20 doing nothing until February.
- Freeze job runtime 4-7 min against its 30-min timeout.
