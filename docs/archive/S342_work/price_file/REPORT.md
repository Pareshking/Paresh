# S342 A, one price file: report (27 Dec 2026)

Branch s342-one-file, head 018cc27, local, not pushed. Suite 6,831 passed, 1 skipped; ruff clean. The switch is off by default.

## Problems first
1. **A floor in rupees moves a January 2010 run.** Three of 40 runs, all with a floor. The new value file holds NSE and BSE money together to 31 Dec 2009 (as a run from before 2010
   reads it); today a 2010 run reads NSE alone. Only the first purchase, 31 Dec 2009, sees it.

   | Floor | Bought before, not now | Bought now, not before | A year |
   |---|---|---|---|
   | Rs 1 Cr | AUROPHARMA, UNITY, ZYDUSLIFE | FMGOETZE, TRENT, VENKEYS | 24.41 -> 24.32 |
   | Rs 5 Cr | BAJAJ-AUTO, IGL | ASIANPAINT, DHAMPURSUG | 24.19 -> 23.94 |
   | Rs 25 Cr, 10 holdings | BAJAJ-AUTO, JINDALSAW | HEGAM, OFSS | 10.09 -> 9.98 |

   With NSE's money alone in 2009 the trades and equity are exactly today's: that is the whole cause. NSE alone would instead move the floors of runs from before 2010. **A choice for the user.**
2. **An older engine fault, not fixed: a holding of no size.** When cash runs out, `backtester._fixed_buys` gives a buy 0 or about 1e-17 of the book, by float rounding. At 0 it is bought in full the next month; at 1e-17
   it counts as held and stays at nothing. So a rounding in one price moves two runs: 30 holdings from 1999, 26.37 -> 26.41 a year (BIRLACORPN, RALLIS); 6-month return only from 1999, 25.29 -> 25.31.
   Reading under 1e-9 as not held, on both sides, leaves 7e-6 and 1.3e-5. The trades are the same either way.
3. **IONEXCHANG, NOVARTIND (and GOODYEAR) have no session in both files**, so their prices before 2006 are not on today's basis: too high by 10 for IONEXCHANG (split 2023), 1.19 off for NOVARTIND. Same as today.
4. **A company is not always one column.** 25 early tickers have a later one in the long file (ADLABSFILM / RELMEDIA), and the long file repeats 55 old names (CASTROL / CASTROLIND). Not merged: the membership lists use these names.
   No share that ended in 2009 was sold after 30 Dec 2009 in the three runs looked at.
5. **git:** the working branch had recorded 2f6c932 and 6e0a195 as merged while keeping its own files; a plain merge deleted this work. Redone in 018cc27 with both sides kept, so this branch now merges back whole.
6. The first proof used go/long_new, which lacks four later corrections (ABIRLANUVO, FRETAIL, STAR, VIYASH/SEQUENT). All figures here are on a rebuild with them. The duplicate-payout rule changes no price in the long file.

## Old against new: 40 runs (14 defaults, 26 varied)
- Same trades in 37; the other 3 are item 1. Every default run has the same trades and the same yearly return to 4 decimals.
- Equity within 1e-6 in 26. Nine differ by 6e-6 to 1.3e-5: JINDALSTEL (14 Sep 2009) or RAJESHEXPO (29 Jan 2008), held that day in each; the early file wrote 1/6 as 0.1667, the new file takes the exact factor. Two are item 2.
- Entry and exit ranks move in 7 runs, with no trade changed; the days from BSE enter the 2009 look-back (GREAVESCOT, UNITY, TRENT, AUTOAXLES...). Nifty 500 from 2010: 3 trades.
- Which source wins in 2008-2009: closes, the long file's; on a day only the early file has, that one: 848 days of 36 companies. Of 252,320 prices in both, the largest difference is 0.11% (DHANI).

## Seconds and peak memory, fresh processes
| | Today | New |
|---|---|---|
| Page's first load (3 each) | 0.13 s, 261 MB | 0.11 s, 248 MB |
| Run from 2010 (6 each) | 9.4 s (8.8-10.1), 645 MB | 9.5 s (8.6-10.2), 626 MB |
| Run from 1999 (3 each) | 19.4 s, 1,085 MB | 19.6 s, 1,101 MB |

Seconds are the same within the spread. A 1999 run takes about 15 MB more. Download for the closes: 22.0 -> 25.5 MB (a 1999 run 29.2 -> 25.5); traded value 26.9 -> 34.8 MB.

| Closes, read 2008 on (3 each, median) | File | Footer | Seconds | Memory added |
|---|---|---|---|---|
| Today's long file | 22.0 MB | - | 0.11 | 114 MB |
| 2008 on alone | 19.1 MB | 0.7 MB | 0.11-0.14 | 98 MB |
| Two blocks (built) | 25.5 MB | 1.0 MB | 0.11-0.13 | 102 MB |
| A block a year | 33.6 MB | 5.5 MB | 0.36-0.45 | 138 MB |

The two-block reader reads 19.5 of 25.5 MB from disk. The download is still the whole file. Split at 1 Jan 2008, not later: the page's first month and all-time highs start at the first row it is given.
The first read of each layout after the machine restarted took 1 to 2.4 s (cold disk) and is left out of the seconds.

## price_actions
2,148 rows, 2,084 taken out. Every factor step of the file has a row but item 3's two. Columns amount, close_before, close_ex and formula added.
- `formula` is worked out from the row: of 243 early payouts 233 are (P-D)/P, 3 fit C/(C+D) (DEEPAKFERT, FOSECOIND, GARWALLROP), and 7 fit neither
  with the figures on file: BALAJITELE, GESHIP, GHCL, GNFC, GTL, MFSL, SCI (`as given`). Read those before the switch.
- Early rows holding a payout with a bonus or split (APTECH, BHARATFORG, CARBORUNIV, GLFL) are `as given`: the switch to C/(C+D) must read them by hand. The switch itself is not made.
- Not published and no workflow writes it: nothing reads it yet. `build_nse_long_prices.py --price-actions FOLDER` does.

## Plan, what I think is wrong
- A block a year (already changed). "A column a company" is not true yet (item 4). The plan does not say which exchange's money 2008-2009 uses (item 1).

## Not checked
- The workflow was not run, nor R2 or release publishing; the guard was run on the real files by hand. The page was not opened in a browser: its own functions were run.
- Four readers at once on the server; other causes than those above were not looked for once a difference was explained.
- No price was compared with an outside source here.

Files: q0.csv, q1.csv, c10-c12.txt, c25.txt (runs), cost1.txt, cost2.txt, layouts.txt, price_actions.csv, unnamed.csv, new/ (the built files).
