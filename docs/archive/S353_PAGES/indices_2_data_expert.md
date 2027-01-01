# Indices: what our data can answer (market data expert, 29 December 2026)

Prices to 24 December 2026. **Every index line we hold begins on the first day the exchange published that index in its daily file, so everything after launch is real and the worked-out past is not in our file at all.** (For 31 old indices the file itself begins on 21 Feb 2012, later than their launch.) Working files: `i*.py`, `idx_*.parquet`, `after_launch.csv`.

---

## 1. Do the clever indices beat the plain one, once they are live?

1. **Question.** "Momentum, quality, value, low volatility: the brochure shows twenty wonderful years. Did it go on after launch?"
2. **Today.** 24 style indices launched since 2012 have five years or more of live record. With dividends added, **12 are ahead of the Nifty 500 and 12 behind; the middle one is level (0.0 points a year). Only 4 are ahead by more than 1 point a year**: Alpha 50 (+6.4 a year over 14 years), Nifty500 Value 50 (+7.9 over 8), Midcap Liquid 15 (+4.3 over 12.6), and the four-style mix of 30 (+3.0 over 9.4). Behind: High Beta 50 (-5.2), Midcap150 Quality 50 (-3.0), Quality 30 (-1.7), Quality Low Volatility 30 (-1.3). Momentum 30: level (-0.1 over 6.3 years).
3. **Normal.** After one year 15 of 41 were behind, after two 20 of 38, after three 10 of 28, after five 10 of 24: close to a coin.
4. **Does not tell.** Indices the exchange closed are not in our file, so even this is flattered. The 24 overlap heavily: they are perhaps five or six separate ideas, over one long rise. Before fund costs.
5. **Show.** One mark per index: points a year ahead or behind since its own launch, launch date on the mark; touch for start, worst fall and dividends. Changes monthly at most.
6. **Sure: 90.** `all_nse_indices_history` + `recent`; dividends from the exchange's own daily yield (its counting changed several times: worth up to about half a point a year).

## 2. Should I buy last year's best index?

1. **Question.** "This index was the winner last year. Is it the one to buy?"
2. **Today.** The leaders of the past year are Pharma (+38%), Mid and Small Healthcare (+36%) and Healthcare (+29%); the laggards Railways PSU (-28%), IT (-19%) and FMCG (-14%). 56 of 121 indices are up over the year, 62 beat the Nifty 500 (-0.8%), 58 are within 5% of their year high.
3. **Normal.** 13 separate years since 2014, only indices already live at the time, dividends in. Buying the three best style indices of one year: ahead of the Nifty 500 in 6 of the next 13 years; the three **worst**: in 9 of 13. Among sectors: best three ahead in 5, worst three in 6. The order of one year says nothing about the next (link -0.06 for styles, -0.01 for sectors, 0.01 for all). The single best sector: +23 in one year, -32 in another.
4. **Does not tell.** Thirteen years are few. Whole years only: shares that rose for some months do tend to go on for a while, which this does not test.
5. **Show.** For each year the winner and what it did next, side by side. Changes once a year.
6. **Sure: 88.** `idx_tr.parquet` (closes and yields since 2012).

## 3. Which index should I measure my own shares against?

1. **Question.** "I hold twenty shares. Which index is the fair one?"
2. **Answer.** The one that holds companies of the same size, not the famous one. We drew 20 shares at random, 300 times a year for ten years (Dec 2016 to Dec 2026). For 20 small companies the result was 20 points a year away from the Nifty 50 in the middle case, 15 from the Nifty 500, 8 from the Smallcap 250.
   With the wrong index, skill cannot be told from size: 20 random small shares beat the Nifty 50 in 99 draws of 100 in 2017, in none in 2018 or 2019, and in all in 2021. Against their own index they win about 4 times in 10 (from 20 to 79 in 100, by year).
3. **Normal.** 20 random shares lose to their own index somewhat more often than they win (large 52% ahead, middle 35%, small 41%): a few big winners carry an index, and most draws miss them. The leftover gap, 5 to 8 points a year either way, is plain luck.
4. **Does not tell.** Equal amounts in each share, no costs, prices only.
5. **Show.** Pick the size of your companies, get the index to use and the "luck band" around it. Changes once a year.
6. **Sure: 88.** Dated members, long price file, shares that stopped trading kept at their last price.

## 4. If I buy the index fund, do I get the index?

