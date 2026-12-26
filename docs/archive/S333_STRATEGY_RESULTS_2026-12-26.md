# Entry, exit and number of stocks: the result (S333, 26 Dec 2026)

By the [plan](S333_STRATEGY_PLAN_2026-12-26.md), fixed before any run. 4,000 runs: 400 rule sets, five review days, two periods. After costs and today's tax. Research only: nothing live changes.

## Answer: keep "sell later", with 20 stocks

A new book was made of every level that helped in both periods. It did not pass the plan's mark, so nothing replaces the rules that go live in January.

| Rule | Recommended | Why not something else |
|---|---|---|
| **Buy** | The best 20 by the site's rank, above the 50-day average and within 20% of the 52-week high | Above the 200-day average: +0.4 and +0.7 points a year, but behind in the 750 since 2021. Within 10%: +1.1 before 2010, -0.3 after |
| **Sell** | Below the 200-day average, past place 90, or over 20% below the 52-week high | Selling below the 50-day average costs 0.8 and 1.0 a year, keeping only to place 40 costs 2.1 and 1.3: **these two are the clearest results of the whole test** |
| **Number of stocks** | 20 at 5% each | 15 is worse in both periods (-1.0, -0.7) and falls further. 30 adds 0.3 and 0.5 and makes the deepest fall 1.8 to 3.3 points smaller, but was 1.6 behind in the 750 since 2021. A choice of comfort, not of return |
| **Sector** | At most 8 of 20 | Not varied: closed in the record |
| **Market filter** | None | No new purchases below the list's 200-day average: +5.3 a year before 2010, **-3.2 after** |
| **Nifty 100** | Bought | Leaving them out: -0.7 before 2010, +2.0 after. The practice book "Best mix" goes on testing it |

**"Sell later" itself is likely, not proven.** It was chosen on 2010-2026. On 1998-2009, the only separate years, it leads in 85% of histories, and the mark set for that question before the run was 90%. The 74% of the [first run](S331_TEST_RESULTS_2026-12-26.md) sold a share that stops trading at half its last price; 85% is
the plan's way here, at its full last price. The other choice still gives 74%.

## The three books, once each

| | 1998-2009, Nifty 500 | 2010-2026, Nifty 500 | 2021-2026, the 750 |
|---|---|---|---|
| Today's rules: a year / deepest fall | 28.9% / -70% | 16.4% / -39% | 20.7% / -35% |
| **Sell later** | **31.4% / -68%** | **20.1% / -35%** | **22.6% / -34%** |
| The new book (above 200 days, 30 stocks) | 32.6% / -64% | 20.6% / -35% | 21.4% / -30% |
| Sell later against today | +2.6, ahead in 85% of histories | +3.8, 100% | +1.9, 86% |
| New book against sell later | +1.2, 76% | +0.5, 74% | **-1.2, 26%** |

The mark was 80% in both long periods and no more than a point behind in the third. It missed all three.
At double the cost and filled a day later the order of today, sell later and the new book is the same in each period.

## What to know before trusting it

1. **Rules that won before 2010 mostly lost after it.** The rank of the 400 sets in one period against the other: correlation **-0.53**. Picking the best set of any one period would have been worse than picking at random.
2. **The deepest fall was 64 to 70%** (2000-2001, 2008) under every book. The 35% of the later years is not the worst to plan for.
3. The returns before 2010 are too high to expect: 1999 alone gave about 200%, few people could trade at those prices, and costs are estimates.
4. C lies inside B. No unread history is left: the only clean test from here is the months from January 2027.

Data: the long file as corrected on 26 Dec (S331), rebuilt here, not the published one. The 18 corrections of F82 came after the tables: on 1998-2009 today's rules go from 28.9 to 28.8, sell later 31.4 to 31.2, the new book 32.6 to 32.5; on 2010-2026 nothing moves by 0.1. After F83 the same evening: today 28.9, sell later 30.6, the new book 32.9, its 20-stock form 31.0; 2010-2026 again unchanged. To rerun: `scripts/research/strategy_design.py`.
