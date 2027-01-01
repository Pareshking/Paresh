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
