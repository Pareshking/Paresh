# Every backtest, in one place (S329, 25 Dec 2026)

**Read this before proposing, running or explaining any backtest.** Owner, 25 Dec: "I need clear and detailed answer here and documented in repo regarding all the backtest we did. It will save times in future also."

| You want | Read |
|---|---|
| What was tried and must not be tried again | §6 here, then the row in [the register](archive/S329_STUDY_REGISTER_2026-12-25.md): 29 studies, 68 ideas, 20 corrections |
| Whether the plan was followed, item by item | §2 here, then [the check of all 114 items](archive/S329_PLAN_CHECK_2026-12-25.md) |
| Whether the prices, lists and corporate actions are sound, year by year | §7 here, then [the data check](archive/S329_DATA_HISTORY_2026-12-25.md) |
| The plan itself, fixed before the runs | [S329_TEST_PLAN](archive/S329_TEST_PLAN_2026-12-24.md) |
| The 2,000 rule sets, the reviewers, results days | [S329_RESULTS](archive/S329_RESULTS_2026-12-24.md) |

## The years before 2010 (S331, 26 Dec 2026)

Four of these books on September 1998 to December 2009, a history nobody had read, by a plan fixed first: [results](archive/S331_TEST_RESULTS_2026-12-26.md). "Sell later" leads today's rules by 1.9 points a year, ahead in 74% of histories: **cannot
tell**, and only because it trades less (without costs it is behind). "Best mix" -0.2 against "sell later": **cannot tell**. Leaving out the Nifty 100 did not help (-0.8). Every book fell 64 to 70% (2000-2001 and 2008).
From February 2000 none beat all members held equally. **This history is used up: do not search it.**

**On the Backtest page since S334 (26 Dec 2026), from July 1999:** the live rule makes 27.2% a year to Nov 2026 against 13.2% for the Nifty 500, and falls 64.7% (Mar 2000 to Sep 2001). A stopped share sold at nothing instead of half: 26.4%. At its full price, with 30 bps
throughout: 29.8%. On the Nifty 50 the same rule makes 13.2% against 11.9%. To Dec 2009 the page makes 32.0% and an independent account (`scripts/research/backtest_1998_2009.py`, first fill 30 Jun 1999, no tax, no interest) 33.1%; with a floor of 5, 10, 15, 20 and 40 millionths 33.8, 35.0, 36.0, 35.3, 35.1 against 32.9, 33.8, 34.5, 35.0, 35.6.
They hold 96 to 97% of the same stocks, their months correlate at 0.98 to 0.99, and the floor passes the same shares on 99.96% of member-days: within 1.5 points either way, from which stock fills a place and at what weight. (A first comparison read 32.3 for the floor of 10: that account began on 1 July and missed the first purchase.) These figures
describe the rule; they do not pick one.

**From F92 (27 Dec 2026):** with BSE's close on the days only BSE traded, and takeovers at their last price, the live rule from July 1999 makes 28.6% a year (was 27.2%), worst fall 63.9%; to Dec 2009 35.8% (was 32.0%); Nifty 50 13.6%, Nifty 100 from February 2000 16.0% (16.2% once the 60 corrections since 2010 are in the long file, after the January freeze read). A second backtest written from the rules alone gave 28.7% and the same trades, both before F95's thin-share days (0.05 lower) ([audits](archive/S331_AUDITS_2026-12-27.md)); two rules it had to be told: one share line per company, and before 2010 a share the trading rule bars takes no place in the ranking. Without BSE's thin days 28.4%. S336 and S337 below were run on the prices before it. [Note](archive/S331_BSE_DAYS_2026-12-27.md).

**Two falls since July 1999, one rule (S388, 1 Jan 2027):** 63.9% here, on today's Backtest page and in `scripts/build_rule_past.py`; 66.0% on the new Backtest page (27.2% a year to 31 Dec 2026; 28.6% with every share dealt in at once). The same high (7 March 2000), low (17 September 2001), daily closes, costs, both before tax; told the same, the two programs give the same fall to four decimals. **The 2.1 points are the waiting (S349):** six sales due on 31 March 2000 closed at their lower limit, and the new page makes them on 3 to 7 April, 8 to 28% lower (GTL, Satyam, DSQ Software, Punjab Communications, Avaya GlobalConnect, Moser Baer; BSE's own table shows the same limits for the first two). Demergers, payouts, tax and costs: nothing. For "how far did it fall" 66.0% is the answer, for the rule deals at closes and at those closes there were only sellers; whoever could still sell on that one day had 63.9%. By month ends alone it reads 57.5%. The 67.1% and 66.6% of older notes are the same test on the single price file (S342) and before a waiting purchase also waited for its money.

**The new page on the corrected prices (S426, 2 Jan 2027):** 27.24% a year since July 1999 (was 27.17%), worst fall 66.0% as before; 23.46% since 2010 (was 23.35%); dealt in at once 28.57%. Its 165 changes and 2,500 random lists were run again: none of the verdicts on the page turns; the rule is ahead of every one of 1,000 random lists through the same filters and of 498 of 500 with its own number of sales, as before.

