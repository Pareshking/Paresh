# U10_ui_screener_pages: Screener table, stock page, Watchlist, Backtest view (audit of 23 Dec 2026, HEAD 0667d53)

Reviewer U10. Read-only. The repository's `git status` was clean before and after (the ignored `__pycache__/` only).
Work files are in `scratch:work/U10_ui_screener_pages/`. Every command below
ran from `/home/user/Paresh` with the audit venv (Python 3.14, Streamlit 1.68, no runtime: cache_data falls back to
memory).

## 1. Coverage

| File | Lines | Read | Diff since 20701ae reviewed |
|---|---|---|---|
| src/ui/backtest_snapshot.py | 168 | 1-168 | +28 -2 (C06-010's `.part` clean-up) |
| src/ui/browser_store.py | 124 | 1-124 | +124 (new file: the shared bridge, C06-017/C07-016) |
| src/ui/export.py | 63 | 1-63 | +18 -2 |
| src/ui/lw_chart.py | 541 | 1-541 | +26 -21 |
| src/ui/screener_table.py | 824 | 1-824 | +37 -51 |
| src/ui/stock_chart.py | 255 | 1-255 | +87 -155 |
| src/ui/stock_lines.py | 889 | 1-889 | +152 -66 |
| src/ui/views/backtest_view.py | 1556 | 1-1556 | +221 -103 |
| src/ui/views/ranking_view.py | 1110 | 1-1110 | +59 -45 |
| src/ui/views/stock_view.py | 678 | 1-678 | +87 -92 |
| src/ui/views/watchlist_view.py | 341 | 1-341 | +25 -36 |
| src/ui/watchlist_lines.py | 528 | 1-528 | +74 -41 |
| src/ui/watchlist_store.py | 73 | 1-73 | +12 -85 |
| static/lightweight-charts.standalone.production.js | 7 (197,922 bytes) | Licence header and the whole file's hash only. It is a vendor build, so it was not read line by line. sha384 = `KkYqTZlM…NChqN`, which matches `lw_chart.LW_INTEGRITY`. | 0 |

I also read these callers and callees where a finding depends on them: app.py 866-1110, 1200-1400 (the route and
its arguments); formats.session_of/old_closes; pipeline.ranking_as_of/last_ranked_session/carried_symbols;
model_plan.py 1-110; systems.py 73-117; rebalance_calendar.member_day; extra_universe_loader.system_universe;
exit_watch.qualified_ranks; actions_page.py 560-590; momentum.py 320-454.

## 2. Findings

### U10-01  On a held-back session the Screener, stock page and Watchlist date their figures by the frame's last row: the Screener says "ranked at the 30 Dec close" over the 29 Dec ranking
- Severity: S2
- Confidence: High (executed)
- Where: `src/ui/views/ranking_view.py:822-832` (`screener_lede`), `:760-766` (`month_ago`, used by `screener_title`
  :815, `_trail_words` :773, `_movers_heading` :778, `_key_numbers` :869, `render_top50_changes` :1022);
  `src/ui/views/stock_view.py:600, 624, 627, 642` (`sl.windows(..., adj_close.index, ...)`; `sl.ladder(row, closes)`
  on uncut closes; trail dates from `month_ago(adj_close, m)`); `src/ui/watchlist_lines.py:183` (`book_plan`);
  `src/ui/screener_table.py:688` and `ranking_view.py:557` (60D lines and new-high counts on the uncut frame).
  Caller: `app.py:1306-1314` and `:1379-1381` pass the untrimmed `adj_close` and `deep_adj_close`.
- What: the price frame can end on a session the ranking holds back. This happens when a session is still being
  published (`pipeline.last_ranked_session`; `formats.session_of`'s docstring describes it). The pill, the data line
  (`data_line`, ranking_view.py:957) and Actions (`actions_page.py:571-573`, fixed by S264 C08-006) all use the
  ranked session. These sites use `index[-1]` instead:
  ```
  ranking_view.py:824  when = ... f" at the {pd.Timestamp(adj_close.index[-1]):%-d %b} close"
  stock_view.py:624    ws = sl.windows(row, rank_df, adj_close.index, None if late else market)
  watchlist_lines.py:183   as_of = pd.Timestamp(prices.index[-1])
  ```
- Evidence (executed, synthetic frames):
  `heldback_screener.py`: 750 stocks, the 30 Dec row holds 744 closes.
  ```
  ranked session (pill, footer): 2026-12-29 | frame last row: 2026-12-30
  lede:    The 750 stocks, ranked by momentum at the 30 Dec close. ...
  key:     since 30 Nov | on 30 Sep and 30 Nov
  ranking's Rank (-1M) is read on: 2026-11-27 | the page names: 2026-11-30
  ```
  `heldback_windows.py`: stock page returns table, same state. The "from" date shown is one session late, and the
  market leg runs over a different window from the stock's.
  ```
   1M  window shown from 2026-11-30  (ranking's window from 2026-11-27)
   9M  window shown from 2026-03-30  (ranking's window from 2026-03-27)  market +12.1% vs +12.2%
  ```
  `heldback_watchlist_plan.py`: the record and plan are stubbed; the dates come from the real `wl.book_plan`.
  ```
  ranking session (Actions' as_of, actions_page.py:573): 2026-12-29
  Watchlist plan as_of (watchlist_lines.py:183):          2026-12-30 | check 2026-12-30 | checked: True
  Watchlist says: The model book buys S2 at the 31 Dec fill, ranked at the 30 Dec close.
  with the ranking's session: If today's prices hold, the model book would buy S2 at the 30 Dec check.
  ```
- When it bites: any night the frame carries a held-back tail. On the signal evening, the Screener's first line
  tells the reader the 30 Dec signal ranking is in when it is the 29 Dec ranking. The Watchlist calls the plan final
  ("buys … at the 31 Dec fill") while Actions still says "would buy … if today's prices hold". The page's "Lead, pts"
  and the "Ahead of Nifty Total Market on k of 5 windows" heading can move by a session of the index. U11-01 dates
  the state: S265, 2 Dec, at the monthly freeze, which runs again 1-5 Jan. The Watchlist plan needs the tail in
  Screener's own store (`deep_adj_close` is unfilled). Launch-relevant: yes (30 Dec evening, 1-5 Jan freeze nights).
- Prior: U11-01 (Market page, same cause, different files); S264 C08-006 fixed Actions and listed the Watchlist as
  already right, but `book_plan` was not covered. None found for these sites (grepped ALL_FINDINGS for
  `screener_lede`, `month_ago`, `book_plan`, `index[-1]`, `session_of`).
- Fix options:
  1. **Recommended:** cut once where the routes get the frames. Pass `adj_close.loc[:session_of(adj_close)]` (and
     the deep frame cut the same way) into `render_ranking_view` and `render_watchlist_view`, only when the session
     is before the last row. This is U11-01's option 2 and covers Market too. About 8 lines and one held-back-frame
     test. Low risk. It gives up nothing, because the held session is not ranked.
  2. Point fixes: `screener_lede` uses `_fmt.session_of`; `month_ago` cuts at it; `stock_view` passes
     `adj_close.index[adj_close.index <= as_of]` and cut closes; `book_plan` uses `formats.session_of(prices)` as
     Actions does. About 8 lines. The 60D lines and new-high counts still include the tail.
- Not checked: a live frame with a tail (no R2). How often Screener's own store, rather than NSE's fill, carries one.

### U10-02  Ultra Nano's first book: a December holding the January list leaves out is sold at the 31 Dec fill, but the Watchlist says the book "does not trade any of your stocks" and the stock page never says it is held
- Severity: S2
- Confidence: High on the mechanism (executed). Medium on reach (the December Nano book is not available offline).
- Where: `src/ui/views/watchlist_view.py:144, 150-157, 167-169` (`matched`, the plan asked only when a ranked stock
  is listed); `src/ui/watchlist_lines.py:173-191` (`book_plan` drops `off_list` and `ended`), `:257-259`, `:297-300`
  (title and sentence read only ranked rows); `src/ui/views/stock_view.py:483-517` (`_render_not_ranked` takes no
  book); also `stock_view.py:611-613` (next check for an ended system).
- What: from the 30 Dec night, Nano ranks the January Ultra Nano list
  (`extra_universe_loader.system_universe` → `outside_nifty_1000`). A December holding now in the Nifty 1000, or
  under ₹1,000 Cr (tracked, not ranked), is not in `rank_df`. `model_plan.off_list_sells` sells it at the 31 Dec fill
  whatever its rank (S198 (e) D6), and the Dashboard and Actions show "Sell" with the reason. The Watchlist builds
  `matched` from `rank_df`, so these names never reach `title`, `plan_sentence` or "Before the fill":
  ```
  watchlist_lines.py:258   held = [s for s in plan.book if s in syms]      # syms = ranked rows only
  watchlist_lines.py:299   sells = [s for s in syms if s in plan.sells]
  ```
  The stock page sends such a name to `_render_not_ranked`, which has no book argument. Two more symptoms come from
  the same code. (a) A list with no ranked name never asks for the plan (`:150`), then says
  `"The model book's plan for the next rebalance is not available just now."`, which is a false reason. (b)
  Combined in December: `model_plan` returns `Plan(holds=book, ended=…)`; `book_plan` drops `ended`, so the
  Watchlist says the book "would keep it at the 30 Dec check" while Actions says Combined has no 30 Dec rebalance.
  The stock page names "the 30 Dec check" for Combined too.
- Evidence (executed, `offlist_watchlist.py`, a BookPlan as `book_plan` builds it on the 30 Dec evening):
  ```
  checked evening: True
  lede:  The model book does not trade any of your stocks at the 31 Dec fill, ranked at the 30 Dec close.
  plan word for OFFLIST: Sell
  not-ranked row: Not a member of the Ultra Nano Cap. | Ranks 812th of 1 in the Nifty 1000.
  lede, no ranked name: The model book's plan for the next rebalance is not available just now.
  Combined watchlist title: Your 1 stock is in the top 20 qualified. The book holds it, and would keep it at the 30 Dec check.
  ended line: Combined ends with December 2026, so there is no rebalance on 30 Dec. ...
  ```
  Reach: 8 of the 20 names in the November Nano book are on today's Nifty 1000 list (`data/record_books.json` nano
  2026-11 against `data/indices/ind_nifty1000_list.csv`: BLISSGVS, KRISHANA, NITINSPIN, RAYMOND, SETL, SSWL, TFCILTD,
  WSTCSTPAPR). The old rule took "outside the 750", so the Nano book routinely holds 1000 members, and each is an
  off-list sale under the new rule.
- When it bites: 30 Dec evening to the 31 Dec fill, the hours a reader checks what the book does at the fill, for
  any watched or looked-up Nano holding off the January list. This could be several of the 20. Launch-relevant: yes.
- Prior: none found. Grepped ALL_FINDINGS, TODO, HANDOVER for `off_list`, `off-list`, `plan_sentence`,
  `not available just now`. S264 C09-030 is about the plan's exception path, not this. #824 (S198 (e)) changed
  Actions and the Dashboard for D6 but not the Watchlist or stock page.
- Fix options:
  1. **Recommended:** ask for the plan whenever the list has symbols. Carry `off_list` and `ended` on `BookPlan`.
     Read held and sold from `plan.book`/`plan.sells` over every listed symbol. Show an off-list holding in "Not
     ranked" with its plan word and reason. Give `_render_not_ranked` the book, so a held name reads "The model book
     holds it and sells it at the 31 Dec fill: {reason}". About 30-40 lines and tests. Risk is low (display only).
  2. Minimal: scope the sentences to "your ranked stocks", and on the not-ranked page add "The model book holds it;
     its plan is on Actions" when held. About 6 lines. It stays vaguer than Actions.
- Not checked: the real December Nano book and the January list (they exist only after 30 Dec); the 750 and 1000
  case (a holding NSE drops with effect from 1 Jan stays in `rank_df` while the plan sells it, so the stock page
  would read "Clear of all three sell rules"). Low likelihood in January.

### U10-03  The stock page states a ⏸ stock's last print as "₹X at the 30 Dec close" and "Close, 30 Dec", while its own data section says it is not
- Severity: S2
- Confidence: High (executed)
- Where: `src/ui/stock_lines.py:231` (`lede`), `:259` (`tiles`), against `:858-860` (`data_checks`)
- What: a stock ranked on its last print (⏸ in Data Gap: up to `MAX_CARRIED_SYMBOLS = 5` a night per system,
  `pipeline.carried_symbols`) has a CMP from an earlier session. The head names the ranking's day as that close's
  date:
  ```
  stock_lines.py:231  parts = [f"{close} at the {formats.date(as_of)} close" + ...]
  stock_lines.py:259  out = [Tile(f"Close, {wl.fmt_day(as_of)}", formats.price(row.get("CMP")), ...
  ```
  Section 7 of the same page says "The price is the last print, not the 30 Dec close". S272 (owner, 4 Dec: "Mark +
  count") put the ⏸ and its date on Actions and Portfolio (`formats.old_close_title`), but not on the stock page's
  head.
- Evidence (executed, `carried_stockpage.py`):
  ```
  lede:  ₹100 at the 30 Dec 2026 close. Up 80.0% over 12 months, ...
  tile:  Tile(label='Close, 30 Dec', value='₹100', sub='+12.0% over 1M')
  check: ['The price is the last print, not the 30 Dec close']
  ```
- When it bites: any night with a straggler. U01-02 counts the Nano list with one on 87 of 471 sessions and on 7 of
  the last 12 month-ends. Ultra Nano's thinner names on the 30 Dec signal are the most likely case. The page whose
  job is to explain a stock gives a false close date in its first line. Launch-relevant: yes.
- Prior: S272 (decided the mark for Actions and Portfolio; "Not checked: … the Combined book's page"). U01-02 is
  about the plan, not this. None in ALL_FINDINGS (grepped `last print`, `carried`, `⏸`).
- Fix options:
  1. **Recommended:** when ⏸ is in Data Gap, name the close's own date in the lede and tile, from
     `formats.old_closes(prices, [sym], as_of)`, with `formats.old_close_title`'s words ("No close on 30 Dec; priced
     at its 24 Dec close"). About 8 lines and a test. No figure moves.
  2. Minimal: drop the date for a carried stock ("₹100, its last close; none on 30 Dec"). About 3 lines.
- Not checked: the Screener's Core and Executive views and the Watchlist table, which have no gap column, so a ⏸
  stock carries no mark there. That follows S272's scope and is not reported.

### U10-04  Section 4's relative-strength heading (and the RS pane) uses a market close a session old when the index is late, while the lede and returns table say it is not in
- Severity: S2
- Confidence: High (executed)
- Where: `src/ui/views/stock_view.py:618-624` (`late` is worked out) against `:655-661` (the heading ignores it);
  `src/ui/stock_chart.py:189-200` (`relative_strength` forward-fills the market to the stock's sessions); RS pane via
  `:203-211`.
- What: when Nifty Total Market's last close is before the page's session, the lede says the close "is not in yet"
  and the returns table shows "–" (S148, STOCK_REQUIREMENTS row 45: "Every figure ends on the page's session"). The
  price heading still prints "its relative strength rose X% over 12 months". That figure is the stock's close today
  over the index's close of the session before.
- Evidence (executed, `rs_late.py`; the market's 22 Dec close missing):
  ```
  late flag (stock_view.py:623): True
  RS last point date: 2026-12-22 value 133.52
  heading: (..., 'against Nifty Total Market its relative strength rose 33.5%', ' over 12 months.')
  returns table market 12M: [None]
  ```
- When it bites: whenever the index file lags the price store. The prices are read at once (S303 F2) and the index
  comes from a different job; the lag is longer when that job runs late (S246: 14.5 h on 30 Nov). The page's own
  `late` test exists for this state. The error is one session of the index, about ±1%, on a figure the page shows
  beside a sentence saying that close is not in. Launch-relevant: minor.
- Prior: none found (grepped ALL_FINDINGS for `relative_strength`, `rs_words`, `price_heading`; S264 C09-034 is the
  `_market()` read failure).
- Fix options:
  1. **Recommended:** when `late`, leave the RS words out of the heading (or say "Nifty Total Market's 22 Dec close is
     not in yet"), as the lede does. About 4 lines.
  2. Cut the chart's closes and the heading's to the market's last session when late. About 3 lines, but the chart
     then ends a session early.
- Not checked: how long the window is each night in production, or which job writes the Total Market series the
  page reads (`benchmark_indices.series`).

### U10-05  Two failures the stock page reads as clean answers: an unreadable model book reads "is not in the model book", an unreadable action list reads "✓ No split, bonus, rights issue or demerger"
- Severity: S2
- Confidence: High on the mechanism (executed). Medium on how often either failure occurs.
- Where: `app.py:1288-1298` (`_screener_book` returns `[]` on any exception, with a WARNING log only);
  `src/ui/views/stock_view.py:591` (`held = sym in set(book_symbols or ())`), `stock_lines.py:221, 481-482`;
  Screener "Held" marks `ranking_view.py:924`; Watchlist place note "; not held" `watchlist_lines.py:129`.
  `src/ui/views/stock_view.py:170-178` (`_nse_action_list` returns `(None, None)` on OSError/ValueError, unlogged) →
  `stock_lines.py:862-863`.
- What: an empty list means "the book holds nothing" and also "the book could not be read". When the book cannot be
  read, every stock page states "… and is not in the model book" and "The model book does not hold it". The
  Screener draws no Held mark under a key that defines one, and the Watchlist notes "; not held". Actions and the
  Dashboard do not swallow the same failure. Likewise, an unreadable action list gives a ticked "No split, bonus,
  rights issue or demerger in NSE's lists", and with no other flag the section heading reads "Nothing to correct".
- Evidence (executed, `failure_paths.py`):
  ```
  title:   Held Co is 4th of 750, passes both filters and is not in the model book.
  holding: ('The model book does not hold it.', '')
  check:   [(True, 'No split, bonus, rights issue or demerger in NSE’s lists')]
  heading: Nothing to correct: a full year of prices with no gaps, and no split, bonus or rights issue to adjust for.
  ```
- When it bites: any exception in `current_book`/`record_run` (duplicate or missing book columns raise in
  `canonical_book.py:51-57`), or a corrupt or schema-changed `actions.parquet` read during a pull. Launch-relevant:
  only if the record run fails on 30 Dec - 5 Jan.
- Prior: none found (grepped ALL_FINDINGS for `_screener_book`, `Held marks`, `actions.parquet`, `_nse_action_list`).
  S264 C09-034 set the rule this breaks: "None reads 'could not be read just now', never 'no events'".
- Fix options:
  1. **Recommended:** `_screener_book` returns None on failure. `with_book_columns`, the stock page and the Watchlist
     read None as "unknown": the title drops the book clause and adds "The model book could not be read just now",
     and no "not held" note is shown. `_nse_action_list` logs, and the data check reads "NSE's action list could not
     be read" (ok False). About 15 lines.
  2. Log-only: keep the text, raise the log to ERROR. Not recommended; the page still states a falsehood.
- Not checked: whether `record_run` has failed in production (no logs available).

### U10-06  The Backtest's stored default page keeps the first reader's system in its Portfolio link (a wrong link; no figure moves)
- Severity: S3 (a wrong link, not a figure; filed here because it does not fit S2)
- Confidence: High (executed)
- Where: `src/ui/views/backtest_view.py:1133-1134` (`page_href("portfolio")` inside `section_trades_head`), stored
  through `_sections` (:1351-1357) and `snapshot.save` (:1548-1550); `_snapshot_key` (:1370-1381) and
  `backtest_snapshot.key` (:41-47) hold no system.
- What: the stored parts are shared by every session in the container. The first default run after a data change
  writes `portfolio` or `portfolio?sys=nano` or `?sys=1000`, according to who ran it, and every later reader gets
  that link. A Nano reader who clicks "Portfolio" after a 750 reader built the snapshot lands, in a new session, on
  the 750's Portfolio without being told.
- Evidence (executed, `bt_link.py`):
  ```
  750 -> href="portfolio
  nano -> href="portfolio?sys=nano
  1000 -> href="portfolio?sys=1000
  snapshot key inputs: (s, h, bench, stock_cap, sector_cap) | system in key: False
  ```
- When it bites: every non-default-system reader of the default Backtest, until the next snapshot. Launch-relevant: no.
- Prior: none (S264 C06-010 is the `.part` clean-up; grepped `snapshot`, `page_href`).
- Fix options:
  1. **Recommended:** keep the system out of stored HTML. Store a placeholder for the link and put in `page_href` at
     draw time in `_draw`. About 4 lines and a test that the stored bytes hold no `sys=`.
  2. Add the system to the key. This stores up to three copies, each a ~23 s cold run. Not recommended.
- Not checked: other stored parts carry no further session state (`page_href` is the only system-dependent call in
  `_sections`; grepped).

### U10-07  Note: Ultra Nano's Screener search offers its internal tag as an index ("NANO · index"; the Nifty 1000's "NANO250 · index")
- Severity: Note
- Confidence: High (executed)
- Where: `src/ui/views/ranking_view.py:344-355` (`idx_label_to_tag` from `SHORT_FORMS`, which has no NANO tags)
- What: on Nano, Combined and the 1000, the search lists the system's own tag under its internal name, against
  PAGE_DESIGN's "no internal names" rule. Choosing it filters nothing on Nano. The table already reads these as "–"
  ("In no NSE size index", `screener_table.py:426-428`).
- Evidence: `search_label("[INDEX] NANO")` → `NANO · index`; `NANO250` → `NANO250 · index`; `SMALL250` →
  `NIFTY SMALLCAP 250 · index`.
- Fix: leave `_SYSTEM_TAGS` out of `idx_opts` (2 lines).

## 3. Cross-unit leads

- `src/engine/exit_watch.py:54-61` (`qualified_ranks`): it counts a ⏸ stock as qualified. U01-02's recommended fix
  (the plan only) would leave the Screener's qualified place and cut lines ("The book buys to here",
  `screener_table.py:333-335`), the stock page's "inside the book's buy line" (`stock_lines.py:311`) and the
  Watchlist's "Top 20 qualified" group counting a stock that neither the record nor the fixed plan can buy. The fix
  needs these readers in scope, or a ⏸-aware `qualified_ranks`.
- `app.py:1306-1314, 1379-1381`: the untrimmed frames handed to the Screener, stock page and Watchlist are the root of
  U10-01 (U11-01's option 2).
- `app.py:1288-1298`: `_screener_book` swallowing the failure is the root of U10-05.
- `src/ui/views/stock_view.py:175` reads `data/nse_prices/actions.parquet` from the checkout, not through `app_pack`,
  so a new pack's action list waits for the pull (minor; other loaders use `_pack`).
- `src/engine/model_record.py:163-181`: record_run cuts the prices to the benchmark's last date. On the 31 Dec fill
  night with a late benchmark, the "current book" (Held marks, Portfolio) stays December's (U03/U09 to check).

## 4. What is solid

- `screener_table`: cell formats through `formats` (pct, signed, from_high, Score places), sort keys and since-listing
  mark; the ⏸ cell and its export words (`export.gap_words`).
- `lw_chart` and `stock_chart`: the vendored library matches `LW_INTEGRITY`; the range chips rebase RS at the same
  first session the heading's `window` uses; the 50D EMA is on the ranking's sessions (D2-003).
- `browser_store`/`watchlist_store`: the expect/seen handshake and the ?wl= merge are consistent.
- `backtest_snapshot`: atomic write, stale `.part` clean-up, and the key covers inputs, code and index store
  (C06-010's fix is right).
- `watchlist_lines.not_ranked`: rename-chain dating (C07-012) and the ELSEWHERE/TOO_NEW order.
