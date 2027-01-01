# One page as plain files, without Streamlit: the trial (S394, 1 January 2027). PART: not finished

**Done so far.** Market is written as a folder of 13 plain files by `scripts/research/plain_page.py` and opens from any file server. Nothing is online.
Market, because of the two pages the plan names it needs the least: one file of figures, no list of names, no piece fetched share by share.

**Three rounds of the five or more asked** (this machine, both servers on it, figures of 31 December; middle value, lowest to highest). "Streamlit, new": the same new page in the app. "Streamlit, today": the page as it is live now.

| Seconds until the page is whole | Plain files | Streamlit, new | Streamlit, today |
|---|---|---|---|
| Computer, no brake, first visit | 0.33 (0.30-0.47) | 1.23 (1.19-1.27) | 1.99 (1.95-2.85) |
| Computer, no brake, next visit | 0.34 (0.33-0.48) | 0.74 (0.68-0.83) | 1.66 (1.51-2.12) |
| Computer, slow line, first visit | 1.96 (1.85-2.00) | 19.0 (19.0-19.1) | 29.2 (29.1-29.2) |
| Computer, slow line, next visit | 0.57 (0.47-0.59) | 1.91 (1.84-2.11) | 10.6 (10.5-10.7) |
| Phone width, slow line, first visit | 1.85 (1.84-1.85) | 19.0 (19.0-19.0) | 29.1 (29.1-29.3) |
| Phone width, slow line, next visit | 0.47 (0.47-0.47) | 1.82 (1.82-1.89) | 10.5 (10.5-10.6) |
| Sent, first / next visit, MB | 0.25 / 0.00 | 3.76 / 0.10 | 4.96 / 1.24 |
| Requests, first / next visit | 13 / 1 | 87 / 6 | 94 to 100 / 6 |
| Processor of the server, first / next visit, s | 0.01 / 0.00 | 0.24 to 0.32 / 0.13 | 1.0 to 1.2 / 0.9 |

Slow line: 1.6 Mbit a second, 150 ms. First words on it at the first visit: 0.67, 18.5 and 14.9 s.

**The same page?** Yes: the figures are the same bytes (306f6d2206618996), and at 1440 and 390 wide, by day and by night, 174 or 175 presses each were made in both: no word, figure or part of the page differs, and the picture of the whole page is equal. Pressed: 6 choices, 21 folds, 8 tables, 33 sliders, 4 tabs, Back, the date; on the phone the menu too.

**Found on the way, not mended:** the nightly job leaves Market and Indices out, because both read `results_calendar_meta.json` and do not have it in their `FILES` (`src/newlook/figures/market.py`, `indices.py`). The site would then make both itself.

**Still to do:** two more rounds or more (`S394_TOOLS/measure.js`, then `table.py` over both files); what happens when a file is missing or the figures are old (`edge.js`, not run yet); Dashboard, Guide and Watchlist built the same way; the server's memory with new pages alone; what is lost, all twelve pages, the host, the recommendation; the row in TODO.