**A second count of the new page (1 Jan 2027, #914):** a program written from the rules by a second session, without our code, gives 27.08% a year and a fall of 65.8%, the index to the decimal, and the same six sales. It took over the page's readings of the rules; its first figure, before that, was 29.5% dealt in at once. One reading has no written rule: **the place of a share counts both lines of Tata Motors,** worth 0.36 points a year through one trade (RECLTD bought in June 2023, not August).

**What to expect, in odds (S386, 31 Dec 2026, asked by the user; two statisticians):** [the answer](archive/S386_ODDS/README.md). If a little under half of the backtest's lead survives, a judgement, January 2027's rules are ahead of the Nifty 500 after tax in about 60, 61-65, 65-69 and 68-75 of 100 futures after 1, 3, 5 and 10 years; December's in 57-59, 58-62, 59-64, 60-68. With no lead left 50, 46, 44, 40. NSE's own momentum indices have led by about nothing since their launches.

**Stress test (S336, 26 Dec 2026):** [results](archive/S336_STRESS_RESULTS_2026-12-26.md). The live score beat 100 of 100 borrowed scores (1999-2009); missing a quarter of purchases moves the result by about 2 points; the best 20 shares carry about half of the lead; a fall of half within 10 years comes in 22% of shuffled histories, 32% if half the edge is real.

**Monte Carlo and luck (S337, 26 Dec 2026):** [results](archive/S337_MONTE_CARLO_RESULTS_2026-12-26.md). 124 variants on 1999-2026, none passes (corrected p 0.54). Live rule 27.2% against 18.0% for random picks under the same filters. Closed: 5 and 10 stocks, 1-3 month scores, index filter (+4.7 before 2010, -2.8 since), stops, 12-month exit, half sold at double. Open, forward only: leaving out the most volatile fifth (+4.5, then 0.0).

**Entry, exit and number of stocks (S333, 26 Dec 2026):** 400 random rule sets on both periods, by a plan fixed first: [result](archive/S333_STRATEGY_RESULTS_2026-12-26.md). **Keep "sell later" with 20 stocks.** On corrected prices it leads today's rules by 2.6 points a year before 2010
(85% of histories with stopped shares at their full last price, 74% at a loss; 90% was the mark, so still not proven) and 3.8 after. The new book (above the 200-day average, 30 stocks) missed the mark: +1.2, +0.5, and -1.2 in the 750. A market filter gave +5.3 before 2010 and -3.2 after. **Rule sets that won in one period lost in the other (-0.53): closed.**

## 1. The rules compared

Five books through the same tests. All: 20 stocks at 5%, at most 8 from one industry, bought above the 50-day average and within 20% of the 52-week high, sold more than 20% below it, equal weight again in March and September, cut back above 15%.

| Book | Score (months, weights) | Sold below | Sold past place | Not bought | Where it is recorded |
|---|---|---|---|---|---|
| **Today** | 1-3-6-9-12: 10/30/30/20/10 | 50-day average | 40 | nothing | the live record |
| **Sell later** | the same | **200-day** average | **90** | nothing | practice book "Loose exits", since December 2026 |
| **Sell later, no Nifty 100** | the same | 200-day | 90 | **Nifty 100 stocks** | with the last 5 days skipped: practice book "Best mix", January 2027 (§4.11) |
| **Best mix, no Nifty 100** | **3-6-9: 25/50/25** | 200-day | 90 | **Nifty 100 stocks** | dropped on 25 Dec for the row above |
| Best mix of 24 Dec | 3-6-9: 25/50/25 | 200-day | 90 | the most traded 20% | dropped on 25 Dec |

"Sold below" the 200-day average: a holding that is above its 50-day average is kept even then, because it still passes the buying rule. "Place" is counted among the stocks that pass the rules, best score first. The first 20 are bought; a holding is kept until it falls past the number in the table.

The account: decided on one close, filled at the next; 0.3% a round trip; today's tax rates with the cess, part-sales included; idle cash earns 5%; dividends under 10% of the price left out on either side; a stock that stops trading is sold after 20 silent sessions at half its last price;
each rule set run on five different days of the month and averaged. Lists: Nifty 500 from January 2010, 750 (Total Market) and Microcap 250 from November 2021, Midcap 150 and Smallcap 250 from April 2016, always the members of that date.

## 2. Was the plan followed?

114 items: **96 run, 14 in part, 4 not run** when the results were first written. The larger fault was the telling: 44 were calculated and never told to the owner. Run on 25 December to close the gaps:

| Missed | Now | What it says |
|---|---|---|
| Results by place, by distance from the high, by ups and downs | Run (§4.8) | No band is good enough to be a rule |
| Choosing again without each sector | Each of the 14 largest sectors left out in turn (§4.7) | "Sell later" stays ahead of today, and "no Nifty 100" ahead of "sell later", in 14 of 14 on both lists |
| Luck of the search on the Midcap 150 and Smallcap 250 | Run (§5) | The past winner is below the middle later 48% and 39% of the time |
| "Sell later" judged by the plan's own lines | Done (§5) | Not proven |
| Nifty 100 left out with today's score, through every test | Done (§4) | Ahead of today in 6 of 6 years on the 750, and also the widest ups and downs of the five there |

Still thin: walk-forward on the 750 (five years are too few), the site's own engine on the three smaller lists, what a Rs 10 crore book would cost in return (only its share of a day's trade is known).

## 3. The answer, before the tables

1. **Nothing is proven by the plan's own test.** It said only "proven" would justify changing the live book. "Sell later" is a sensible judgement, not a verdict.
2. **The 50-day exit is the part of today's rules with the most evidence against it.** Over 2,000 random rule sets, selling below the 200-day average instead was better on average on all five lists, and in both halves of the years on the Nifty 500. That is t 1.8, no more than luck
   gives the best of 38 levels. As a whole book "sell later" is ahead on three lists and slightly behind on two (Midcap 150, Microcap 250).
