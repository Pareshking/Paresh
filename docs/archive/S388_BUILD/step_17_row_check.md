# Built new pages against the approved rows (S388), 1 January 2027

Own test server, 31 December's figures, reader's view, 1280 and 390 px. Nothing changed on any page. Backtest not looked at.

## Weak points of this check (read first)
- One day only (a day after the check's trades). Parts that show only on some days were judged from page.js and the figures code, not seen.
- Total Market list only; Nifty 1000 and Smaller companies pages were not opened.
- A row "found" means its content is on the page; its figures were not compared with the old page or the drawing.
- Buttons were not all pressed (a sample on each page). The 390 px text was collected but rows were mostly judged at 1280.
- The owner's view (Data's files and buttons) and the Configuration page were not opened. The rows marked "gone by approval" were not re-argued.

## 1. Rows not found, or only half there
Row numbers are the approved table's. "Dash" = comparison_39_items.md. "Named?" = does any document say it is left out.

| Page, row | What it was | Where it should be, what is there | Looked in | Drawing had it? | Named? | To add |
|---|---|---|---|---|---|---|
| **Screener fold "What if the months counted otherwise?"** = Configuration 24, 25, 26-28, 51 | The five weights to set (steps of 5), ready choices, "Use this order here", back to the site's own, kept or forgotten | Screener. **The fold opens EMPTY**: only its headline. A reader cannot set any weighting at all | Clicked at 1280 and 390; `#f-order` has an empty hidden div; all 39 other words searched ("equal", "Only 12", "Back to the site") | Yes | No. step_9a says the weightings were checked "equal to the engine's" | Easy: page.js `own()` returns when `~months` is not loaded (`if(!periods()){put('order1','')...`), and nothing fetches it unless a weighting is already kept. Data is built. |
| **Market, Dash 22** | Seven momentum signals: 3 months ago, 1 month ago, now, place in history | Market. Only the table "The sign / What it told" (past tests); no present readings. Dashboard keeps its one line | "signal", "reading", "3 months ago", "momentum is ahead" in text, page.js, drawing | **No: lost at the drawing** (market notes file it under "Does any sign say what comes next?") | No | Medium: words and history to be counted |
| Market, Dash 24 (half) | Foreign buying as a share of the market's value (owner asked: DASHBOARD_REQUIREMENTS 25) | Market. Month, rank, 21 days, 12 months are there; the share of value is not | "market cap", "market's value", "share of the market", "free float" | **No: lost at the drawing** | No | Small: market values are held (nse_market_caps.csv) |
| Market, Dash 19 (half) | Strongest fifth against all, every month since Dec 2021, with usual range | Market has four periods, the usual range of three comparisons, and the lead below its best since 2010; no month-by-month figures | "every month", "month by month", "usual range", "fifth" | No (same as built) | No | Medium |
| Market, Dash 32 (half) | The market three ways (index, average share, middle share), 1 and 6 months | Market table has 1, 3, 6, 12 months with index, middle share, "beat the index"; **no average share** (Dashboard has it for two periods only) | "average share", "three ways", "6 months"; figures code computes `average_share_pct`, page.js does not print it | No (same table) | No | Very small: figure is held |
| Market 37 (half) | Foot: date, counts, gaps | Dates and counts of companies there; no count of shares without a price or with gaps | "price gap", "no price", "short history", "missing" | No | No | Small |
| Indices 48 (half) | Long text of the rules, moved to the Guide (PAGE_MOVES "Guide: Indices 48") | Indices has its short lines ("How it is counted"); the Guide has no text on how indices are counted | Guide: "price to profit", "index counted", "financial", "checks" | No | No | Small (words) |
| Screener 31 (half) | "A mark when it applies": price gap, old close | Screener. Flags cover young shares and few periods; **no mark for a price gap or for a last close of an older day** (`pday` is sent to the page and never used) | "gap", "filled", "older close", "⏸", "last print" in text, page.js, drawing | No | Partly: screener_6/mended.md 19 (owner approved dropping the two columns, "a flag says it where it applies"; there is no such flag) | Small: data held. Matters on a day a share has no close |
| Screener 43 (half) | Foot counts: gaps, old closes, short history | Short history counted (19 of 750); gaps and old closes are not | same words, and "not ranked" | No | No | Small |
| Screener 6 (half) | The file holds every column taken off the screen | 71 columns; four are missing (place among those that pass 1, 2, 3, 6 months ago), also the outside site's sector words and "ATH source" | step_9a; file columns in page.js | - | Yes: step_9a weak point 4 | 10 s of counting; nightly job, or owner drops them |
| Watchlist 16 (half) | In the opened row: place among those that pass, now | Opened row gives place of all 750; place among those that pass only inside the sentence for a share that is leaving | "that pass", "among those", "qualified" in text, page.js, drawing | **No: lost at the drawing** | No | Small: held |
| Configuration 20-23 (half) | Files on disk and the owner's buttons → Data, owner only | Data's script has the files table and server copies for the owner; **the buttons stay on Configuration**, which has left the menu | data/page.js, figures/data.py line 60 | - | Yes: figures/data.py and step_3 | Medium; Configuration must stay reachable until then |

