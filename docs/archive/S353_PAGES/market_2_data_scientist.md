# The Market page: patterns in the data, and what is only noise (market data scientist, 29 December 2026)

Prices to the close of 24 December 2026. "The 500" is the Nifty 500 with its members of each date, not today's. Every pattern was tested in two halves of the history.
Disclosure: while listing headings I saw the titles of the data expert's 15 questions (not the answers or figures). Where my subject is the same, the choice is not fully independent; the figures are.

## 1. The market has gone nowhere for a long time. Is that normal?

- **Today:** the Nifty 500 last made a new high on 26 September 2024 (24,496.90). On 24 December 2026 it was 3.4% below that: 27 months (819 days) without a new high. The deepest point was -18.8% on 28 February 2025. The last two years gave 5.6% in all, the last year -0.8%.
- **Normal:** this is the third longest wait for a new high since June 1999. Only the falls that began in 2000 (58 months) and 2008 (76 months) took longer, and both lost about 65%. All 13 other falls of 10% or more were made good in 2 to 17 months. A two-year gain is usually 29% (13.5% a year); one-year periods ended lower 25% of the time, two-year periods 21%, three-year 11%, five-year 1.3%.
- **So:** what is different is the length, not the depth: a long flat stretch without a deep fall. We have no earlier case like it since 1999.
- **Does not tell:** what comes next (no earlier case). Prices only, no dividends (about 1% a year more). The Nifty 50 did make a high in between, on 2 January 2026, so the sentence must name the index.
- **Show:** one sentence with a line since 2024, and a small table of the longest waits. The day count changes daily, the finding slowly.
- **Sure:** 95. `indices/nifty500_nifty50_1999_on.csv`

## 2. The index is close to its high. Is the usual company?

- **Today:** the Nifty 500 is 3.0% below its highest close of the past year; the middle company of the 500 is 21.0% below its own. 52% of the 500 are 20% or more down. Over three months the index rose 3.2% and the middle company fell 4.9%; only 31% of companies did better than the index.
- **Normal:** when the index was this near its high, the middle company was usually 10% down. It has been 20% or more down on only 114 of 1,857 such days since 2010, in 6 earlier periods (May 2013, late 2013, mid 2018, spring 2019, one day in 2020, autumn 2022). A 31% share beating the index is lower than on 94% of days since 2010; the usual figure is 45%.
- **What came after:** the index was higher a year later in 4 of the 6 (from -23% to +58%). So it describes the present; it does not warn.
- **Both halves:** the gap (18 points; usual 12) is in the widest 7% of days to June 2018 and the widest 13% since.
- **Show:** two bars side by side (index -3%, middle company -21%), with the usual pair behind them. Moves by about a point a day; the picture lasts for months.
- **Sure:** 92. Long price file, dated members, index file. (The data expert has a title on this too.)

## 3. When the index gets back to its old high, do my shares too?

- **Today:** the Nifty 500 is 3.4% below its high of 26 September 2024. Of the companies in it that day, 34% are at or above their own price of that day; the middle one is 16% lower; 47% are down 20% or more, 14% have halved, 3% have doubled.
- **Normal:** in the seven falls of 10% or more since 2015 that ended, on the day the index was whole again only 26% to 56% of companies were back at their own price, about four in ten as a rule (47, 53, 26, 31, 39, 41, 56%). The middle company was still behind in five of the seven.
- **So:** "the market has recovered" has usually been true of the index and untrue of more than half of the companies in it.
- **Does not tell:** seven periods, all after 2015; each company is measured from the day of the index's high, not from its own high. No dividends.
- **Show:** a row of bars, one per fall: share of companies back at their price on the day the index was. Today's bar updates daily; the past ones never change.
- **Sure:** 93. Long price file, members on the day of each high.

## 4. My share has fallen a lot. Do such shares come back?

- **Today:** 53% of the 500 are 20% or more below their highest close of the past year; 27% are 30% or more below; 3% have halved; none is down 70%.
- **Normal (since 2010, members of each month):** the deeper the fall, the rarer the return to that old high.

