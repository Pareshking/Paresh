# S351 and S379: all corrections of today's pages, built and waiting for 7 January (1 January 2027, 05:35 IST)

Kept as `s351_corrections_1_jan.patch.gz` beside this file: eight commits on main of 31 December, 23:20 UTC (48aafc5f). On 7 January, on a branch made from `main`:
`zcat docs/archive/S351_BUILD/s351_corrections_1_jan.patch.gz | git am -3`. The fifth commit is row 22, the sixth row 23: each goes out (`git rebase --onto`, or a revert) when the user says no.
A pull request only after the read of 5 January; CI there runs the parts not run here.

**Settled by the coordinator:** the line of S379 is 1.5 times, not 1.2 (28 shares are left blank instead of 74). By our dated share counts most jumps between 1.2 and 1.5 are true new shares (Shriram Finance 1.25,
Sammaan Capital 1.40, Paradeep 1.27, EFC 1.41), and there the smaller growth a share is the right figure. Rows 10, 11 and 4: the page's own figures stand (rounded once; the last evening's; the average as the page counts it).
**How long they live:** the new pages replace all of these on the day they go live. If that is 9 January, S351 is on the site for two days; if the 8 January table moves the day, it matters more.

All 23 rows and S379 are built. No rank, record, book, price or data file changed; the changes are in what pages count and say.
Suite: 3286 passed, 2 skipped, 6 errors; 3467 passed. The 6 are tests/test_nse_prices.py ("NSE closes are not cached",
this machine; not re-run on main). ruff clean. Dashboard requirement check 44 of 44.
Every page opened by `headless_smoke.py` without a fault (1 January, 05:31 IST). Not run: number_format_audit, glossary_audit, the other requirement scripts. Phone width checked on Screener only.

## Weak points (read before merging)
- Row 10: the page counts micro 18.9, not the approved 19.0 (median -18.949; 19.0 looks rounded twice).
- Row 11: at 31 Dec the gap reads -0.1. The approved 0.9 is the 24 Dec figure, which the method reproduces.
- Row 4: the average is equal-weighted as the page always did (+0.5 on 24 Dec), not the statistician's simple mean (+2.4).
  Medians match (-9.0). The whole table, 1M to 12M, now counts the members of a year ago, not only 12M.
- Row 19: the Data page STILL shows -78.3% until the next nightly check rewrites data/corporate_actions_log.json.
- Row 5: the signal test figures (data/signal_tests.json) are still on reporting-day months; "Heavy foreign buying" still reads Pass.
- Row 9: the yield chart loses its usual-range band and high/low marks until there is a year on the new basis.
- Backtest page (no row): still averages dividend yield since Feb 2012, and words the average sale "below its 200D EMA"
  although the rule needs below both averages.
- Row 16: the Screener key was changed too (it said "above its 200D EMA"); the glossary forces "200D EMA/50D EMA" wording.
- Row 23: older days in data/breadth_history.csv keep the old count until the build job rewrites it.
- Rows 7, 13, 15, 22: their state is not present today, so they are unit tested only.
- Leaving out row 22 but keeping 23 gives a conflict in CHANGELOG.md only (adjacent lines).

## Rows (paths under src/; tests under tests/)
| Row | File:line | Before | After | Seen | Test |
|---|---|---|---|---|---|
| 1 | ui/views/dashboard_home_view.py:367,428 | +54.5%, 9 of 12, unqualified | "January to September worked out later" | yes | test_dashboard_month_start |
| 2 | same:778,2071 | "4 point to a stronger month" | gone | yes | test_s203_templates |
| 3 | same:1079 | "Better months for momentum next" box and chart line | gone; next sentence stands alone | yes | test_s203_templates |
| 4 | same:1480; engine/systems.py:197 | today's members | members of a year ago; median -9.7, average -0.7 (31 Dec) | yes | test_dashboard_insights |
| 5 | engine/dashboard_insights.py:272 | reporting day | trading day; Rs 29,000 Cr, 1-30 Dec | yes | test_dashboard_insights |
| 6 | ui/components.py:226 | Near 52W high | Within 20% of 52W high | yes | test_s264_group2_constants |
| 7 | ui/missing_words.py:118; views/actions_page.py:736 | none announced | says the board-meeting file is missing | no | test_s203_watchlist_backtest |
| 8 | engine/swap_evidence.py:157; views/actions_page.py:441 | one total | Worked out later and Live apart, first list out | yes | test_swap_evidence |
| 9 | ui/views/indices_view.py:58,848 | one basis throughout | breaks and dates of the three recounts | yes | test_s203_indices_sectors |
| 10 | same:624,630 | micro 18.9, small 21.9 (different years) | adds the same years: small 18.0, micro 18.9 | yes | test_s203_indices_sectors |
| 11 | ui/views/sector_view.py:186 | 6.2 points | members of a year ago; -0.1 (31 Dec) | yes | test_dashboard_insights |
| 12 | same:666 | 12 months, summed | the lead table's 12M; metals -15.2, healthcare +30.6 | yes | test_s203_indices_sectors |
| 13 | ui/views/actions_page.py:687 | buys share the X% sells free up | freed X%, bought Y%, rest cash | no | test_s203_actions |
| 14 | ui/views/stock_view.py:336 | fixed label order | order of the marks | yes | test_stock_page_v2 |
| 15 | ui/stock_lines.py:772 | almost tripled | two and a half times | no | test_stock_page_v2 |
| 16 | ui/watchlist_lines.py:93; stock_lines.py:344; views/ranking_view.py:924,973; watchlist_view.py:252 | one or two of three parts | top 90, within 20% of high, not below both EMAs | yes | test_stock_page_v2 |
| 17 | ui/formats.py:383 | 0 with a short history | 19 with a short history (31 Dec) | yes | test_stock_page_v2 |
| 18 | ui/rule_settings.py:112 | Recommendation | 30 holdings | yes | test_config_rules |
| 19 | engine/action_checks.py:121 | rounded to 4 then 1 places | 6 places | no (old data) | test_s325_corporate_action_checks |
| 20 | ui/watchlist_lines.py:115 | a holding is sold | sold only past one of the three lines | yes | test_s203_watchlist_backtest |
| 21 | ui/views/backtest_view.py:649,712 | two ways of selling | three | yes | test_s329_sell_later_live |
| 22 | ui/views/actions_page.py:211 | filled on 31 Dec (before the close) | they fill at the 31 Dec close; then filled at | no | test_s203_actions |
| 23 | engine/breadth.py:42; engine/pit_breadth.py:92 | two counts | one; 19 highs, 26 lows in both (31 Dec) | yes | test_pit_breadth |
| S379 | engine/earnings_review.py:218; ui/views/stock_view.py:442 | EPS -62% (ICICIAMC) | no per cent, with a note | yes | test_screener_quarters |

Rows not done: none. Rows where today's page was already right: none.

## Commits (oldest first)
- bd4f55f7 rows 1-6
- 588b1702 rows 7, 8, 13
- 178111cd rows 9-12
- 9676655b rows 14-21, S379, CHANGELOG
- 36878861 row 22 (waits for yes)
- 2bbd06aa row 23 (waits for yes)
- 56da68b7 test for row 17 (keep it)
