# The pages on great days of the past (S423)

The owner wants to know how the twelve new pages behave on days unlike today: big falls, big rises, a Budget on a Saturday or Sunday, the evening session of Diwali. Nothing is made up: **every file is cut at that day**, the night's writers run with the clock set to that night, and the pages are drawn as a reader would have seen them the next morning. The first fault to look for: **a page that knows what came later**. A part whose file begins later is no fault if the page says so plainly.

`S=/tmp/claude-0/s/023438141657/scratchpad`, `P=$S/past` (yours to write in), Python `$S/venv/bin/python`, `faketime` is installed.

**The days.** By eye, all pages: 2024-06-03 (+3.3%) and 2024-06-04 (−5.9%), 2025-04-07 and 2025-05-12, 2026-03-23 and 2026-04-08, Budget 2025-02-01 (Saturday) and 2026-02-01 (Sunday), Diwali session 2026-11-08 (Sunday). By machine: thirty more days drawn by chance since January 2024 (fixed seed, written down).

## Where things are
| What | Where |
|---|---|
| Code (frozen copy of the branch) | `$S/wpast` (read only) |
| Data of tonight, closes of 1 January 2027 | `$S/audit2/site/data` and the published files `$S/audit2/files` (read only) |
| Account A's sandbox scripts, with a README | `$P/sandbox_a` (for days to come; its last paragraph speaks of days of the past) |
| The night's writers | `scripts/rehearse_january.py`: `night_steps`, `night_env`, `night` (its `prepare` makes up closes: not used here) |
| The pages' figures without a browser | `$S/join/figs.py <copy> <out> <page>...` as `$S/audit2/figs2.sh` calls it (env: NEW_LOOK=on, UMIYA_DATA_DIR, UMIYA_SCREENER_URL, UMIYA_RANKINGS_URL, UMIYA_NSE_LONG_URL) |
| A page in the browser | start the copy as `$S/audit2/serve_copy.sh` does, then `cd $S/audit2 && node look.js http://127.0.0.1:<port> <address> [w=390] out=NAME text=1` |

## The cut, file by file (`$P/cutday.py DAY OUT`)
1. Copy the code of `$S/wpast` and the data to `$P/<DAY>`; write `.rehearsal-sandbox`; a folder `serve/` for the published files, a cache folder beside it.
2. **Published files:** `screener_prices`, `nse_long_close`, `nse_long_value`, `own_test_tables` (its date column) end at DAY; `nse_long_report.json` re-dated; `nse_early_*` stay. Closes of the site (`data/nse_prices/closes.parquet`, read before the published copy): for a day in 2026 cut `nse_closes.parquet`; for an older one take the last 27 months to DAY of `nse_long_close`, filled up from the Close columns of `screener_prices`. (Prices of before a later split stay on today's basis: that is no fault, but note where a page prints such a price as the price of that day.)
3. **Tables with a date** (`date`, `month`, `period`, `ATHDate`, `filed`, `told`, `quarter` ...): only rows known by the evening of DAY. Results: by the day they were filed (`reference/nse/results_filed.parquet`, `results_told.csv`), not by the quarter's end. Index levels: `nse_indices_history.parquet` and `nse_indices_recent.csv` together, cut, and split again with the last 20 sessions in the second. `at_limit.csv`: the last five sessions of `at_limit_history.parquet`.
4. **Lists of companies:** the seven files in `data/indices/` as of DAY from the membership history (`src.engine.index_universe.index_history`, `membership.members_on`, present symbols); `membership_history.json` without changes after DAY. For the Nifty 1000 and the smaller companies no list of before autumn 2026 exists: keep those of today that had a price on DAY, and note it.
5. **Market values and highs:** today's value times (close of DAY / close of 1 January 2027), dated DAY, noted as a stand-in; all-time highs counted again from the closes to DAY.
6. **Records:** only months that ended before DAY's month; none for 2024 and 2025 (the record had not begun): what does each page say then?
7. Trading days, calendar of results, limits, share changes, flows: cut, or re-dated where the file is one day's picture (say which). Files that cannot be had for that time are taken away, not filled with later ones.
8. Left as they are, and named in the report: the files of the weekly backtests (`backtest_page.json`, `rule_on_past_prices.json`, `backtest_reference.json`) and the studies. The Backtest page is left out.

Then `faketime '<DAY + 1> 02:00:00'` (Indian time: TZ=Asia/Kolkata) the night's writers, then the figures of eleven pages and of three stock pages (one strong, one weak, one listed shortly before).

## Checks
- **Knows what came later:** no date after DAY + 1 in any figure file of a page except announced ones (holidays, results dates told by DAY), by a script over all figures.
- **Counted a second way, by your own script from the raw files:** how many of the 750 rose and fell on DAY, the five largest rises and falls, the day's change of the Nifty 50, 500 and Total Market beside NSE's own index file, how many at a new one-year high and low, how many above their 50- and 200-day average.
- **Sentences:** read all words of each page for that day: is each true on a day when nearly all shares fell, or rose? Words like "most", "only", "none", "quiet", "the largest since", "the last twenty sessions".
- **Pictures:** axis and labels on an extreme day (bars cut off, labels over each other), 1440 and 390.

## Rules
Change nothing outside `$P`. No push, no post, no request to any outside host. Start no other helper. Write every find at once into `$P/findings.md`: `| No. | Day | Page | What stands there | What should stand there | Proof | Weight (1 wrong or broken, 2 hard to understand) |`. Never write an e-mail address, a key or the name of a website that sells or shows prices. The machine has four cores and others work on it: run one heavy thing at a time, with `nice`.
