# Indices page: patterns, and what is only noise (market data scientist, 29 December 2026)

Closes of 24 December 2026. Levels are price levels: no dividends, no fund costs. "The 500" is the Nifty 500.
**A gift in our file:** each index starts on the first day the exchange printed it in its daily list, not at its paper "history". So all counts below are after publication. 31 indices were already there on 21 February 2012, our first day. **A hole:** every index in the file is alive today; those the exchange dropped are missing, so the averages flatter.

## 1. The clever indices (momentum, quality, value, low volatility): do they beat the plain market?

- **Answer:** fewer than half did. Of 27 style indices with five years or more in public, 10 were ahead of the 500 a year on average, 17 level or behind. The middle one was about 0.2 points a year behind.
- **Best and worst (a year, against the 500 over the same days):** Alpha 50 +6.8 points (since Nov 2012), Midcap Liquid 15 +4.3, Value 50 +4.2 (since Oct 2018); High Beta 50 -5.0, Liquid 15 -3.8, Midcap150 Quality 50 -3.2. Momentum 30: exactly level since August 2020. The three quality indices of large and mid companies were all behind, by 2 to 3 points.
- **Luck?** Only Alpha 50's lead is larger than chance would usually give a single index, and with 27 tries about one such is expected by luck.
- **What it does not tell:** dropped indices are missing; before costs; each index has its own start.
- **How to show:** one row per index, a bar left or right of the 500, with the date it was first printed. Touch: its years, its worst fall. Changes slowly, monthly.
- **Sure:** 90. `all_nse_indices_history` + `recent`.

## 2. This index did best last year. Shall I buy it?

- **Answer:** the past says nothing. Each 24 December since 2013, the five indices that had gained most in the year were ahead of the 500 in the next year in 5 of 13 (middle case -3.6 points). The five that had gained least: 4 of 13. By three-year gain: 6 of 11.
- **Link between one year's order and the next:** near zero (-0.03 to 2019, +0.04 since; three-year order 0.05 and 0.05). Some years it is strongly the same (2019, 2024), some strongly the opposite (2016, 2018).
- **What it does not tell:** 13 separate years; all prices, no costs; the number of indices grew from 31 to 111.
- **How to show:** one sentence, and 13 pairs of small bars (top five, bottom five, next year). Yearly.
- **Sure:** 90. Same files.

## 3. A new index is out, with a fund on it. Is it late?

- **Answer:** no better and no worse than the market, once it is public. Of 82 new style, theme and sector indices first printed since March 2012, 49 beat the 500 in their first year (middle +1.4 points); over two years 38 of 72; over five years 18 of 38 (middle -0.1 a year).
- **By kind over five years:** style 11 of 24, theme 4 of 9, sector 3 of 5. **Halves:** started before 2020: 13 of 27; since: 5 of 11.
- **What it does not tell:** how good the made-up years before the launch looked: we do not hold them. That gap is the point: judge an index only from its first public day.
- **How to show:** on every index's line, a mark at its first public day and nothing before it. The count as one sentence. Quarterly.
- **Sure:** 85. Same files.

## 4. My shares against the index: am I good, or was it the year?

- **Answer:** mostly the year. Take 20 of the 500 blindly, equal money, for a year: against the Nifty 500, 97 of 100 such baskets won in 2023 and 1 of 100 won in 2018 and in 2019. This year (24 December to 24 December) 53 of 100 won against the 500 and 66 against the Nifty 50.
- **The fairer yardstick:** the average share of the 500. Against it blind baskets win 43 to 50 of 100 in **every** one of 16 years. In public it exists as the Nifty 500 Equal Weight index, printed only since June 2024: +0.9% over the past year against -0.8% for the 500.
- **How much is luck:** 8 blind baskets in 10 end within about 11 points of their middle. A lead or lag of that size in one year proves nothing.
- **Both halves:** same pattern (2011-18: from 1 to 92 of 100; since 2019: 1 to 97).
- **What it does not tell:** no dividends or costs; members at each start; equal money, held a year.
- **How to show:** the reader types his result for a year; the page places it among 100 blind baskets of that year. 16 thin strips, one a year. Yearly; the current one weekly.
- **Sure:** 92. Long price file, dated members of the 500, `nifty500_nifty50_1999_on`.