3. **The rank limit of 90 fits 20 stocks with the 200-day exit.** It lies in a flat range (75 to 200), so nothing calls for another number; 40 gives the gain away (§4.6).
4. **Leaving out the Nifty 100 has helped on the two broad lists,** by 1.6 and 2.3 points after tax (1.2 and 1.9 on the site's own engine). It was asked after the test, and does nothing on a list that has none of its stocks.
5. **The 3-6-9 score adds nothing we can rely on:** +0.7 on the Nifty 500, -0.2 on the 750, +2.9 on the Midcap 150, -0.8 on the Smallcap 250 and **-3.6 on the Microcap 250**. The simpler book, today's score without the Nifty 100, comes closest to a "better bet" on both broad lists: by a small margin (91% against a line of 90 on the 750), found afterwards, and with one line that holds before tax only (§5).
6. **Expect less than the first table of §4:** about 14% a year after tax with a fall of 40 to 45% at some point (three independent reviewers), against about 11% for an index fund.

## 4. The five books through every test

% a year after costs and tax unless said. N = Nifty 500, 2010 to 2026. T = the 750 list, November 2021 to 2026, the list the site ranks; five years are few.

### 4.1 Return and pain

| | Today | Sell later | Sell later, no N100 | Best mix, no N100 | Best mix 24 Dec |
|---|---|---|---|---|---|
| Before tax, N / T | 19.6 / 23.3 | 23.5 / 25.2 | 25.1 / 27.5 | 25.9 / 27.3 | 26.7 / 25.6 |
| **After tax, N / T** | **16.3 / 20.8** | **20.2 / 22.5** | **21.8 / 24.7** | **22.5 / 24.5** | **23.2 / 22.9** |
| The same, all sold and taxed at the end | 16.2 / 19.2 | 19.9 / 20.9 | 21.4 / 22.9 | 22.1 / 22.7 | 22.8 / 21.3 |
| Worst and best review day, N | 14.5-17.3 | 18.5-21.6 | 20.0-24.3 | 20.9-23.7 | 20.8-24.5 |
| Worst and best review day, T | 17.9-22.9 | 18.9-26.7 | 21.5-29.3 | 21.3-27.1 | 17.7-26.5 |
| Site's own engine, T, after tax | 19.3 | 20.9 | 22.8 | 22.9 | 20.5 |
| Site's own engine, N, after tax | 17.2 | 20.5 | 21.7 | 22.2 | 23.1 |
| Deepest fall, N / T | -38 / -35 | -35 / -33 | -34 / -29 | -34 / -28 | -33 / -27 |
| Longest time below an old high, trading days, N / T | 878 / 703 | 862 / 683 | 851 / 566 | 826 / 557 | 749 / 610 |
| Worst month, N / T | -22 / -16 | -22 / -14 | -22 / -14 | -22 / -13 | -22 / -12 |
| Worst quarter, N / T | -20 / -20 | -20 / -16 | -19 / -16 | -19 / -16 | -18 / -14 |

**On the site's own review day alone the later rule is behind on the 750's list** (added 25 Dec, the Backtest's engine, before tax, Oct 2021 to Nov 2026, live rule against the rule to December 2026):
23.8% against 25.3% a year. Four other review days, 4, 8, 12 and 16 sessions earlier: 29.3 / 25.9, 26.2 / 23.8, 25.9 / 27.1 and 26.2 / 21.3. On average 26.3 against 24.7, ahead on three of five; deepest fall 28 to 37%
against 32 to 38%. The day of the month moves these figures more than the rule does, so five years of one list settle nothing.

### 4.2 Trades

| | Today | Sell later | Sell later, no N100 | Best mix, no N100 | Best mix 24 Dec |
|---|---|---|---|---|---|
| Trades a year, N / T | 92 / 101 | 49 / 61 | 44 / 58 | 42 / 53 | 41 / 51 |
| Won, %, N / T | 46 / 46 | 50 / 45 | 51 / 46 | 51 / 47 | 52 / 46 |
| Average gain and loss of a trade, N | +21 / -9 | +35 / -12 | +39 / -13 | +41 / -14 | +40 / -13 |
| The same, T | +21 / -10 | +31 / -12 | +33 / -13 | +35 / -14 | +36 / -14 |
| Rupees won for each lost, N / T | 2.0 / 1.8 | 2.9 / 2.2 | 3.0 / 2.2 | 3.1 / 2.3 | 3.3 / 2.2 |
| Trades that lost over 20%, %, N / T | 4 / 6 | 8 / 9 | 10 / 10 | 10 / 12 | 9 / 12 |
| Days that need action a year, N / T | 12 / 12 | 12 / 12 | 12 / 12 | 11 / 12 | 11 / 12 |

Selling later makes a loss of over 20% nearly twice as likely for each trade; as there are half as many trades, their number a year is the same (4 on N, 5 to 6 on T). It wins because the winners run longer. **The price of it is watching larger single losses.**

### 4.3 In practice

| After tax, N / T | Today | Sell later | Sell later, no N100 | Best mix, no N100 |
|---|---|---|---|---|
| 0.6% a round trip | 15.0 / 19.1 | 19.5 / 21.5 | 21.1 / 23.8 | 21.8 / 23.6 |
| 1.0% a round trip | 13.2 / 17.0 | 18.5 / 20.2 | 20.1 / 22.5 | 20.9 / 22.5 |
| Filled a day late | 16.9 / 20.5 | 20.5 / 22.5 | 22.3 / 24.8 | 22.9 / 24.7 |
| No trade at a price limit | 16.2 / 20.1 | 19.7 / 22.0 | 21.5 / 24.0 | 22.2 / 23.8 |
| Dearer for the less traded (1.0 / 0.6 / 0.2%) | 15.5 / 20.1 | 19.8 / 22.1 | 21.2 / 24.3 | 22.0 / 24.1 |
| Without its ten best trades | 13.7 / 12.5 | 17.4 / 13.5 | 18.8 / 15.7 | 19.8 / 17.0 |
| Without its best sector (Auto; Capital Goods) | 16.5 / 19.3 | 19.8 / 21.8 | 22.1 / 23.3 | 21.8 / 23.5 |

A Rs 1 crore book is 0.1% of a day's trade in the middle purchase on the 750; a Rs 10 crore book about 1%, and 4 to 5% in the thinnest tenth. On the Nifty 500, with its thin years of 2010 to 2015, Rs 10 crore is 34 to 42% of a day's trade in the thinnest tenth: too much.
**Ten trades, of 270 to 510, made 8 to 9 points a year on the 750.** (They are taken out with hindsight, so this measures how few winners carry the result, not what missing a purchase costs.)

### 4.4 Each year, % after tax

| N | Today | Sell later | No N100 | Best mix, no N100 | Index | All members equally |
|---|---|---|---|---|---|---|
| 2010 | 24 | 28 | 31 | 33 | 14 | 19 |
| 2011 | -11 | -8 | -4 | -5 | -27 | -35 |
| 2012 | 34 | 41 | 45 | 49 | 32 | 37 |
| 2013 | 9 | 7 | 4 | 4 | 4 | -9 |
| 2014 | 78 | 78 | 78 | 78 | 38 | 59 |
| 2015 | 7 | 11 | 11 | 11 | -1 | 5 |
| 2016 | 1 | -3 | -2 | -5 | 4 | 2 |
| 2017 | 50 | 61 | 67 | 78 | 36 | 50 |
| 2018 | -19 | -19 | -21 | -22 | -3 | -22 |
| 2019 | 5 | 16 | 18 | 16 | 8 | -8 |
| 2020 | 25 | 34 | 40 | 41 | 17 | 26 |
| 2021 | 86 | 96 | 104 | 100 | 30 | 49 |
| 2022 | -3 | 4 | 4 | 3 | 3 | 0 |
| 2023 | 44 | 46 | 44 | 48 | 26 | 41 |
| 2024 | 5 | 7 | 6 | 6 | 15 | 22 |
| 2025 | -18 | -16 | -15 | -13 | 7 | 0 |
| 2026 (to November) | 18 | 24 | 30 | 32 | 2 | 3 |

| T | Today | Sell later | No N100 | Best mix, no N100 | Index | All members equally |
|---|---|---|---|---|---|---|
| 2022 | 3 | 6 | 7 | 7 | 3 | 3 |
| 2023 | 68 | 72 | 76 | 79 | 27 | 48 |
| 2024 | 16 | 19 | 16 | 14 | 16 | 24 |
| 2025 | -23 | -21 | -20 | -18 | 6 | -3 |
| 2026 (to November) | 48 | 43 | 53 | 48 | 3 | 4 |

**2018 and 2025 are the years to be ready for:** every version lost 13 to 23% while the index lost 3% and made 7%. In 2018 the average member fell as much; in 2025 only these rules did. In 2024 and 2025 together no version kept up with the index.

### 4.5 Rolling returns, and has it stopped working?

| | Today | Sell later | Sell later, no N100 | Best mix, no N100 |
|---|---|---|---|---|
| Any 1 year, worst / middle, N | -34 / 13 | -29 / 17 | -31 / 19 | -28 / 19 |
| Any 1 year ahead of the index, N / T | 72% / 60% | 75% / 63% | 74% / 64% | 74% / 62% |
| Any 3 years, worst / middle, a year, N | -7 / 17 | -2 / 21 | -2 / 22 | -2 / 22 |
| Any 3 years ahead of the index, N / T | 71% / 85% | 82% / 99% | 83% / 99% | 89% / 100% |
| Any 5 years, worst / middle, a year, N | -2 / 19 | 0 / 23 | -1 / 24 | 1 / 25 |
| Months ahead of the index, N / T | 56% / 66% | 59% / 64% | 60% / 62% | 60% / 59% |

Lead over today's rules, points a year after tax:

| | Sell later | Sell later, no N100 | Best mix, no N100 |
|---|---|---|---|
| N: lead, and t | +3.3 (3.4) | +4.6 (3.5) | +5.2 (3.8) |
| N: since 2022 / since 2024 | +3.3 / +2.9 | +4.3 / +4.8 | +5.5 / +6.3 |
| N: years ahead of 17 | 14 | 13 | 13 |
| T: lead, and t | +1.4 (0.9) | +3.2 (1.4) | +3.1 (1.1) |
| T: since 2024 | +0.6 | +2.5 | +1.8 |
| T: years ahead of 6 | 4 | 6 | 3 |
| Ahead of today in resampled histories, N / T | 100% / 82% | 100% / 100% | 100% / 95% |
| Ahead of sell later in resampled histories, N / T | | 97% / 91% | 99% / 81% |

- **By blocks on the Nifty 500** "sell later" led today's rules by 3.7, 0.6, 1.1, 7.7, 3.1 and 3.6 points (2010-12 to 2025-26): never behind, but two blocks of three years with almost nothing.
- **Momentum itself:** the score's power to rank next month's returns fell on the Nifty 500 from 0.09 (2010-15) to 0.03 (2022-26). The Smallcap 250 fell too, from 0.06 to 0.04. On the 750 (0.04, t 3.0) and the Microcap 250 (0.06, t 4.1) it is above zero since 2022; their lists are too young to show a fall.
- **Alarm** (lead of the last 36 months over the list held equally, below the worst 5% of resampled histories): **ringing on the Nifty 500 for today's rules and for sell later, a hair from ringing for sell later without the Nifty 100, quiet on the 750 for all.**
  **Counted again on 31 Dec 2026 (S371): on the Nifty 500 it no longer rings for sell later:** lead +0.2 a year over five buying days (−1.2 to +1.7
  by day, so never quote one day), limit −0.9. It would have rung at 17 month ends running, April 2025 to August 2026, at worst −6.8. The −2.5 behind the
  "ringing" left out shares with under a year of prices (1.7 points); other days, locked shares and the engine made the rest (1.0). The lead itself is about
  nil. The rules until December: −2.3 against −2.8, quiet by a hair. The 750 was not counted again. Source: `docs/archive/S353_PAGES/final_round/backtest_statistician_3.md`.
- No break, trend or season is strong enough to act on.

### 4.6 The rank limit, 20 stocks, sold below the 200-day average

| Kept to place | 30 | 40 | 50 | 60 | 75 | **90** | 105 | 120 | 150 | 200 | no limit | today (50-day, 40) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| N | 17.1 | 16.9 | 18.1 | 19.2 | 19.8 | **20.2** | 20.0 | 20.4 | 20.7 | 20.9 | 18.7 | 16.3 |
| T | 21.2 | 21.1 | 20.6 | 21.0 | 22.2 | **22.5** | 22.9 | 23.3 | 23.1 | 23.3 | 23.6 | 20.8 |
| Smallcap 250 | 19.5 | 20.2 | 20.8 | 21.8 | 22.2 | **23.6** | 23.2 | 23.1 | 24.6 | 23.0 | 23.2 | 19.3 |

Stocks at places 61 to 90 still beat their list by 0.6% in the next month, those past 150 by almost nothing. **The two parts work together.** After tax, N / T: today 16.3 / 20.8; only place 90 (50-day kept) 17.5 / 21.6; only the 200-day average (place 40 kept) 16.9 / 21.1; both 20.2 / 22.5.
Averaged over random rule sets the deeper rank adds nothing (+0.1), even among sets that already sell at the 200-day average. At our own settings it does; we do not know why, and that is a reason to expect less than the table shows.

**The average and the place together** (owner, 25 Dec: "100-day average, rank 60. Did we tested it ?"; run that day as whole books, % a year after tax; the place is for 20 stocks and shrinks with the holdings):

| Sold below / past place | N | T | Midcap 150 | Smallcap 250 | Microcap 250 | Mean |
|---|---|---|---|---|---|---|
| 50-day / 40 (today) | 16.3 | 20.8 | 22.2 | 19.2 | 35.7 | 22.8 |
| **100-day / 60** | 18.5 | **20.3** | 22.5 | 21.3 | 36.0 | 23.7 |
| 200-day / 40 | 16.9 | 21.1 | 23.4 | 20.2 | 37.4 | 23.8 |
| 200-day / 60 | 19.2 | 21.0 | 22.8 | 21.7 | 36.1 | 24.2 |
| 200-day / 90 (sell later) | 20.2 | 22.5 | 21.5 | 23.6 | 34.5 | 24.5 |
| 100-day / 60, no Nifty 100 | 21.5 | 22.6 | 22.5 | 21.3 | 36.0 | 24.8 |
| 200-day / 90, no Nifty 100 | 21.7 | 24.7 | 21.5 | 23.6 | 34.5 | 25.2 |

100-day / 60 is a half-way house: ahead of today in 99% of histories on N and 37% on T, ahead of 200-day / 90 in 0% and 5%. The deep place 90 pays on the lists where 20 stocks are held; on the Midcap 150 and Microcap 250, with 6 and 10 holdings, a tighter place did better, within luck.

### 4.7 By size, sector and list

| Ahead of the group's own members, points a year before costs | Today | Sell later | Best mix, no N100 |
|---|---|---|---|
| N since 2016: large (Nifty 100) | -1.2 | +1.1 | not bought |
| N: mid | +12.1 (t 2.7) | +13.5 (3.1) | +9.1 (2.3) |
| N: small | +4.9 | +7.4 | +6.9 |
| T since 2021: large | -2.2 | -2.2 | not bought |
| T: mid | +2.8 | +5.0 | +7.9 |
| T: small | **-4.2** | **-6.5** | -1.5 |
| T: micro | +17.4 (2.1) | +20.6 (2.5) | +17.4 (2.2) |

The gain does not come from large companies. It is clear in mid caps since 2016 and in micro caps since 2021 (t above 2); small caps are not settled, ahead on the Nifty 500 and behind on the 750, both within luck. A micro company costs more to trade than the 0.3% assumed.

| After tax, own list | Today | Sell later (the same as "no N100" there) | Best mix, no N100 | Best mix 24 Dec |
|---|---|---|---|---|
| Midcap 150, 6 stocks, 2016-26 | 22.3 | 21.6 | 24.5 | 23.4 |
| Smallcap 250, 10 stocks, 2016-26 | 19.3 | 23.6 | 22.8 | 24.8 |
| Microcap 250, 10 stocks, 2021-26 | 35.7 | 34.5 | **30.9** | 36.7 |

The Midcap 150 and Smallcap 250 are inside the Nifty 500: only the Microcap 250 is other evidence.

**Without each sector in turn** (the 14 largest): on both lists "sell later" stays ahead of today's rules in 14 of 14, and "no Nifty 100" ahead of "sell later" in 14 of 14. No sector carries the result.
The 3-6-9 score is ahead of today's score, both without the Nifty 100, in 10 of 14 on the Nifty 500 and in **1 of 14 on the 750**.

### 4.8 What was bought, and what happened after a sale

| Average trade, %, N / T | Today | Sell later, no N100 | Best mix, no N100 |
|---|---|---|---|
| Places 1-5 | 6.3 / 6.3 | 12.9 / 7.2 | 13.4 / 11.2 |
| Places 6-10 | 5.4 / 4.2 | 13.3 / 10.2 | 13.7 / 9.3 |
| Places 11-20 | 3.7 / 3.2 | 13.9 / 6.5 | 18.4 / 4.9 |
| At the high (within 1%) | 5.0 / 4.2 | 11.5 / 7.7 | 13.2 / 9.0 |
| 5 to 10% below it | 4.3 / 5.5 | 14.3 / 15.0 | 15.9 / 10.2 |
| 15 to 20% below it | 1.5 / -1.0 | 18.4 / -0.9 | 10.3 / -2.8 |
| Calmest fifth | 3.1 / 0.9 | 9.4 / 5.0 | 10.9 / 6.7 |
| Wildest fifth | 3.9 / 4.3 | 11.0 / 9.0 | 14.1 / 8.7 |

Nothing here is a rule: apart from the calmest fifth, which made least on both lists, the bands swap order between the lists. The wildest fifth is 26 to 44% of all purchases and holds about half (N) to two thirds (T) of the losses over 20%; leaving it out was tried and adds nothing (register, "Wildest left out").

| After a sale (N) | Share of sales | The stock's next month | Its replacement's |
|---|---|---|---|
| Today: below the 50-day average only | 44% | +2.0% | +1.5% |
| Today: rank or sector | 40% | +2.3% | +2.4% |
| Sell later: rank or sector | 59% | +1.6% | +2.3% |
| Sell later: over 20% below the high | 22% | +1.4% | +1.8% |
| Sell later: both, over 20% below and below the 200-day | 12% | **+4.1%** | +1.9% |

The 50-day average makes almost half of today's sales, and on the Nifty 500 the stock sold then did 0.4 points better than its replacement in the next month; on the 750 there was no difference (2.05% both). It points the same way as §4.6 and is weak alone. "Sell later" has its own bad exit, the last row.

### 4.9 Where the return comes from, % a year

| N / T | Today | Sell later | Sell later, no N100 | Best mix, no N100 |
|---|---|---|---|---|
| The index | 10.8 / 10.2 | | | |
| All members equally | 11.1 / 13.6 | | | |
| All that pass the buying rules | 16.7 / 17.9 | the same | 19.1 / 19.9 | 19.1 / 19.9 |
| The 20 best ranked of them, afresh each month | 22.9 / 23.9 | the same | 26.1 / 25.3 | 26.1 / 22.2 |
| With the selling rules, no cost | 21.2 / 25.1 | 24.4 / 26.3 | 25.9 / 28.6 | 26.7 / 28.3 |
| After costs and tax | 16.3 / 20.8 | 20.2 / 22.5 | 21.8 / 24.7 | 22.5 / 24.5 |
| The ranking beats 20 at random from those that pass | 100% / 94% | 100% / 93% | 100% / 90% | 100% / 70% |

The filters (above the average, near the high) give about half of the lead, the ranking the rest. On the 750 the 3-6-9 score ranks worse than today's score: one random pick in three does as well.

### 4.10 Market state, seasons, funds

- **State, N, after tax (today / sell later / best mix no N100 / index):** bull 18/22/22/8; correction 4/7/11/4; bear 15/19/20/**22**; rebound 20/21/27/9. On the Nifty 500 all these rules trail the index after a bear market, when the most beaten stocks lead; on the 750 they led it (55/52/51/34, 14 months). Switching off in bad markets costs 1 to 4 points a year, because the turn is missed.
- **Months:** weakest January to March, best April to September against the index. April trails the plain list by 2% (t about 2) with every rule. Of five named seasons none is worth a rule.
- **Against NSE's momentum indices, before tax:** Nifty200 Momentum 30 since September 2020 made 15.6; the books on the Nifty 500 made 22.6 / 26.8 / 28.7 (today, sell later, best mix no N100). Midcap150 Momentum 50 since September 2022 made 15.7; on the Nifty 500 the books made
  **12.3 / 14.6** / 17.3, on the 750 22.3 / 23.5 / 25.7. Since then today's rules and sell later on the Nifty 500 did worse than an index that funds follow.

### 4.11 The practice book: which version earns most

Owner, 25 Dec: "Use best of all, in practice book to maximize return". Added to "sell later, no Nifty 100", % a year after tax, and in how many resampled histories it leads that book:

| Added | N | T | Midcap 150 | Smallcap 250 | Microcap 250 | Mean | Leads, N / T |
|---|---|---|---|---|---|---|---|
| Nothing | 21.7 | 24.7 | 21.5 | 23.6 | 34.5 | 25.2 | |
| **Last 5 days skipped (chosen)** | 22.2 | 25.3 | 23.4 | 23.5 | 36.7 | **26.2** | 72% / 85% |
| and no six-monthly reset | 21.9 | 25.4 | 23.3 | 23.1 | 36.9 | 26.1 | 55% / 82% |
| and no reset, kept to 120 | 22.7 | 25.6 | 23.7 | 24.0 | 36.3 | 26.5 | 80% / 71% |
| and 3-6-9 | 22.2 | 25.4 | 24.7 | 22.8 | 33.6 | 25.7 | 69% / 72% |
| and 3-6-9, no reset, kept to 120 | 23.1 | 25.7 | 22.7 | 24.0 | 32.7 | 25.6 | 85% / 66% |
| 3-6-9, no reset, 120, reviewed weekly | 23.4 | 26.8 | not run | not run | not run | | 92% / 88% |

The mark set before looking (more on N and T, and ahead in 90% of histories on both) was met by none. Skipping the last 5 days was taken all the same, as the owner asked for the most return: it is the only addition level or better on all five lists, the engine runs it already,
and one more rule on top (no reset, 120) adds 0.3, which is luck. The weekly one earned most and cannot be recorded: the record is monthly. Not changed again after 25 December.

## 5. The plan's verdicts, applied line by line

"Proven" needs a lead beyond the luck of the search; "better bet" needs all the other lines and earns a practice book only.

| Line | Sell later (against today) | Sell later, no N100 (against sell later) | Best mix, no N100 (against sell later) |
|---|---|---|---|
| Beyond the luck of the search (N: 3.3 once in 20; T: 3.2) | N t 3.4, just; **T t 0.9, no** | no | no |
| Ahead in 90% of histories, N / T | 100% yes / **82% no** | 97% / 91% yes | 99% yes / **81% no** |
| Ten halves of the stocks | ahead on 10 of 10 | ahead on 10 of 10 (21.7 against 19.7) | ahead on 9 of 10 |
| Not behind on the Microcap 250 | **34.5 against 35.7, no** (within luck) | the same book there, yes | **30.9 against 34.5, no** |
| Ahead of the equal list since 2022, before tax / after tax against the untaxed list | N yes / **no** (10.9 against 12.3); T yes | N yes / **just no** (11.9 against 12.3); T yes | yes |
| Ahead without ten best trades, at 0.6%, a day late | yes | yes | yes |
| Deepest fall no worse | yes | yes | yes |
| **Verdict** | not proven, and not a better bet by the plan's lines | closest to a better bet; found after the plan, by a small margin | not a better bet on the 750 or the Microcap 250 |

The halves are not a fresh test: these rules were put together with every stock in view. And the last three books were found on the same years they are judged on. How often the best rule set of half the time falls below the middle one later:
Nifty 500 12%, Smallcap 250 39%, Midcap 150 48%, Microcap 250 58%, **750 61%**. On the 750, the Midcap 150 and the Microcap 250 picking the winner of the past was worth nothing, so a new combination that wins on the 750 is not news. (The "yes" on the Microcap 250 in the middle column is by construction: that list has no Nifty 100 stock.)

## 6. Closed questions: do not run these again on this history

About 4,400 rule sets were read by S317 to S329, after about 5,000 in October to early December. Another winner from these years is luck. The figure is points a year; the full row is in the register.

| Question | Answer |
|---|---|
| Months and weights of the score | 72 mixes, then 2,000 sets: no difference that lasts. One month alone is bad (12% a year) |
| Skip the last 5 days | +4.0 when found, +1.6 on random lists, +0.1 to +0.2 in the full test. A practice book since December |
| Dividing by volatility | Keep it: without it -2.2 and deeper falls |
| Residual score and 14 published signals (trend clarity, seasonality, smooth climbs and others) | None passes. Same-month seasonality came nearest: +0.1 and +1.0 in the two eras, with a deeper fall |
| RSI, Bollinger, Supertrend, Stochastic, ADX, moving-average crosses, 27 indicators and 60 settings tuned for momentum | None. High RSI required: the higher the bar, the lower the return (23.6 to 17.3) |
| Distance from the high, to buy or to sell (10, 20, 25, 30%) | Flat |
| All-time high in place of the one-year high, both within 20%, to buy and to keep (S410, 1 Jan 2027) | Nifty 500: +1.7 a year since 1999, +1.0 since 2010 (t 1.0, 0.7), ahead on all five review days and after tax: not proven. Behind on five of six other lists; Microcap 250 -11.0, behind in all five years (t -2.8), and those 250 are in our live 750. One-year high kept |
| Price stops at 15% | -2.0 to -2.8 |
| Selling the day a rule breaks | -1.1 to -2.0 with cash until the review. With the place filled at once: +0.2 on N, +5.0 on T in one test, nothing in the full one; a lead, not closed |
| Weekly, two-weekly, quarterly | Weekly +0.4 (t 0.7), quarterly slightly worse |
| Market timing: 200-day line, breadth, volatility target, Kelly, brakes | -0.5 to -3.9 by list, about 2,900 combinations in November and the full test |
| Sector caps, strong sectors only, scores within the sector, sector books | Under half a point; sector books 11 to 14% |
| 10 to 50 stocks | Flat from 20 to 30; fewer adds risk, more adds nothing |
| Equal weights each month, pyramiding, more in calmer stocks | A tenth of a point; none; risk only |
| Dips, losers, value, quality, low volatility | None beats momentum. Gold as a fifth: 2 points less a year, a fall of 27% for 33% |
| Stocks that slip out and come back | 23.0% in the next year against 26.3% for new names |
| Results days | A bad reaction is followed by a weak month (t -5.4), worth 0.4 a year in a book of 20 |
| Earnings momentum **by the price's move around the result, the only measure tried** (S360, 1 Jan 2027; rule fixed first): the weaker half of the list dropped, neither bought nor kept | **Does not pass.** Nifty 500 after costs: +2.0 a year in 2010-18, **-2.9 in 2019-26**, -0.3 over all; beats 903 of 1,000 random halves, 950 asked. Kept from buying only, looked at and not the test: +2.8 over all, +1.3 over five review days, no better than a random half in 2010-18: only months to come can settle it. [Result](archive/S360_EARNINGS_MOMENTUM_RESULT_2027-01-01.md). **SUE, the surprise in profit itself: tried on three quarters only, no verdict; open, S465** |

**Open, and worth something only when it comes:** the months from January 2027, another country's list, dated company profits, surveillance lists, pledges, India VIX.

## 7. How sound is the data?

Owner, 25 Dec: "how good per month or year our historical data is ? ... Else we will be doing wrong test on wrong data". Checked the same day on the exact files the tests read. Year by year, list by list: [S329_DATA_HISTORY](archive/S329_DATA_HISTORY_2026-12-25.md).

**Good enough for these tests: no hole found changes the order of the books.**

| | Nifty 500, 2010-26 | 750, 2021-26 |
|---|---|---|
| Trading days missing | 0 (all 21 weekend sessions are in) | 0 |
| Members a day | 500 or 501, leavers included; none without a price | 750 to 752 |
| Member prices missing | 143 of 2.1 million (0.007%); worst year 2013, 80; 174 of 205 months have none | 86 of 960,000 (0.009%); 54 of 63 months have none |
| One-day moves over 25% | 126, every one the same in NSE's raw closes: none made by a wrong split or bonus | not counted apart |
| Splits, bonuses, rights, demergers | 666 on members; none leaves a jump of over 20% on its day; 31 are priced by the day's own fall | |
| Name changes | 195 of 1,383 stocks had more than one ticker, all joined; five restructured companies stay as two lines, none held at the break | |
| March and September changes of the list | all found | all found |
| Trades whose return matches NSE's raw closes within a point | 99.5% of 17,725 | 99.8% of 6,471 |
| Outside check, all members equally | NSE's Nifty500 Equal Weight since June 2024: 0.9999 a day, years within 0.4 points; Nifty 100 and 50 Equal Weight since 2013 and 2017: 0.999 | |

**Without every doubtful stock** (a gap, a big move, a hand-made correction, a rename, under a year of prices, a corporate action) the Nifty 500 gives 16.4 / 19.7 / 21.3 for today, sell later and the best mix without the Nifty 100, against 16.5 / 19.4 / 21.7 when as many random stocks are barred: the doubt is worth nothing.
On the 750 it gives 15.3 / 18.5 / 21.0 against 21.2 / 22.8 / 23.1: stocks that split or gave a bonus rose more, in NSE's raw closes too. It is not a fault, but it shows how few stocks made that list's return.

**What is really weak, largest first:**

1. The 750 and Microcap 250 lists begin in late 2021; NSE publishes none before. Five years, one bull market and one bad year.
2. Dividends under 10% of the price are left out of the books and of the index.
3. Industries are today's labels, not each day's. They touch only the limit of 8 per industry and the sector tables.
4. A company taken over while held counts at half its last price, which is too harsh: up to 0.2 a year.

**Not checked:** an outside list for each date of the Midcap, Smallcap, Microcap and 750; an outside equal-weight index for the Nifty 500 before June 2024; each of the 1,488 factors of trades with an action while held, one by one.

## 8. What we said and had to correct

- After-tax figures before 25 December were about a point too high: part-sales were not taxed. The 750 was first run with 30 stocks; the book holds 20.
- "The best mix passes every line of section 7" was too strong: one line cannot be judged, and on the 750 it fails the first (55%).
- "Every other level is under half a point" was wrong for one: selling below the 100-day average adds 1.1 (t 1.8), between the 50 and the 200.
- "Rank 90 alone adds nothing" is true alone and misleading: with the 200-day average it makes the gain (§4.6).
- The lead of "sell later" shrank with better testing: +5.6, then 3 to 4, then 3.3 after tax on the Nifty 500, 1.4 on the 750. The first is before tax. Expect 1 to 2: a judgement, not a result.
- Fifteen more are in the register.

## 9. To run something again

`scripts/research/full_test.py` is the account (`simulate`), `full_report.py` the reports, with the commands in their first lines; prices from the read-only store (`docs/DATA_CATALOGUE.md`). A new idea needs, before any run: this page searched for it, the question and the
pass mark written down, all five lists, five review days, 2010-17 and 2018-26 apart, tax with part-sales, and a comparison with "sell later", not only with today's rules.
