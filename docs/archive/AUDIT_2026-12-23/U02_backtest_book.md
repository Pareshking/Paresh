# U02 backtest and model book: audit report (23 Dec 2026, HEAD 0667d53)

Reviewer U02_backtest_book. Read-only; no tracked file written (`git status` clean at the end). Scratch scripts:
`scratch:work/U02_backtest_book/` (each finding names the one it used).
Synthetic runs patch `nse_calendar.covers` to True where 2027 must be covered, as `tests/test_s245_last_session_fill.py`
does; everything else runs the repository's code unmodified.

## 1. Coverage

| File | Lines | Read | Diff since 20701ae reviewed |
|---|---|---|---|
| scripts/build_backtest_reference.py | 186 | 1-186 | +29 / -25 |
| src/engine/actions.py | 192 | 1-192 | +75 / -34 |
| src/engine/after_tax.py | 269 | 1-269 | +269 (new file) |
| src/engine/backtest_export.py | 320 | 1-320 | +94 / -67 |
| src/engine/backtest_page.py | 392 | 1-392 | +86 / -25 |
| src/engine/backtester.py | 2528 | 1-2528 | +574 / -303 (hunks of #838 read separately) |
| src/engine/book_accounting.py | 139 | 1-139 | +139 (new file) |
| src/engine/book_exposure.py | 143 | 1-143 | +54 / -8 |
| src/engine/book_risk.py | 187 | 1-187 | +40 / -24 |
| src/engine/corporate_actions.py | 539 | 1-539 | +99 / -21 |
| src/engine/exit_watch.py | 268 | 1-268 | +54 / -17 |
| src/engine/portfolio.py | 249 | 1-249 | +15 / -65 |
| src/engine/portfolio_report.py | 426 | 1-426 | +104 / -24 |
| src/engine/rebalance_calendar.py | 166 | 1-166 | +34 / -5 |
| src/engine/swap_evidence.py | 142 | 1-142 | +33 / -6 |

Callers read where a finding depends on them: `src/ui/views/backtest_view.py` (60-330, 1060-1090, 1150-1310,
1395-1454), `src/ui/views/portfolio_page.py` (150-182, 662-712, 780-860, 1160-1200, 1425-1445),
`src/ui/views/portfolio_view.py` (30-160, 202-350), `src/ui/book_series.py`, `src/engine/model_record.py`
(255-440), `src/engine/rank_history.py` (118-175), `src/loaders/nse_calendar.py`, `src/engine/liquidity.py`,
`src/engine/membership.members_on`, `src/ui/views/dashboard_home_view.py` (1366-1390, 1560-1660).

Docs read: BRIEF, `docs/BACKTEST_REQUIREMENTS.md`, `docs/TRACK_RECORD.md` §4-5, `docs/ACTIONS_REQUIREMENTS.md`,
TODO S111, S137, S245 (+ notes), S211 (TODO_DONE), HANDOVER "Found, not fixed", S278 rehearsal 1 notes, every
ALL_FINDINGS row naming one of the 15 files.

## 2. Findings

Summary: S1 1, S2 5, S3 1, Note 2. Three of them (U02-01, U02-02, U02-03) come from one root: code written before
S245 reads a fill date as its book's month, and from the January 2027 book the fill is the last session of the month
before. They can ship as one PR with one helper (`rebalance_calendar.fill_book`).

### U02-01  Portfolio's year-to-date "Mix in the book's size split" loses the January book: "–" all January 2027, then measured from 28 Jan for the rest of 2027
- Severity: S1
- Confidence: High (executed the page's filter and `size_mix` on synthetic indices; the live page not opened)
- Where: `src/ui/views/portfolio_page.py:797` (caller, another unit's file) with `src/engine/portfolio_report.py:341-364`
  (`size_mix`). Row label `YTD_ROWS` "Mix in the book’s size split", portfolio_page.py:55.
- What: The page keeps the rebalances strictly after 31 Dec of last year, and `size_mix` starts each segment at the
  close before the fill:
  ```
  portfolio_page.py:785  year_start = pd.Timestamp(year=p.as_of.year - 1, month=12, day=31)
  portfolio_page.py:797  ex_since = p.exposure[pd.to_datetime(p.exposure["date"]) > ytd_start] if len(p.exposure) else p.exposure
  portfolio_report.py:348    dates = list(size.index) + [as_of + pd.Timedelta(days=1)]
  portfolio_report.py:351        a, b = d - pd.Timedelta(days=1), min(dates[i + 1] - pd.Timedelta(days=1), as_of)
  ```
  The exposure's `date` is the fill (`book_exposure.books` keys by the period's start, the fill;
  `data/book_exposure.csv` rows are 2026-01-01, ..., 2026-11-02). Under the old rule the January 2026 book was filled
  on 1 Jan, after `ytd_start`, so the year started right. Under S245 the January 2027 book is filled on **31 Dec 2026
  = `ytd_start`**, and `>` drops it. From 1 Jan to 28 Jan 2027 no rebalance is left, `size_mix` returns None and the
  row reads "–" with the reason "no NSE index for Nano Cap and Ultra Nano Cap" (portfolio_page.py:801-802), which is
  false for the 750. From the 29 Jan fill to the end of 2027 the yardstick runs from the 28 Jan close, while the
  book's YTD beside it runs from 31 Dec, so the row and its "over/under" against the book are wrong by January's move.
  (A second, older and smaller error: `a = d - 1 day` applies each new mix from the signal close, one session before
  the book switched.)
- Evidence: executed (inline script in the session; same filter and function, four synthetic size indices each
  rising steadily, mix 25/25/25/25, fills 1 Oct, 2 Nov, 1 Dec, 31 Dec, 29 Jan, 26 Feb, exposure cut at `as_of`):
  ```
  2027-01-15 rebalances kept []             size_mix None  | the mix held since 31 Dec 0.967
  2027-02-15 rebalances kept ['2027-01-29'] size_mix 1.056 | the mix held since 31 Dec 2.842
  ```
- When it bites: every Portfolio view from the first January 2027 session (launch) to the end of 2027, every
  system, and again each January (each January book is filled on 31 Dec). Launch-relevant: yes.
- Prior: none found (grepped `size_mix`, `ex_since` in ALL_FINDINGS, TODO, HANDOVER, DATA_CORRECTNESS).
- Fix options:
  1. (Recommended) Open the year on the rebalance in force at `ytd_start`: keep the last fill on or before
     `ytd_start` plus every later one, and in `size_mix` start each segment at its fill's close (`a = d`), the first
     one clipped to `ytd_start`. ~8 lines and a test with a 31 Dec fill; also fixes the one-session shift at each
     rebalance. Moves the row's figure for 2026 slightly (the shift), which the owner sees in the before/after.
  2. One character: `>=` at :797. Fixes January's "–"; the yardstick then starts at the 30 Dec close (one December
     session inside 2027's YTD). Cheapest, leaves the shift.
- Not checked: the live page; whether the 750's freeze appends a 31 Dec row to `data/book_exposure.csv` exactly as the
  live tradebook does (by reading `update_track_record` was not done).

### U02-02  On a month's last session the record applies two pending fills but returns only the second's changes: the 31 Dec 2026 night drops the December rebalance (1 Dec) from Portfolio's trade history, trade tiles, exposure and the Dashboard's churn
- Severity: S2
- Confidence: High (executed)
- Where: `src/engine/backtester.py:2039-2051` (the pending loop resets `change_rows` for the second fill), consumed by
  `src/engine/model_record.py:372-440` (`with_live_month`), `rank_history.month_books`, Portfolio
  (portfolio_page.py:157-168, 1168-1175, 1433-1445), Dashboard (`dashboard_home_view.py:1572`).
- What: On the 31 Dec night the in-window loop stops at 30 Nov (`completed_month_window`) and two books are pending:
  December's (signal 30 Nov, fill 1 Dec) and January's (signal 30 Dec, fill 31 Dec). The loop applies both, but
  ```
  2040        if _n:
  ...
  2050            change_rows = []
  2051            live_ranks = {}
  ```
  so `month_changes` holds only the 31 Dec fill. `with_live_month` builds the live tradebook lines and the sold
  trades from `month_changes` and `fill_date` alone, so the 1 Dec rebalance's lines and its sales exist in no table
  until the first January session is on file (then the December book is in-window).
- Evidence: executed `dec31_night.py` (the S245 test market, seed 42, the record-like run of `_run`):
  ```
  == as_of 2026-12-31 ... basis sold book
  tradebook period starts (last 4): ['2026-09-01', '2026-10-01', '2026-11-02', '2026-12-31']
  closed trades exit dates (last 3): ['2026-10-01', '2026-11-02', '2026-12-31']
  == as_of 2027-01-01 ... basis rebalanced book
  tradebook period starts (last 4): ['2026-10-01', '2026-11-02', '2026-12-01', '2026-12-31']
  closed trades exit dates (last 3): ['2026-11-02', '2026-12-01', '2026-12-31']
  15 Dec: 1 Dec fill sold ['S18', 'S21', 'S22', 'S24'] bought ['S13', 'S19', 'S20', 'S29']
  ```
  The four 1 Dec sales and the 1 Dec rebalance vanish on 31 Dec and return on 1 Jan.
- When it bites: from the 31 Dec 2026 close being on file (after 22:30 IST and the sync) until the 1 Jan close is,
  i.e. the first one to two days of launch given GitHub's late starts; every system. Shown wrong: Portfolio's "Trade
  history" chart and its two CSVs, "Changed at a rebalance", the closed-trade tiles (wins, average win/loss, exits by
  rule), the sector/size history (no 1 Dec row), the Dashboard's churn average. Same on each later month's last
  session. Nothing frozen is affected (the freeze reads in-window months). Launch-relevant: yes.
- Prior: none found (grepped `change_rows`, `with_live_month`, `month_changes`; rehearsal 1's 31 Dec checks do not
  look at the trade history). Related: D2-006 (closed by the owner: a month is finished only at the next month's
  first session), which is why the December book is out of window that night.
- Fix options:
  1. (Recommended) Keep each pending fill's rows: collect `(fill_date, change_rows)` per pending fill, return the last
     as `month_changes` (unchanged for Actions) and all of them as `pending_changes`; `with_live_month` adds lines and
     sells for each fill. ~20 lines in two files, a test on the 31 Dec night. No figure moves.
  2. Only label it: a note on the 31 Dec night that the 1 Dec rebalance shows after the first January session. Cheap,
     leaves the tables short.
- Not checked: the live app on a last-session night; `month_books`' rank columns for the missing book.

### U02-03  Other places read an S245 fill date as its book's month: Portfolio's history labels, `month_books` keys, the whole-share tolerance
- Severity: S2 (labels and a lost book in `month_books`); the tolerance part is negligible in effect
- Confidence: High (executed for `month_books` and `whole_shares`; labels by reading)
- Where: `src/ui/views/portfolio_page.py:692` and `:702` (`MON[d.month - 1]`, `MON[c.month - 1]` on fill dates);
  `src/engine/rank_history.py:161` (`key = f"{pd.Timestamp(s):%Y-%m}"`, s = fill); `src/engine/book_accounting.py:27-28`.
- What:
  (a) Portfolio's size bars and industry heat map label each rebalance by its fill's month. From 1 Jan 2027 the
  1 Dec and 31 Dec fills both read "Dec", and every later book reads as the month before the one it holds.
  (b) `month_books` keys by fill month: the January book (fill 31 Dec) overwrites the December book under "2026-12",
  and there is no "2027-01"; the Dashboard's churn average (`dashboard_home_view.py:1572-1574`) loses that book.
  (c) X00-008's whole-share tolerance is meant "from the January 2027 book" (`WHOLE_SHARE_TOLERANCE_FROM = "2027-01"
  # the first book month it applies to`), but compares the fill's month:
  `fill.to_period("M") >= pd.Period(WHOLE_SHARE_TOLERANCE_FROM, freq="M")`, so the January book (fill 31 Dec) does
  not get it and the February book does. (`scripts/rehearse_january.py:149` checks the constant, not the behaviour.)
- Evidence: executed.
  ```
  month_books keys (last 3) ['2026-10', '2026-11', '2026-12']
  2026-12 book start 2026-12-30 names 8          # the January book's signal; the December book is gone
  2026-12-31 book month 2027-01 shares [4999, 4999]   # whole_shares, quotient 4999.9999999999995
  2027-01-29 book month 2027-02 shares [5000, 5000]
  ```
- When it bites: (a), (b) from the first January 2027 session, every month after; (c) only if a quotient lands within
  1e-9 of a whole number (none of 80 holdings did on 1 Dec, per X00-008), so practically never. Launch-relevant: (a)
  and (b) yes, cosmetic/count errors on launch pages.
- Prior: X00-008 (fixed 4 Dec; its fix misses the January book under S245). Labels and `month_books`: none found
  (grepped `MON[`, `month_books`, `fill_book`).
- Fix options:
  1. (Recommended, with U02-01) Use `rebalance_calendar.fill_book(d)` wherever a fill is turned into a month: the two
     labels, the `month_books` key, `whole_shares`' comparison. ~4 one-line changes plus a 31 Dec test each;
     `freeze_bundle` already does this (lines 129, 353, 357).
  2. Key by signal date + 1 month (`book_month`) where the signal is at hand. Same effect, more call-site plumbing.
- Not checked: other views outside the files read (grep found no further `%Y-%m` on a fill in `src/`).

### U02-04  A non-monthly Backtest run's month in progress is measured on the wrong book (C04-001's fix is incomplete)
- Severity: S2
- Confidence: High (executed)
- Where: `src/engine/backtester.py:2019` (pending), `:2235` (`fill_cost` key), `:2310-2331` (`fill_book_month`,
  "sold book"), `:2416-2434` (`closed_leg`); caller `backtest_view.py:378` (Rebalance every N trading days) and `:90`
  (`fill_rule_from=THROUGHOUT`), shown at `backtest_view.py:1268-1272`.
- What: C04-001 made `held_from` and `_member_day` monthly-only. The month-to-date path still maps every signal with
  `book_month(signal)` (= signal month + 1). For `rebal_freq != 21` a fill in the current month after its 1st is
  read as "today's close bought next month's book": the MTD is measured on the book held before the latest fill
  (`mtd_basis = "sold book"`), a `closed_leg` is built on a mid-month night, and two fills in one month overwrite one
  `fill_cost` key.
- Evidence: executed `nonmonthly_mtd.py` (30 synthetic stocks, `rebal_freq=10`, THROUGHOUT, as_of 22 Dec 2026):
  ```
  as_of 2026-12-22 signal 2026-12-16 fill 2026-12-17 basis sold book mtd_from 2026-11-30 strategy_mtd -0.022781
  curve 30 Nov -> as_of: -0.024511     # the same days off a longer run's curve, with the 3 and 17 Dec fills
  ```
- When it bites: any custom Backtest run with a frequency other than 21 that ends at the latest month: the "month in
  progress" sentence under the years table shows a figure for a book the run no longer holds. Not on the default page
  or the record (both monthly). Launch-relevant: no.
- Prior: C04-001 (fixed #763, "fix incomplete"); grepped `rebal_freq`, `non-21`.
- Fix options:
  1. (Recommended) One helper `_book_month_of(i)`: `book_month(signal)` when monthly, else the fill's month; use it at
     :2019, :2235, :2310. ~6 lines, a test with `rebal_freq=10`.
  2. Show no month-in-progress figure for non-monthly runs. 2 lines in the view.
  3. Take non-21 frequencies off the page (C04-001's other option). Loses a research setting.
- Not checked: the export and `short_books` (`fill_book` also assumes monthly fills; research only).

### U02-05  The stored after-tax figure includes one extra session (the first of the current month), held in the previous book
- Severity: S2 (small, systematic; it is the Backtest page's "after tax" row and its replay check)
- Confidence: High (executed)
- Where: `src/engine/after_tax.py:224-226`; caller `scripts/build_backtest_reference.py:136-152`.
- What: `run` values both replays at the frame's last row:
  ```
  224    last = frame.ffill().iloc[-1]
  225    end = pd.Timestamp(frame.index[-1])
  226    return res, [r.finish(end, last) for r in replays]
  ```
  The reference cuts the frame at the first session of the current month (it must, for the engine to count the last
  month as complete), so the replay ends one session after the backtest's curve, and under S245 that session is held
  in the previous book (the new book was bought at the curve's last close, a fill the in-window loop never strikes).
  The after-tax "a year" uses the curve's years (`yrs = bp.calendar_years(eq)`), and the Nifty 500's after-tax uses
  the curve's dates (`index_after_tax(n500, eq.index[0], eq.index[-1])`), so the rule's side alone carries the day.
  The `replay_gap_pts` check compares the same biased replay with the backtest, so the bias shows up as "gap".
- Evidence: executed `after_tax_lastday.py` (40 synthetic stocks, 2022-2026, frame to 1 Dec 2026):
  ```
  with every stock +6% on 1 Dec:   backtest a year 17.6785%   replay before tax 19.4250%   after tax 15.5164%
  with 1 Dec flat (control):       backtest a year 17.6785%   replay before tax 17.6767%   after tax 14.1224%
  ```
  On the real 16.9-year run the error is about the book's 1st-session move / 16.9 a year: ~0.06-0.1 pts on an
  ordinary day, above the 0.1 warning on a 2% day, and a refused write (`REPLAY_GAP_STOP_PTS` 0.5) on an ~8% day.
- When it bites: every weekly `backtest_reference` build; the page shows it to one decimal (15.2%), so it flips the
  last digit on an ordinary day. Launch-relevant: no.
- Prior: C10-018, C10-019 (the replay's home and gate; fixed); S245 notes (run 46574961786 refused for another
  cause). Grepped `finish(`, `after_liquidation`.
- Fix options:
  1. (Recommended) Value the replays at the curve's last session: `end = pd.Timestamp(res["equity_curve"].index[-1])`,
     `last = frame.ffill().loc[end]`. 2 lines; the gap check then measures only the replay's own pricing (the control
     run gives 0.002 pts), so `REPLAY_GAP_WARN_PTS` can tighten. Moves the stored after-tax figure once.
  2. Extend `Replay` to take the last pending fill too. More code, no gain for the stored figure.
- Not checked: the real long file (not on this machine), so the real 1 Dec 2026 effect is not measured.

### U02-06  The Backtest's history scores every stock the index ever listed, later joiners included, at each signal before 30 Nov 2026; its "Look-ahead: Checked" line does not say so
- Severity: S2 (a published research figure; it moves the Backtest's headline, so the owner decides)
- Confidence: High for the mechanism and the one-year measurement; the 17-year effect not measured
- Where: `src/engine/backtester.py:1131`, `:1209`, `:1158-1175` (`members_only_scoring_from` defaults to
  "2026-11-30"); callers that keep the default: `backtest_view.engine_kwargs` (:81-91),
  `scripts/build_backtest_reference.py:57-65`, `after_tax.run` (:205-211); the frame is `iu.ever_members(...)`
  (`backtest_view.py:305`, `bp.frame_for`). Page text: `backtest_view.py:1066-1068`.
- What: Before `members_only_scoring_from`, `_composite_z_score` z-scores each window over every priced column of the
  frame. The Backtest frame is every stock the index EVER listed, so the cross-section at a 2012 signal includes
  stocks that joined the Nifty 500 years later (index additions skew to recent winners) and stocks that had left.
  Membership is applied after scoring, but the window means and SDs, the ±3σ winsorising and so the window weights in
  the composite all move with that field: a look-ahead in the score. The record forward-dated members-only scoring
  to keep frozen months (DATA_CORRECTNESS rows 169, 212); the Backtest has no frozen months and already applies the
  record's other new rules throughout (S245 fill, the six-monthly reset), but not this one. The page's checklist
  says "Look-ahead ... Index lists are used from their effective date ... Checked".
- Evidence: executed `members_only.py` on NSE's committed two-year closes (`data_cache/nse_prices_closes.parquet`,
  to 4 Dec 2026), the Nifty 500's point-in-time list, the page's settings, Dec 2025 - Nov 2026:
  ```
  frame (541, 847) ever-members priced 847
  books (fill, names that differ): [... ('2026-06-30', 1), ('2026-07-31', 1), ... ('2026-10-30', 1)]   # 3 of 11
  total return: whole frame 12.6836%, members only 12.1423%
  ```
- When it bites: every Backtest figure for signals before 30 Nov 2026 (default run and every custom run), and the
  weekly reference's stored rows. Launch-relevant: no (research page), but it is a published number.
- Prior: DATA_CORRECTNESS §5 rows 169 and 212 (the model's forward-dated rule), C14-003 (research scripts). None on the
  Backtest page (grepped `MEMBERS_ONLY`, `members only`, `ever_members` in ALL_FINDINGS, TODO, docs).
- Fix options:
  1. (Recommended, owner to decide: it moves published Backtest figures) Score members only throughout on the
     Backtest: pass `members_only_scoring_from=rebalance_calendar.THROUGHOUT`-style date ("1990-01-01") in
     `engine_kwargs`, the reference build and `after_tax.run`, together, so "as tested" stays the page's own run.
     3 lines; one long-file run to measure before/after (S211's pattern: "Backtest figures before and after").
  2. Keep the run, change the checklist line to "Soft spot": the score's field before 30 Nov 2026 is every stock the
     index ever listed. Text only; leaves the look-ahead.
- Not checked: the 17-year default run (long file not here); whether rank ties or the ±3σ clamp make the long-run
  effect larger or smaller than this year's.

### U02-07  Speed: where a default-shaped run spends its time, and three bounded savings
- Severity: S3
- Confidence: High (measured on synthetic data of the long file's shape; the real file not available)
- Where: `src/engine/portfolio.py:155-192` (`apply_caps`), `src/engine/backtester.py:742-778` (`_fixed_buys`),
  `:514-532` (`_index_mask`, per signal `members_on` + `Index.isin`), `:2478-2498` (row-by-row `pd.to_datetime`),
  `:66-100` (`_rolling_high_at`); scoring in `calendar_momentum.period_sharpe_at` (U01's file).
- What / Evidence: executed `profile_default.py` and `time_parts.py` (4,869 sessions 2008-2026 x 1,430 symbols,
  listings/delistings and 0.5% holes, ~500 members changing twice a year, 22 industries, the page's settings, THROUGHOUT
  and the six-monthly rule). Wall 10.7-12.1 s (S204's real run: 17.7 s in Nov). Parts, wall time:
  ```
  _signal_scores 5.81 s (48%)   apply_caps 1.06 s   _rolling_high_at 0.81 s   _fixed_buys 0.80 s   _index_mask 0.71 s
  gap_log_returns 0.27 s        _drift_holdings 0.26 s   _book_return 0.16 s   schedule 0.11 s
  ```
  `apply_caps` and `_fixed_buys` spend their time in pandas label indexing of 20-row Series (`w[syms]`, 2,681 calls,
  pandas 3 Arrow-string `isin`/`take`), not in arithmetic. `_index_mask` replays the membership changes from the
  baseline at every signal. The stateful filter calls `pd.to_datetime` once per trade row (7,158 calls, 0.86 s under
  cProfile).
- When it bites: only on a snapshot miss or a custom Backtest run (the default page is served from
  `backtest_snapshot`), and the weekly reference (9 runs). Not launch.
- Prior: S204 (speed audit; 52W high and day loop done), S220 (parked to 2 Feb).
- Fix options (bounded by the measured time of each part; parity: weights must match to 1e-12, books exactly):
  1. numpy for `apply_caps` and `_fixed_buys` (integer group codes, arrays): up to ~1.9 s (~15%). ~60 lines; the
     risk is a numeric difference in a frozen replay, so run the parity gate. Recommended first.
  2. Membership mask once per distinct member day (a dict cache in `run_backtest`, or one boolean matrix): up to
     ~0.7 s. ~10 lines, no numeric change.
  3. Build the stateful filters on the frames (vectorised `pd.to_datetime`): ~0.5 s. ~10 lines, no numeric change.
  The biggest part, the window Sharpe's `DataFrame.std` per window per signal, is U01's (see leads).
- Not checked: the real long file's timings; memory.

### U02-08  Note: an unannounced closure (or a missing last-session file) on a month's last session moves the S245 signal back a session in every later replay
- Severity: Note (rare trigger; a stated rule and the code disagree)
- Confidence: High (executed)
- Where: `src/engine/rebalance_calendar.py:14-16` (docstring) vs `:63-65` (`month_sessions` returns the held
  sessions once the month has closed in the data); `tests/test_s245_last_session_fill.py`
  (`test_a_closure_on_the_planned_last_session_fills_at_the_next_one`) asserts the code's behaviour.
- What: The docstring and S245's done-when say "if NSE does not trade on the planned last session (a closure at
  short notice), the book is bought at the next session NSE holds". Live, the 30 Dec evening ranks the January book
  (`next_rebalance("2026-12-30")` = 30 Dec, 31 Dec). If NSE then does not trade on 31 Dec, every replay after the
  first January session (pages, the freeze, its stored book) re-derives the signal from the held sessions: ranked on
  29 Dec, bought at 30 Dec, a book nobody could have traded (the 29 Dec close was not known to be the second-last).
  The same happens if the price frame lacks the month's last session at replay time.
- Evidence: executed:
  ```
  as planned on 30 Dec: (Timestamp('2026-12-30'), Timestamp('2026-12-31'))
  replay after an unplanned 31 Dec closure: signal 2026-12-29 fill 2026-12-30
  ```
- When it bites: only on an unannounced full-day closure or a missing last-session file. Launch-relevant: only if
  31 Dec 2026 is lost.
- Prior: S245 notes ("an unannounced closure falls back to the next session"); none in ALL_FINDINGS (grepped
  `unannounced`, `short notice`).
- Fix options: 1. Owner picks one rule and the docstring/test follow; if "falls back", give `signal_day` the planned
  calendar (NSE's list as of the signal day) for months whose list covers them. ~15 lines. 2. Record it in
  DATA_CORRECTNESS §4 as accepted. Recommend 2 now (rare), 1 after launch.
- Not checked: how `update_track_record` / the S185 gate would react to a replayed fill date that differs from the
  live one.

### U02-09  Note: the trades download says "Membership on the signal date"; monthly runs rank on the book month's first day's list
- Severity: Note (wording on a look-ahead claim)
- Confidence: High (by reading)
- Where: `src/engine/backtest_export.py:222-232` ("Membership on the signal date, not today's list") against
  `backtester.py:1484-1490` / `rebalance_calendar.member_day` (first day of the book month for every monthly
  THROUGHOUT run).
- What: The rules file states the membership date as T; the engine reads the list of the book month's 1st (decided:
  NSE announces about four weeks ahead; the page's checklist says it). Only the export's sentence is off.
- Fix options: say "the index as it stood on the first day of the month the book holds (NSE announces changes about
  four weeks ahead)" for monthly runs. 1 line.
- Prior: C08-016 (timing words, fixed); none for the membership sentence.

## 3. Cross-unit leads

- `src/ui/views/portfolio_page.py:797` `> ytd_start` drops the 31 Dec fill (U02-01); `:692`, `:702` label fills by month (U02-03).
- `src/engine/rank_history.py:161` keys `month_books` by fill month; 1 Dec and 31 Dec collide (U02-03).
- `src/engine/model_record.py:372-440` `with_live_month` can add only one pending fill (U02-02).
- `src/engine/calendar_momentum.py:294` `period_sharpe_at`: 48% of a run (5.8 s), `DataFrame.std` per window per
  signal; a cumulative-sum form makes each window O(columns), but must pass the parity gate (float order).
- `src/ui/views/backtest_view.py:1066-1068` "Look-ahead ... Checked" (U02-06).
- `src/engine/portfolio_report.py:208` (mine, too small to file): `risk()`'s calendar-year slice starts at `.loc[31 Dec:]`,
  so in a year whose previous 31 Dec is no session (first: 2029, as 31 Dec 2028 is a Sunday) the year's first return is
  dropped; `year_slice` (C09-007) already has the right rule.

## 4. What is solid

- `rebalance_calendar` by execution: December 2026 signal 30 Dec / fill 31 Dec; March 2027 30/31 Mar; months ending on
  holidays (Mar 2025, Mar 2026) pick the right last two sessions; 2027 months in progress read "cannot tell" (S137).
  `member_day`, `fill_book`, `next_rebalance` and `closes_month` around 30-31 Dec and 1 Jan are right.
- Position accounting: 3,000 random `_fixed_buys` / `_let_winners_run` cases kept weights + cash = 1, no name above
  15%, no industry above 40%, no negative cash; `_drift_holdings` keeps cash. The share-lot replay (`after_tax`)
  reproduces the engine's curve to 0.002 pts a year (U02-05's control): no money appears or disappears.
- Look-ahead: prices, EMA, 52-week high, all-time high, liquidity, inverse-volatility window and pins all read the
  signal row or earlier; C04-001's `held_from`/`_member_day` fix holds for the window and the membership.
- C04-021 (the "Dec 2009" month) is fixed: `months()` starts at Jan 2010 from a 31 Dec 2009 fill, `years_table` has no
  2009 row (executed).
- `corporate_actions.adjust_prices`: re-verifies each event against the prices in hand, so a restated or
  already-adjusted frame and a duplicate event are not applied twice; renamed HEG is logged under both tickers.