## 5. How long can an index stay behind the plain market?

- **Answer:** ten years and more. Months since the last best lead over the 500 (24 December 2026), and how far behind that lead:

| Index | Last ahead at its best | Months | Now behind that best |
|---|---|---|---|
| Nifty 50 | Sept 2013 | 159 | -19% |
| Quality 30 (of 100) | Feb 2016 | 130 | -25% |
| Next 50 | Jan 2018 | 108 | -9% |
| Low Volatility 50 | May 2020 | 79 | -18% |
| Value 20 (of the Nifty 50) | Feb 2023 | 46 | -19% |
| Momentum 30 | June 2024 | 31 | -22% |
| Alpha 50 | July 2024 | 29 | -11% |
| Value 50 (of the 500) | June 2026 | 7 | -13%, was once -39% |
| Midcap 150 | Aug 2026 | 4 | -6%, was once -19% |

- **What it does not tell:** price levels only: Low Volatility and Value pay a little more in dividends (Value 50 about 3 points a year more, so its true picture is better). What comes next.
- **How to show:** "index divided by the 500", daily line; touch gives the date and the lead. Slowly.
- **Sure:** 92. `all_nse_indices_history` + `recent`.

## 6. Low volatility, momentum, quality: does an index do what its name says?

- **Answer:** the quiet ones and the wild ones keep their word; that is the only trait that lasts. Low Volatility 50 swings about 0.85 as much as the 500 from day to day in both halves (now 0.86). In months when the 500 fell it lost 83% as much to June 2019 and 72% since; in months when it rose it gained 96% and 82% as much. It fell less in 7 of the 8 falls of 10% or more since 2015, and gained more in only 1 of the 5 long rises. In 14 years the result was level with the market (+0.6 points a year): quieter, not richer.
- **High Beta 50** swings 1.7 to 2 times as much, fell more in all 8 falls and still ended 5 points a year behind. **Momentum 30** took 135% of the falling months and 119% of the rising ones since 2020.
- **What does not last is the lead:** last month's, quarter's, half-year's or year's best three style indices were ahead of the 500 next time in 45 to 55 of 100 tries (161, 52, 25 and 11 separate tries): a coin.
- **What it does not tell:** Momentum 30 has only six years and two falls. No dividends.
- **How to show:** a field with two axes, "in falling months" and "in rising months", one dot per index. Touch: name, falls. Quarterly.
- **Sure:** 90. `all_nse_indices_history` + `recent`.

## 7. If I hold three index funds, do I hold three different things?

- **Answer:** probably not. Of 121 stock indices printed through the past year, 54 moved almost one for one with the 500 (link 0.9 or more, 1 = the same move); the middle one 0.89. 58 of them fit in one single group. Sorted that way, 121 names come down to about 35 different things, and about a dozen if you look only at how they differ from the market.
- **The most different now:** IT (0.33), property and infrastructure trusts (0.41), media and state-owned companies (0.54), medicines (0.56).
- **Always so:** 10 of 31 at 0.9 or more in 2013-15, 13 of 48 in 2016-18, 36 of 90 over the last three years. IT was the least linked in every one of these spans but one.
- **What it does not tell:** indices share companies; we did not count the overlap (members are held for eight broad ones only). Links rise in a fall.
- **How to show:** the reader picks two or three; one sentence answers: "these two move almost alike" or "these two differ", with the link behind it. Slowly, monthly.
- **Sure:** 85. Same files.

## 8. A company joins the index, another is thrown out. Which one should I have?

