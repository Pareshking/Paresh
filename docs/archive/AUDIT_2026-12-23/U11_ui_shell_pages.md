# U11_ui_shell_pages: the page shell, Configuration, Guide, Indices, Market, Sectors (audit of 23 Dec 2026)

Repository read at HEAD 0667d53 (22 Dec 2026). Read-only. Reproductions ran in the audit venv from the repo root; their
scripts are in `work/U11_ui_shell_pages/`. The early runs may have written gitignored `__pycache__` files under `src/`.
The later runs used `PYTHONDONTWRITEBYTECODE=1`. `git status` stayed clean. A temporary parquet in the work folder was
deleted.

## 1. Coverage

| File | Lines | Read | Diff since 20701ae (reviewed) |
|---|---|---|---|
| src/ui/__init__.py | 3 | 1-3 | none |
| src/ui/components.py | 579 | 1-579 | +85 / -173 |
| src/ui/daily_history.py | 103 | 1-103 | +19 / -10 |
| src/ui/ema_utils.py | 3 | 1-3 | none |
| src/ui/formats.py | 465 | 1-465 | +224 / -28 |
| src/ui/host_history.py | 100 | 1-100 | new file (+100) |
| src/ui/indices_data.py | 43 | 1-43 | none |
| src/ui/industry_names.py | 32 | 1-32 | none |
| src/ui/missing_words.py | 144 | 1-144 | +16 / -14 |
| src/ui/page.css | 899 | Partly. CSS only: every `display:none` rule, the header and phone blocks (30-65, 200-215, 385-395, 555, 880-896). The rest was not read line by line. | +25 / -623 |
| src/ui/page_kit.py | 242 | 1-242 | +7 / -122 |
| src/ui/page_titles.py | 9 | 1-9 | new file (+9) |
| src/ui/risk_settings.py | 27 | 1-27 | new file (+27) |
| src/ui/rule_settings.py | 153 | 1-153 | +19 / -8 |
| src/ui/site_notice.py | 63 | 1-63 | new file (+63) |
| src/ui/system_param.py | 90 | 1-90 | +20 / -5 (diff read) |
| src/ui/theme.py | 810 | 1-500 and 732-810. 500-731 is the inline table stylesheet `_saas_css` and the sort script; skimmed only. | +486 / -576 |
| src/ui/tokens.py | 227 | 1-227 | +9 / -9 |
| src/ui/views/__init__.py | 3 | 1-3 | none |
| src/ui/views/config_view.py | 917 | 1-917 | +151 / -94 |
| src/ui/views/guide_view.py | 307 | 1-307 | +46 / -28 |
| src/ui/views/indices_view.py | 890 | 1-890 | +141 / -99 |
| src/ui/views/market_questions_view.py | 827 | 1-827 | +59 / -59 |
| src/ui/views/market_view.py | 299 | 1-299 | +65 / -57 |
| src/ui/views/sector_view.py | 886 | 1-886 | +36 / -44 |
| src/ui/widget_state.py | 92 | 1-92 | +12 / -8 |
| static/fonts.css | 175 | 1-40, plus a count of its 18 `@font-face` blocks | none |

Callers and callees read where a finding depends on them: app.py 870-1000, 1080-1180, 1300-1530;
`pipeline.ranking_as_of` and `last_ranked_session`; `startup_metrics.note` and `snapshot`;
`market_time.last_due_session` and `trading_days_behind`; `nse_calendar.covers`; `daily_history_store`;
`scripts/build_daily_history.py`; `systems.retired`; `extra_universe.NanoWords`; `momentum.get_rankings`;
the S232 test in `tests/test_market_questions.py:323-345`.

## 2. Findings

### U11-01  Market shows a session the ranking holds back, while the header pill and the footer name the session before it
- Severity: S2
- Confidence: High
- Where: `src/ui/views/market_questions_view.py:761, 767, 773, 778` and `src/ui/views/market_view.py:236-244, 266, 281`.
  Caller: `app.py:1391-1394`, which passes the whole frame and `_daily_history()` of it. Compare
  `src/ui/views/sector_view.py:846-851`.
