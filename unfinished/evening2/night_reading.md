# With the night's figures: does the first reader wait for anything more with four lists than with three? (2 January 2027, begun 14:18 UTC)
Three lists = 2e45275b (own copy of it: n500/night/three, a detached worktree). Four = x_night, 9f1e9e4f. Tools in n500/night. Data under `data/`, requirements: the same in both.

## How the site finds the night's figures
- Workflow app_pack.yml, job `night`: `python scripts/newlook_night.py --publish --jobs 3` after the app pack. It puts two files in R2: snapshots/newlook/pages.zip and stock.zip.
- The site (src/newlook/lib/night.py) asks R2 alone; the address must be https and Cloudflare's (src/storage/r2.py 104-109), so no setting reads a folder or 127.0.0.1.
- But it looks first in its own folder, where a download is put: <APP_DISK_MEMO_DIR>/newlook_night/pages-<32 letters of its SHA-256>.zip. `--out DIR` writes the files under exactly these names.
  So: files from `--out` are put into that folder of a fresh cache. All after the download is the real way; the download itself (one HEAD and one GET a file) is not in the times.
- The job makes eleven pages: ten in pages.zip and the stock page (every code) in stock.zip. Backtest is not among them, in either version: it reads data/backtest_page.json.

## Night job, run as the workflow does (`--out` for `--publish`, 2 processes for 3), files of 1 January
- Three lists: all eleven pages made, none left out, no file read that is not in the name. Ten pages 2 minutes; the stock page (two processes) 15 minutes, 18 m 20 s in all, 14 m 19 s of processor.
  The machine was full (load 5 to 18, four cores), so its clock times say little. pages.zip 1.90 MB, stock.zip 64.2 MB.
- First look (14:40): a fresh site with these files says "the figures of portfolio are the night's" for all ten pages and makes none.

## Found on the way, by reading (14:26): a file that is not there yet
- dashboard.FILES names track_record.json, _1000 and _nano, not track_record_500.json; portfolio.FILES and actions.FILES are made from dashboard.FILES. Screener, Stock, Watchlist, Guide, Data name it.
  The file is written by the first monthly freeze of the Nifty 500 (early February 2027). From then the night reads it for these three pages, does not find it in their name and would leave them out. To be proven below.
- 14:45: the lead has added the file to dashboard.FILES on b6/b-nifty500, with a test over eight pages. Not proven further here. x_night stays at 9f1e9e4f, without that change (the file does not exist, so it changes nothing below).
- Four lists, 14:46: all ten pages made, none left out, no file outside the name. pages.zip 1.93 MB.
- First pass (14:47-14:49, five pages): four lists' stock.zip was not finished, so the site's own round (lib/ahead.py) began to count the stock page some 3 s AFTER the first page stood (the log has its rankings:
  750, 1000, 500). That is my set-up, not the code; with three lists, whose stock.zip was there, the round counted nothing but Backtest's file. The whole pass is done again with both files.

## Counting alone, in one Python process (count.py; 14:50-14:51, machine at load 12-13 on 4 cores: take the processor's seconds, the clock's are about twice as long)
| | clock | processor |
|---|---|---|
| the twelve months of 2026 of the Nifty 500 alone (`_counted`), three times | 0.003-0.004 s | 0.003-0.004 s |
| what they are read from: the replay of its record (`current_book`) | 1.9-2.0 s | 1.0 s |
| its prices shaped, ranked, made ready (`load`): after the Total Market / as the first list | 5.9 / 8.2 s | 2.9 / 3.9 s |
| the Nifty 500 in all, curve and plan too: after the Total Market / first | 8.2 / 10.3 s | 4.0 / 5.1 s |
| the Total Market first / Nifty 1000 / smaller companies after it, in all | 10.1 / 7.9 / 8.9 s | 5.5 / 4.4 / 4.1 s |
The record's months cost nothing beside the replay, which every list has, and the ranking. The Nifty 500 has no published ranking yet in these files (rankings_500.parquet: 404), and the other two do not fit
these prices, so all are ranked here; with a published one that fits, the engine and the ranking (0.5 s of processor) fall away.

