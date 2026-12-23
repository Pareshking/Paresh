# U09_ui_book_pages: audit report (reviewer U09, 23 Dec 2026, HEAD 0667d53)

Harness scripts are in `scratch:work/U09_ui_book_pages/` (`comb_lead.py` and
`comb31.py`; the others are inline below). Nothing was written into the repo. Run with
`. (the audit venv)/bin/activate; cd /home/user/Paresh; PYTHONPATH=. python <script>`.

## 1. Coverage

| File | Lines | Read | Diff since 20701ae |
|---|---|---|---|
| app.py | 1538 | 1-1538 | +265/−100 |
| src/ui/dash_charts.py | 276 | 1-276 (CSS block skimmed) | +10/−9 |
| src/ui/views/actions_page.py | 793 | 1-793 | +228/−89 |
| src/ui/views/actions_view.py | 123 | 1-123 | +26/−48 |
| src/ui/views/dashboard_home_view.py | 2605 | 1-300, 356-700, 1366-1870, 1844-1875, 2054-2150, 2278-2460 read. 700-1366 skimmed for date and period logic only (momentum, flows, size, strong/weak sections). 1870-2054 and 2150-2278 not read line by line (chart inputs, signals). CSS 2460-2605 not read. | +584/−285 |
| src/ui/views/portfolio_page.py | 1450 | 1-1450 (CSS skimmed) | +384/−211 |
| src/ui/views/portfolio_view.py | 434 | 1-434 | +97/−144 |
| src/ui/views/qualified_view.py | 124 | 1-124 | +12/−20 |
| src/ui/views/track_record_view.py | 116 | 1-116 | +33/−21 |
| static/dash_charts.js | 707 | 1-707 | +82/−55 |

I also read these callers and callees: `src/ui/canonical_book.py`, `src/ui/model_plan.py`, `src/ui/book_series.py`,
`src/ui/system_param.py` (current, retired_choice), `src/engine/systems.py:1-230`, `src/engine/model_record.py:140-470`,
`src/engine/rebalance_calendar.py:50-160`, `src/engine/dashboard_insights.py` (book_month, first_fill),
`src/engine/track_record.awaiting_freeze`, `src/engine/portfolio_report.py` (chain, in_record, trades_table), and
`scripts/update_track_record.py:585-700`.

## 2. Findings

### U09-01  Combined on the 31 Dec night shows a January book it never holds, and Actions says "the record ends 31 Jan"
- Severity: S1 (launch night; the window is short, see "When it bites")
- Confidence: High (verified by execution, on the engine and on the page text)
- Where: `src/engine/model_record.py:219-361` (`record_run_uncached`: no cut at `systems.last_month`), read through
  `src/ui/canonical_book.py:41-43` by Actions (`actions_page.py:583-587`), the Dashboard (`dashboard_home_view.py:1512, 1547-1549`)
  and Portfolio (`portfolio_page.py:1385`). `src/ui/views/actions_page.py:232-235` (`record_end`); `actions_page.py:188`.
- What: `scripts/update_track_record.py:605` stops Combined's ledger at December (`until=systems.last_month(system)`),
  but the pages' record run has no such cut. On the 31 Dec night, once the prices reach 31 Dec, the replay signals the
  January book at 30 Dec and buys it at the 31 Dec close, on the ₹2,000 Cr list it keeps
  (`membership_for(combined)` = 750 + `nano_history(before_switch=True)`). `live_book` is therefore Combined's
  January book, so:
  - Portfolio's "Current book" lists the January book, with that night's buys entered on 31 Dec. Its trades and
    rebalance lines add a 31 Dec rebalance that the record never makes.
  - Actions takes the January book as its holds. Because the next check is now 28 Jan, it prints a wrong end date and
    a wrong month: `record_end = check + MonthEnd(0)` gives 31 Jan, and the tile prints `p.check:%b %Y` = Jan 2027.
  - The Dashboard's section 2 reads "What happens on 28 Jan" over the January book's holdings.
  December's month-to-date itself is right (`mtd_basis` "sold book", no January cost).
- Evidence (by execution):
  - Engine: `comb_lead.py` uses the S245 synthetic market (`tests/test_s245_last_session_fill._market/_run`) and `with_live_month`:
    ```
    === data through 2026-12-30   fill_date 2026-12-01, live_book entries ['01 Dec','01 Oct','02 Nov']
    === data through 2026-12-31   signal_date 2026-12-30, fill_date 2026-12-31, mtd_period 2026-12, mtd_basis sold book
      live_book entry dates: ['01 Dec', '01 Oct', '02 Nov', '31 Dec']   (S29, S1 bought 31 Dec; S5, S17 sold)
      tradebook period starts: [..., '31 Dec 2026']
      next_rebalance: 2027-01-28 2027-01-29 | retired(combined, 2026-12-31): False
    ```
  - Page text: `comb31.py` builds `actions_page.Plan` the way `gather` builds it, with `ended=no_rebalance_line("combined", check)`:
    ```
    2026-12-30  title: Nothing to sell or buy: the record ends 31 Dec.    status: Past a sell rule · record ends 31 Dec
    2026-12-31  title: Nothing to sell or buy: the record ends 31 Jan.    status: Past a sell rule · record ends 31 Jan
                ended: Combined ends with December 2026, so there is no rebalance on 28 Jan. ...
    ```
  - Code: `grep -n "last_month\|retired(" src/engine/model_record.py src/engine/backtester.py src/ui/canonical_book.py` finds nothing.
