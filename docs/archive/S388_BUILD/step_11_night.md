# S393, the night: the new pages' figures are made by the job after the app pack, not by the first visitor (1 January 2027, 00:30 IST)

In the building branch since 1 January, 00:45 IST. Nothing in R2. `app.py` and `data/` unchanged.

**Since then, tried on GitHub (run 53021922268, reads only):** 4 min 49 s in all, up to 1.0 GB a process, and **every page left out**: GitHub's machine has no app pack yet, and the pack's own unpacking was taken for the pages' reading. Mended with a test; on main it would have been found on the first night. **Second run (53023878542): all ten pages and 3,213 pages of shares in 6 min 25 s**, 1.8 and 59.7 MB, at most 1.04 GB a process. The whole test suite of the branch is green on GitHub (53023875746).

## Weak points first
1. **Never run on GitHub or against the real R2.** The way there and back is tested with a stand-in for R2 (whole file, half a file, broken download, damaged copy, 404, no keys). The first real run must be watched: does the live site then say `of the night`? (below, "What the merge must watch")
2. **Between new data and the night's file the site now waits** (second part, below). Only when the night's file fails for 45 minutes, or the code is new, does the server make pages itself, one at a time.
3. **Every merge that touches a `.py` under `src/` gives all figures another name**, and `app_pack.yml` does not run on such a push. Until the next data job the server makes the pages itself. Mend: add `src/**` to its push paths (about 10 machine minutes a merge). Not done: before the go-live nobody would read it.
4. **Actions minutes.** About 10 a full run (estimated), up to 8 runs a day; a page whose name has not changed is taken over, not made again. With the switch off nobody reads them. Merge the job shortly before the go-live, or accept the minutes.
5. **A long own test holds the others up.** The gate works both ways: a page that must be made waits for a reader's test (up to a minute), and the test for the page. With the night's file neither happens.
6. **The published ranking is not in the name.** It is used only when its own contract fits prices, members, weights and splits; its other columns could differ if it were published twice for the same prices. So it was before S393 too.
7. **On the first of a month every page is made anew**: whether the running month is over is asked of the calendar (`portfolio_view.live_month_state`), so the month is in the name (added at the merge). The server makes the pages from midnight until the morning's job.
8. The live site's Python, pandas and numpy were not looked at. If pandas or numpy differ from `requirements.txt`, no name fits and the site makes everything itself: slow, never wrong.

## What was built
- `scripts/newlook_night.py`: each page in a process of its own that starts with nothing kept, by the page's own `figures()`. A page is left out when it fails, when it opened a data file that is not in its name (every open() is traced), or when its name was another one at the end. **Seen for real tonight:** the prices of 31 December came while the shares were being made, and that part was left out.
- `src/newlook/lib/night.py`: the site takes figures only under exactly the name it has for them now. JSON, no pickles; every part proves its SHA-256 each time. R2 is asked only when the figures here are not right, at most once a minute.
- **The name** (`lib/version.py`) holds what each file contains (SHA-256, read again only when the file changed), the store's and the long file's revision, the code, numpy and pandas. No times of writing, so it is equal on every machine. A restart no longer needs the 19 MB long file to know it.
- **Found on the way:** the names lacked up to ten files the pages do read (member lists, F&O list, sectors, highs). Kept figures would have stayed after a change in one of those alone. Now in every name.
- **The stock page: all 3,212 codes finished**, 60 MB. It costs 10 minutes of processor at night and saves the server the 15 to 17 s ground and about 150 MB at rest. Two mends made it affordable: the question for the long file's revision once in ten minutes instead of for each share (0.3 of 0.45 s), and a loop in `price()`.
- **The gate** (`src/engine/compute_gate.py`) serves as it is: one making at a time; today's Backtest waits at it already.
- **A fault of the Data page mended:** it could not be made while NSE's long file is a day behind the site's prices, which is so on most evenings.
- `app_pack.yml`: job `night`, `needs: pack`, may fail. The concurrency group moved from the workflow to the job `pack`, or the next pack would have waited for the night.

## Measured (test server, 31 December's prices, one pass each)
The middle column, Data in the last one and the last row were read with all inputs held still; the rest shortly before that.

| First visit with nothing kept, seconds until the figures stand / the run is over | Before | Now, without the night's file | With it |
|---|---|---|---|
| Dashboard (first page after the start) | 14.5 / 42.3 | 14.4 / 40.5 | 3.7 / 3.9 |
| Actions | 6.3 / 6.4 | 6.7 / 6.8 | 1.1 / 1.1 |
| Screener | 8.9 / 42.5 | 8.8 / 37.8 | 1.2 / 1.2 |
| Portfolio | 6.8 / 7.1 | 5.7 / 6.0 | 1.1 / 1.1 |
| Market | 10.7 / 11.0 | 11.5 / 11.7 | 1.1 / 1.3 |
| Indices | not read (the bench broke off) | 8.0 / 8.2 | 1.2 / 1.2 |
| Sectors | 15.6 / 15.8 | 11.9 / 12.0 | 1.1 / 1.1 |
| Watchlist | 3.3 / 11.2 | 3.3 / 10.0 | 1.1 / 1.1 |
| Data | 14.3 / 14.4 | 15.6 / 15.5 | 1.4 / 1.3 |
| Guide | 3.6 / 28.7 | 3.4 / 28.9 | 1.1 / 1.1 |
| Stock page, first share; second share | 16.7 / 17.0; 1.6 | 16.2 / 16.5; 1.5 | 1.0 / 1.3; 1.2 |
| The server after all of them; its peak | 679 MB; 1,200 | 687 MB; 1,115 | **276 MB; 353** |
| Market, Screener and today's Backtest at the same moment after a start: until all is done; peak | 108 s; 1,356 MB | 108 s; 1,064 MB | **14 s; 581 MB** |