## Result (15:08-15:15, both files of the night in place, each opening on a fresh start with an empty folder)
Answer: NO. With the night's figures in place the first reader waits for nothing more with four lists. All eleven night pages are served from the night in both versions, none is made by the site.
The machine was loaded by five other runs (load 7 to 9 on four cores), so a second more or less is noise; the processor's seconds of the site are the steadier figure.

| Address, first opening after a start | three: finished page | four: finished page | three: processor | four: processor | made by the site after the start |
|---|---|---|---|---|---|
| /?list=tm | 6.1 s | 6.1 s | 2.3 s | 2.3 s | nothing, both |
| /portfolio?list=tm | 5.4 | 4.8 | 2.3 | 2.3 | nothing, both |
| /portfolio?list=nifty500 (three: no such list, shows the first) | 6.0 | 5.2 | 2.3 | 2.2 | nothing, both |
| /actions?list=nifty500 (the same) | 5.3 | 5.6 | 2.3 | 2.3 | nothing, both |
| /screener?list=nifty500 (the same) | 4.9 | 5.1 | 2.4 | 2.4 | nothing, both |
| /stock?stock=ITC | 5.8 | 4.9 | 2.7 | 2.6 | nothing, both |
| /watchlist | 6.0 | 5.5 | 2.9 | 2.5 | nothing, both |
| /guide | 5.5 | 6.7 | 2.3 | 2.4 | nothing, both |
| mean | 5.6 | 5.5 | 2.4 | 2.4 | |
Finished page = the figures stand and the run is over (mem.js's measure, without the 1.2 s it waits afterwards: add them to compare with 13.0 / 17.6 / 6.0 s).
An earlier pass of the first five addresses (load 11-13; four lists then without stock.zip): three 7.2 5.4 5.9 6.1 8.3 s, four 5.9 6.5 6.4 6.5 6.1 s, processor 2.2-2.4 s in both.

Proof, from the logs of these 8 starts and the run over every page, each version (n500/night/logs/*-2.log, *-whole.log): "the figures of X are the night's" for all ten pages, the page's own facts say
"newlook_<page>: of the night" (Stock too); "ranked here", "are made", "the ground of the stock page is read", lists of companies read: 0 lines in both. The one thing the site does by itself afterwards
(lib/ahead.py) is Backtest's file, 4 to 6 s after the first page stood, in both.

| | three | four |
|---|---|---|
| pages.zip / stock.zip | 1.90 / 64.16 MB | 1.93 / 64.18 MB |
| Dashboard, Portfolio, Actions, Screener as sent to the browser, packed | 22, 28, 39, 155 kB | 24, 29, 40, 163 kB |
| memory: after the first page / at rest 15 s after all pages and lists / highest | 248 / 277 / 350 MB | 247 / 275 / 357 MB |
| the night job, processor | 14 m 19 s | 15 m 0 s |
| most memory of one process of it | 1,167 MB | 1,243 MB |

## Not measured, or other than on the real site
- The download from R2 (one question and one GET a file) is not in the times; with four lists it is 27 kB and 26 kB more.
- This local site has no R2: to learn the name of the prices it loads the store (12 MB, from this machine). The real site reads a pointer. The same in both versions.
- The night job ran with 2 processes, not 3, on a full machine; its clock times (18 m, and 27 m with my pauses) say nothing of GitHub's. Its limit there is 30 minutes.
- b6/b-nifty500 has moved on since (track_record_500.json in dashboard.FILES); read at 9f1e9e4f.
- Each address once in the clean pass, as the lead asked.
Cleared up: my file server stopped, my worktrees `three` and `feb` removed, site folders deleted. Kept: n500/night/out_three, out_four (the night's files), logs, scripts.