## 2. One line per page (rows = found + other page + some days + half + missing + gone by approval + other)
| Table | Rows | Found as they stand | Found on the other page it moved to | Only on some days (seen in code) | Half | Missing | Gone by approval | Backtest / waits |
|---|---|---|---|---|---|---|---|---|
| Dashboard (39) | 39 | 18 | 15 | 1 | 3 (19, 24, 32) | 1 (22) | 1 | 0 |
| Market | 38 | 26 | 4 | 1 | 1 (37) | 0 | 6 | 0 |
| Portfolio | 46 | 37 (34 still in its fold) | 0 | 4 | 0 | 0 | 4 | 1 (23 waits) |
| Actions | 38 | 19 | 2 | 13 | 0 | 0 | 4 | 0 |
| Indices | 49 | 40 | 0 | 6 | 1 (48) | 0 | 2 | 0 |
| Sectors | 44 | 37 | 0 | 1 | 0 | 0 | 6 | 0 |
| Stock page | 59 | 45 | 3 | 8 | 0 | 0 | 3 | 0 |
| Screener (items 3-44, 47-51) | 47 | 37 | 1 | 5 | 3 (6, 31, 43) | 0 | 1 | 0 |
| Watchlist | 39 | 27 | 2 | 8 | 1 (16) | 0 | 1 | 0 |
| Configuration | 47 | 0 | 12 | 0 | 4 (20-23) | 6 (the empty fold) | 3 | 22 |
| Data | 35 | 22 | 0 | 11 (with the owner's 9) | 0 | 0 | 2 | 0 |
| Guide | 47 | 31 | 8 | 0 | 0 | 0 | 3 | 5 |
| **All** | **528** | **339** | **47** | **58** | **13** | **7** | **36** | **28** |

Configuration 4-6, 16-19 count as "other page": the switch, the size filter and the first line of the fold are there; the fold's controls are not (row above).
The new points of the step 5 tables (dividend, how long a place lasts, room before a sale, "at the same price in 20 sessions", the two rule lines in the list, "₹100 became", "did better than the market", does it move to cash, ₹38) were all found in text or script.

## 3. Plainly broken on the real pages
- Screener, "What if the months counted otherwise?": opens empty, both widths. The only empty fold found (every fold on 11 addresses was clicked).
- No "NaN", "undefined", "Infinity" or "[object" in any page's text; no text cut off that a reader sees (the program's hits were screen-reader labels).
- "Not here yet" stands on the stock pages ("What did the price do after each result?") and in two lines of Data; builders declare these.
- "Zensar Technolgies" on Sectors (the exchange's spelling; step_9a asks for one line in names.py).
- Seen, not judged: Watchlist shows Cupid -51% in a week and Actions sells it; not checked whether it is a real fall or an unadjusted split. Worth one look (data-check).