| Fall from the year's high | Back within 1 year | Within 3 years | Within 5 years | 3 years, to 2016 | 3 years, since 2017 |
|---|---|---|---|---|---|
| 10-20% | 62% | 83% | 88% | 82% | 84% |
| 20-30% | 40% | 72% | 80% | 70% | 73% |
| 30-50% | 24% | 57% | 68% | 53% | 61% |
| 50-70% | 14% | 37% | 49% | 29% | 49% |
| over 70% | 2% | 11% | 19% | 6% | 16% |

- **Both halves:** same order in both; the level is kinder in the second, which was mostly one long rise.
- **Does not tell:** "back" means it touched the old high once. Monthly readings of the same share overlap: the deepest row rests on 227 companies, the next on 623. A company that stopped trading counts as not back.
- **Show:** the table, or five bars; today's mix of falls beside it. The odds hardly change from month to month, the mix changes daily.
- **Sure:** 92. Long price file, dated members.

## 5. If I had bought any company at random, how would I have done?

- **Answer:** worse than the index, most likely. Of the 500 companies of January 2010, 39% have beaten the index since; 27% are below their price of then and 20% have lost more than half. The middle one gained 245%, the index 442%. The best tenth (50 companies) made 63% of the whole gain.
- **Normal over five years (seven starts, 2010 to 2021):** between 29% and 55% beat the index, more than half only once (start of 2020). 8% to 45% ended lower. The best tenth made 41% to 81% of all the gain.
- **Most recent three years:** 40% beat the index (+24%); the middle company gained 4%, and without the best tenth the average gain is 4% too.
- **Both halves:** the same in starts to 2016 and after, except 2020.
- **Does not tell:** the windows overlap a little; no dividends; a company bought out counts at its last price. It is not proof that nobody can choose well.
- **Show:** one row of 100 dots (39 above the index, 27 below their price), or a table by start year. Changes slowly: monthly is enough.
- **Sure:** 93. Long price file, dated members.

## 6. Do last year's winners go on winning? Do wild shares stay wild?

- **Answer:** wildness lasts, winning hardly does. Sort the 500 each December. A company's place by how much its price swings is nearly the same a year later (rank link 0.73; 0.63 to 0.78 in every one of 16 years). Of the top fifth by gain, 25% are in the top fifth again a year later; chance alone gives 20%.
- **Small edge, real:** the middle winner did better than the middle loser in 13 of 16 years (6 of 8 to 2018, 7 of 8 since), by about 14 points. But it beat the index in only 8 of 16.
- **Calm against wild:** the calmest fifth fell 22% at worst in a usual year, the wildest 41% (calm fell less in all 16 years) and the calm ones also gained more in 12 of 16.
- **This year (to 24 December):** winners of 2025 -9%, losers -16%, calmest -9%, wildest -15% (middle company of each).
- **Does not tell:** 16 yearly tests; no costs, no dividends; not a rule for buying.
- **Show:** two small pairs of bars. Once a year, or a slow monthly figure.
- **Sure:** 88. Long price file, dated members.

## 7. Do all shares move together, or does the choice matter?

- **Today:** they move unusually apart. Over the last 21 sessions the average link between two of the 500 was 0.08 (0 = no link, 1 = the same move); the usual figure is 0.19. It was lower on only 7% of days since 2010. Over three months it is 0.19, which is normal.
- **Normal:** they move apart in calm and together in falls. After a month in which the index lost 5% or more the link is 0.26 to 0.30; after a gain of 5% or more it is 0.15. On the 112 days since 2010 when the index fell 2% or more, nine in ten companies fell with it, and never fewer than 65%.
- **So:** owning many shares spreads the risk of one company, not the risk of a market fall.
- **What came after:** nothing usable. After the 24 earlier times the link was this low, the index did about the same as after any other day.
- **Both halves:** 0.18 and 0.19 in usual months, 0.26 and 0.30 in falls; nine in ten on bad days in both.
- **Show:** the sentence "On the market's bad days, nine in ten companies fall" is fixed; the link itself is a thin line, weekly. It does not last: a quarter later it is unrelated to today's figure.
- **Sure:** 90. Long price file, dated members.

