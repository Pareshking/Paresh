# S264 findings parked for the owner: the 11 Dec 2026 triage (S303 F11)

Owner, 11 Dec 2026: "Build whatever required but fix everything first." The 18 findings parked for the owner were
triaged against the rule in CLAUDE.md: fixed by rule where no published rank, frozen record or model-book money
moves; the rest are asked, one at a time.

## Fixed by rule (on the S303 branch)

| id | what changed | owner to confirm |
|---|---|---|
| C09-036, X00-003 | Sectors' industry board asks the page's five (`sp.MIN_STOCKS`) and cleans labels as the other sections do. Its groups of two to four were never drawn; a label with a stray space no longer reads as a group the board lacks | - |
| C08-041 | One line, 40, for the typical-stock table's red and its "Only" sentence (approved template S203 dash.size.7). The red was at 30 | yes |
| C08-047 | Beta to two places on the Dashboard and Portfolio (it read 1.0 on one and 0.97 on the other; PAGE_DESIGN's example "beta 1.02") | yes |
| C04-028 | Market's 52-week highs and lows ask 126 closes, as the Screener and the backtester (owner, 13 Oct). The 750's share at new highs: 5.38% to 5.37% (helper's measure, not re-measured) | - |
| C04-048 | An index's P/E, P/B or yield not in for the page's session reads "–" and is named ("NSE's 20 Nov P/E for Nifty 50 is not in yet."), not the session before's figure (the S148 rule). No such session in the store since 2025. A record under three months has no 3M figure instead of a KeyError | - |
| C05-027 | The equal-weight industry and market level counts a move across a gap of up to five sessions on the next print, as the ranking's returns (display only: Sectors, Market, Dashboard). Not measured on Nano or Combined | - |

Closed, unchanged: C05-015 (one constant each; the compounded and simple cash rates are each right for their use,
`track_record.py:315`, `metrics.py:155`). Unchanged and still the owner's: X00-005 (a deletion,
`docs/PENDING_DELETIONS.md`; owner, 11 Dec: "Keep them", closed), C14-008 (owner, 11 Dec: "Keep today's", closed: the research screen keeps today's industry labels, the ones the backtest and the record cap by), D2-006 (owner, 12 Dec: "Keep as now", closed: a month counts as finished at the next month's first session). K01-021 was in this list; it is now a row below.

## For the owner, one at a time

| id | question | figures | recommendation |
|---|---|---|---|
| C04-004 | A second pending fill measures turnover against a holdings-only book, so the new buys are left out of turnover, fill cost and month-to-date cost. Count them? | Fix built and held: it changes the model book's cost on a night with two pending fills (the test's 29 Jan 2027). Nothing shown changes today | Yes, with D2-004. **Owner, 11 Dec: "Fix now".** Fixed: the cost is priced over every column. That night's second-book cost is read nowhere today, so the replay of 30 Nov moved nothing |
| D2-004 | Size the second pending fill's buys on the account after the first fill's cost? | Not measured. Illustration: 25% turnover x 30 bps moves a 5.000% buy to about 5.004%, ₹375 a buy on ₹1 Cr | Yes, so Actions matches the record. **Owner, 11 Dec: "Fix now".** Measured on 30 Nov with two pending fills: the old code sized the buys too small, not too large (750 cap 4.7785% against the record's 4.7851%; Nano 5.4531% against 5.4614%; Combined 4.9003% against 4.9057%). Fixed to the record's. That night's buys were cash-limited (750 6 at 4.6677%), so no weight moved |
| C08-003 | Actions' Buy Amount: Shares x Price instead of the target? | Nano: ₹4,43,745 shown; 830 x ₹534 = ₹4,43,220 | Shares x Price, one total for the tile and the cash line. **Owner, 11 Dec: "Shares × Price".** Built: Amount is whole shares at today's price; the tile, the h1 and the cash line add it. Prices still show in whole rupees (S173), so Shares x the shown price can differ by under ₹0.50 a share |
| C04-005 | The record's per-year return: count months (12/n) or days (365.25)? | Jan-Nov 2026: +55.76% by months, +55.59% by days | Months for a monthly record; name the method where it is shown. **Owner, 11 Dec: "Months, as now".** The question was wrong on one point: no page reads the month count (`track_record.summary_stats`; only research scripts do). The Portfolio page's "A year, since start" and the Backtest already count calendar days and show a rate only past 365.25 days, so the 750's first appears on Mon 4 Jan 2027 (368 days after the 1 Jan 2026 fill; 20.0% since start would read 19.84%), not on 1 Jan. Nothing changed; the Guide names the days method the pages use (tests/test_s264_c04_005_a_year.py) |
| C04-012 | Cap a carried exit price at five sessions in the backtest? | 7 of 3,184 default fills, all sells in 2010-12, 6-18 sessions stale; `stale_exits` already lists them | Keep the carry and the list. **Owner, 11 Dec: "Keep, as now".** No change: a stock that stops trading is sold at its last close, and the Backtest's note keeps naming the sales. Not checked: whether BSE still dealt in the 7 on those days, so the note's "taken over or delisted" is not proven for each |
| C05-024 | Carry the last close in the momentum-health spread? | 54 stock-months over 37 months; 0.011 pts on average, 0.21 at most | Yes, with C14-012, so the history is rewritten once. **Owner, 11 Dec: "Fix"; built (S303 F12)** |
| C14-012 | The month slice's look-ahead (S303 F12) | 29 of 202 months move by 0.005 pts or more; the latest 12 months 5.02 to 5.21 pts | Fix, with C05-024. **Owner, 11 Dec: "Fix"; built (S303 F12)** |
| C10-015 | A limit on the symbol changes after June 2021 that no source judges? | 5 on the 10 Dec file (13 on a night BSE's table is not downloaded, which the build only warns about). A limit fails the Saturday build and holds the file back | No limit: report the count (as built). **Owner, 11 Dec: "No limit, report it".** Closed as built: the count is in raw_summary.json each Saturday; a judged ISIN change still fails (RAW_ISIN_CHANGED = 0). Not checked: the 5 renames by hand against an outside source |
| K01-021 | Two collectors can publish the same NSE day at once (the daily sync and nse_collect.yml, in different concurrency groups); readers follow the last pointer written. Re-check before publishing, leave it, or one queue? | 1-11 Dec: GitHub started scheduled runs hours late (the 16:11 UTC slot ran at 18:51 on 10 Dec). One true overlap, 4 Dec 22:11:00-22:11:27 UTC (runs 47435635083, 47435636504): both published nothing, the day was already held. The 4 Dec "benign" verdict predates S276 (7 Dec): two copies of a day can now differ, one without the full file's rows. `nse/` is outside retention, so the losing copy stays on R2 | Re-check: one queue could wait behind a 350-minute backfill, and GitHub's default queue cancels a waiting run when another arrives. **Owner, 11 Dec: "Re-check first".** Built: `collect(held=...)` asks for the day's prices pointer after the full file is read and skips the day (NSE_HELD, `held=` on the NSE_COLLECT line); `tests/test_s264_k01_021_recheck.py`. Not closed: the check and the write are two calls (about a second apart), and not checked: whether two parses of one zip give the same bytes |

Not checked: no live render or screenshots of the page changes; C05-027 not measured (D2-004 measured 11 Dec, rows above); C04-028 is the
helper's measure.
