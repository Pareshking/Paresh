# The live site's own speed, 31 December 2026, 23:00 IST (S393)

The user, 23:00 IST: "speed test you are doing are irrelevant because actual might be having big difference". Read on the live site with today's pages, one reader, one page
after another, from this cloud machine; one pass each, so a second either way is noise. A reader in India on a phone was not measured.

| Page, seconds until whole | Live, a browser that was never there | Test server, warm |
|---|---|---|
| Dashboard | 15.6 | 2.5 |
| Screener | 10.3 | 2.1 |
| Market | 12.2 | 2.3 |
| Sectors | 9.4 | 1.7 |
| Guide | 8.5 | 1.1 |

**Where the live seconds go** (Guide and Market, the same browser twice):

| | First visit ever | Next visit |
|---|---|---|
| Until our program is asked: Streamlit's own files (4.5 MB, about 180 files) | 7.6 to 7.7 | 2.1 |
| Our part | 1.0 to 2.3 | 0.8 to 1.9 |
| Whole page | 8.7 and 9.9 | 2.9 and 4.0 |

GitHub's check of the same day had the site ready 7.8 s after it was opened. **Nothing we build shortens the first line** while Streamlit serves the site.

**Memory.** The live process holds 740 to 810 MB with today's pages, against 275 to 400 on the test server, and has once been at **2,296 MB** since it started 6.5 days ago (the
host's limit: about 2.7 GB). The worst case on the test server was 2,059 MB (two new pages made for the first time beside an own test). Added up, about 2.4 to 2.5 GB on the live
site: an estimate, not a measurement, and too close.

**So, before the go-live:** the nightly job makes every page's figures; a reader's own Backtest test waits while pages are being made; then, with the switch on "owner", each page is opened
once on the live site and its seconds and memory are read from the site's own start-up figures (`umiya-startup-metrics`). No slower than the table above, peak under 2,300 MB.

Tools: `tools/t.js` (five pages, whole time), `tools/split.js` (where the seconds go).

## On the real host, 2 January 2027 (S429)

A second Streamlit app of the same code (`939432c4`), new look on, no key for R2: so no figures of the night, **the worst case**. Started 07:40 IST. Seconds from the address to the whole page, a new
browser each time, in the host's own frame (about 8 of them are the host's):

| Page | First reader, 1280 px | Next reader, 390 px |
|---|---|---|
| Dashboard | 10.1 | 9.8 |
| **Actions** | **58.0** | 9.1 |
| **Portfolio** | **62.0** | 8.8 |
| Screener | 9.2 | 8.8 |
| Stock (SAILIFE) | 21.3 | 9.0 |
| Market | 17.3 | 8.9 |
| Indices | 18.7 | 8.7 |
| Sectors | 30.8 | 9.0 |
| Watchlist | 13.3 | 8.8 |
| Backtest | 9.7 | 9.6 |
| Data | 9.0 | 8.6 |
| Guide | 9.0 | 9.0 |

- The same browser coming back: 2.7 s, three times.
- A test of one's own on Backtest (30 shares, then 15; July 1999 to December 2026) while another check ran: 11.3 s, then 2.4 s.
- No page error, and no fault in `scripts/newlook_check.mjs` for any of the twelve pages, run against that host (08:03).
- **Memory, from the app's own notes after all of this:** at most 1,492 MB, 1,294 MB at rest. Today's live site at most 2,189 MB; the host's limit is 2,700 MB.
- **Not read there:** the same with the night's figures: on the live site with the switch on "owner".
- So between a merge of code and the end of the job "night" the first reader of Actions or Portfolio waits a minute: why S428 starts that job after every merge.
