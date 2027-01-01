# Indices page, seen by a fund manager

Prices to 24 December 2026. I run other people's money, so I ask first: can it be bought, can it be sold on a bad day, what does it really give, and how long will I sit behind the market. "Fund" here means an index fund traded on the exchange. I did not open the other three lists.

**About histories.** Our file takes each index from the exchange's own daily list, so each one starts when the exchange began to publish it day by day (the oldest on 21 Feb 2012, when our file starts). No worked-out past is in it. Every "since launch" below is therefore a real record, not a made one.

## 1. Shall I buy the index that did best last year?

1. **Question.** "Healthcare made 38%. Is that the fund to buy?"
2. **Today.** Best of 120 indices over the past year: pharma +38%, small and middle healthcare +36%. Worst: railways -28%, IT -19%. The Nifty 500: -0.8%.
3. **Normal.** Each December since 2013, take the five best style, theme and sector indices of the year. **The year after, they beat the Nifty 500 in 4 of 13 years; middle result 5 points behind.** Only 0.5 of the five stayed in the top five on average. The five worst did no better: ahead in 6 of 13. It is not even in time: 0 of the first 7 years, 4 of the last 6 (2020, 2022, 2023, 2025). Taking the best three or ten, or leaving out sectors, gives 4 to 7 of 13. So: no rule either way, and nothing to pay for.
4. **Does not tell.** 13 years. The five best are often cousins (three healthcare indices this year), so it is fewer than five bets. No dividends.
5. **Show.** One pair of bars per year: the five best, and what they did the year after, against the 500. Touch gives their names. Once a year.
6. **Sure: 88.** `indices/all_nse_indices_history`, `index_groups`: 23 indices in 2013, 92 in 2025.

## 2. Do the style indices (momentum, quality, value, low volatility) earn more?

1. **Question.** "The leaflet says this index beat the market for years. Did it for people who really bought it?"
2. **Answer, only from the day each one was first published.** Of 31 style indices with three years or more of real record, **13 beat the Nifty 500; the middle one was 0.2 points a year behind.** With dividends (yields as printed): 15 of 31, level.

| A year, since launch | Index | Nifty 500 | Launch |
|---|---|---|---|
| Alpha 50 | +19.5% | +12.6% | Nov 2012 |
| Value 50 (of the 500) | +17.4% | +13.3% | Oct 2018 |
| Midcap 150 Momentum 50 | +16.2% | +10.4% | Aug 2022 |
| Momentum 30 (of the 200) | +15.5% | +15.5% | Aug 2020 |
| Low Volatility 30 (of the 100) | +11.2% | +12.1% | July 2016 |
| Quality 30 (of the 200) | +9.0% | +11.3% | Apr 2018 |
| High Beta 50 | +7.6% | +12.6% | Nov 2012 |

3. **Normal.** In their first year in public 63% of 41 style indices were ahead; in the second 39%, in the third 36%. 57 of all 147 share indices were first published in the last three years: most have no record worth reading.
4. **Does not tell.** One long rise; launches bunch, so few separate periods. We do not hold the worked-out past the leaflets show, so we cannot set the two side by side. Closed indices may be missing.
5. **Show.** A sorted strip of 31 dots, points a year against the 500, launch year on touch. Monthly.
6. **Sure: 88.** As item 1; starts read from the exchange's own daily list.

## 3. How long may a good index trail before I lose patience?

1. **Question.** "I bought the momentum fund and it lags. Is it broken?"
2. **Today, against the Nifty 500.** Momentum 30 has not made a new best lead since June 2024: 31 months, 22% behind it. Quality 30: 80 months, 29% behind. Low Volatility 30: 80 months, 17%. Value 50: 13%.
3. **Normal.** This is what each has cost before: Value 50 fell 39% behind its best lead and needed 56 months to come back, and it is one of the best of them since launch. Alpha 50: 30% behind, 29 months. Equal-weight Nifty 50: 15% behind, 104 months. **Each of the 27 style indices with five years of record has once gone 29 months or longer without a new best lead.** The index that pays most is the one hardest to keep.
4. **Does not tell.** Whether a lag ends. Quality has been late for almost seven years and nobody can say it will turn.
5. **Show.** One line per style, hanging below its own best lead (as the Dashboard draws strong shares). Touch: date, points behind, months. Daily values from launch.
6. **Sure: 90.** Same file.

## 4. Which of these can I really buy, and sell again?