1. **Question.** "There is a fund for everything. How much is lost on the way, and can I sell it again?"
2. **Today.** We matched 144 exchange-traded funds to 63 indices by how they move. Over the last year the middle fund trailed its index (with dividends) by 0.63 points; over three years by 0.75 a year. By kind, over a year: broad 0.4, sector 0.8, theme 0.7, style 0.9. The oldest Nifty 50 fund lost only 0.2 a year over five years.
   **Trading is the real problem:** 90 of the 144 change hands for less than Rs 1 crore on a usual day, 28 for less than Rs 10 lakh; only nine indices have a fund that trades above Rs 10 crore. On its worst day of the year the middle thin fund closed 1.6% away from its index's move.
3. **Normal.** Broad cheapest, style and theme dearest: a style index must win by about a point a year before its buyer gains anything. Beside item 1: only 4 of 24 did.
4. **Does not tell.** Fees themselves, and ordinary index funds bought from the fund house (not traded, not held). A fund's close can differ from what it owns.
5. **Show.** Table: index, busiest fund's daily trading, points lost a year. Touch a row for one, three and five years. Changes monthly.
6. **Sure: 80.** `raw_daily_2010_on` (38 fund splits undone), index closes and yields. Matching is by movement (0.97 or closer), not by name: check each name before printing it.

## 5. Is the figure I compare with complete?

1. **Question.** "My app says the Nifty 50 rose so much. Is that what I would have earned?"
2. **Answer.** No: the index on screen leaves dividends out. Since Feb 2012 the Nifty 50 rose to 4.5 times by price and to 5.5 times with dividends (10.7% against 12.1% a year). Nifty 500: 5.3 and 6.4 times.
   It changes who won: public-sector companies (PSE index) 3.0 times by price, **5.4 with dividends**, level with the Nifty 50; Dividend Opportunities 50: 3.6 against 5.7; Metal 3.4 against 5.3; Realty only 3.1 against 3.4.
3. **Normal.** 1.2 to 1.3 points a year for the broad indices, 3 to 4 for public-sector, metal and dividend indices, half a point for realty.
4. **Does not tell.** Tax on dividends. We hold the daily yield, not the exchange's own with-dividends index, so the second figure is our sum.
5. **Show.** A switch "with dividends" on every line and table; default on for anything over a year. Changes nothing daily.
6. **Sure: 85.** Cross-check: the oldest Nifty 50 fund, which keeps its dividends, beat the price index by 1.2 a year over five years, as our sum says it should.

## 6. What is really inside?

1. **Question.** "Fifty companies: am I spread out?"
2. **Today (our estimate).** Nifty 50: ten companies are about 53% of it, nine make half; HDFC Bank about 11%, ICICI Bank 10%, Reliance 7%. Financial companies are about 38%. Nifty 500: ten are 29%, 36 make half, financials 32%. Midcap 150: ten are 21%. Smallcap 250: ten are 14%, 60 make half. So the Nifty 500 fund is still mostly the Nifty 50.
3. **Normal.** Not known by date for the index's own weights; by full company value the top ten of the 500 are near their lowest since 2010 (Market has it).
4. **Does not tell.** We do not hold the exchange's weights. We take each company's value less the founders' stake; other locked shares are missed, so single weights can be off by a point.
5. **Show.** One bar of fifty slices by size, touch for name and weight. Changes monthly.
6. **Sure: 80.** Check: with these weights the Nifty 50 should have risen 11.5% from 30 Sept to 24 Dec and really rose 11.8%; Nifty 500 6.9% against 7.2%; Smallcap 250 0.4% and 0.4%. By full value it would have been 9.5% and 4.9%: do not use full value for an index.

## 7. How far can each index fall, and how long until it is whole?

1. **Question.** "If I am unlucky with the day I buy, how bad does this one get?"
2. **Answer (live record since 2012, price only).**

| Index | Worst fall | From high to whole again | In the 2024-26 dip |
|---|---|---|---|
| Nifty 50 | -38% | 10 months | -16% |
| Nifty 500 | -38% | 10 months | -19% |
| Next 50 | -42% | 35 months | -27% |
| Midcap 100 | -49% | 36 months | -21% |
| Smallcap 100 | -65% | 41 months | -25% |
| Low Volatility 50 | -29% | 6 months | -17% |
| Quality 30 | -34% | 26 months | -21% |
| Alpha 50 | -41% | 30 months | -31% |
| Value 50 | -54% | 22 months | -23% |
| Public-sector (PSE) | -55% | 48 months | -29% |
| High Beta 50 | -71% | 66 months | -28% |

   All bottomed on 23 or 24 March 2020, but the smaller and wilder ones had been falling since January 2018. Now: Nifty 50 4.0% below its high (of 2 Jan 2026), Next 50 8.0%, Smallcap 250 4.0%.
3. **Normal.** The order holds in each of the four dips since 2018 with few exceptions: wild and small fall furthest, low volatility least.
4. **Does not tell.** One great crash. None of these was live in our file in 2008, when the Nifty 500 lost 64%: every figure here is too kind.
5. **Show.** One hanging bar per index, its depth, with months as the label; touch for the dates. Changes only in a crash.
6. **Sure: 90.** `all_nse_indices_history` + `recent`.

