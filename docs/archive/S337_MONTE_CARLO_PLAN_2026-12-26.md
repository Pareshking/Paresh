# Settings, entry and exit rules under Monte Carlo, and what is luck: the plan (S337, 26 Dec 2026)

Written before any variant was run. User, 26 Dec 2026: "run monte Carlo simulations for different inputs for example lookback, portfolio stocks like 20, 25, 10, 5 ... fine new entry and exit rules and test them also using monte carlo for full history of nifty 500 first", and "Let's test luck as well to understand what is real vs luck also".

**What this cannot be.** Not one year of this history is unread. About 9,400 rule sets were read on 2010 to 2026 and 400 on both periods ([S333](S333_STRATEGY_RESULTS_2026-12-26.md): sets that won in one period lost in the other, -0.53). "Chosen on one half, judged on the other" below is a test of whether choosing works at all; it is not fresh evidence for a rule. No result here changes a live setting.

## Already asked (register of S329), and why it is asked again

| Idea | What the record says | Here |
|---|---|---|
| Score months | 72 mixes: the winner of one half is a coin toss in the other | Again, for 1999 to 2009, never read for months |
| Number of stocks, place kept to | 20 to 30 much the same; flat from 75 to 200 | Again with 5, 10 and 40, and before 2010 |
| Average to buy and to sell, distance from the high | "Sell later" ahead; distance flat | Again on both periods as one family, for the correction |
| Market filter | +5.3 before 2010, -3.2 after | Again, and with everything sold |
| Price stops at 15% (closed) | -2.0 and -2.8, 2010 to 2026 | Again only because 2000-2001 and 2008 were not in that test |
| Last 5 days left out; not divided by volatility; sold the day after; equal every month; volatility target | No steady gain | Once each, for the correction |
| **Not in the record** | | Buying in two halves; first places twice in a row; 50-day above 200-day; not over 50% above the 200-day; not up over 30% in a month; not the most volatile fifth; no gain after 6 months; out after 12 months; half sold once doubled; trailing stop by the share's own volatility |

## The account

The live Backtest's: Nifty 500 of the day, July 1999 to November 2026, decided on one close and filled at the next, before tax, idle cash earns nothing, costs of the time (3.0, 1.2, 1.0, then 0.3% a round trip), a stopped share at half, the gate of S334. A separate, faster account does the runs. **It must first give the page's 27.2% a year and 64.7% fall**, within 0.3 and 0.5 points, and agree with the site's engine on six variants within one point a year; otherwise nothing is reported.

A holding that still passes the buying rule is kept, as on the site. So "buy: no average needed" also stops the sale below the average, and "any distance from the high" the sale by distance. A stopped-out share is not bought back at the next review. A stop is decided on a close and filled at the next, and the money waits for the review.

## The 124 variants (each changes one thing in the live rule, except the grid)

- **Stocks (6):** 5, 10, 15, 25, 30, 40; the place kept to stays 4.5 times the number.
- **Place kept to (7):** 20, 30, 40, 60, 120, 180, no limit.
- **Score months (12):** 1, 3, 6, 9, 12 alone; 1-3; 3-6; 3-6-9; 6-12; all five equal; live without the last 5 days; 12 without the last month. **Score (1):** not divided by volatility.
- **Grid (60):** the 6 other numbers of stocks with the 10 other month mixes, to see whether a good cell has good neighbours.
- **Buy (15):** above the 20, 100, 200-day average or none; within 5, 10, 30% of the high or any distance; none while the Nifty 500 is below its 200-day average; half now and half at the next review (a spike costs less); only a share in the first places two reviews running (one good month is not enough); 50-day above 200-day (a turn, not a bounce); not over 50% above the 200-day, and not up over 30% in a month (what ran too far falls back); not the most volatile fifth.
- **Sell (18):** below the 50, 100, 150, 250-day or no average; 15, 30% below the high or never for that; stop 15 and 25% below cost; trailing 20, 30% and 2.5 times the share's own monthly volatility (a calm share gets a tight stop); the day after a close below the 200-day; no gain after 6 months (dead money); after 12 months whatever (momentum fades within a year or so in the papers); half once doubled; everything while the Nifty 500 is below its 200-day.
- **Size and review (5):** by inverse volatility; equal every month; less when the book's own volatility passes 20% a year; reviewed every 2 and 3 months.

Two more are **made by the rule itself**: the best level of each family by return on 1999-2009 joined into one book, judged on 2010-2026, and the reverse. Total 126.

## Measures and the pass mark

Each variant runs on **five review days** (the site's, and 3, 6, 9, 12 sessions earlier), costs once and twice. Main figure: the average of the five, months log return, less the live rule's on the same days. 10,000 histories of 12-month blocks (3 and 24 as a check), **the same months for the variant and the live rule**.

A variant is **better** only if all hold:
1. ahead in at least 90% of histories in 1999-2009 **and** in 2010-2026;
2. **after the correction for all variants tried**: Hansen's test (SPA) over the family on the whole history below 0.10, and the variant itself above the luck bar;
3. ahead at double cost in both periods;
4. ahead on 4 of 5 days in both periods;
5. its neighbours (next level either side, or the other form of the idea) are ahead too;
6. its deepest fall is no more than 3 points deeper in either period.
It is **worse** if behind in 90% of histories in both periods. Anything else: **cannot tell**.
For the fall: the share of histories in which the variant's deepest fall is shallower, with the return beside it. "Less pain" needs 90% in both periods and less than half a point a year given up.

## Luck or real

1. **Random portfolios.** 1,000 accounts each: from the shares the live rule may buy that month, picked at random; the same number, gates, sales, costs; held ones let go at a rate that gives the live rule's turnover. Where does the live rule rank, in 1999-2009, 2010-2019, 2020-2026 and the whole? A second 1,000 without the buying gates (any member with a score) shows what the filters add.
2. **Random sales.** 500 accounts with the live rule's purchases, selling the same number at each review but at random. And for each daily stop, the same number of sales on the same days at random (200): a stop is worth something only if it beats them.
3. **The luck bar.** All leads are set to zero on average and resampled together: how large is the best of 124 then (middle and 95th)? Shown beside the best found.
4. **Does choosing work?** The months cut into 16 blocks, every split of 8 against 8 (12,870): how often is the winner of one half below the middle in the other (probability of overfitting)? Pass: below 20%; 50% is pure luck. Also the lead of the 1999-2009 winner in 2010-2026 and the reverse.
5. **The live rule's own lead** over the Nifty 500, and over all members held equally: with a 90% range, by period; how many years a true lead of 3 and of 5 points needs to show (80% power, one-sided 5%); the part from the best 10 and 20 trades and the best 10 and 20 months.
6. **Day and tie luck.** The live rule on 16 review days (0 to 15 sessions earlier), and 200 runs with small noise on the score (0.05 of a unit; the first places are about that far apart). The spread is luck of timing.
7. **Real but not skill.** Simple lists from the same members, monthly, costs left out: all equally; those outside the Nifty 100; the top fifth by 12-month return; all that pass the filters. The live rule's months regressed on them: what is left, with its t.

**Verdict words.** Real: beats 95% of the chance runs in every period and its range excludes zero. Probably real: 90% on the whole and more than half in each period. Luck: inside the chance runs' middle 80%. Cannot tell: the rest.

Not tested here: tax, other lists, a rule made of many variants beyond the two above, weekly review.
