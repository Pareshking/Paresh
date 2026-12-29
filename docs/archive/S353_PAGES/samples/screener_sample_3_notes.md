# Screener, sample 3: the map first (30 December 2026)

**Idea.** All 750 shares are dots on a map cut into 25 to 36 fields. Every field shows, before it is touched, how many shares it would leave. Touch a field, draw over several, or pull the frame's corners: headline, names on the map and the table follow. A filter set elsewhere (panel, ready wish, sector) appears on the map too, as a frame or as dots that turn pale.

Build `node src/build.js`; checks `node src/check.js`; pictures `node src/shoot.js all`.

## The nine rows
| Row | Where |
|---|---|
| 1 which fit, how many left | Headline, wish in words, map; count at every choice; "as it is / against Nifty 500" over the table |
| 2 highs and lows | Tab Highs: sentence, one line per sector (lows left, highs right), opens to names with day and place |
| 3 many shares or one bet | One live sentence over the table; opens to 22 sectors and 5 sizes against all 750, each a filter |
| 4 what a place is worth | Tab Doubts, fold; exact places stay in the table (bands only in the fold: open) |
| 5 which columns hold | The panel's two groups with a sentence each; fold with seven bars |
| 6 price against profit | Third map, with the warning on low figures; column; no ready filter |
| 7 trust this row | One mark a row, reasons in the card; two filters ("without a mark", "leave out ...", off at first, says how many it hides); fold with counts |
| 8 what would it have earned | Fold: we do not say, and why |
| 9 my share is not here | The search answers in words; works for three names only (Ratnaveer, AGI Infra, Hubtown), the rest get the general sentence |

## The user's six points
Highs and lows: tab, `?new=high`, two buttons. Passes both filters: first ready wish, 210, place "119th of 210" in the table, file under it, origin in the row-3 sentence. One sector: `?sector=healthcare&cols=past`. Growth: fourth map, column set Growth, seven filters. Best mix: ready wish marked "practice, from January 2027". Three lists: header switch, 1,000 and 405 with no rows.

## 0, 3 and 750 rows
0: "No share fits all of it. Drop one wish, and you have", each wish with the count without it. 1 to 3: the rows, then the same list. 4 to 40: names on the map. 750: 50 rows, then "Show 100 more" or all.

## Speed and steadiness
One touch, everything redrawn (count, map, table), 27 presses each: 390 px about 11 to 14 ms in the middle, 26 at most over three runs; processor slowed four times about 60 and 101; 1280 px about 14 and 34. File 379 KB. Not tried on a real phone.
Nothing above the table moves at 320, 390 and 1280 (all fields, wishes, maps): 0. Folds: 54 pressed, 0 moved. No sideways overflow.
Figures: 1,606 compared with a second plain count from `rows.json`: 15 wishes with fields and sectors, every filter's promised count against what it gave, 50 rows in three column sets. 0 wrong. Not covered: words in the card.

## Decisions to know
- The steps are unequal, and inside a field dots stand in order, not to scale. So 750 dots do not pile up; said under the map.
- Phone: drawing must begin sideways, because up and down scrolls. Touch one field and pull its corner is the sure way.
- Nine columns come in three sets (First look, Changes, Growth); the phone shows four of each. On the phone profit per share stands small under profit.
- "Keeps" of finance companies: no figure. Over 100 is written so.

## For the coordinator
- `rows.json` holds `NaN` three times (`listed`): a browser refuses it. I read it as empty.
- Best mix cannot be ordered here: its rule leaves out the last five days, which the rows do not hold. It shows shares that pass, without the 100 largest, in the usual order, and says so. That rule is from `docs/BACKTEST_RECORD.md` 4.11, not from `approved.json`; the statistician should confirm.
- "Above its 50-day average" is from the Actions page.

## Left out
Saved wishes with "6 new, 4 gone" (needs a second day) · a share's own last year of places · stuck rows shown pale (none today; code only names them) · links to share pages lead nowhere yet.

## Least sure of
1. Whether a reader with a plain wish ("banks") is slowed by a map: for him the panel is two touches away, the map none.
2. On the computer the table begins below the first screen; names on the map answer "which" only from 40 down.
3. Best 100 and "near its high" are nearly one wish, so the first map's top left is empty. It teaches that, but costs space; Size may be the better first map.