- **Answer:** neither. In the year **before** joining the Nifty 500 a company had beaten the index by 27 points in the middle case; one thrown out had trailed by 24. In the year **after**, both trailed: joiners by 8 points, leavers by 10. 41 of 100 of each beat the index, which is about what any company does.
- **Both halves:** joiners -10 and -7, leavers -10 and -10. By year of the change, leavers did better in 8 of 16 years. For the Nifty 50 (52 joiners, 51 leavers): -4 and -3.
- **So:** the big move is over when the change happens. An index buys what has already risen.
- **What it does not tell:** measured from the day of the change, not from the announcement weeks earlier. Companies that had stopped trading on the day are left out (34 of 901 leavers). Many changes fall on the same days: 134 dates.
- **How to show:** two lines from a year before to a year after, joiners and leavers, crossing nothing. Twice a year.
- **Sure:** 88. Dated members of the 500 since 2010, long price file.

## 9. Nifty 50 or Nifty 500: does it matter which I follow?

- **Answer:** day to day hardly (link 0.98 since 2012, 0.96 since 2024), over years yes, and mostly in favour of the 500. The Nifty 50 was ahead in 12 of 27 years since 2000, but in only 5 of the last 14 (2013, 2018, 2019, 2022, 2025). In 2026 it is 2.5 points behind (24 December to 24 December: -3.3% against -0.8%).
- **Normal since 2012:** after one year the Nifty 50 was ahead in 35 of 100 starting months, after three years in 23, after five in 28; the middle five-year gap is 12 points.
- **When it leads:** in years when small companies fall hard (2018, 2019, 2025). A gap in one year is usually 3 to 6 points.
- **Both halves:** 7 of 13 years to 2012, 5 of 14 since: do not read the last 14 years as a law.
- **What it does not tell:** no dividends; levels before 2012 not from the exchange. The starting months overlap: three separate five-year stretches.
- **How to show:** 27 small bars, one a year, up when the Nifty 50 led. Touch: both results. Weekly for the last bar.
- **Sure:** 92. `nifty500_nifty50_1999_on`.

## 10. These are levels without dividends. Does that change who won?

- **Answer:** seldom, but for a few a lot. The 500 has paid about 1.25% a year. State-owned companies (CPSE) paid 3.3 points more a year: from 2.9 points a year behind the 500 to level. Value 50: 3.1 points more, PSE 2.7, metals 1.9, Dividend Opportunities 1.8 (still a point behind). Of the 27 style indices, 12 instead of 10 come out ahead.
- **So:** any table that ranks indices must say "without dividends", and the three state-owned and value ones need the addition beside them.
- **What it does not tell:** a rough sum: the yearly yield the exchange prints, averaged to 8 October 2026 and added to the yearly gain. The yield's way of counting changed on 9 October 2026 and in smaller steps before.
- **How to show:** a pale piece added to the end of each bar in item 1. Yearly.
- **Sure:** 75. Same files.

## A reader would ask; our data cannot answer

- Which fund follows this index, what it costs and how closely it follows: no fund data.
- What the index did before it was public, and how good that made-up past looked.
- The indices the exchange stopped: only those alive are in the file.
- The weight of each company inside an index, and what two indices share (members for eight broad ones only).
- Returns with dividends, exactly.

## Tried, and failed or too weak

- **Style as a trend to follow** (1, 3, 6 and 12 months): no link in either half.
- **Buying the index that is cheap against its own past:** 5 yearly tries since 2022, link from -0.46 to +0.13: nothing. Price to profit compares only since April 2021.
- **"How many indices are at a record":** 3 of 121 within 1% today, usual 4%; 11 are 20% or more below, as usual. Ordinary, and the names overlap: no use.
- **How far the best style stands from the worst:** 13 points over a year, usual 17: ordinary.

## Not checked

- Whether the first day in our file is the launch day itself or a little later. It is never earlier than public.
- Any index level against a second source.
- Changes of an index's own rules along the way (some were rewritten, which breaks "the same index").
- The SME index (+17 points a year) is left out of the claims: its shares trade too thinly to buy at those prices.
