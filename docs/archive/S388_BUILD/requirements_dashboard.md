# The Dashboard's requirements against the new look (S388), 31 December 2026

`docs/DASHBOARD_REQUIREMENTS.md` is not rewritten. Read off the new Dashboard on the closes of 30 December 2026 (folds and "Figures"
tables open), with `docs/PAGE_MOVES.md` and `S350_PANEL_2026-12-28/comparison_39_items.md`. A judgement by reading, not by a marker.
"To settle" means: no approval to drop or move it was found, and it was not found on the page. It is for the owner.

| # | Requirement, in short | State | Note |
|---|---|---|---|
| 1 | Everything visible (phone: parts folded, 5 of 20 shown) | Met | folds and "Figures" hold the detail |
| 2 | The answer first: date, headline, two sentences, links | Met, new form | date in the header, headline, three part tabs |
| 3 | Sections in the agreed order, numbered | Gone | three parts: Today, The list, The market |
| 4 | Each section's headline states the finding | Met, new words | |
| 5 | Market = Nifty Total Market, named | Met | |
| 6 | Frozen months kept, Total Market beside | Met, new words | "Nifty 500, as recorded: ..." |
| 7 | NSE momentum indices against the list | Met | five as a range, Nifty 500 Momentum 50 marked |
| 8 | Month chart, two colours, negatives leftward | Met, new form | strips and the steps picture |
| 9 | No month-by-month returns here | To settle | three months stand in the momentum table |
| 10 | Record since its first day; months ahead | Moved: Portfolio | items 4, 5 |
| 11 | Holdings with Sell / Watch / Clear | Met, new form | the nearest rule named; no badges |
| 12 | Place 3 months ago, 1 month ago, now, trail | Met | |
| 13 | Rank caveat in plain words | To settle | the sentence on today's rule not found |
| 14 | Sector gaining or fading under each name | Moved: Portfolio | items 8, 13 |
| 15 | Next in line, usual changes, results due | Met in part; Moved | next in line on Actions; usual number "Not here yet" |
| 16 | Turnover in the top 40 | Moved: Actions | item 17 |
| 17 | Momentum's lead: 12M, 3M, last month, this month | Moved: Market | one sentence should stay (item 18): not found |
| 18-22 | The signals: pass, 3M/1M/now, history, meaning, flip | Moved: Market | item 22; one line should stay: not found |
| 23 | "Describing is not forecasting" | Met, new words | "describes today and says nothing about what follows" |
| 24 | FII as its own section, with inference | Met in part; Moved: Market | one paragraph stays |
| 25 | Foreign buying against the market's value | Moved: Market | item 24 |
| 26 | Domestic institutions beside foreign | Moved: Market | item 25 |
| 27 | What heavy foreign buying has meant | Moved: Market | reworded (item 28); one sentence stays |
| 28 | What the foreign and domestic figures are | Moved: Market | |
| 29 | Size leadership against momentum indices | Met in part; Moved: Market | sizes stay (item 33) |
| 30 | The list by size | Met | |
| 31 | Breadth by size, with 3M and 1M ago | Moved: Market | item 30 |
| 32 | The typical stock against the index | Met | "The index is not the usual share" |
| 33 | Where the list is strong and weak, by sector | Moved: Portfolio | items 8, 13; one sentence stays (item 7) |
| 34-36 | Rotation quadrants and lists | Gone | dropped 21 November |
| 37 | At a glance: index moves, breadth, risk | Met in part; Moved | index moves to Indices, beta to Portfolio |
| 38 | Breadth on each date's members | To settle | "leavers included" not found |
| 39 | Every chart gives values on touch and pointer | Met, one fault elsewhere | `chart_hover_audit.mjs`: all steady here |
| 40 | Every chart: what, how to read, its table | Met, new words | "How to read it", "Figures" |
| 41 | Data date in the footer, no sources | Met, moved on the page | "Prices to the close of" in the header |
| 42 | Valuation and styles, three lines | Met in part; Moved: Indices | valuation stays (item 35), styles move (item 36) |
| 43 | Top fifth below its best, deepest falls | Moved: Market | item 20 |
| 44 | Top 50 and ranks 51-100 | Moved: Market | item 21 |
| 45 | Coming up: board meetings by day | Met | "Dates ahead" |
| 46 | Foreign flows over the whole record | Moved: Market | item 27 |

**Weak point.** PAGE_MOVES says nothing leaves the Dashboard before its row there reads "live". No row does, and Market, Indices and
the Screener have no new form in this branch, so every "Moved" above is, today, on neither the new Dashboard nor its new home.

## What the check should read once the switch is on

1. `check_dashboard_requirements.mjs` now waits for a new page to be drawn whole and opens its folds (`_settle.mjs`,
   `_requirements.mjs` unchanged), so it can be pointed at the new Dashboard. With today's markers most rows fail: do not add it to CI so.
2. A list of the new page's own, `docs/DASHBOARD_NEW_REQUIREMENTS.md`, with the same columns, made from the rows above once the owner
   has settled them: "Met" rows with the new page's words as markers; "Moved" rows in the list of the page they moved to, added the day
   its PAGE_MOVES row reads "live"; "Gone" rows left out, with the approval named.
3. Its Order line: `Today → The list → The market`. The script's built-in Dashboard order (seven numbered sections) must then apply to
   the old file only: it does so when the file named is not `DASHBOARD_REQUIREMENTS.md`, but the pattern there also matches a
   `*_DASHBOARD_REQUIREMENTS` name, hence `DASHBOARD_NEW_REQUIREMENTS.md`.