- When it bites: Combined is still selectable until 00:00 IST on 1 Jan (`systems.retired` uses IST's date). The 31 Dec
  sync is dispatched at 22:35 IST, and the prices are live by about 23:40 IST (HANDOVER "Dated checks"). So from roughly
  23:40 to 00:00 IST on launch night, `?sys=combined` shows a January book on Portfolio, Actions and the Dashboard, and
  "record ends 31 Jan". A late night (after midnight) closes the window; the outside clock (S307) does not open it
  earlier. On 1-4 Jan the redirect hides Combined. Its Systems-table row stays right: `_systems` reads Combined's
  December from the ledger and from `record_mtd`'s December. Rehearsal 1 read Combined's Actions on 31 Dec before S305
  existed. The S305 tests use the 30 Dec check only (`CHECK_DEC`).
- Prior: S305 (Actions' December wording; this is its 31 Dec night case), S198 (e) D4, S245. Not in S264 (grepped
  `last_month`, `record_end`, `combined`).
- Fix options:
  1. **Recommended.** Retire Combined from the January fill in the data, not only by the calendar: `systems.retired(system,
     today, data_to=None)` also returns True when `data_to` ≥ the fill of the first book after `last_month`
     (`rc.fill_book(...)`). app.py passes the price frame's last session. The 31 Dec data then open the 750 with the
     retired line, as 1 Jan does. Cost: about 10 lines and 2 tests, under an hour. It gives up Combined's own pages for
     the last ~20 minutes of 2026; December's figure stays on the Systems table and, after the freeze, in the ledger.
  2. Cut the live book: when `rc.fill_book(live_meta.fill_date)` falls in a month after `last_month(system)`, have
     `record_run_uncached` (or `current_book`) give the book held before that fill (the HELD and SOLD rows of
     `month_changes`) and drop the 31 Dec period from the tradebook. About 30-40 lines and tests, and it touches the
     engine adapter after the code freeze, so the risk is higher.
  3. In any case, `record_end(p)` should read `systems.last_month(system).end_time` instead of `check + MonthEnd(0)`
     (2 lines; this needs `system` on `Plan`). On its own it fixes only the wording, not the holdings.
- Not checked: the real Combined frame and membership on a 31 Dec clock (the synthetic market stands in for them). How
  `_month_books` labels the 31 Dec fill for Combined is a lead already reported (month labels by fill month).

### U09-02  Combined's Dashboard in December marks a holding past a sell rule "Clear" (green)
- Severity: S2 (on the live site until 31 Dec)
- Confidence: High (verified by execution)
- Where: `src/ui/views/dashboard_home_view.py:605-660` (`section_rebalance`), line 650:
  `status = "Sell" if sym in plan.sells else ("Watch" if r["status"] == WATCH else "Clear")`
- What: from 1 Dec, `next_rebalance` points at the 30 Dec check, and `model_plan` returns `Plan(sells=[], ..., ended=...)`
  for Combined (`model_plan.py:30-32`). A holding that `exit_watch.assess` marks SELL is therefore not in `plan.sells`,
  and gets the green "Clear" badge in the "If unchanged" column. Next to it the row prints the rule it broke
  (`str(r["why"])`, e.g. "below its 50D EMA"). S305 (owner-approved, 16 Dec) changed the same rows on Actions to
  "Past a sell rule · record ends 31 Dec". The Dashboard was not changed, so the two pages disagree about the same holdings.
- Evidence (inline script; a Plan with `ended=no_rebalance_line("combined", 30 Dec)` and AAA status `sell`):
  ```
  AAA   sell   0.0% below its 50D EMA
   | AAA | X | 0.0% below its 50D EMA | Out | Out | Out | Out | Clear |
  HEAD: Combined ends with December 2026, so there is no rebalance on 30 Dec. ...
  If unchanged header present: True
  ```
  Rehearsal 1 counted 8 of Combined's 20 holdings past a sell rule on the 30 Dec read (S278 rehearsal note).
- When it bites: Combined's Dashboard, every day to 31 Dec (live now). Not launch-critical, but it says the opposite of
  Actions.
- Prior: S305 (Actions only); tests `test_s198e_pr3.py:296-313` check the head and the missing check line, not the
  badge. Not in S264.
- Fix options: 1. **Recommended:** under `plan.ended`, a SELL-status row reads "Past a sell rule" in `dh-down` (S305's
  wording, from `actions_page.status_label`), and the column head "If unchanged" becomes "Status". About 4 lines and 1
  test, 15 minutes. 2. Drop the badge for an ended plan. Fewer words, but it loses the signal S305 kept.
- Not checked: the phone layout of the longer badge.

### U09-03  After a system fails to load and the app falls back to the 750, Portfolio still runs the chosen system's record, on the 750's prices
- Severity: S2
- Confidence: High that the page uses the wrong system (by reading); Medium on what the page then shows (not run: needs R2)
- Where: `app.py:1125-1136` (fallback), `app.py:1341-1347` (`render_portfolio_view(prices=deep_adj_close, rank_df=rank_df)`,
  with no system passed), `src/ui/views/portfolio_page.py:1381` (`system = system_param.current() or SYSTEM_750`),
  `src/ui/system_param.py:23-36`
- What: when Nano, the 1000 or Combined fails to load, app.py rebinds its local `system = SYSTEM_750`, reloads the 750
  and warns "... so the app shows Nifty 750". It deliberately leaves the session's system (and `?sys=`) on the chosen
  one ("The chosen system, not a fallback, is what the address keeps"). Every page that receives `system` from app.py
  follows the fallback. Portfolio does not: it reads `system_param.current()`, which is still e.g. `nano`, and calls
  `current_book(deep_adj_close /*the 750's*/, bench, "nano")`. The Nano record then replays on a frame that holds none of
  Nano's current members. Only former members are added, from the former-member file
  (`model_record.py:248-249`), so the month in progress is formed from almost no priced names. Its holdings have no
  price in the 750's frame either. The page header still says "The book follows the Nano Cap rules". Depending on what
  the replay keeps, the reader sees a wrong Nano book and month-to-date, or "No model book" for a system that has one,
  under the app's own banner saying the 750 is shown. The same cause, with smaller effects: the Screener's lede
  (`ranking_view.screener_universe`, :840) names the chosen system's universe over the 750's ranking, and Market
  (`market_view.py:195`) chooses its breadth history by the chosen system.
- Evidence: by reading. These are all the `system_param.current()` call sites (`grep -rn "system_param.current()" src/ui app.py`):
  backtest_view:1471, market_view:195, ranking_view:840, portfolio_page:1381, sector_view:838 (app passes system there),
  indices_view:874, stock_view:568, config_view:330. Portfolio is the only one that runs a record on it.
- When it bites: any night or hour a non-750 system's load raises or ranks empty (R2 partly down, a list file missing,
  a market-cap read failing). This is exactly when readers are already being told the data is degraded. Launch-relevant:
  yes. The Ultra Nano switch and the 1000's list are the newest data paths.
