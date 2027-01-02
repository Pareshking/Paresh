# The engine's leftovers: S264, S193, S263, S259 (2 January 2027)

Measured on the site's price files of 1 January 2027, the code before (`02e7e67c`) against the code after. The code before gives the published
rankings of 1 January exactly (750, 1,000, 468 and 1,218 rows), so the comparison starts from the published figures.

**Nothing published moves.** After every mend the four ranking tables have the same ranks, scores and filters; the runs of all ten records, their
shadow runs and the January lists of the three pages are the same to the last digit. One column changes: the day of the all-time high (S264 below).

## S264: the seven partly closed findings and what stood beside them

| Finding | What was wrong | Now |
|---|---|---|
| C04-002 | A share with no industry was "a group of its own" in some places and one shared group "Other" in others, so the sector limit could bind on shares that have nothing in common | One rule, `portfolio.industry_group`, read by the selection, the weights, the reasons for a sale, Actions and the Backtest. No share in any list lacks an industry today (1,982 names), so nothing moves. `tests/test_s458_left_engine.py` |
| C02-026 | A changed row in the frozen index history | Closed: the run refuses it by name, writes the rest and fails after its commit. `tests/test_s264_batch_b_code.py` |
| C05-029 | The fingerprint of the prices could miss a change of one paisa | Closed, measured: only above Rs 1,31,072 a share, which is MRF alone (286 of 10,42,021 closes). Two paise are always seen. Tested |
| C08-034 | The key in the address of a private page | The code part is done (it leaves the address bar once read). A sign-in in its place is the owner's choice |
| C10-040 | Three small finds in the audit tools and documents | (a) and (b) done. (c) keep or delete `docs/archive/RRG_REQUIREMENTS.md`, which nothing reads: the owner's choice |
| C12-021 | Files left behind in the store | Closed: retention plans them itself. `tests/test_s264_r12_group7_scripts.py` |
| D2-007 | The one-year high is counted in two ways | One choice stays with the owner: S259 (a) below |
| Package 1, the writers (C10-020, C07-032, C07-037, C02-007, C11-029, K01-002, K01-013, C07-029) | Runs that could write over a frozen or newer file | All eight are guarded in today's code, each with a test |
| The 12% line of `dash_charts.js` | The line was typed in the page's code | Done since #768: it comes from `portfolio_page.HIGH_WATCH_PCT` |
| The smaller companies' all-time high had no day | The nightly table took the day from a snapshot that does not hold these shares | The day is that of the close that gave the high. Days filled: 468 of the smaller companies, 251 of the 1,000. One day is corrected in both larger lists: PICCADIL, 26 December 2024 and not 27 December (1,012.55; our count from the long file says the same) |
| "Rank (-6M)" in four places | The place six months ago differed from an older count | The published places are right: a count of each day's prices alone gives all 418 of 418 on 1 January, 365 of 365 on 24 December and 367 of 367 on 29 December. The other count used the return rule in force before 1 December 2026. Guarded by a test. The older count itself was not found |

Not checked: of the 469 days of the all-time high in the combined table, 301 are the day our count from the long file gives and 24 another day at nearly the
same price; 142 are of a later high, because the nightly file begins in 2016 and the older high is above it. The pages already show the older one.

## S193: the weekly prices, and the month of the smaller companies

- **A skipped weekly fill is now said.** When NSE's closes cover under 95% of a list, or cannot be read, the week's fill was left out with nothing in the
  log. It is now a warning in the run, which `alert_green_scan.py` turns into an issue. Today it is not near: 697 of 697, 931 of 931, 400 of 403.
  `tests/test_screener_weekly_fill.py`.
- **The smaller companies' month differed by 0.1 between two pages** (-2.9 and -2.8 on 20 November). Both pages now read one frame (S259, item 4).
  Measured again on nine days from 6 November to 1 January for all four systems: no difference. Nothing was left to mend.
- Named, not done: an older wording of the row asked for the share of a list by NSE's listing dates too.

## S263: the records replayed with the one sector map

