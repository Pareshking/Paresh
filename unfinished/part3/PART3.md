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

## How to run (learnt on 2024-06-04 and 2026-04-08)
```
cd /tmp/claude-0/s/023438141657/scratchpad/past
./day.sh 2025-04-07 8660                     # everything: cut, night, figs, check, site (two free ports: 8660 for the site, FILES=8669 for the day's published files)
./words.sh 2025-04-07 8660 > out_2025-04-07/words.log   # words and pictures of all pages, 1440 and 390 (first: export NODE_PATH=$(npm root -g))
./overlap.sh 2025-04-07 8660                 # words on each other or cut off in the pictures -> out_DAY/overlap.txt
python3 later_words.py 2025-04-07            # every later date in the words (the rules from January 2027 and the studies are no find)
./day.sh 2025-04-07 8660 drop                # both servers off, copy and cache deleted; out_DAY stays
```
One part alone: `./day.sh DAY PORT night`, `figs`, `check`, `site`, `stop`. For the thirty days drawn by chance, without a browser: `./day.sh DAY 8660 cut night figs check stop`, then `drop`. Draw them from the sessions of the long file (`nse_long_close.parquet`), with the seed written here: DAY must be a trading day (the Saturday, the Sundays and the Diwali evening in the list above are).

**Time and room for one day** (four cores shared with others): cut 25 s, two builders 10 s, night's writers 90 to 100 s, figures 220 s (alone) to 440 s (beside others), checks 5 s: **6 to 10 minutes**; words and pictures 6 to 9 minutes more, overlap 4. Disk: copy 97 to 114 MB, cache 111 to 137 MB, figures 2 MB, pictures 55 MB: **about 0.3 GB while it runs, 2 MB after `drop`** when no pictures were taken. The running site holds about 0.65 GB of memory; the writers' and the figures' peak was not measured.

`firstresult.py` counts how often find 32 would have stood on a page; it needs no day.

**What to read in `out_DAY/`:** `figs.log` (a page that says FAIL), `later.txt` (every date after DAY + 1, by file and place), `count2.txt` and `check3.txt` (own count from the exchange's rows beside the Market page; `**` marks a difference), `storecheck.txt`, `lastclose.txt`, `large.txt`, `look/`, `overlap.txt`. `./txt.sh DAY PAGE` prints a page's words in few lines, `sheet.py DAY` puts the pictures side by side, `warn.sh DAY PORT PAGE` says why a picture is not drawn, `onefig.sh DAY PAGE` gives the whole traceback of one page.

**What has to be so, and why**
- **A memo folder of its own.** The site keeps what it has worked out in `APP_DISK_MEMO_DIR`, else in `<temp>/app_disk_memo` (`src/core/disk_memo.py:94`), and all test servers of this machine share `/tmp/app_disk_memo`. `day.sh` sets `APP_DISK_MEMO_DIR=$P/cache_DAY/memo` and `TMPDIR=$P/tmp/DAY` for the night, the figures and the site, stops if that folder is not the day's own, and empties it with each night.
- **The file server must be the day's own.** The ports 8661 to 8667 were held by another helper's servers with made-up evenings; a night read them without a word. `day.sh` now asks for `serve/day.txt` and stops when the answer is not DAY.
- **The reader's clock.** The pages count how late prices are by the browser's clock: `look.js now=` sets it to 08:00 of the next morning. Without it every page of a past day says "late".
- **Trading days with day and month exchanged.** The pack of splits holds many exchanged dates since October 2025; the site mends what its window of 120 days can tell, the cut the rest. Without it a split stands on a wrong day and the share shows a fall of half that no owner had.
- **Changed codes.** In the copy a share stands in every file under its code **and name of today** (Zomato of June 2024 is "Eternal", Tata Motors "Tata Motors (cars)"), because sectors, identity numbers and today's store are keyed by them: such a name on a page of the past is the cut's, no find. The rows from before a change of code are joined; else a share has one close a week and no place.
- **A git commit of the evening of DAY** in the copy: the writer of the 750's timeline reads the history of the list from git.
- **File times** are set to 23:30 of DAY after the night: the Data page prints them.

**Where the cut departs from the recipe above:** the closes of an older day are made from the exchange's raw rows, not from `nse_long_close` (that one is on today's basis of splits); market values are the number of shares of that day times the close where the number is known (1,472 of 1,536 shares in 2026, 1,266 of 1,276 in 2024), else today's value turned back; the daily closes of `screener_prices` are filled up for the 15 months before DAY, because today's file holds them once a week before October 2024 (2026: 51 of 372,000 cells differ from the long file by more than half a point, 2024: 13 of 329,000).

**What stands in, or is missing, and must not be taken for a fault**
- Prices stand on today's basis of splits (55 of 1,554 shares in 2026, 231 of 1,276 in 2024): Screener, stock page, Watchlist and Portfolio print Reliance at half, Vedanta at 36% of the price of that day. So Data says "19 of the closes are not the one in the exchange's own file".
- Nifty 1000 and the smaller list are today's members with a price on DAY: 1,000 and 414 in 2026, 942 and 234 in 2024, survivors all.
- **Dashboard, Actions and Portfolio are one sentence each before January 2026** ("There is no paper list yet"); **Guide fails before January 2026** (find 1), **Data fails before 23 July 2024** (find 19): expect two FAILs, no more. These empty pages cost 93 s each in `words.sh` and `overlap.sh` (look.js waits for 1,200 letters): for a day before January 2026 set `PAGES` for the overlap, e.g. `PAGES="market:market screener:screener indices:indices sectors:sectors watchlist:watchlist stock_X:?stock=X" ./overlap.sh DAY 8660`. Portfolio and the stock page then say that the list 'could not be read' (find 28).
- Before the record of a day there are no announced results dates, no provisional flows, no index weights, no owners' filings, no price limits of that day (today's bands), no sector labels of that day.
- The weekly studies know the future, as agreed: `dashboard.data.rule`, `.jolt`; `portfolio.F.before`; `actions.F.past`; `guide.D.falls`, `.rule`, `.split`. `later.txt` lists them on every day: 77 and 88 lines that are no find. Anything else in it is one.
