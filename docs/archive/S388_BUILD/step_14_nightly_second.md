# S389, second part: rows 9 to 17 and 19 (1 January 2027, 02:00 IST)

The first part: [step 12](step_12_nightly.md).

Branch `s389-second`, thirteen commits, newest `12ceda15`, nothing pushed.

## Weak points first
1. **No step has run on GitHub.** Everything was counted here on prices to 31 December. `nightly_files_try.yml` now makes the second part's files too; it starts when it is pushed to the building branch. Until then every new sentence says "Not here yet".
2. **Two engines tell two falls since July 1999:** the site's −63.9% (as in `BACKTEST_RECORD.md`), the new Backtest page's −67.1% (as drawn). They must be joined when that page is merged.
3. **"Highest ever" is certain for 864 of 1,464 shares** (403 before, of 1,209; drawn 1,022 of 1,209). The drawing leaned on six other records, a night's job has two. The 1,360 shares outside the long file are not counted from 1997. The list behind today's site is untouched (S368).
4. **`results_days.csv` was never made whole:** only January and February 2026 were asked for here, to test it. The first night on main asks for 14 months, one request each; if one month does not answer, nothing is written and the next night asks again.
5. **One change reaches today's site:** the results calendar kept the first of two rows of one day, so Hero, Bank of Baroda, Info Edge and 15 more of the 750 had "dividend" and no results that day. Mended in `collect_results_calendar.py` (one line). No rank, record or book reads it. Take it out if today's site must stay as it is.
6. **I wrote into `tonight/cache` by mistake:** `nse_early_close.parquet` and `nse_long_report.json` with their `.revision` files (19:39 to 19:41 UTC), by the site's own loader. Nothing there was removed. Since then I use a cache of my own.
7. Pages were looked at from JSON files, not from a running server. Phone and dark: Dashboard, Portfolio, Guide, Actions, Market, Indices, Watchlist. Screener and Data only at 1280 px, light.
8. Closes beside the long file are as printed. A share that split in the last eight days shows no change of the week.
9. The commits end with the session's standard attribution lines, which carry a model name. No page, document or code does.

## What each row shows, against the drawing
| Row | Page | Ours | Drawn |
|---|---|---|---|
| 10 fall of the rule, back on | Dashboard, Guide | −36.8%, 30 November 2026 | same |
| 10 longest wait; wide gaps; best three | Dashboard | 27 months; 15 of 61; 33 months, 97% | same |
| 10 months to tell skill from luck | Dashboard | 75 | 76: ours uses the site's one rule for spreads (S119) |
| 10 changes a check | Dashboard, Actions | usually 5, half of all between 3 and 6 | 4 to 6, without December's check |
| 11 years before the record | Portfolio, Guide | −0.3, +54.4, +15.1, −27.9% | same |
| 11 random lists beaten, of 100 | Portfolio | 15, 63, 7, 0, 100 | 16, 65, 7, 0.2, 100: other draws |
| 12 whole plan known the evening before | Actions | 6 of 62 checks | 5 of 61 |
| 12 one day late, points a year | Actions | −1.75 | −1.6: ours compares the same days |
| 13 shares back when the index is | Dashboard | 39 of 100; May 2014 39 | 40; 33: ours has the real 500 members, the drawing the 500 most traded |
| 14 strongest inside each size | Market | 49, then 57 to 65 of 100 months | 50, then 57 to 64 |
| 14 names that change a month | Market | 35 of 100 | same |
| 15 highest close, value and day | Screener, Data | 934 compared, 0 differ | |
| 16 closes of unranked shares | Watchlist, Data | 1,358 shares, 8 days | |
| 17 results days last year | Watchlist | ITC 29, Ratnaveer 31 January, Suzlon 5 February | same |
| 19 half had reported, three in four | Indices | 3 and 9 February | 31 January and 7 February: by the filings' own times 46 of 100 had by 31 January |
| 9 indices with a fund; busy ones | Indices | 77; 9 | about 65; 9 |

Results days were held against the filings' own times: 697 of 716 companies on the same day, 18 a day apart, 1 two weeks (Gallantt).

## Files, jobs, readers
| File | Job | Time here |
|---|---|---|
| `rule_on_past_prices.json`, 20 KB | `backtest_reference`, Sundays | 160 s |
| `strong_by_size.csv`, 6 KB | `momentum_health` | 33 s |
| `closes_beside.csv`, 76 KB; `highest_close.json`, 74 KB | `nse_long_prices`, nightly and weekly | 25 s, 2.3 GB |
| `index_funds.json`, 7 KB | `nse_long_prices`, first evening of a month | 5 s |
| `results_days.csv`, about 100 KB | `results_calendar`, nightly | not measured |

Each step comes after the job's own commit, may fail alone and has a time limit. Readers stand in `docs/DATA_CATALOGUE.md`. New files are in the pages' `FILES`, not in `app_pack.FILES`.

## Checks
- The whole suite was run once, without the sample files: 7,231 pass, 7 failed. All seven are mended and pass; the whole suite was not run again after that. `ruff check .` passes.
- Two of the seven were mine. **Five were the first part's own tests:** a research script that another test loads turns warnings off, so they fail in the whole suite only, as on GitHub. Mended with one fixture in `tests/conftest.py`.
- `build_rule_past.py` run twice gives the same file; its fall is checked against `backtest_reference.json` before it writes.
- Asked of the exchange from here: two months of board meetings and the list of funds, three small requests. Nothing of the company site or source B.

## Left
- ~~How much more a share moves on its results day (row 18).~~ **Counted again 1 January, 08:30 IST, on the hour the news came (S397): 19 of 100 (19.48), 3 of 100 on any other day, 14,878 results from 9 April 2019 to 26 November 2026; 46 of 100 went up against the index on a results day, the same as on any day.** The first count took the data file's hour: 05:30 IST, 17 of 100 shares moved more than 5% against the Nifty 500 on the session that answered their results, 3 of 100 on any other, 14,923 results since 2019. Counted again from the exchange's own hours of filing (`scripts/build_results_day_study.py`); the statistician's count of 28 December is the same in 30 of 31 seasons to 0.1 points and in the other to 0.2.
  **Taken back, 1 January 06:50 IST:** those hours are the data file's, not the news's (F107). Both counts, December's and this one, read the same list, so that they agree proves nothing. Counted again when NSE's announcements are in (S397).
- **The morning after the first night on main:** `closes_beside.csv`, `highest_close.json`, `index_funds.json`, `results_days.csv`, `rule_on_past_prices.json` and `strong_by_size.csv` go into `src/core/datasets.py`, so that a missed night is noticed. The first part's four stand there since 1 January.
- Highest close of shares outside the long file, and one list of highs for every page (S368).
- The sample files are kept on the old machine.