Every stored list was set aside and the months chosen again, once with the old map (the tape's own vote, a shared "Other") and once with the one map.
**The same shares, the same weights and the same curves, in every month**: the 1,000 (November to January), the smaller companies (October to
January), the combined list (October to December) and the 750 (January 2026 to January 2027). The reason: of all names ever on these lists (1,002, 786, 1,233
and 861) none gets another group from the one map. Both replays give the frozen months, except the 750's October (frozen -4.25%, replay -4.02%
with either map): the known difference, which has nothing to do with sectors. The sector question of the row can close.

Not checked: months before these, where the record was worked out from other files.

## S259: one rule each

**(a) How many closes a one-year high asks.** Joined nowhere; a page's figures would move, a rank never.

| Who | Asks |
|---|---|
| Ranking, record, Backtest, the share's own page, the count of shares near their high | 126 closes in the year |
| Market's count of new highs and lows, its net and its history (`market_questions._hl_flags`), the same on the Dashboard | 20 closes, and listed for 330 days |
| The index's own high (`_from_high_series`), one study | 200 closes |
| `figures/watchlist.py` line 113 | 200 of the last 250 rows |
| `figures/screener.py`, `fitted()` | 126, counted over all years and not the last one (no share affected today) |

What 126 in place of 20 would change on Market on 1 January 2027:

| List | Highs and lows that day | Shares counted | Week's net new highs |
|---|---|---|---|
| 750 | 20 and 20, same | 734 to 748 | -9.95% to -10.16% |
| 1,000 | 21 and 28, same | 980 to 998 | -11.12% to -11.32% |
| Smaller | 7 and 9, same | 416 to 422 | -10.10% to -9.95% |

Over the last year the weekly figure would differ by at most 0.84, 0.69 and 1.34 points, and its sign on 3, 2 and 3 of 250 days. NSE itself asks no
minimum: its file of 1 January (`CM_52_wk_High_low_01012027.csv`) gives a one-year high to all 47 of our shares with under 126 closes.
**Recommended: 126 on Market too**, so one word means one thing. The owner decides.

**(b) From how many closes an average counts.** Joined: the market header, the two tables by weather, the 200-day line of the pages and the day's shares above
their averages now ask `breadth.ema_warmup` (160 for 200 days, 30 for 50). The day's share above the 50-day average asked 40 where its history asks
30; no share has 30 to 39 closes today, so nothing moves. `tests/test_s259_one_rule.py` fails when a page types its own number.
Not joined, because it is the record's rule: the sale below the 200-day average asks 30 closes, the pages' share above it 160. No share held in January has
under 160 closes. Counting from 30 on the pages would change the share above the 200-day average from 37.69% to 37.73% (750), 34.88% to 34.80% (1,000)
and 36.99% to 35.12% (smaller).
Described only, in page files of another stream: `figures/watchlist.py` 111, `figures/guide.py` 142 and `figures/screener.py` 166 ask no number
at all; `figures/indices.py` 112 and 125 start the 200-day average of an index in another way (`adjust=False`); `figures/stock.py` types 126 and 30.

**(c) The last close on or before a day.** Every place in the engine and the pages' library was compared; all give the same session wherever the day lies inside the prices. They differ only for
a day before the first price, on purpose: some give nothing, some the first row. The six copies written by hand now read `peer_index.on_or_before`
or `row_on_or_before`; a test holds the rest to it. Left alone: the own-test files (`src/engine/owntest/panel.py`), where another stream works.

Checked after the joins: the four ranking tables, all records and lists, the market header, the two tables by weather, the weekly chart, the places of
a month and six months ago, and 250 days of the shares above their averages: the same before and after.

## Tests

The whole suite once, in two halves side by side: 9,766 passed, 3 skipped, 20 failed and 6 could not start. None of the 26 comes from these changes.
Seven need NSE's two-year closes, which are fetched in the full validation and were not on this machine; with the file in place all 45 tests of their two
files pass. Nineteen (`tests/test_s409_missing_files_b.py`) read the log after another test had turned warnings off; they now turn them on first, as the
tests of S389 do, and all 71 pass with warnings off at the start.