## 8. How wide is the gap between the best and the worst?

- **Today:** over the past year the best fifth of the 500 gained 60% on average and the worst fifth lost 36%, while the index gained 0.7%. A gap of 96 points.
- **Normal:** 104 points; between 92 and 128 half of the time; never under 64 (30 September 2025), at most 278 (April 2021) since 2011. Even over a single month the gap is 26 points (now 25) and has never been under 16.
- **So:** a flat index hides a wide spread, always. The spread of now is a little narrower than usual; 2025 (79) and 2026 (88) are among the three narrowest years since 2011.
- **Both halves:** 105 and 103.
- **Does not tell:** who will be in the best fifth (see 6).
- **Show:** a strip with the best fifth, the middle and the worst fifth, the index marked. Weekly is enough.
- **Sure:** 93. Long price file, members at the start of each year.

## 9. Will it be rough or calm next month?

- **Answer:** this is the one thing recent prices do say something about. Rough months follow rough months, calm follow calm (link 0.63 since 1999; 0.59 to 2012, 0.48 since). A good month says nothing about the next (0.03).
- **Today:** December has been calm: daily moves at a yearly rate of 8%, half of a usual month. The last one-day fall of 2% or more was on 8 October, 53 sessions ago; 2026 has had 8 of them (4 or 5 is usual since 2010). India VIX, the exchange's gauge of the swings traders expect, is 12.7; it was lower on only 15% of days since 2010 (usual 16.2).
- **Normal since 2013:** after the calmest quarter of months, the next month had a day of -2% or worse 12% of the time; after the roughest quarter, 45%. But the average gain of the next month was no better after calm.
- **Best and worst days live together:** 14 of the 20 best days since 1999 came within 30 days of one of the 20 worst (14 of 20 to 2012, 15 of 20 since, each counted on its own).
- **Does not tell:** direction, or the start of a fall: big falls have begun from calm.
- **India VIX overstates:** it was above the swings that followed on 78% of days (82% and 74% in the halves), by about 3.4 points.
- **Show:** one sentence ("calm: a usual day moves x%") with a line of monthly roughness since 1999. Weekly.
- **Sure:** 90. Index file since 1999, `extra/india_vix_daily.csv`

## 10. Which figures are worth looking at every day, and which are noise?

How well a figure today foretells itself later (1 = fully, 0 = not at all), since 2010 (foreign buying since 2016):

| Figure | Next day | A week | A month | A quarter |
|---|---|---|---|---|
| Index's move of the day | 0.10 | 0 | 0 | 0 |
| Share of companies up on the day | 0.16 | 0 | 0 | 0 |
| Foreign buying of the day | 0.46 | 0.24 | 0.07 | 0.06 |
| Foreign buying, 21 sessions together | 0.99 | 0.89 | 0.26 | 0.12 |
| Gain of the past month | 0.95 | 0.74 | 0 | 0.05 |
| Share of companies above their 50-day average | 0.97 | 0.83 | 0.42 | 0.11 |
| Share of companies above their 200-day average | 0.99 | 0.96 | 0.82 | 0.55 |
| How far the middle company is below its high | 0.99 | 0.96 | 0.84 | 0.59 |
| India VIX | 0.98 | 0.92 | 0.74 | 0.50 |

- **So:** one day's rises and falls are gone the next day; a line "75% of companies fell on 24 December" is news, not information. The share above the 200-day average, the middle company's distance and the VIX are the slow ones: they can carry the page, and need comparing with last month, not with yesterday.
- **Does not tell:** part of the slow figures' memory is built in, because they average many past days. A figure that lasts is not a figure that foretells prices.
- **Both halves:** the order is the same (month column 0.80 and 0.82 for the 200-day share; 0 and 0 for the day's rises).
- **Show:** not a chart: a rule for the page. Day figures small and grey, slow figures large with "a month ago" beside them.
- **Sure:** 90. All files above.

