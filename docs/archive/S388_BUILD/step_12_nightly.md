# S389: what is written at night for the new pages (1 January 2027)

In the building branch since 1 January, 01:00 IST; its three steps then run once on GitHub from there (`nightly_files_try.yml`, reads only, the files kept as an artifact). Points 1 to 3 are built, tested and wired into their pages (point 5 for them). Point 4 is not started.

## Weak points first

1. **No workflow has run.** The three new steps were run by hand here on samples of 28 to 31 December. The pack of raw prices, the index store and the exchange's answer to GitHub's machines are untried. A refusal there leaves the files of the evening before; for limits the day is then worked out from prices and asked for again on five evenings.
2. **"Stuck" figures differ from the approved drawing.** The drawing: 32 of 100 free the next day after one price all day, 68 where the share still moved (1,155 of today's shares). All shares since April 2016, those gone since included (3,720): **27 and 61**. Today's shares alone, same rule: 30 and 64. Market, Guide and the stock page now show 27 and 61.
   A year after three or more stuck days: 4% lower against 1% for the usual share; the drawing said 8% against level.
3. **History before 1 January 2027 is worked out from closing prices**, not from the exchange's limits. Against its own lists of 8 June 2016, 23 March 2020, 11 January 2024 and 30 December 2026: 441 of 449 main-board shares of 10 rupees or more were found. Under 10 rupees it is weak (95 of 226 on 23 March 2020). Before April 2016 nothing.
4. **No daily file shows waiting orders.** The approved sentence "who wants to sell finds no buyer" is more than the file proves; it stands as approved. Shares with futures have no fixed limit and are never counted. On the day of a split or free shares the base price is not in the file, so that one day can be missed.
5. **Bonds, cash and the fear index were drawn with made-up lines.** The store with their real closes lies on R2, which I cannot read. Real: the ends on 26 September 2024 and 30 December 2026 from the exchange's files (bonds +13.6%, cash +13.3%), and the fear index of 2010 to 2012 plus 28 December. The steps between come with the first run.
6. **Bonds and cash are other things than in the drawing**: an index of 4 to 8 year government bonds (drawing: a five-year bond fund, +14.3%) and overnight money (a cash fund, +12.6%). The page says "Government bonds" and "Cash" and explains both in the small line.
7. **Our weights are not the index's.** Price x shares x part not held by founders, against its sheet of 31 December: finance 30.8 against 31.4, every sector within 0.7 points but consumer services (5.5 against 4.6). The page says "by our own weights" and prints both sums (5.3 against 5.6%). Three property trusts and TIMEX have no founders' row and count in full.
8. Founders' parts after 23 December come from one request a night to the exchange's list of filings. The sample gave 13 filings, 6 changed. Its answer in mid January (about 2,000 filings in ten days) is untried.
9. "More shares in a year" now also speaks of companies with outside owners (39 of the Total Market over 10%). RBL Bank, Biocon and Shriram Finance look right; none was looked up in a company's own paper.
10. Pages were drawn from their figures in a browser file by file, wide and narrow (Market, Dashboard, Sectors), wide only (the others); not on a running server.

## Tests

The whole suite once (7,100 tests): 63 failed. 56 of them only because a search path of my shell was left set; run again without it they pass. 7 were mine and are mended (last commit). The 38 files that had failed, all S388, S389 and S391 tests, unnamed sources and doc references then: 904 passed; `ruff check .` clean. The whole suite was not run a second time after the mends.
That first run also changed `data/membership_history.json` in the working copy (a test writes it, or a search path led it there); I put the committed file back.
Two entries I added to the list of reviewed forward fills in `tests/test_v1_hardening_regressions.py` are mine alone and want your eye: `limit_study.py` (a year on, at most ten sessions) and `beside_shares.py` (the dividend yield as last printed).

## One thing the safety check stopped

A command of mine with `rm -f` on an empty folder of its own was refused. Nothing ran and nothing was deleted; I used new folders instead.

## The list

| | Row of [the table](s389_table.md) | State |
|---|---|---|
| 1 | Limits of the day, closed at one, one price all day, delivery only since when | **done**: Stock, Screener, Watchlist, Data, Dashboard, Actions, Portfolio |
| 2 | How often a stuck share was free the next day; 23 March 2020 by size | **done**: Market, Guide, Stock |
| 3 | Numbers of shares | **done**: price to profit, more shares in a year, Dashboard's Vodafone Idea, Stock while stuck |
| 4 | Founders' part | **done**: Sectors' "who did the lifting", Portfolio's weights of the market by sector |
| 5 | Of 100 rupees, in finance and in the ten largest | **done**: Indices |
| 6, 7, 8 | Fear index; bonds and cash; gold | **done**: Dashboard; Market |
| 9 | Funds of indices | left (a list to match by hand, then one file a month) |
| 10 to 14 | The rule since 2021 by week, before its record, early plans, since July 1999, strongest inside each size | left: all in the Sunday job or `momentum_health` |
| 15, 16 | Highest close ever; closes of shares no list ranks | left: `nse_long_prices`, from the same pack |
| 17, 19 | Results days of a year ago | left: `results_calendar` |

Still named as missing: Market inside_sizes; Indices funds; Screener ever, shares (before a listing); Watchlist last_year, beside; Data before_2008, beside; Portfolio before; Actions past_checks; Guide since_1999, fell_when, y2025, change; Stock S359's six. Dashboard and Sectors: none in NOT_HELD, but the Dashboard's sentences from the rule on past prices (row 10) still say "Not here yet".

Left out of the approved drawing because nothing counts it yet: Market "the money traded in the middle share fell by 54 to 81%", "milder since 2021"; Actions "more than 5% from one close to the next in 7 of 100 cases"; Stock's link "what it meant before".

## What rides where

| Workflow | New step | Time here | Writes |
|---|---|---|---|
| `nse_long_prices` | after "Commit breadth": `build_price_limits.py`, `build_other_prices.py --pack`, then one commit | 29 s with downloads, about a minute more once a week | `price_limits.json` 147 KB, `at_limit.csv` 4.5 KB a night, `at_limit_history.parquet` 0.56 MB once, `at_limit_study.json`, `share_changes.csv`, `gold.csv` 83 KB |
| `nse_indices` | after "Commit the app's copy" | seconds; first run about 20 requests for 2010 to 2012 | `fear_bonds_cash.csv` |
| `nse_reference_sync` | before the snapshot's commit | 1 request a night; 3 sheets once a month | `reference/nse/founders.csv`, `index_weights.csv` |

Each step may fail alone, has a time limit, comes after the night's own work and is waited for by nothing (`tests/test_s389_workflows.py`). No new schedule. Two more commits a night.

## What the merge must watch

1. **After the first night, not before:** add the new files to `src/loaders/app_pack.FILES` and `src/core/datasets.py` (a listed file that is missing stops the whole pack). Until then the site sees only the copy that came with its last deploy. This needs a second small pull request the morning after.
2. S393 names a page's figures by the pages' `FILES`; I added the new files there. I touched none of its files.
3. The index sheets stand at their address for one month only: December's are lost if the job first runs after about 29 January.
4. The first run writes about 700 rows of share numbers and the ten years of limits. At a month's end about a fifth of all numbers change in one evening; the job refuses only when over half change or most double or halve.
5. `.gitignore` leaves out every `*.parquet`, so `at_limit_history.parquet` has its own exception. Keep it when merging, or the whole commit step fails.
6. `price_to_profit.py`, `shares.py` and the figures of nine pages changed. The middle of the Total Market list moves from 37.68 to 37.77 times.
7. Three sentences are new, for you to read: Actions "Can it deal at the close?" (the drawing's block "Closed at its price limit", as a fold), Sectors' last line "A company counts with the part its founders do not hold", Market's small line on what gold, bonds and cash are.
8. "Stuck" is one day at one price; the Screener's drawing asked for two running.

## Checked against someone else

- Limits: the exchange's own list of shares that touched one, four days (point 3); HFCL, Ratnaveer, Sterlite by hand.
- Portfolio's trades at a limit: 44 trades, the same four as the drawing, 0.54 points against its 0.55. Delivery-only days: the same four shares and days as the drawing.
- Sectors: finance 29.0% of the weight, 3.47 points, sum 6.29 against the index's 6.62 on 24 December: the drawing's figures.
- Gold: +61.2% since the record; a second gold fund +61.6%. 1 lakh a year since 2008: 67 and 75 lakh, as drawn; with dividends about 78 (counted from the yearly yield the exchange prints, before 2012 that of 2012).
- Vodafone Idea: 874 and 10,834 crore shares, the price of 31 December 2018 in the exchange's file, as drawn.

How each figure is counted: [`S389_NIGHTLY.md`](../S389_NIGHTLY.md).