- Prior: none found (grepped S264 for "fallback", "could not be loaded just now", "system_param.current").
- Fix options: 1. **Recommended:** pass the served system explicitly: `render_portfolio_view(prices, rank_df, system)`,
  then `portfolio_page.render(..., system)`. Do the same for the Screener lede (app already has `_ranked_list`) and for
  Market. About 6 lines and 1 test that patches `load_all_data` to fail for nano and checks Portfolio's `current_book`
  system. 2. Keep a "served system" in session state, written by app.py, that `current()` returns for the rest of the
  run. Fewer call sites change, but it overloads a function whose job is the address.
- Not checked: the exact book the Nano replay forms on the 750 frame (needs the former-member file and R2 closes).

### U09-04  Portfolio's "systems, side by side" silently drops a system's month in progress from its "Since …" figures when that system's month-to-date cannot be read
- Severity: S2 (a silent figure for a different period)
- Confidence: High on the mechanics (execution); Medium on how often it happens
- Where: `src/ui/views/portfolio_page.py:257-261, 269-273, 288-290`; `track_record_view.py:49-66` (an empty frame
  when the store is missing, with no log on that path); `portfolio_report.in_record:291-298`
- What: `_systems` adds a running system's month so far only when `record_mtd` returns it. When another system's frame
  cannot be built (`screener_cache.configured()` gives no store: an empty frame, no log), or `record_mtd` raises
  (`except (ValueError, KeyError, TypeError, IndexError): lm = {}`, no log), the month is missing. `since()` then
  compounds to the last frozen month (`in_record` clips `hi` to `max(s)`). That row's "Since {common}, all three" and
  "Since it started" cells show figures to the end of last month, beside rows that include this month. Only the
  month cell reads "–", and no note says why.
