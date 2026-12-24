# S317: the best rule combination for a long-only book, and momentum before and after 2020 (24 Dec 2026)

**Corrected the same day by [S327](S327_STRATEGIES_2026-12-24.md):** with holdings in proportion to the list, selling later leads on the Midcap 150 and
Smallcap 250 too (section 3 bought 20 stocks from each). Traded value is held since 2008, so rules on it could be run, and one of them adds to the return.

User, 24 Dec 2026: "which was that combinations?", "find out which other combinations can increase long only portfolio returns", "test and
finalise the parameters required", "Momentum before 2020 was having different behaviour and post 2020 is different".

**Research only.** No live rule, rank, record or model book changed. Scripts: `scripts/research/combination_review.py` (the runs),
`scripts/research/paper_ideas.py` (the papers' rules). Papers: [S317_PAPERS_2026-12-24.md](S317_PAPERS_2026-12-24.md).

## Answer

1. **What helps is selling later.** Buy as today; sell a holding only below its **200-day** average (today 50-day) or once it falls past rank
   **90 to 120** (today 40). Both must change: either alone adds 1 point a year at most. This is the shadow book "Loose exits", recorded from the
   December 2026 book, so nothing new needs recording.
2. **Everything else is noise.** Holdings 20, 25 or 30, the lookback weights, and skipping 5 days do not separate. No published idea added to it.
3. **Expect about 2 points a year, not 4.** The lead is 3 to 4 points on the Nifty 500, about 2 on the Nifty 100 and the Total Market, and nil on the
   Midcap 150 and Smallcap 250. No t-statistic reaches 3.
4. **The user is right about 2020, in part.** Winners' edge over losers roughly halved, because losers recovered. A long-only book was not hurt.

## How it was run

- Engine and settings of the Backtest page: each stock scored against that date's members only (S309 D1), 30 bps a round trip, after tax by the
  share-lot replay, to 30 Nov 2026. The record's rules give 20.7% a year on the Nifty 500, as the page prints.
- The pass rule was written in the script before the first run (its docstring). About 190 rule sets were run here, after 402 in S292 and S243's grids.
  On the same history that many tries make a lucky winner likely, so a pass is a reason to record a book forward, not proof.

## 1. The known books, Nifty 500, Jan 2010 to Nov 2026

| Book | A year | After tax | Sharpe | Deepest fall | 2010-17 | 2018-26 | 2010-19 | 2020-26 | 12-month windows ahead | t |
|---|---|---|---|---|---|---|---|---|---|---|
| Record (today) | 20.7% | 16.8% | 0.74 | 34.3% | 24.0% | 17.9% | 18.1% | 24.6% | | |
| Recommendation (30 names, keep to 90, 200D) | 24.8% | 20.8% | 0.98 | 35.4% | 27.8% | 22.2% | 21.7% | 29.5% | 75% | 2.6 |
| **Loose exits** | 24.6% | 20.8% | 0.96 | 33.0% | 26.1% | 23.3% | 20.8% | 30.4% | 65% | 2.1 |
| Loose exits + skip 5 | 24.3% | 20.5% | 0.96 | 32.4% | 25.7% | 23.1% | 20.3% | 30.3% | 66% | 1.8 |
| Mid 25 | 25.5% | 21.2% | 1.02 | 35.0% | 28.0% | 23.3% | 22.4% | 30.1% | 76% | 2.7 |
| Long 20 | 23.3% | 19.9% | 0.87 | 36.0% | 25.5% | 21.3% | 20.3% | 27.6% | 57% | 0.9 |
| Skip 5 | 21.7% | 17.7% | 0.79 | 36.4% | 26.8% | 17.3% | 20.8% | 23.0% | 54% | 0.7 |
| Near-high 90% | 20.3% | 16.3% | 0.74 | 33.3% | 22.7% | 18.1% | 16.5% | 25.9% | 46% | |

Against the record month by month and year by year (same runs, added later on 24 Dec):

| Book | Months ahead | Calendar years ahead | 12-month windows ahead | 36-month windows ahead |
|---|---|---|---|---|
| Recommendation | 54% | 13 of 17 | 75% | 98% |
| Loose exits | 53% | 10 of 17 | 65% | 77% |
| Loose exits + skip 5 | 54% | 11 of 17 | 66% | 70% |
| Mid 25 | 59% | 13 of 17 | 76% | 94% |
| Long 20 | 53% | 11 of 17 | 57% | 55% |

Turnover: 37% a month for the record, 19 to 24% for the first four. Passed the rule at month-end: Recommendation, Loose exits, Loose exits + skip 5.
Mid 25 failed on the other lists (behind on two of four), Long 20 on the 12-month windows, Skip 5 and Near-high 90% on the halves.

## 2. The selling rule alone (25 settings, Nifty 500, a year; the record is 20.7%)

| Sell below the | keep to 40 | 60 | 90 | 120 | 160 |
|---|---|---|---|---|---|
| 50-day average | 20.7% | 21.7% | 20.4% | 20.3% | 21.1% |
| 100-day | 21.3% | 23.4% | 23.7% | 23.0% | 23.9% |
| 150-day | 21.4% | 23.6% | 24.4% | 23.9% | 26.4% |
| 200-day | 21.6% | 24.5% | 24.6% | 25.3% | 26.3% |
| 250-day | 21.5% | 24.5% | 24.7% | 24.8% | 26.6% |

A flat top from the 150-day average and rank 60 outwards, not a peak: the setting is not a fluke of one value. Rank 160 is the best cell and is not
chosen for that reason; 90 to 120 is the middle of the flat part.

**The other settings around it (108: holdings 20/25/30, keep 60/90/120, buy above 50D or 200D, three weightings, skip 0 or 5):** all 108 beat the
record on return and Sharpe on the Nifty 500, and in both 2010-19 and 2020-26. Between the values of each setting the Nifty 500 averages differ by under 1 point. The order before
2020 says nothing about the order after it (rank correlation -0.24), so choosing the top one is choosing luck.

## 3. The review day and the other lists

The same rules reviewed 0, 4, 8, 12 or 16 sessions before the site's own day. Lead over the record on the same day, averaged over the five, and on how
many of the five it leads:

| List | Loose exits (90) | Loose exits (120) | Recommendation | Mid 25 |
|---|---|---|---|---|
| Nifty 500, 2010- | +3.2 (5) | +3.7 (5) | +3.1 (5) | +3.2 (5) |
| Nifty 100, 2010- | +1.9 (5) | +1.9 (5) | +1.1 (4) | +1.6 (5) |
| Midcap 150, Apr 2016- | -0.2 (3) | -1.0 (1) | -0.3 (2) | +0.7 (3) |
| Smallcap 250, Apr 2016- | +0.5 (2) | +0.1 (2) | +1.2 (3) | +0.2 (2) |
| Total Market, Nov 2021- | +1.6 (3) | +2.3 (4) | +0.4 (3) | +1.0 (3) |

- **The review day moves the record itself by 2 points on the Nifty 500 (20.1 to 22.2%) and by 6 on the Total Market (21.3 to 27.1%).** A lead seen
  on one day only is not a lead.
- Skip 5 is behind the record in 2020-26 on four of the five days: it worked before 2020.
- The lists overlap, so this is a robustness check, not independent evidence. The live book trades the Total Market list, where five years cannot
  separate any of these from luck.

## 4. The papers' ideas

Fourteen signals blended into the score at half its weight (frog in the pan, months 12 to 7, moving-average distance, 52-week high, lottery days, low
volatility, residual momentum, acceleration, same-month seasonality, one-month reversal, trend clarity, long-term reversal, industry momentum,
downside risk), on the record and on Loose exits. **None beats Loose exits in both 2010-19 and 2020-26 except same-month seasonality, by 0.1 and 1.0
points with a deeper fall and no better Sharpe.** Residual momentum (+1.0) and acceleration (+2.0) lead over the whole run and trail after 2020.

From the survey's further list, on the record: no volatility division, half division, more weight on the 12-month return (30, 50, 70%), returns
measured to the high, 12, 15 or 18 names, weights tilted by rank, agreement of 6 and 12 months, and refusing stale winners, jumpy winners and old highs.
**None passes.** Fewer names, the agreement rule and refusing jumpy winners or old highs cut the return. Refusing stale winners is +0.8 points at best
(t = 0.4) and -1.1 at its other setting. No or half volatility division, and more 12-month weight, add 0.1 to 1.2 points with falls of 38 to 47%. Not run: rules needing traded value or dated market caps,
and staggered halves (they average two review days; section 3 shows what that would smooth).

## 5. Before and after 2020

| | 2010-19 | 2020-26 |
|---|---|---|
| Our data: top less bottom tenth, a month | +1.63% | +0.39% |
| Our data: bottom tenth, a month | -0.05% | +1.69% |
| **Independent, IIM Ahmedabad's factor file (Sep 2026): winners less losers, a month** | +1.53% | +0.73% |
| IIM Ahmedabad: big losers, small losers, a year | -1.7%, -8.9% | +19.2%, +13.5% |
| The record against the Nifty 500 index, a year | +9.5 points | +10.7 points |
| Half the score on the plain 12-month return, against the record, a year | -1.1 points | +3.9 points |

- The change is in the losers. A long-short fund lost half its edge; a long-only book did not.
- More weight on 12 months wins after 2020 on all five review days and loses before it on four of five, with falls of 35 to 48%. Thakker (2026) finds
  the same in India. It is a bet that the last six years go on, so it is not proposed.
- Neither difference is significant (t = -1.7 on our data, -1.2 on IIM Ahmedabad's), and the split was chosen after seeing it.
- IIM Ahmedabad's file: https://faculty.iima.ac.in/iffm/Indian-Fama-French-Momentum/ , `2026-09_..._Monthly_SurvivorshipBiasAdjusted.csv`.

## 6. Recommended

- Keep the live rules for the launch. Read "Loose exits" against the record each month on Portfolio.
- If the owner wants to change the live rule, this is the one with evidence: two numbers, half the turnover (about 0.7 points a year in costs at 30 bps,
  which is not a matter of luck). It moves the record and the book, so it needs the owner's yes and a start month.
- Do not re-test: more weights, holdings, skips or the ideas of section 4 on this history. It has been searched enough.

## Not checked

- Liquidity and impact at size; the runs charge a flat 30 bps (60 bps also run: the lead holds).
- ~~SSRN's own copies of seven papers~~: read from the owner's PDFs and their untested rules run the same day (S320; the papers file, sections 7 and 8).
  None passes, so section 6 stands.
- The Nifty 1000 and the Ultra Nano Cap, which have no long membership history.
