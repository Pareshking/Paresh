# The live prices against NSE's daily file, 13 months to 24 December 2026 (S331, F93)

Every stock of the Nifty 750, the Nifty 1000, the > Rs 2,000 Cr list and the Ultra Nano band: 1,561 names, 1,560 in Screener's store (the other is NSE's
placeholder DUMMYINXGN). NSE's closes were adjusted with our own rules from NSE's action list, then compared day by day. 408,655 closes, 284 sessions.

**Result: outside large payouts and demergers, one close since 24 December 2025 is more than 0.6% off NSE's (BELDING, 1.2%).** No wrong company, no stale run, no missing session beyond the known weekly stretch (10 November to
18 December 2025) and three old tickers that stop at their rename (HEG, SHUKRAPHAR, TAJGVK).

## What differs by more than 1 point over a year or less

| Cause | Stocks | Which is right |
|---|---|---|
| Payout of 10% or more left in Screener | FMGOETZE, JAGRAN, PTC, SIYSIL (F80) and **EXPLEOSOL, new** | NSE's file. The fix of F80 covers the first four |
| Demerger priced another way | TRIVENI, VEDL, HEGAM, VERANDA, GUJENERGY, GENUSPOWER | Neither is an error, except TRIVENI: below |

**EXPLEOSOL:** Rs 110 paid on 31 July 2026 ("DIV - RS 110 PER SH", NSE's daily action file), 12.1% of 906.60. Screener reads -11.4% that day; the holder had +0.7%. F80's fix does not reach it: the fix
needs the stock's NSE closes in `data/nse_prices`, and 378 of the band's 556 stocks are not there.

## HEGAM and VEDL: the terms, and three ways to value them

NSE's daily file prices what left at **last close less the special opening price** of the ex-date: the new shares' first "previous close" equals it to the paisa for VEDL (4 x 121.02 = 773.60 - 289.50), HEG (468.25 = 728.25 - 260.00),
HINDUNILVR, GUJENERGY, TRIVENI, VERANDA, ALLCARGO and INDIAGLYCO. That also proves the ratios: VEDL 1 of each of four for 1, HEG 1 for 1, GUJENERGY and TRIVENI 1 for 3. (INDIAGLYCO's two new shares add up within Rs 0.05.)

The parent's return on the ex-date, in %:

| Stock, ex-date | NSE long file (owner's rule, 13 Oct: close / last close) | Screener | At the opening price | What the holder got, new shares at their first close |
|---|---|---|---|---|
| VEDL, 30 Apr 2026 | 0.0 | -3.0 | -6.2 | +4.0 (15 Jun) |
| HEGAM, 7 Sep 2026 | 0.0 | +2.1 | +4.7 | +10.3 (27 Nov) |
| TRIVENI, 22-24 Jul 2026, locked days in | 0.0 | **-12.5** | -14.2 | **+0.7** (12 Oct) |
| HINDUNILVR, 5 Dec 2025 | 0.0 | -0.8 | -3.4 | -3.8 (16 Feb) |
| GUJENERGY, 2 Jul 2026 | 0.0 | +1.7 | +3.5 | +6.1 (30 Sep) |
| INDIAGLYCO, 2 Sep 2026 | 0.0 | +0.4 | +5.0 | +1.9 (4 Nov) |
| VERANDA, 6 Oct 2026 | 0.0 | +8.7 | +4.6 | +14.6 (18 Nov) |
| Average distance from the last column | 5.9 | 6.2 | 6.7 | |

The last column carries the weeks until the new shares listed, so it is a rough measure. It favours our file for VEDL and Screener for HEGAM, and on average neither. TRIVENI is the one clear case: Screener keeps the two locked days
as a fall. How Screener reaches its own figure is not known: it matches neither the open, the close, nor the day's average.

**On the ranks** (NSE's rule in place of Screener's, month-ends April to December 2026): no top 20 changes in the 750 or in the Nifty 1000 and > Rs 2,000 Cr lists from when they are ranked. Largest moves: TRIVENI 110th to 39th (31 Aug), VEDL 41st to 28th (30 Apr), VERANDA 65th to 88th (Nifty 1000, 30 Oct),
HEGAM 79th to 85th and 96th to 103rd (24 Dec).

## Small errors

- **8 December 2025:** Screener holds BSE's close for 76 stocks, up to 2.1% off NSE's (SALSTEEL). Another 90 such cells are spread over November and December 2025, before the year the ranking reads; TIL, ASIANENE and DYCL carry BSE's to 11 December.
- In the year read today: MAFATIND on 21-23 April (0.4 to 0.6%), BELDING on 13 October 2026 (909.00 for 898.45, its last day before Screener switched to NSE's), and KICL on 5 November (4,355.00 on a day neither exchange traded it).
- 32 names have BSE's closes for the time before they joined NSE. They equal BSE's daily file but for the splits, bonuses and rights applied to them.

## Not checked

Volumes, highs and lows; the days before November 2025; stocks in none of the lists; DECNGOLD's step of x0.952 on 9 December 2025, on BSE only then (the terms were not looked up).