## 8. Do I own the same thing twice?

1. **Question.** "I have a Nifty 50 fund and a Nifty 500 fund. Is that spreading?"
2. **Answer.** Hardly: the fifty are about 55% of the Nifty 500 (our estimate). By week the two have moved together at 0.955 (1 is identical) over three years; the Total Market and the Nifty 500 at 0.999, never more than 1.0 point apart in four full years. The two ESG indices of the hundred largest, plain and "enhanced", are one index in all but name (1.000). Of 111 indices with two years of life, 52 pairs move together above 0.98.
   What does differ: Nifty 50 against 500, middle gap 4.5 points a year since 2013, the 50 behind by 1.8 on average; equal amounts in each of the fifty, ahead of the Nifty 50 by 3.2 a year in 8 years (up to 10 in one year).
3. **Normal.** Broad ones are near copies; IT (0.43 with the Nifty 500) and pharma (0.61) are the ones that really move on their own.
4. **Does not tell.** Moving together is not the same result: small yearly gaps add up.
5. **Show.** Pick two indices, get one sentence, "how alike", and both lines from the same day. Monthly.
6. **Sure: 88** (the 55%: 80).

## 9. Are companies that join the index good buys?

1. **Question.** "A share has just been taken into the Nifty 50. Should I buy it?"
2. **Answer.** The gain comes before. 52 joiners of the Nifty 50 since 2010 (33 dates): the middle one had beaten the Nifty 500 by 28 points in the year **before** joining, and trailed it by 4 in the year after. The usual member trails by 3, so joining added nothing. Of the 52 removed: 27 points behind before, 1 behind after.
3. **Normal.** The same in every size: Nifty 500 joiners +25 before, -7 after (901 names, 133 dates); leavers -21 before, -10 after. The swap is one to six companies a year in the Nifty 50, about 11 in the Next 50, 30 in the Midcap 150, 50 to 60 in the 500.
4. **Does not tell.** Nothing on the days between announcement and change: we hold the change date only. The middle company, not the average: a few joiners did very well.
5. **Show.** Two bars, before and after, for joiners and leavers. Changes twice a year.
6. **Sure: 88.** `index_membership_history`, long price file; companies that stopped trading kept at their last price.

## 10. Why are there so many new indices?

1. **Question.** "New index funds appear every month. Is a new one a good sign?"
2. **Today.** Of the 78 style and theme indices that started after early 2012, 35 arrived in the last three years: **19 in 2024, the year the market stopped at its high (26 Sept 2024)**, against one to six in every other year before. Of those 19, 12 have trailed the Nifty 500 since; the middle one by 1.3 points a year.
3. **Normal.** Over all launches: 31 of 70 were behind after one year, 31 of 62 after two, 15 of 33 after five. A new index is neither better nor worse than a coin.
4. **Does not tell.** Its shining past before launch is worked out backwards; we do not hold it, so we cannot show how much of the shine was lost.
5. **Show.** Bars of launches a year under the Nifty 500 line. Changes a few times a year.
6. **Sure: 85.** First day in the exchange's daily file taken as the launch; a public notice may be some days earlier. Closed indices are not held.

---

## A reader would ask; our data cannot answer

- The worked-out past before launch, so not "how much did it lose once it was real".
- Any index the exchange has closed or replaced: only those alive today are in the file.
- The exchange's own with-dividends levels, member lists and weights (we hold members for seven size indices only).
- Fund fees, fund size, and funds bought straight from the fund house.
- How any of these did in 2008, except the Nifty 50 and Nifty 500 (price since 1999).

## Tried, and failed or too weak

- **"Buy what the index buys":** joiners do no better than others afterwards (item 9).
- **"Buy the worst index of last year":** style losers led in 9 of 13 years, sector losers in 6: not a rule.
- **Cheap or dear by style index:** Value 20 (14.6 against 17.5), Low Volatility 50 (23.3 against 28.6) and Dividend 50 (12.3 against 15.1) are all near their lowest since April 2021, but so is the Nifty 50 they are drawn from. No separate message.
- **Matching funds to the Nifty 1000 or its equal-weight twin:** 28 days of life match anything; left out.

## Not checked

- Launch days against the exchange's notices; we take the first day in its daily file.
- Fund names against what they track (matched by movement only).
- The daily dividend yield against dividends really paid: it jumped with counting on 9 Oct 2026 and earlier. The three oldest style results that lean on it most are Value 50, PSE and Dividend Opportunities.
- Days between the announcement of a member change and the change.
