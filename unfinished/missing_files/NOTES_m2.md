# Missing, old, empty files: Dashboard, Actions, Screener, stock page, Portfolio, Watchlist (m2, branch b5/m2)

Begin commit a16244f4. "Whole" = every file of the branch and the price cache here. Tried with S/miss2/m2/run_m2.py (one file taken away, emptied, or as of 23 December), drawn with
S/miss2/m2/draw.js, set against the whole pages with S/miss2/m2/cmp.py (`both.sh <out> <mode__file>`). Outputs: out/a (begin commit), out/b (mended code + b5/m1). Stock page: CUPID, SBCL, BOSCHLTD, HEG, ABAN, SHREEJISPG (16 codes in the first runs).
ok = made, and what changed is said or is no change; WRONG = a wrong statement; STOP = no page.

| file | how | page | before | now |
|---|---|---|---|---|
| corporate_actions_log.json | missing, old, empty | Watchlist | WRONG: "In twelve months three times one of yours changed" (five: SBCL 24 Dec, Bosch 23 Dec left out); STYLAMIND's split of 8 January not announced | ok: NSE's own list stands in, "not checked yet"; without that list too "Not here yet: changes after 4 December" |
| | | stock | WRONG: SBCL, Bosch "Not clear: many new shares came within the year"; Bosch earned Rs 284.95 a share (14.25) | ok: 14.25 and the times paid as with the file; "splits after 4 December 2026 are not checked yet" |
| | | Screener | WRONG: the same two shares "not clear", 187 flags for 185 | ok: no difference |
| | | Dashboard, Actions, Portfolio | ok (growers 665 to 664 on Dashboard) | ok: no difference |
| at_limit.csv | missing | Screener | WRONG: "None of the 750 is stuck at its lowest allowed price on 31 December" (Shreeji Shipping is) | to be tried |
| | | Actions, Portfolio | WRONG: "at 4 of 48 live trades" (5) | to be tried |
| price_limits.json | missing | all six | ok, "Not here yet" | ok |
| nse_market_caps.csv | missing | Screener | WRONG: values of the month's list told as "on 31 December" (1,829 for 1,857 Cr); 26 shares with over 10% new shares (32) without a word | day told; the count of 26 still has no word |
| | | stock | WRONG: "The whole company costs" a value of another day | left out |
| | | Dashboard, Actions, Portfolio, Watchlist | ok | ok |
