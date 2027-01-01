# One page as plain files, without Streamlit: a trial (S394, 1 January 2027)

**This is a trial. Nothing of it is on the site or anywhere online.** It was built and timed on one machine.

**Recommendation: yes to the next step, not yet to all pages.** Once the twelve new pages are live (not before 12 January), put this one folder on Cloudflare Pages and open it in India, on a phone, five times beside the live page.
If it is whole in under half the live page's time there, move the other pages that only show figures. Backtest's own test, the owner's buttons and, at first, the shares' pages stay in Streamlit.
**Cost:** hosting Rs 0 a month; one key you make at Cloudflare and keep in GitHub's secrets; one more step in the nightly job. **Gives up:** one address for everything (unless a name of our own stands before both), the reader's saved list on the new address, one place to look after.

**What was built.** `scripts/research/plain_page.py` writes Market as 13 files (0.44 MB) that open from any file server, with the page's own files unchanged and the figures the night makes. The plan names Guide or Market; Market needs the least: one file of figures, no list of names, nothing fetched share by share.

## Seconds and megabytes
Market three ways: as plain files; the same new page in Streamlit; today's page in Streamlit, as it is live now. Middle of five readings or more (lowest to highest).

| Seconds until the page is whole | Plain files | New page, Streamlit | Today's page, Streamlit |
|---|---|---|---|
| Phone width, slow line, first visit | **1.9** (1.8-1.9) | 19.0 (19.0-19.1) | 29.1 (29.1-29.3) |
| Phone width, slow line, next visit | **0.5** (0.5-0.5) | 1.9 (1.8-2.0) | 10.6 (10.5-10.7) |
| The same with a processor four times slower, first visit | **3.1** (2.8-3.2) | 20.5 (20.1-21.7) | 29.6 (29.4-29.9) |
| Phone width, home line, first visit | **0.5** (0.4-0.6) | 2.3 (2.2-2.5) | 3.9 (3.7-4.0) |
| Phone width, no brake, first / next visit | **0.35 / 0.33** | 1.35 / 0.85 | 2.3 / 1.7 |
| Computer, slow line, first visit | **1.9** (1.8-2.0) | 19.0 (19.0-19.1) | 29.2 (29.1-29.7) |
| Computer, slow line, next visit | **0.5** (0.5-0.6) | 1.9 (1.8-2.1) | 10.6 (10.5-11.1) |
| Computer, home line, first visit | **0.5** (0.5-0.6) | 2.4 (2.1-3.2) | 4.0 (3.9-7.5) |
| Computer, no brake, first / next visit | **0.34 / 0.34** | 1.25 / 0.75 | 2.1 / 1.7 |
| *First words, phone width, slow line, first / next visit* | **0.7 / 0.2** | 18.6 / 1.1 | 14.9 / 1.5 |

| What it takes | Plain files | New page, Streamlit | Today's page, Streamlit |
|---|---|---|---|
| Sent, first / next visit, MB | **0.25 / 0.00** | 3.76 / 0.10 | 4.96 / 1.24 |
| Requests, first / next visit | **13 / 1** | 87 / 6 | 94 to 104 / 6 |
| Processor time of the server, first / next visit, s | **0.01 / 0.00** | 0.2 to 0.3 / 0.14 | 1.1 / 0.9 |
| Memory of a server that shows this page alone: after ten visits / the peak with ten readers at once, MB | **22 / 27** | 262 / 353 | 482 / 824 |
| The evening's first visitor, when the night made no figures | the page of the evening before | 18 s, 1,061 MB at the peak | not read |

Slow line: 1.6 Mbit a second, 150 ms; home line: 20 Mbit, 40 ms; no brake: this machine alone. **Why:** at the first visit Streamlit sends 3.5 MB of its own before our page begins. On the live site this took about 7.6 s on 31 December ([read then](S388_BUILD/live_speed_31_dec.md)).

## Is it the same page?
**Yes.** The figures are the same bytes as the server sends. At 1440 and 390 px, by day and by night, 174 or 175 presses each were made in both (6 choices, 21 folds, 8 tables, 33 sliders, 4 tabs, Back, the date, the phone's menu): no word, figure or part of the page differs, and the picture of the whole page is equal.
Dashboard, Guide, Watchlist and Screener were written by the same script without a change to it: same figures, words and picture as in Streamlit at 390 px (not pressed).
A file that is missing gives a sentence and a way on. Figures that stay old: the page keeps its date; Market adds "two trading days late" on a wide screen but only a sign on a phone, the Dashboard says it in words.

## What needs the server
| | As plain files |
|---|---|
| A reader's own test (Backtest), the owner's buttons (Data) | **Not possible.** They stay in Streamlit; the plain page links there |
| The new look for the owner alone, the log of faults in a reader's browser | **Gone.** Who has the address sees the page. A look before others: a second address |
| A reader's saved shares | The browser keeps them for one address: **on a new address the list is empty.** A link (`?wl=`) takes the names over, not which are held. One name for both sites would solve it. Market keeps nothing |
| Shares opened one by one | Possible, not built: the night already makes all 3,212 pages (60 MB); each becomes a file of about 19 KB |
| Other lists (Nifty 1000, smaller companies) | Work: they are in the page's figures (tried on Dashboard and Screener) |
| Links between pages | Work as plain links. To a page not in the folder they open the site (all 15 of Market's tried) |
| The page's earlier form (`?look=today`) | Opens on the site |
| The daily renewal | The nightly job writes the folder and sends it |

## All twelve pages
**What it takes:** the nightly job builds one folder for all pages and sends it; frame.js fetches a page's or a share's figures itself when the reader goes there; the first visit's list of saved shares is carried over; Backtest and the owner's part stay in Streamlit.
**Who renews:** the job `night` on GitHub, after each evening's data. Nobody by hand.
**Where:** Cloudflare Pages, where the owner has an account: free, without a limit of visits; at most [20,000 files and 500 builds a month](https://developers.cloudflare.com/pages/platform/limits/) (the shares' files of two evenings are about 6,500). GitHub Pages is free too, with [100 GB a month](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits), and not for a business. R2 alone needs a name of our own: its free address is [for trials](https://developers.cloudflare.com/r2/buckets/public-buckets/).

**What could go wrong**
1. **Yesterday's page beside today's.** One folder is sent whole, so all pages are of one evening, except a page the night left out. The job should then say so; each page names its own date. The plain pages and Streamlit can differ for some minutes.
2. **The job fails:** yesterday's pages stay, under their date. Today the server would make them itself.
3. **A page left open overnight** asks for files that are gone. The script gives every file a name made from its content and keeps the old ones three days; a host that replaces the whole folder must be sent these too.
4. **The first of a month:** the pages say that the month is over only after the next job, not from midnight.

## Found on the way, not mended
**The nightly job leaves Market and Indices out.** Both read `results_calendar_meta.json`, and it is not in their `FILES` (`src/newlook/figures/market.py`, `indices.py`; so on main too). Until it is added there, Streamlit makes both pages itself each evening: the 18 s and 1,061 MB above.

## Not checked
The live site, Cloudflare, India, a real phone, Safari and Firefox. All three ways ran on one machine, the plain files from a small server of mine that packs files and lets the browser keep them as a host would (`python -m http.server` opens the folder too; not timed five times). The slow line is the browser's own brake: it does not slow the making of a connection. Other work ran on the machine during the last two rounds; the middle values above for a first visit moved by less than half a second, except today's page on a computer's home line (5.2, then 4.0). Tools: [`S394_TOOLS`](S394_TOOLS/).