- What: the frame can end on a session the ranking does not rank. Ranking needs 100% coverage, or at most 5 carried
  stragglers (`pipeline.last_ranked_session`, `RANKING_COVERAGE_FLOOR = 1.00`). The header pill, the Screener and
  every footer name the ranked session (`formats.session_of` = `ranking_as_of`). Sectors cuts its prices at that
  session, citing S193 E. `docs/FIGURE_INVENTORY.md` states the rule: "Every page cuts each series at its own session,
  the one in its header (`formats.session_of`; S148, S193 E)". Market does not cut:
  ```
  # market_questions_view.py
  761    bench = bench[bench.index <= prices.index.max()]          # the frame's last row, not the ranked session
  767    end = bench.dropna().index[-1]
  778    f'... <p class="qp-date">Market · end of day, {_fmt.date(end)}</p>'
  # market_view.py
  238    breadth_df = compute_ma_breadth(ph, adj_close, tuple(sel_mas), lookback=lookback, ma_type=ma_type)
  241    hl_df = compute_hl_timeseries(ph, adj_close, window=hl_window, lookback=lookback)
  299    ...foot_line_html(rank_df, _fmt.session_of(adj_close))   # the footer does use the ranked session
  ```
  The two answers, the share above the 200D EMA, Today's charts and their sentence, Participation by index, and the
  new highs and lows table all read the unranked row. They count only the stocks that have a close in that row.
- Evidence, verified by execution. `work/U11_ui_shell_pages/market_head.py` and `market_tail.py` use a synthetic
  frame of 750 stocks whose last row (31 Dec) holds 744 closes:
  ```
  ranking_as_of: 2026-12-30 | session_of: 2026-12-30 | Market questions 'end' bound (prices.index.max()): 2026-12-31
  Market · end of day, 31 Dec 2026                       <- the Market page's date line
  footer the same page draws: Data to 30 Dec 2026 · NSE
  Today's charts: On 31 Dec, 62% ... 54 made a new 52W high and 12 a new low.   (all 750 in: 13 lows)
  ```
  With 450 of 750 closes in the last row, the sentence reads "60% above their 50D EMA ... 30 made a new 52W high and
  8 a new low". The same session with every close in reads 62%, 54 and 13. The figures are taken over whichever
  stocks have a close.
- When it bites: whenever the frame has a held-back tail. The code expects this state. `session_of`'s docstring and
  `components.data_freshness` ("Latest session · still publishing") both describe it. S265 is a dated case: on 2 Dec
  NSE's closes gained a session after the day's sync, because the monthly freeze publishes them, and it held 745 of
  751. The same freeze runs on 1-5 Jan 2027, so this is launch-relevant. The reader sees "Market · end of day, 2 Jan"
  under a pill reading "closes of 1 Jan" and above "Data to 1 Jan". The header's own market line is bound the same way
  as Market (app.py:1181, a cross-unit lead below), so the header disagrees with its own pill. The thinner the tail,
  the more the counts are wrong as well as late.
- Prior: none found. Grepped S264 for market_view, market_questions_view, "session", "held", "last row". Sectors' cut
  (S193 E) shows the rule was meant for every page.
