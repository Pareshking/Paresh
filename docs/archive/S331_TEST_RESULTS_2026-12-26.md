# The four books on September 1998 to December 2009: results (S331, 26 Dec 2026)

[The plan](S331_TEST_PLAN_2026-12-26.md) was approved and committed before the run. Nothing here changes a live book. Code: `scripts/research/backtest_1998_2009.py`; its account gives the same line as `full_test.py`'s, to the last
digit, when the period's own rules are off.

## The answer

| Question | Verdict | Lead, % a year after costs and tax | Ahead in resampled histories |
|---|---|---|---|
| Was it right to sell later? | **Cannot tell**, leaning yes | +1.9 (corrected, below: +2.6) | 74% (84%); 90% was needed |
| Is the practice book "Best mix" better still? | **Cannot tell**, no sign of it | -0.2 (+0.4) | 43% (55%) |

1. **"Sell later" is ahead because it trades less, not because it picks better.** Without costs and tax it is *behind* today's rules by 1.5 points (0.7 corrected). It makes 55 trades a year instead of 85.
2. **Leaving out the Nifty 100 did not help here:** -0.8 a year (-0.3 corrected). On 2010 to 2026 it added 1.6.
3. **From February 2000 none of the four books beat holding every member equally:** 16.5 to 17.7% after costs and tax against 20.7% without either. Before costs and tax the books made 23 to 26%, so the ranking worked and
   the costs of the time took it.
4. **Every book fell by 64 to 70% at some point,** and stayed below its old high for about seven years. On 2010 to 2026 the deepest was 38%. The list itself fell 63% in 2008.
5. **1999 makes the headline.** From September 1998 today's rules made 26.9% a year, from February 2000 16.5%. In 1999 alone they made 191%.

## A fault of the plan, corrected and shown both ways

The plan sold a share that stops trading at half its last price. **All 20 shares this touched were taken over, merged or restructured, and none had failed:** Atlas Copco, Reckitt Benckiser, Eicher, Digital, India Photographic, L&T in 2004 and
others. Each account met 7 to 10 of them, a false loss of 1.6 to 2.4 points a year. "Corrected" sells at the full last price. No verdict changes.

| % a year after costs and tax | Today | Sell later | Sell later, no Nifty 100 | Best mix |
|---|---|---|---|---|
| From Sep 1998, as planned | 26.9 | 28.8 | - | - |
| From Sep 1998, corrected | 28.5 | 31.2 | - | - |
| From Feb 2000, as planned | 16.5 | 17.7 | 16.9 | 17.5 |
| From Feb 2000, corrected | 18.3 | 19.9 | 19.6 | 20.3 |

## Whether the choices mattered (as planned)

| % a year | Today, from 1998 | Sell later, from 1998 | Sell later, from 2000 | Best mix, from 2000 |
|---|---|---|---|---|
| Main: Rs 1 lakh, 10 millionths | 26.9 | 28.8 | 17.7 | 17.5 |
| Filter off | 25.1 | 27.7 | 16.8 | 15.0 |
| Filter at 40 | 28.3 | 30.4 | 19.2 | 18.2 |
| Rs 50,000 / Rs 3 lakh / any size | 26.4 / 27.2 / 27.2 | 28.4 / 28.9 / 29.0 | 17.9 / 17.8 / 17.7 | 17.6 / 17.5 / 17.4 |
| Before tax | 32.2 | 33.4 | 20.2 | 19.7 |
| Cost 0.3% / half as high again | 32.4 / 23.8 | 32.6 / 26.5 | 20.3 / 15.8 | 19.9 / 16.1 |
| No cost, no tax (added after the first look) | 40.2 | 38.7 | 24.0 | 23.4 |
| Filled a day late / no trade at a limit | 27.4 / 26.0 | 29.0 / 27.9 | 17.5 / 17.6 | 17.5 / 17.0 |
| No sector limit / doubtful data out | 27.0 / 27.4 | 29.0 / 29.2 | 17.8 / 17.8 | 17.5 / 17.5 |
| Without its ten best trades | 18.9 | 20.9 | 12.0 | 11.9 |

- **The thinly traded shares lowered the return.** The filter off is worse for every book, so leaving it on hides no gain.
- **The size of the account hardly matters** from Rs 50,000 up, as far as rounding goes. The test does not model a large order moving the price.
- **The doubtful data is worth half a point at most.**

## The lines of the verdict

| Line | Sell later against today | Corrected | Best mix against sell later | Corrected |
|---|---|---|---|---|
| 1 Ahead in 90% of histories | 74%, no | 84%, no | 43%, no | 55%, no |
| 2 Both halves (to 2003, from 2004) | -0.5 / +3.2, no | +0.8 / +3.1, yes | -3.2 / +1.8, no | -2.2 / +2.0, no |
| 3 Four of five review days | 4, yes | 4, yes | 3, no | 4, yes |
| 4 Filter off and at 40 | yes | yes | no | no |
| 5 At a cost of 0.3% | +0.2, yes | +0.9, yes | no | no |
| 6 Without the ten best trades | yes | yes | no | yes |
| 7 Fall no more than 3 deeper | yes | yes | yes | yes |
| 8 Doubtful data out | yes | yes | no | no |