- Evidence (by execution):
  ```
  since common, mtd failed: -1.0000000000000009   (Nov only)
  since common, mtd ok    : 1.970000000000005     (Nov + Dec 3.0)
  since start, mtd failed: 0.98   ok: 4.0094
  ```
- When it bites: R2 or the store is unreadable for the comparison while the page's own frame is still cached, or a
  coding fault in one system's replay. The figure is wrong by that system's whole month so far.
- Prior: S264 C09-017 (named the KeyError case, logged on one path only). Not reported in this form.
- Fix options: 1. **Recommended:** when a running system's record has started but `lm` has no month in progress, set
  its two "Since" cells to None, add a column note ("month so far not read just now"), and log on both paths. About 6
  lines and 1 test. 2. Hide the row with a note. Simpler, but the reader loses the frozen figures.
- Not checked: how often `screener_cache.configured()` returns no store in production.

### U09-05  Portfolio's trade history crashes on a trade with no "Days held" or no return (S264 C05-036's fix is incomplete)
- Severity: S2 (latent: a broken page; reachability Low)
- Confidence: High on the crash (execution); Low that the input occurs
- Where: `src/ui/views/portfolio_page.py:1252-1258` (`history_spec`: `float(r["Return %"])`, `int(r["Days held"])`).
  Its source is `portfolio_report.trades_table:423`, which since C05-036 writes `None` for a missing holding period.
  NaN reaches `dash_charts._json(..., allow_nan=False)`, which raises.
- What: C05-036 stopped `trades_table` raising on a live-month row without an entry date
  (`model_record.with_live_month:420-427` writes `"Holding (Days)": None`). Its consumer `history_spec` still casts
  with `int()`. A closed trade with no recorded entry has `Return % = NaN` (`backtester.py:1730-1735`), and that would
  fail the same expander through `allow_nan=False`. Separately, the JS filter `x[11] <= 0` counts a null return as a
  loser.
- Evidence (by execution):
  ```
  trades_table(...) -> Days held: [NaN, 61.0]
  history_spec raised ValueError cannot convert float NaN to integer
  ```
- When it bites: the night a sold or held row has no entry date, or a position has no recorded entry. render() raises
  inside the "Trade history" expander, and the Systems section and footer below it are not drawn.
- Prior: S264 C05-036 (fixed in `trades_table` only).
- Fix options: **Recommended:** `num(r["Return %"])` and `None if pd.isna(r["Days held"]) else int(...)` in
  `history_spec`; in JS, `x[11] == null` matches neither winners nor losers, and print "–". About 4 lines and 1 test.
- Not checked: whether pinned (S185) books can produce a position with no entry date in practice.

## 3. Cross-unit leads
- `src/engine/model_record.py:219` (engine unit): the record run has no `last_month` cut for a retired system (U09-01).
  Any other caller of `record_run(..., "combined")` after a 31 Dec close inherits a January book.
- `src/ui/views/ranking_view.py:840`, `market_view.py:195`: these read `system_param.current()` after the app's 750
  fallback (U09-03).
- `src/engine/portfolio_report.py:423` together with `backtester.py:1730-1735`: NaN Return % and None days flow into
  every consumer of `trades_table`. The Backtest export may share the int() cast; not checked.
- `src/engine/rebalance_calendar.next_rebalance` on a year that NSE's list does not cover (S137) counts weekdays, so
  `sessions_between(31 Dec, 28 Jan)` includes 26 Jan (Republic Day): "N sessions away" is one too many until the 2027
  list lands. The caveat is already shown, so known (S137).

## 4. What is solid
- `static/dash_charts.js`: S264 C07-017 is fixed (`gap()` in `R.month`), as are C07-018 (`R.shared`) and C07-019
  (`na()` formatters). Dates are parsed from strings, never through `new Date(string)`; `monthsBack` uses UTC. Empty and
  one-point series are guarded in `linePane` and `barPane`.
- The year turn on the Dashboard: `book_month` takes the year from the page's session, so the 31 Dec night reads
  2026, and from 1 Jan January alone. `prev` (December) reads "not frozen" until the freeze. S284 (c)'s "was ... in
  December" holds on the 31 Dec night.
- Portfolio from 1 to 5 Jan: S286's awaiting-freeze chaining. The Systems section stays hidden until every running
  system has frozen December (`common_window`/`waiting_for`). Combined's row is marked ended by the data date, so the
  31 Dec night keeps its December.
- Portfolio's "This year against other indices" window at the year turn: `idx_start` becomes 31 Dec 2026 for all three
  systems in 2027.
- The 31 Dec night for the 750, Nano and the 1000: the January book is the live book, December's month-to-date
  carries no January cost, and the closed leg is chained (as S245 and S286 intend; re-run on the synthetic market).

Not reported, by design: every page, Indices included, runs `load_all_data` before routing because the header KPI bar
on every page needs `rank_df`. This was not timed offline (no R2), so it is not reported as S3.
