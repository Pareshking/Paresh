# The Screener: ten questions, from the strategist

Closes to 24 December 2026, the 750 shares of the Nifty Total Market. Scripts `q2` to `q5`, notes in `screener_notes.md`.
**"What followed"** was counted at every month end with the members *of that date*: Total Market 62 months since September 2021, Nifty 500 191 months since December 2010. The unit is the month (or the year), never the single share. The places are my rebuild of the site's score, about 2 off among the first 100. No costs taken. The two lists overlap: one finding, not two.

## 1. "What do I gain by looking near the top of the table?"
- **Answer.** A little, on average, for a while. Next month against the average share:

| Place | Nifty 500, 191 months | ahead in | Total Market, 62 months | ahead in |
|---|---|---|---|---|
| 1 to 20 | +0.8 points | 61% | +0.8 | 56% |
| 21 to 50 | +0.8 | 62% | 0.0 | 60% |
| 51 to 100 | +0.4 | 62% | +0.6 | 63% |
| 101 to 200 | +0.1 | 58% | +0.5 | 68% |
| 201 to 400 | -0.2 | 36 to 42% | -0.1 | 37% |
| the last 100 to 150 | -0.3 | 43% | -0.3 | 37% |

- **Normal.** A year on (Nifty 500, 16 separate years): of the top 13%, 63 in 100 had risen, 10 had lost 30% or more; of the last fifth 49 and 20. The difference is more in what is avoided than in what is won: 35 against 25 gained 30%.
- **Does not tell.** Anything about one share: nearly four in ten of the best were lower a year later.
- **Show.** The table itself, and one sentence above it: "Place says how strong a share has been." Touch a place: this small table. Yearly.
- **Sure: 80** (Nifty 500; more than chance for places 1 to 100), 55 for the Total Market alone.

## 2. "Which filter has worked best?"
- **Answer.** Last year's best is no guide. I built 214 filters from place, distance from the high, yearly rise, swings, trading and the 50-day average, and each year took the one that had led most over the last 12 months. Nifty 500, 15 separate years: it had led by **35 points; in the next year by 12**, the middle filter by 5; in five years it did worse than the middle filter. Total Market, four years: 22 points became 6, exactly the middle filter.
- **Normal.** A filter's lead in one year and in the next hardly go together (0.08, where 1 is perfect). The little that remains is what all strength filters share.
- **Does not tell.** Costs, which would take more from the narrow filters.
- **Show.** Never "this filter returned x%". If a reader saves a filter: its result only **from the day it was saved**. Daily from then on.
- **Sure: 85.** `q4.py`.

## 3. "How would this list have done over the last years?"
- **Answer.** Far worse than the table would suggest. The average of **today's** 750 shares rose 252% in five years; the average of the 750 that were in the list **five years ago** rose 117%. Three years: +68% against +27%. One year: +8% against +2%.
- **Normal.** A list of today contains those that grew into it. 488 of today's 750 were members five years ago; 172 had no price then.
- **Does not tell.** Which half of the gap is new listings and which is promotion.
- **Show.** No past average for a filtered list, at any length. Under the one-year column: "These are the ones that are here today." Fixed.
- **Sure: 90.** Membership file, long prices (companies that are gone kept at their last price).

## 4. "Strong, but not yet at its high: which are they, and is that the better moment?"
- **Answer.** 22 of the best 100 stand 5 to 15% below their one-year high, among them Cupid, Leela Palaces, PVR Inox, Coforge, Bosch, Diamond Power, Welspun Living. **It was not the better moment, nor a worse one.** Next month against the average share, Nifty 500: strong and within 5% of the high +0.5 points; strong and 5 to 20% below +0.6. A year on: 63 and 61 in 100 higher, 9 and 11 lost 30%.
- **Normal.** 62 of the best 100 usually stand within 5% of their high, 75 today.
- **Does not tell.** Why a strong share has come back.
- **Show.** A slider "below its one-year high", with that one sentence when both filters are set. Daily.
- **Sure: 80.** Even "over 15% above the 50-day average", often called too far gone, led by +0.7 (more swings: 15 in 100 lost 30%).

## 5. "I set six filters for strength. Is my list now safer?"
- **Answer.** No: it is one filter six times. Above the 50-day average, within 20% of the high, within 5% of it, up over 10% in three months, over 20% in six, over 30% in twelve: 51 shares pass all, **50 of them are simply in the best 100**. Of the best 100, 97 are above the 50-day average and all are within 20% of the high.
- **Normal.** The score is made of the same prices.
- **Does not tell.** Which mixture of prices and *other* facts would help; see 8.
- **Show.** One filter for strength, the place. When a filter removes nothing, say so beside it: "takes away 3 of 100". On every touch.
- **Sure: 95.** Ranking file.

## 6. "How long is my list good for?"
- **Answer.** About a month. Of the best 100, 60 are still there after one month, 37 after three, 22 after six, 14 after a year. Of the best 50: 52, 28, 13 and 8 in 100.
- **Normal.** Nifty 500: 66, 46, 32, 22 of the best 100.
- **Does not tell.** That those who left did badly: most only became average.
- **Show.** On a saved filter: "since you saved it: 6 new, 4 gone", with names. Daily. (The Dashboard has the best 20.)
- **Sure: 95.**