"Sell later" from February 2000 leads by 1.2 (corrected 1.6), ahead in 66% (76%).

## Each year, % after costs and tax (as planned)

| | Today | Sell later | Best mix (from Feb 2000) | All members equally, no cost |
|---|---|---|---|---|
| 1998 (from Sep) | -1 | -1 | | 5 |
| 1999 | 191 | 205 | | 104 |
| 2000 | -27 | -28 | -34 | -29 |
| 2001 | -29 | -25 | -31 | -21 |
| 2002 | 34 | 27 | 25 | 36 |
| 2003 | 106 | 92 | 72 | 135 |
| 2004 | 18 | 18 | 33 | 37 |
| 2005 | 64 | 80 | 90 | 49 |
| 2006 | 35 | 53 | 52 | 19 |
| 2007 | 110 | 94 | 93 | 66 |
| 2008 | -62 | -60 | -60 | -63 |
| 2009 | 72 | 72 | 73 | 129 |

The books of 2000 differ between tables, because one account began in 1998 and the other in February 2000. **After both crashes, in 2003 and 2009, every book trailed the list by a wide margin,** as after the falls of 2010 to 2026 (BACKTEST_RECORD §4.10).

## Return and trades, from September 1998 (as planned)

| | Today | Sell later |
|---|---|---|
| Lowest / highest review day | 25.5 / 28.4 | 26.7 / 31.3 |
| Deepest fall | -70% | -68% |
| March 2000 to September 2001 | -62% | -59% |
| January 2008 to March 2009 | -61% | -59% |
| Worst month / quarter | -28 / -43 | -24 / -38 |
| Trades a year | 85 | 55 |
| Trades won | 42% | 42% |
| Average gain / loss | +43 / -14 | +69 / -17 |
| Rankings with fewer than 20 shares to buy | 16% | 16% |
| Rs 1 lakh became, at the end of 2009 | Rs 15.0 lakh | Rs 17.7 lakh |

The largest winners are real shares at NSE's own closes: Unitech (Nov 2004 to Jul 2006, 50 times, over a split and a 12-for-1 bonus), Zee (Sep 1998 to Mar 2000, 16 times), Himachal Futuristic (Aug 1999 to Mar 2000, 8 times).
Ten trades of about 960 make 8 points a year of today's rules.

## What it means

- **"Sell later" stays what it was: a judgement.** Two separate periods now lean the same way, 1.9 to 2.6 here and 3.3 on 2010-2026, and the reason is clear: fewer trades. As costs are lower now, expect less.
- **The practice book has lost some support.** It is not contradicted, and stays on trial.
- **A fall of 60 to 70% belongs in anyone's expectations of this system.** The 38% of 2010 to 2026 had no crash of this kind in it.
- This history has now been used. Another search on it would only find luck.

## Run again on the completed data (26 December, evening)

Nine missing actions, one wrong date and seven missing tickers were corrected after this test (report, "Each share's whole life"). Every verdict is the same. Sell later against today: 1.9 a year, ahead in 75% of histories (was 74%);
with stopped shares at their full last price 2.6, 85% (was 84%). Best mix against sell later: -0.2, 43%, and 0.4, 55%, unchanged.
After seven more actions and two corrected ones the same evening: 1.9, 74%; 2.6, 84%; -0.2, 44%; 0.4, 57%. Same verdicts. With DCL Polyesters joined to its new name: the same figures.
After the 18 of F82 (BSE's daily prices): 1.7, 72%; 2.4, 82%; -0.1, 45%; 0.5, 57%. Same verdicts, with sell later a little weaker: at a cost of 0.3% its lead as planned is now -0.1 (was +0.2), so line 5 turns to no there; corrected it stays +0.6.
After the 53 of F83 (Economic Times tables, 44 of them dividends): sell later against today 1.1, 63%, and with stopped shares at their full last price 1.9, 74%; best mix against sell later 0.4, 55%, and 0.7, 61%. Every verdict is still "cannot tell",
but sell later is weaker: behind today in the first half (-1.8, corrected -0.3), so line 2 now fails on both; at a cost of 0.3% its lead is -0.6 (corrected +0.1).

## Not checked

- Dividends, which were larger then: left out on both sides, in favour of neither.
- NSE's Nifty 500 index is not compared; the equal list stands in for it. (Corrected 26 Dec: levels from 7 Jun 1999 were at hand, in `data/benchmarks.csv`, from the Kaggle NSE dataset. The Backtest page compares with them, S334.)
- The costs come from three published averages for liquid shares; a small account paid more.
- What holders got in each of the 20 takeovers and mergers: the full last price is an approximation.
- Whether a purchase at the close was possible that day, beyond the price-limit test.
