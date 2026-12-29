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