"With it" was read with the file already on the machine's disk; the first visitor of an evening also waits for its download (1.8 MB, or 60 MB for the shares). How long that takes from R2 on the live server is not known.
The night here, two processes: ten pages 2 min 20 to 3 min, shares 4 to 5 min, 6.5 to 8.7 min in all; up to 1,006 MB a process. Files: 1.8 MB and 59.7 MB.

**Equal?** Yes: all ten pages under the same name and byte for byte what the server made itself from the same data. Six addresses of the stock page (ITC, TCS, ZOMATO, BANCOINDIA, an unknown code, none) show the same text letter for letter; the other shares were not compared. The first comparison differed in Market and Sectors: the long file had been published anew in between (18:22:05 UTC); with the inputs held still it is gone.

## Second part: the evening's half hour (1 January 2027, 00:45 IST; 3 more commits)
- **New data, no night's file yet:** the last evening's figures stand under their date with the line "Newer figures are being read. Until they are here, this is the page of ...", the run ends and nothing is made. The same for a share, by its finished page of last evening.
- **Only if the same code made them**, a file of the night is there and has the page, and for 45 minutes: from the newest data's own time (store and long file by R2, the app pack, the last commit under `data/`), and never longer than 45 minutes from the first look of this process. So a restart does not begin them again, nor does a clock set back.
- **R2 is asked after the page stands**, once a minute, by one reader; the night's figures then take the page's place in the same visit. After a restart with an empty disk, last evening's come from R2 first (1.8 MB, or 60 MB for a share): there the reader does wait for the download.
- **One evening:** a page's figures and its files are of one making. Two pages can be of two evenings for some minutes; each says its own date.
- **The half point apart** (-7.4 and -7.9): ten of the twenty shares of December's list of smaller companies had left the companies it chooses from. Their closes come from the file of former members, which still ended on the 30th, so those ten stood still for a day. The month's result was right, the steps were not. `book_figures.late` now sees that the file ends before the prices, and the page says that some closes have not arrived. The table of the shares held reads the same file and can still show a day-old price then; it was not changed.
- **The job makes nothing while the index files end a day before the prices.** Seen on the real mixed state (31 against 30 December).
- Tried on the test server with a changed long file and a restart: last evening's page after 4.3 to 4.5 s (first page after the start) and 1.7 s, 250 MB, nothing made, the line there. **Not tried:** the 45 minutes in real time, R2's own times, git on the live server. If the store's time cannot be read, the first look alone counts, and a restart does begin the 45 minutes again.
- On the live page `umiya-startup-metrics` then says `newlook_market: "of last evening, the night's is awaited"`.

## Tests
`tests/test_s393_night.py`, 61 with the second part, most of them about what must not be taken. With `test_s388_*`, `test_s391_route` and every test that names the long file, the pack or the workflows: 2,189 passed. Two failed for rules this change alters (no job may name the new look; a job that commits nothing reads the pack): the first now knows this job, the second is obeyed; both pass. Six in `test_nse_prices.py` need NSE's closes in the cache, which CI fetches. `ruff check .` clean. The whole suite was not run.
After the second part, the same set: 2,226 passed, 2 failed, both on `company_pages_once.yml` of S359 (it sets `APP_PACK_OFF` and commits nothing; its publisher is not in the list of `test_s264_c12_015`), not on this work.
`price()` of the stock page, changed for speed: the same result as before for all 2,149 codes that have closes.

## What the merge must watch
1. Conflicts likely in `figures/stock.py` (imports, `price`, `closes_of`, everything from `kept` to `figures`), `lib/kept.py`, `figures/dashboard.py` (its own `version()` is gone) and `frame.py` (`_pack` is split into `text` and `_pack`).
2. **A page's new data file goes into its `FILES`.** If it is forgotten, the job says so as a warning and leaves the page out.
3. A new page goes into `PAGES` in the script; a test fails until it is there. Backtest is excepted: its figures are a committed file.
4. After the first run on main: the log lists each page's seconds; then `umiya-startup-metrics` on the live page has `newlook_market: "of the night"` (or `"made here"`). "made here" half an hour after a green run means the names differ: compare `--names market` on both sides.
5. The job reads the store by R2's pointer (`R2_STREAMLIT_READER_ENABLED=1`). If the live site has that switch off, no name fits.

## What Backtest must call
In `src/newlook/own_test.py`, `Bench._result`, around the run:
`with compute_gate.turn("A reader's own test"): self.kept[key] = self.run(text, last, beat, self.held)`
- `job.began` must be set anew once the gate is open, or the waiting counts as computing and spoils `usual()`.
- While `compute_gate.busy() and not compute_gate.mine()`, `_told` should say so ("The site is making a page; your test is next").
- Stop pressed during the wait takes effect at the first `beat`, after the gate. Its panel (450 MB) stays in memory beside a page's making: let it go before waiting, if the peak matters.
