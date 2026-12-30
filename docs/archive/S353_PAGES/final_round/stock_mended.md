# Stock page: mended, 30 December 2026

`work/fin_stock/stock.html`, prices of 24 December. Index: `total_market_daily.csv`; both series have the same 1,289 sessions since 14 October 2021.

| Where | Before | After | How counted |
|---|---|---|---|
| First screen, line under answer 1 (Sai Life, ITC, Kotak) | The Nifty 500 fell 1% | The Nifty Total Market fell 0.4% | 24 Dec 2025 to 24 Dec 2026: -0.37% (Nifty 500 -0.78%) |
| Part 1, heading or sentence, all four real shares | the market fell 1% | the market fell 0.4% | same |
| Next session after the result | Sai +1.0, ITC +1.3, Ratnaveer +1.6, Kotak +0.8 | **+0.9, +1.2,** +1.6, +0.8 | the day's move |
| Bars and table, 1, 3, 6, 12 months | -0.4, +4.9, +2.3, -0.8 | -0.4, +4.4, +2.2, -0.4 | same first days |
| "How its place is made", market and lead | ITC -26.3 over a year, Kotak +18.6 | -26.7, +18.2; 9 months +12.9 (12.3) | share less index |
| Price "against the market", 1, 3, 5 years, since listing | Nifty 500 | Nifty Total Market, in line, reading, label, how-to | set to the same start |
| The same, "All", ITC and Kotak only | Nifty 500 | stays, named, reason once: "the Nifty Total Market began in October 2021" | from June 1999 |
| Reading of that picture | 0% would stand beside "fell 0.4%" | one decimal under 1% | |
| Choice above the picture | Against the Nifty 500 | Against the market | true for both |
| The made-up share | Nifty 500 +9.1% since its listing | The market: +8.7% | 22 Oct to 24 Dec |
| Note 2, Ratnaveer (coordinator, 30 December: it was false) | Six others of the 405 fell by the same three steps on the same days | Six others **on the exchange** fell ... | exchange file, -20%, -20%, -10% on 22, 23, 24 Dec: AGI Infra, Hubtown, Marsons (these three are of the 405), Motisons, Commercial Syn Bags, Sunshine; `check_figures.py` now counts it |

**What turned round:** nothing. "The market fell 1%" is now "0.4%": near to no change over the year. ITC over 6 months: lead -0.2, now -0.1.

## "Stuck", day by day (exchange file: high, low, close)
Ratnaveer: **22 Dec** 516.70 to 411.65, traded, *closed at* its limit (-20%). **23 Dec** 329.35 all day, **24 Dec** 296.45 all day. The page said "since 23 December, one price all day" and never called the 22nd stuck: right, every "stuck" keeps its place. The past cases ("40 earlier cases") were counted by the same rule (one price all day, exactly at the limit). One gap closed: 11 days in September and October 2024 were stuck by the same rule (2% limit) and the picture did not say so; their reading now does. Sai Life, ITC, Kotak: no such day. `check_figures.py` now checks both ways: none called stuck that was not, none left out.

## 200-day average
The page already used the record's own: ITC 297.76 (-0.4%), Sai Life 1,467.20 (+53.4%), Kotak 438.17: `with_exit_average` gives the same to the hundredth. Nothing changed.

## Names, "50 largest"
Neither Tata Motors nor "50 largest" stands on this page.

## What stays with the Nifty 500
- "All" for ITC and Kotak: they are older than October 2021.
- ITC, "Of Nifty 500 shares 20 to 30% below their one-year high, 40 in 100 were back": month ends since January 2010.

## Checks on the final build
Figures 17,020 in pictures, 397 in words: 0 wrong; spoilt on purpose: words 397 of 397 caught, readings 366 of 400 and 382 of 399 (as before). Layout 320 to 1440, 395 looks: 0. Links 317: 0. Touch 0. Theme 0. Press 390 and 1280, five views: 0. Jump 320, 390, 1280, five views and the market picture: 0. Drift as before (10.0 and 11.7 screens). Lengths: no sentence cut; three of the first screen's five fill a third line at 1280, inside the room already kept there.
**Found and mended to reach 0:** Kotak at 320 px, the reading of April to June 2024 was 11 px too wide and moved the picture by a line (it did so before too).

## Seen and left alone
1. The words "highest close" lie over the blue line for ITC ("All") and Kotak (5 years, phone). As before.
2. The 200-day line starts after 160 sessions: right by `src/engine/breadth.py`, `ma_warmup` (S259); it stays.
Pictures: `shots/mended_*.png`.