1. **Question.** "The exchange lists dozens. Which ones are more than a name?"
2. **Today.** Of 147 share indices, **65 have a fund on the exchange that follows them; for 37 the funds together trade Rs 1 crore a day or more, for 12 Rs 10 crore or more** (average of 21 sessions). Nifty 50 alone: Rs 250 crore in 18 funds (a few of them may follow its near twin of the other exchange). Then Bank 64, IT 63, government banks 46, Next 50 36, Smallcap 250 31, Midcap 150 26, Defence 23, private banks 20, Pharma 16. Momentum 30: 3.5. Quality 30: 0.3. The Nifty 500 itself: 2.4.
3. **Normal.** Not known by year; funds are new. Of the 147 funds matched, about 24 trade under Rs 10 lakh a day.
4. **Does not tell.** Funds bought from the fund house (not on the exchange) are not in our files and are the larger door for most people. 82 funds are too young to match, so the true count is higher.
5. **Show.** A mark beside each index's name: a fund trades easily, thinly, none found. Monthly.
6. **Sure: 80.** Funds matched by their weekly moves over two years (link above 0.97), not by their papers. `raw_daily_2010_on`, fund splits undone.

## 5. On a bad day, does the fund give me the index's price?

1. **Question.** "If I sell in a crash, do I get what the index says?"
2. **Today.** Yes: the usual gap at the close is 0.1%, for large and small funds alike.
3. **Normal.** It opens when everybody runs. On the ten worst days since 2021 (4 June 2024 apart) about one fund in seven closed over 1% away from its index, the busy ones too. **On 4 June 2024 the gap was over 3% in more than half of the funds**: the Next 50 fund closed 8.6% too high, and whoever bought it lost 3.8% the next day while the index rose 4.4%. In March 2020 the largest Nifty 50 fund was up to 5.8% too high; small ones ranged from 8% too low to 33% too high. In these two crashes the price was more often too high than too low: bad for the buyer.
4. **Does not tell.** Closing prices only; the gap inside the day was wider. Fund and index may close at slightly different moments. Our measure is the fund against its own usual ratio, not its published value.
5. **Show.** One sentence, and the four worst days as a small table. Rare: a reference fact.
6. **Sure: 80.** `raw_daily_2010_on` against the index file, 147 funds.

## 6. Which index should I measure my own shares against?

1. **Question.** "I beat the Nifty 50. Am I good?"
2. **Answer.** Only if your companies are that size. Lists of 15 shares picked at random, held a year, 39 starts since April 2016:

| Your companies are mostly | Measured with the Nifty 50, a usual list misses by | With the index of its own size | Ahead of the Nifty 50 by luck alone |
|---|---|---|---|
| among the 100 largest | 6 points | 5 (Nifty 500) | 50% of lists |
| middle-sized | 9 | 7 (Midcap 150) | 61% |
| small | **15** | **8** (Smallcap 250) | 56% |
| micro (since Oct 2021) | 16 | 10 (Smallcap 250; its own not tried) | **71%** |

3. **Normal.** With small companies the start decides, not the skill: against the Nifty 50 the middle random list was anywhere from 34 points behind to 56 ahead.
4. **Does not tell.** Equal money in each share, no trading, no dividends. Starts overlap.
5. **Show.** Four rows; the reader taps his size and gets the index to use. Never changes much: yearly.
6. **Sure: 87.** `adjusted_close_2008_on`, dated size lists, 200 lists a start.

## 7. What does the index leave out?

1. **Question.** "My fund did better than the index on the page. Why?"
2. **Answer.** The indices here count prices only; the fund also keeps the dividends. Over ten years the Nifty 50 index became 3.2 times, the fund on it 3.5 times: **1.2 points a year.** Next 50: 0.8. Government companies (CPSE): **3.4 points a year**, 2.7 times against 3.6. Bank: 0.3. Newer style funds give almost nothing on top: Momentum 30 0.2, Alpha Low Volatility 0.3 (three years), Alpha 50 minus 1.2 (one year): costs of constant trading eat the dividends.
3. **Normal.** So an index of high payers always looks worse on a price page than it was. Any ranking of indices by price is unfair by up to three points a year.
4. **Does not tell.** Fee and dividends cannot be told apart. A few funds, one country.
5. **Show.** One sentence under every table of index results; the pair "index, fund" for the few with ten years.
6. **Sure: 85.** Fund prices against index levels, matched as in item 4.

## 8. How far can each one fall, and how long did it take to come back?

1. **Question.** "Which of these would have hurt least?"
2. **Today.** Below their highs: Nifty 50 -4%, Midcap 150 -5%, Low Volatility 30 -6%, Quality 30 -16%, Momentum 30 -21%.
3. **Normal.**