## 7. "It is 262nd. Is that worse than 240th?"
- **Answer.** No. In one day the usual share moves 12 places, one of the best 100 moves 5; in a month 78 and (best 50) 18. The score falls by 1.6 over the first 100 places but only by 1.2 over the next 275: the middle is packed.
  The calendar moves figures too: over the next ten sessions, with **no change in price at all**, the one-year change of **80 shares will move by more than 10 points**, because an old rise or fall drops out. Seven would pass the "within 20% of the high" filter for that reason alone.
- **Does not tell.** Whether a big jump in place has a cause in the company.
- **Show.** Exact places to 100; below, bands: "200 to 300". Arrow for a month's move only when it is over 100 places. Daily.
- **Sure: 90.** `q5.py`, `q9.py`.

## 8. "Show me cheap ones."
- **Answer.** The filter finds banks and trouble, not bargains. The 100 lowest prices in times of yearly profit (1.3 to 12) are 41 financials, 10 metals, 9 oil and gas; 69 of them fell in the last year, 48 are 30% or more below their high, three are in the best 100. In nine, half or more of the profit came in a single quarter.
  Not in the filter at all: 34 companies with a loss, 11 without a full year of results.
- **Normal.** ITC stood at 11 to 15 times for a year because of one gain when its hotels were split off; without it, 18 to 19.
- **Does not tell.** Whether low later paid: results reach back three years only, too short to test. So the page must not claim it either way.
- **Show.** Column "times yearly profit", never the word "cheap", no filter by itself; beside it the middle of the sector. Prices daily, profit quarterly.
- **Sure: 85** on the counts.

## 9. "Small companies in medicines, strong, easy to sell, growing. How many are left?"
- **Answer.** 43 small and micro companies in healthcare; 13 in the best 100; 10 when they must also trade Rs 10 crore a day and have earned more than a year ago.
  A longer chain over all 750: best 100, then Rs 10 crore a day: still 100, profit up: 82, under 40 times profit: **19**, within 10% of the high: 15.
- **Normal.** One wish does nearly all the cutting; here the price. And every wish for strength brings the sectors of the hour: 21 of the best 100 are healthcare, 21 capital goods; 70 are small or micro.
- **Does not tell.** That 10 shares of one sector are one bet, not ten.
- **Show.** Beside each filter the number left, and a bar of the sectors in the result against all 750. On every touch.
- **Sure: 95.**

## 10. "Can I get in and out of what I found?"
- **Answer.** Half of the 750 trade under Rs 30 crore a day (365), 135 under 10, 32 under 5. Of the best 100 none is under 10, 19 under 30.
- **Normal.** Middle share: Nifty 50 Rs 373 crore, mid-sized 82, small 29, micro 13.
- **Does not tell.** What is left on a bad day: Ratnaveer traded Rs 122 crore a day and then Rs 7 crore, stuck.
- **Show.** Column in crore a day; filter "at least"; a mark for a share stuck at its limit today. Daily.
- **Sure: 90.** Middle of 60 sessions; other pages use other windows, the site needs one.

## Columns, filters, and what misleads
- **Phone (4):** place · share, with its sector in small letters · six-month change · below its one-year high.
- **Computer (9):** place, with the month's move · share and sector · size group · one-month change · six-month change · below its one-year high · traded a day · profit *per share* against a year ago · times yearly profit.
- **Filters (6):** sector · size · place (best 50, 100, 200) · at most so far below its one-year high · traded at least · profit per share up (yes or no).
- **Misleading, with the count:** "low price to profit" (item 8). "Volume doubled": next month 0.0 points on the Nifty 500, ahead in 51% of 191 months. "Above its 50-day average": removes 3 of the best 100. "Fallen 40%" as a bargain: -0.9 points next month, a quarter lost 30% more within a year. "Record high": 6 of the 12 shares at our file's high were listed after 2020. "Profit growth in %": cannot be formed for 49, over 200% for 40.

## Asked, but our data cannot answer
- Debt, return on capital, cash flow, who else owns it (funds, foreigners), what analysts expect.
- What the company *does* beyond its sector's name; news.
- A filter's result after a private person's costs and tax.
- Whether shares low in times of profit did well: no dated profits before 2023, no filing dates per quarter.

## Ideas that failed
- "Strong and calm" as a better list: calm shares lose less often (5 in 100 lost 30%), but did not lead.
- A buying moment by distance from the high or from the 50-day average: no difference.
- Trading volume as a sign, up or down: nothing.
- A best number of filters: after the first, the rest changed names, not results.

## Not checked
- Places against the site's own at past dates beyond six months; costs on narrow filters.
- Filters on profit in the past: the files give the quarter, not the day it was known.
- The Nifty 1000 and smaller companies: no members by date.
- The 172 shares without a price five years ago one by one (renamed or newly listed).
- Sectors are today's labels.