- Fix options:
  1. **Recommended:** in `render_market_view`, cut `adj_close` and `history_prices` at `_fmt.session_of(adj_close)`
     before anything reads them, as `sector_view.py:849-851` does. Cut only when the session is before the last
     row, so the common case keeps `known_fingerprint`'s remembered hash. About 6 lines and one test on a
     held-back frame. Risk is low. It gives up nothing, because the held session is not ranked.
  2. Trim once in app.py, handing every page the ranked frame (the header's regime too). This is broader, touches the
     precompute's `ranked_session` matching and every page, and carries more risk.
- Not checked: live frames. Whether the production frame has a held-back tail tonight is not known (no R2 access).
  `breadth_answer`'s internals were not traced past the last row.

### U11-02  January 2027: the header's "prices are behind" check raises a false Late band most weekday nights and misses a Friday's missing closes
- Severity: S2
- Confidence: High
- Where: `src/ui/components.py:481-489` (`data_freshness`) and `:493-510` (`stale_prices_notice`). The root is
  `src/core/market_time.py:262-264`.
- What: `last_due_session` returns None ("cannot tell") as soon as its newest candidate falls in a year NSE's holiday
  list does not cover. 2027 is not covered (S137). `data_freshness` then skips the due-session rule and keeps the
  older flat tolerance (`stale = behind is None or behind > tolerance`, tolerance 1). `trading_days_behind` counts
  today as a session even before it has traded.
  ```
  # components.py
  484        due = last_due_session()
  486        if due is not None:            # None for every 2027 day: the 1-trading-day rule stands instead
  # market_time.py
  262        if not covers(day.year):
  263            return None
  ```
  The PRICE_PIPELINE note ("The old rule, one trading day behind counts as current, let 8 Oct read as current all of
  10 Oct") describes the rule that comes back. It errs both ways.
- Evidence, verified by execution (`work/U11_ui_shell_pages/yearturn_stale.py` and `yearturn_stale2.py`, clock
  patched, committed holiday file):
  ```
  covers(2026): True covers(2027): False
  Wed 23 Dec 2026 01:00 IST | prices to 2026-12-21 | due=2026-12-21 | behind=2 | stale=False | notice=''      (control)
  Tue 05 Jan 2027 01:00 IST | prices to 2027-01-01 | due=None | behind=2 | stale=True |
        notice='Prices stop at 1 Jan and are behind. A background price update has failed or is late.'      (false alarm)
  Thu 07 Jan 2027 06:30 IST | prices to 2027-01-05 | due=None | behind=2 | stale=True | (same false alarm)
  Sat 02 Jan 2027 12:00 IST | prices to 2026-12-31 | due=None | behind=1 | stale=False | notice=''           (missed)
  ```
  In the first false-alarm case, Monday's closes are not due until 09:00 Tuesday. In the missed case, Friday 1 Jan's
  closes are missing.
- When it bites: from 00:00 IST each weekday in January until the previous session's prices land. The amber band and
  "Late:" pill then show on every page. The nightly price commits land about 02:30-05:30 IST (git log, 17-22 Dec, plus
  S252's late starts), so this happens most nights of launch week. The opposite case: a Friday's missing closes
  (1 Jan, the January book's first session) show no Late notice from Sat 09:00 to Sunday midnight. Launch-relevant:
  yes. It lasts until NSE's 2027 list lands, which is S137's deadline of 27 Jan.
- Prior: S137 (open) records that "January's sessions come out right without it ... only `signal_day("2027-01")` ...
  reads 'cannot tell'". The header freshness check is a second consumer S137 does not list, so this is worse than
  recorded. U07 noted `last_due_session`'s "cannot tell" as decided. The defect is how `data_freshness` treats that
  answer. Grepped S264 for last_due_session, covers, holiday.
- Fix options:
  1. **Recommended:** for a year the list does not cover, have `last_due_session` count weekdays minus
     `nse_calendar.FIXED` as sessions. `nse_calendar.sessions` already does this for such a year, and "since S248
     every weekday counts as a session". It would be wrong only the morning after an unlisted holiday, and January
     2027 has none besides 26 Jan, which is FIXED. About 3 lines plus a test. It is inside the code freeze, so it
     needs the owner's word.
  2. In `data_freshness`, when `due` is None, count only sessions before today until `PRICES_DUE`. This stops the
     false alarm but keeps the missed weekend.
  3. Add NSE's 2027 list by hand once NSE publishes it (S137). This removes both errors but waits on NSE.
- Not checked: the live clock and a real January night. The false-alarm window depends on when each night's prices
  land.

### U11-03  The header line on every page blames "under 3 months of prices" for a long-listed stock that stopped getting closes
- Severity: S2
- Confidence: High for the mechanism, Medium for how often it happens
- Where: `src/ui/site_notice.py:114, 122-127, 151-153`, drawn by `components.render_header_kpi_bar:302` on every page.
  The decision text in `DATA_CORRECTNESS.md:142` and HANDOVER (S296) carries the same premise.
- What: the line counts every member the ranking has no row for and gives one reason. The module docstring states the
  premise: "the engine drops every stock it cannot score ... which is a stock with under 63 sessions of prices".
  The premise is false. A stock with years of prices is also dropped when its last close is more than 5 sessions old,
  because the score's end anchor is forward-filled at most `ANCHOR_STALENESS_LIMIT = 5` sessions. The usual causes are
  a trading suspension, a ticker the price join misses after a rename, or Screener and NSE both lacking it. Such a
  feed or market problem is shown as a stock that is too new.
- Evidence, verified by execution (`work/U11_ui_shell_pages/suspended.py`). `pipeline.build_engine` and
  `rank_with_weights` ran on 40 stocks. S00 has 367 closes, then none for 40 sessions. S01 has 399 closes, then none
  for 8 sessions:
  ```
  ranked: 38 of 40 | S00 ranked: False | S01 ranked: False
  sessions of prices S00: 367 S01: 399
  <div class="stale-notice stale-notice-info" ...>2 of 40 stocks have under 3 months of prices, so they are not ranked yet: S00 and S01.</div>
  ```
- When it bites: any member, on any system, with no close for six or more sessions. Ultra Nano Cap (from 30 Dec)
  holds smaller companies, where suspensions are likelier. A rename that the ticker map misses gives the same picture.
  From 10% of the system the amber band shows instead, saying "Data not available ... until their prices arrive",
  which is true in this case. Launch-relevant: partly, since Ultra Nano's first list is 30 Dec.
- Prior: U01 listed this as a cross-unit lead, by reading only. This finding adds execution. S296 is closed and the
  wording was confirmed on the stated premise. Grepped S264 for site_notice, "under 3 months", "not ranked".
- Fix options:
  1. **Recommended:** split the cause. The header already has the frame (app.py:1513 passes members). Pass
     `adj_close` too and name members with at least `MIN_OBSERVATIONS` closes as "no close since <date>"
     (`last_valid_index`), keeping "under 3 months of prices" for the rest. About 15 lines and a test. The new
     wording is the owner's; record it as "decided by rule, owner to confirm".
  2. Keep one sentence but make it cause-neutral ("cannot be ranked from the prices held"). This costs 1 line but
     loses the reason.
  The Screener footnote (`ranking_view.NOT_RANKED_REASON`, another unit) has the same premise.
- Not checked: whether any live member is in this state today.

### U11-04  Sectors' cached model still pickles our own classes, the S232 PicklingError that S232 says it removed
- Severity: S2
- Confidence: Medium. The pickle contents were verified; the race was not reproduced.
- Where: `src/ui/views/sector_view.py:157-178` (`@st.cache_data def _model`). The guarding test is
  `tests/test_market_questions.py:323-345`.
- What: S232 (TODO, `[~]`) recorded a fix on 26 Nov: "`get_market_regime` and `indices_data._frames`, the only two
  `st.cache_data` functions returning our own classes, now cache plain values". The cause S232 found was that
  `st.cache_data` pickles its result, and a pull that re-imports `src/` between building the object and pickling it
  raised "PicklingError: ... it's not the same object". `_model` returns `sp.Leads`, `sp.Share`, `sp.Gap`, IndexLine
  objects and similar, all from `src.engine.sectors_page`. The test checks only the two functions.
- Evidence, verified by execution (`work/U11_ui_shell_pages/sector_pickle.py`, unwrapped `_model` on a synthetic
  frame):
  ```
  pickled bytes: 50694 | module names of ours in the pickle: ['src.engine.sectors_page']
  model keys: ['hist', 'ld', 'map', 'months', 'nse', 'shares'] | ld type: src.engine.sectors_page.Leads
  ```
- When it bites: a code pull, which evicts and re-imports `src/` on another session's next run, can land while a
  reader's Sectors model is being built (about 3 s cold, per the S304 notes). That reader gets Streamlit's exception
  instead of the page. A second form: a pull that changes a `sectors_page` dataclass but not `_model`'s source keeps
  the old cache entries, and these unpickle into the new class without the new fields. This matches S232's "dataclass
  `NoneType.__dict__`" tracebacks. Pulls are rarer after the 24 Dec freeze, but live-fault fixes still deploy.
  Launch-relevant: low.
- Prior: S232 (open, `[~]`). The fix is incomplete. Grepped S264 for "pickl", sector_view `_model`.
- Fix options:
  1. **Recommended:** make `_model` a `st.cache_resource` with a small `max_entries`. Nothing is pickled, `page_parts`
     only reads the result, and the change is 1 line. Then extend the S232 test to scan every `st.cache_data` function
     under `src/ui`.
  2. Cache plain fields and rebuild the objects outside, as S232 did for `RegimeData`. About 30 lines.
- Not checked: the other units' `st.cache_data` functions (listed as cross-unit leads).

### U11-05  The freshness facts outlive the load they describe: a stale "Latest session · still publishing" row on Configuration
- Severity: S2 (narrow)
- Confidence: High for the stale row. Low for the cross-session part, which was not run concurrently.
- Where: `src/ui/components.py:353, 453-475, 485-487` reads `startup_metrics`' process-wide facts. They are written by
  `app.py:975-992` on every run of every session. Shown by `config_view._freshness_table:151-161`.
- What: `price_deferred_as_of` and `price_deferred_coverage` are written only when the frame has a newer session than
  the ranked one, and nothing clears them (`startup_metrics._facts` is reset only by tests or by a code reload). After
  the frame catches up, `data_freshness` still adds "Latest session · still publishing" for a session that is now
  ranked. The same old date also feeds `held >= due`. The facts are also process-global: a reader's header pill reads
  whatever the last load wrote, which can be another session's run on another system.
- Evidence, verified by execution (`work/U11_ui_shell_pages/deferred_fact.py`, two loads written as app.py writes
  them):
  ```
  Prices | 22 Dec | 750/750 | age: ' · 1 trading day behind' | stale: False
  Latest session | 22 Dec | 700/750 | age: ' · still publishing' | stale: False
  ```
  Configuration's table (the owner's "one place to check") then shows "Latest session · 22 Dec · 700/750 · still
  publishing · Current" under a Prices row on the same date.
- When it bites: after any held-back session, as in S265 and possibly in the 1-5 Jan freeze. It lasts until the next
  code pull or reboot, which may be days during the code freeze. A wrong suppression of the Late flag needs another
  system's or an earlier load's deferred date to be at or after the due session. That is possible but unlikely.
- Prior: none found. Grepped S264 for "deferred", "price_as_of", "process-global".
- Fix options:
  1. **Recommended:** in app.py, write `price_deferred_as_of = ""` when there is no newer session. In `data_freshness`,
     ignore a deferred date at or before `price_as_of`. About 4 lines.
  2. Keep the freshness facts per session and system in `st.session_state`. This is the right shape but a larger
     change.
- Not checked: concurrent sessions on different systems (needs a live multi-session run).

### U11-06  Non-750 Market and Sectors visits download the 750-only published daily history (about 10 MB) to miss it, and overwrite S304's live metric
- Severity: S3
- Confidence: High by reading. Size is from HANDOVER. The parse was timed.
- Where: `app.py:1318-1324` (`daily_history.frame(adj_close, published=True)` for every system).
  `src/ui/daily_history.py:47-49`; `src/loaders/daily_history_store.py:134-151`;
  `scripts/build_daily_history.py:22-27, 39-44` (the job builds the 750's frame only).
- What: the store's own docstring warns: "asked for any other frame it would download ~11 MB to miss". app.py asks for
  it on every system, and on any non-default "Indices to rank". `published()` fetches the R2 object (SHA-checked),
  parses the whole parquet, then finds `frame_fingerprint` differs and builds anyway. It also writes
  `daily_history_published = miss_frame` into the process-wide facts. That fact is S304 B's done test ("live
  `daily_history_published: hit`"), and Production QA prints it (`production_qa.py:929, 2350`). One Nano or 1000
  visitor flips the reading for the 750 too.
- Evidence: by reading for the flow. Executed: on a synthetic 8.5 MB copy, `read()` plus parse took 0.13 s and
  `published()` took 0.37 s before returning None. HANDOVER:147 gives the real file as 10.27 MB.
- When it bites: each cache and disk miss of a non-750 system's daily history (Market and Sectors). Combined with
  the known KEEP=2 thrash, that can be several times a night. From January there are three systems, so Ultra Nano
  readers pay it.
- Prior: S304 (open) does not mention it. Grepped TODO notes for daily_history.
- Fix options:
  1. **Recommended:** `published=(system == SYSTEM_750 and selected_indices == default)` in `_daily_history()`. One
     line, no risk.
  2. Read only the parquet footer's contract (a ranged GET) before downloading. This saves the download for any frame
     but is more code.
  3. Publish one copy per system each night. This costs R2 and job minutes; per S195 do it only if a reader needs it.
- Not checked: R2 fetch time from Streamlit Cloud (no credentials).

### U11-07  Indices recomputes its styles and every-index tables twice a run, and caches nothing above the frames
- Severity: S3
- Confidence: High, timed locally
- Where: `src/ui/views/indices_view.py:847-864` (`page_parts`), called twice by `render_indices_view:875, 887`.
- What: each call computes `ip.valuation`, `ip.styles` and `ip.every_index` before looking at `part`, so the "pre" call
  computes styles and every_index and throws them away. No figure on the page is cached, so every widget change (the
  value-history picker, the earnings scope) reruns all of it.
- Evidence, verified by execution (`work/U11_ui_shell_pages/indices_time2.py`, committed NSE index files, median of 5):
  ```
  page_parts(pre) 0.37s, page_parts(post) 1.15s; valuation+styles+every_index 0.37s (computed in both calls)
  ```
  About 1.5 s of compute per Indices run locally, 0.37 s of it duplicated. S304's live/local factor is about 1.65.
- When it bites: every Indices view and every click on it (S304 page load is open).
- Prior: none found (grepped S264 for indices_view page_parts, every_index).
- Fix options:
  1. **Recommended:** compute `vals, sts, every` once in `render_indices_view` and pass them to both calls. About 6
     lines and no change to output.
  2. Also cache valuation, styles, every_index and size_years as plain values keyed on `indices_data._stamp()`. This
     makes widget clicks nearly free, for about 20 lines. Keep to plain values because of S232.
- Not checked: live timings.

### U11-08  Note: any reader's "Indices to rank" choice evicts a system's shared price frames for every reader
- Severity: Note
- Confidence: Low. By reading only.
- Where: `config_view.py:348-360` (the public multiselect) and the weight sliders. They feed `app.py:713`
  (`_resolved_prices_shared`, `max_entries=4`), `:365` and `:830` (`max_entries=4`), and `:800`
  (`_run_engine_base`, `max_entries=2`).
- What: the four systems already use the four slots of the shared price-frame cache, keyed by symbol set. A visitor
  who picks other indices adds a fifth key and evicts a system's frames. That system's next reader rebuilds them:
  6.9 s, or 1.3 s from disk (S304 A), and disk itself is the known KEEP=2. The owner-only buttons are hidden for this
  reason ("one reader clicking repeatedly would do that to everyone", `config_view.py:48-53`), but this control is
  open to everyone. From January there are three systems, which leaves one slot of headroom.
- Fix options: key a non-default index set outside the shared caches (a session-scoped build), or raise `max_entries`
  by one per system. Recommend the first if the control stays public.
- Not checked: whether any visitor uses the control (no live metrics).

## 3. Cross-unit leads

- `app.py:1180-1182`: the header's regime ("Nifty Total Market x% above its 200D EMA") is bound at
  `adj_close.index.max()`, which is the held-back session. The pill and the footers use `ranking_as_of`. Same cause as
  U11-01.
- `app.py:973-992`: the root of U11-05, the deferred facts written but never cleared.
- `src/core/market_time.py:262-264` and the S137 row in `docs/TODO.md`: the root of U11-02. The S137 impact statement
  understates it.
- `src/ui/views/ranking_view.py:720-728` (`NOT_RANKED_REASON`, `system_note`): the same false premise as U11-03, in the
  Screener footnote for the systems beyond the 750.
- `st.cache_data` functions in other units to check for our own classes (U11-04's pattern):
  `dashboard_home_view.py:243, 286, 2194`, `ranking_view.py:893`, `backtest_view.py:1336`.
- `src/loaders/nse_indices.py:484-489` (`read_compact`): the history is read from the checkout and the recent rows from
  the pack, and the existence and size check runs on the checkout path. After a `--freeze` night
  (`nse_indices.yml:85-93`), a pack ahead of the checkout serves an empty recent file over the old history, and
  Indices loses the frozen sessions until the pull. Low confidence; not run.
- `src/loaders/extra_universe_loader.py:52-54, 144-148`: Combined's live universe reads the newest nano list. From the
  30 Dec list (Ultra Nano rule) until Combined retires at 00:00 IST 1 Jan, Combined's Screener would rank the 750 plus
  the Ultra Nano list, not its record's list above ₹2,000 Cr. `systems.py`'s docstring says Combined uses the Nano
  lists to December only. Low confidence; not run.
- The app's fallback to the 750 also mislabels Market (`market_view.py:193-197`) and Configuration
  (`config_view.py:330-345, 878-885`). U09 already listed these call sites with its Portfolio finding, so it is not
  repeated here.

## 4. What is solid

- `system_param`: `?sys=` is adopted once per session, an unknown value becomes the 750, a retired system becomes the
  750 with a one-time line, `sync_url` drops the parameter for the 750, and links go through `current()`.
- `sector_view` cuts every figure at `session_of` (846-851). `config_view.file_dates` ran on committed data: 26 rows,
  0.66 s cold and 0.10 s warm, statuses consistent with the files.
- `widget_state` mirror and resolve, and `rule_settings` presets, are coherent. Weights reaching zero are handled
  without writing widget keys.
- `site_notice`'s 10% threshold, name list ("and N more") and DUMMY exclusion behave as decided, apart from the reason
  text in U11-03.
- `host_history` strips `?owner=` before copying the query to the host's address bar.