| | Worst fall | Longest wait for a new high | Jan 2018 to Mar 2020 | Sept 2024 to Feb 2025 |
|---|---|---|---|---|
| Low Volatility 30 | -31% | 27 months, open | -24% | -17% |
| Nifty 50 | -38% | 24 | -29% | -16% |
| Nifty 500 | -38% | 27, open | -36% | -19% |
| Midcap 150 | -44% | 35 | -44% | -21% |
| Value 50 | -54% | 22 | not born | -21% |
| Momentum 30 | -32% (never met 2020) | 27, open | not born | **-29%** |
| Smallcap 250 | -61% | 40 | -60% | -25% |
| High Beta 50 | -71% | 66 | | |

   Low volatility kept its promise once, in 2018-20. In 2022, 2025 and 2026 it fell as much as the Nifty 50.
4. **Does not tell.** One deep fall in the record. **An index born after 2020 shows a mild worst: that is luck of birth, and must be said beside it.**
5. **Show.** Bars of worst fall with the birth year printed; touch draws the line. Monthly.
6. **Sure: 92.** Same index file.

## 9. Am I buying the same thing twice?

1. **Question.** "I own a Nifty 50, a Nifty 100 and a low-volatility fund. Am I spread out?"
2. **Answer.** Hardly. A usual year puts the Nifty 100 2.7 points from the Nifty 500, the Nifty 200 1.1, the Nifty 50 3.7, Low Volatility 30 3.9. Of 93 indices with a long enough record 11 usually stay within 3 points. What really differs: Pharma 13 points, IT 18, Value 50 16, Alpha 50 13, Smallcap 250 12.
   Midcap 150 and Next 50 move almost as one (link 0.94 by week), Midcap and Smallcap too (0.94).
3. **Normal.** Half of 108 indices have a link of 0.90 or more with the Nifty 500. In a market fall the rest join in (item 8).
4. **Does not tell.** Which companies they share: we hold member lists by size only, none for styles.
5. **Show.** One row of dots: usual yearly distance from the Nifty 500. Tap two, read how far apart they usually end. Yearly.
6. **Sure: 88.** Same file, year-long gaps read each quarter since 2017.

## 10. My share was put in, or thrown out. Is that news for me?

1. **Question.** "It joined the Nifty 50. Will the funds push it up?"
2. **Answer.** The good part came before. Joiners of the Nifty 50 had beaten it by 31 points in the year **before**; the year after, the middle one trailed by 3. Those thrown out had lost 28 points before; after, the middle one was 2 ahead. In the Nifty 500, joiners trailed by 6 points in the next year and leavers by 10, when a usual member trails by about 8: no difference to act on.
3. **Normal.** About 2 changes a year in the Nifty 50, 56 in the Nifty 500, 65 in the Smallcap 250.
4. **Does not tell.** Counted from the day of the change, not of the news, which comes weeks earlier. 45 cases for the Nifty 50. Leavers that stopped trading are left out, so theirs looks better than it was.
5. **Show.** One sentence and four small bars; the next changes when announced. Twice a year.
6. **Sure: 82.** `index_membership_history`, 52 joiners and 52 leavers since April 2010; 901 each for the 500.

---

## A reader would ask; our data cannot answer

- What a fund costs a year, how large it is, and who runs it.
- The index with dividends: only through the few funds on the exchange.
- What stands in a style or theme index and how heavy the largest share is: no weights, no member lists outside the size indices.
- The worked-out past before launch, to show how much rosier it was.
- What anyone paid through a fund house; tax.

## Tried, and failed or too weak

- **"A new index always disappoints after launch."** Not so: of 82 launched since mid 2012, 60% beat the Nifty 500 in the first year and 62% over three. Only the style ones faded (item 2).
- **"Buy last year's worst."** Ahead in 6 of 13 years.
- **Price for profit as a guide between indices.** Next 50 costs 17.4 times profit, lower on 1% of days since April 2021 (usual 22.9); Quality 30 25.6 (usual 29.0); Defence 59.7 (usual 48.1). Under six years, one cycle: a line in the table, not an answer. The Smallcap figure is lifted by loss-makers.
- **"Equal weight is better."** Nifty 50 Equal Weight: level with the Nifty 500 since April 2017.

## Not checked

- Fund names and their stated index against the funds' own papers.
- Launch days against the exchange's notices: I took the first day in its daily list.
- Whether the printed dividend yields are right (their way of counting jumped in October 2026).
- Fund splits: undone where a price fell or rose by a whole-number step (49 cases), not against notices.
