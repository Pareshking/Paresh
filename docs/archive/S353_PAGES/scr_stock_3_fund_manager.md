# Second round, fund manager: Screener and Stock page (29 Dec 2026, prices to 24 Dec)

DE, DS, ST = data expert, data scientist, strategist. Scripts e1, e2.

## Screener

| My item | Verdict | Why |
|---|---|---|
| 1 What a place is worth | **merge** DS5, ST7, ST6, DE7 | One finding. Print DS's table (held ranks); below 100 bands, not places. How long a list lasts (ST: 60 of the best 100 after a month) is one line under it |
| 2 What must I sit through | **merge** DS7 | He has the column that foretells (ordinary day's move: 6 against 27 of 100 lost 30%); mine only looks back. Mine becomes the touch: "worst fall in a year" |
| 3 Can I buy and sell | **keep, merge** ST10 | Column and filter; new: how long busy trading lasts goes to the Stock page |
| 4 Strong, not at its high | **merge** DS6, ST4, DE5 | See differences. The count stays ("7 of the best 100 are 10 to 20% below"); no claim that it is the better moment |
| 5 Does picking pay | **merge** DS1, ST1 | Longer count (16 years) than mine; one sentence, folded |
| 6 My filter finds winners | **merge** DS3, ST2, DE1 | See differences |
| 7 "Cheap" | **merge** DE2, DS8, ST8 | See differences |
| 8 Small, medicines | **merge** DS9, ST9, DE6 | They are right: 43 by the exchange's size groups, 13 in the best 100. My 36 and 8 (cut by market value) are withdrawn |
| 9 Is anything the matter | **keep** | Nobody else has the mark on the row; carries point 5 of the brief |
| 10 The list a year ago | **merge** DS4, ST3, DE1 | Four counts, same figures (+68% against +27%) |

**The user's part: new one-year highs and lows in the last 20 sessions** (open, its own tab beside "all 750"; Market links here). From 27 November to 24 December **137 shares made a one-year high, 111 a low, none both.** Usual since 2022: 128 and 57 (eight days in ten: 48 to 344, 10 to 213), so highs are ordinary and lows many. Highs: healthcare 30, capital goods 20, financials 17, cars 17; 48 of them are outside the best 100. Lows: capital goods 19, financials 16, metals, power, chemicals and construction 8 each, large names among them (ONGC, Tata Steel, Tata Power, PFC). 19 of the list's 20 made a high (not Sigma), none a low. **What followed:** nothing sure after a high (+0.3 points next month, t 1.2); after a low **-0.8** (t -2.8, 59 months). List: share, sector, last date, place; filter high, low, sector. *Sure 85: Market prints 31 healthcare highs and 47 lows on the 24th, I count 30 and 43: take Market's code for both pages.*

**New (two)**
- **"The list's middle share costs 87 times profit. Are there strong ones that cost less?"** Fourteen of the best 100 cost under 31 times (the middle of all 750); ten without a mark on their profit, among them Force Motors (16th), PVR Inox (33rd), Aurobindo (39th), Motilal Oswal (43rd). The middle of the best 100 is 63. Show: place against price in times of profit, a cloud of 100 dots. Daily. Sure 80. Not said: that they do better.
- **"The list is 84% small companies. Which strong ones are large?"** 18 of the best 100 are among the 100 largest: Divi's 1st, Laurus 2nd, Eternal 18th, HAL 25th, Kotak 31st, ICICI Bank 59th. Show: size filter with its count. Daily. Sure 92.

## Stock page

| My item | Verdict | Why |
|---|---|---|
| 1 Its own or the market's | **merge** ST1, DS2, DE2 | Four times the same. Sector = its middle share, as on every page |
| 2 How deep, how long | **merge** DS6, ST3 | DS's sentence for young shares is better than mine |
| 3 Can I get out | **change** | Only this share's trading and what it was; days to sell is on Portfolio. With new item A |
| 4 Stuck: what follows | **merge** DS1, ST2, DE1 | First on the page when it applies. See differences |
| 5 Is today a lot | **merge** DS5 | |
| 6 Profit and price | **merge** DE5, DE6, ST6, ST7, DS7 | DE's "per share" is the point I missed: Ratnaveer's profit +60%, **per share -1%** |
| 7 What the rules say | **merge** DE3, DE10, ST8, DS9 | Place over time, inside or outside, link to Actions |
| 8 When could it jump | **merge** DE7 | He has last year's dates and longer counts |
| 9 Owners' share | **merge** DE9 | Same finding, his share counts |
| 10 What it does to my money | **strike** | The Dashboard has "Could you sit through that" |

**New (one)**
- **A. "It trades Rs 157 crore a day, a year ago 19. Will that last?"** Mostly. Of shares whose trading had grown four times or more in a year, **80% was left a year later in the middle case, but in 37 of 100 less than half**; for all shares it grew to 1.2 times (37 month ends, about four separate years). 53 of the 750 are such today. Show: twelve small bars of trading a day under the price. Monthly. Sure 80.

I would also take from the others: DS3 with ST5 (**figures that will change by the calendar alone**: ITC's -27% turns to -13% in ten sessions and about -7% in a month at the same price). Nobody else tells a reader this.

## Known differences

1. **Stuck two days.** Three things differ: the smallest trading counted (Rs 3, 5 or 10 crore), from which year, and whether the share had already fallen. Once these are fixed we agree. My count at DS's limits (Rs 3 crore, since 2016): 395 cases, middle -16%, 25 of 100 higher; he: 422, -14%, 28. ST's 251: -13%, 3 in 10. Those that had already lost 25%: -36% (39 cases; DS 41, -36%; I, from 2010, 47, -37%); DE's 69, two falls of 10%: -35%. **I defend DS's 422 as the main sentence, and the 41 as a second one when the share has already lost a quarter, as Ratnaveer has.** The first alone would be too kind to it. Always "of so many", never a forecast.
2. **Under 15 times profit.** 135 or 136 is the same count. The warnings: mine (55) mixed two things. A fallen profit is a fact, not a fault in the figure, and other income means nothing for a lender. **Defend: a mark only where the figure itself is odd:** one quarter made over half the year, or, outside lenders, over half came from outside the business, or a split-up lies between. That is **12 of 135** plus split-ups (Vedanta). Say beside it that 52 are lenders. One formula for the site: owners' profit of four quarters against **today's** number of shares (ITC 20, Ratnaveer 33, not 29; Bosch right).
3. **Record high.** "At" must mean the close *is* the highest: **14 at a one-year high** (Market's figure), 12 at the highest of our file. The 74 are "within 5%". On the Screener use the one-year high only.
4. **Rupees traded a day.** Sai: Rs 157 crore over 20 sessions, 96 over 60. **Defend 20 sessions, middle day:** the user's final Dashboard has it, and Portfolio and Actions follow. Its weakness is a share that has just run: new item A and the bars answer that. A stuck share shows the last day's trading instead.
5. **Best filter.** One finding, three rulers: a month ahead on 43 filters (mine, 47 months, one market), 15 separate years on 214 (ST), seven separate two-year stretches on 497 (DS). All say: **a quarter to a third of the lead is left.** Defend DS's 27 to 7% a year: longest, the best ten and not one lucky one, stretches that do not overlap. Mine is withdrawn.
6. **Strong and a little under its high** (not on the list, but we differ): DS finds +0.8 points for 3 to 10% under, against shares right at the high; ST nothing for 5 to 20%; I nothing for 10% and more. The zones differ. It is one zone of four tried, gone within the year: **do not print it as a better moment.**

## A share that cannot be sold (Ratnaveer, 90th of 405)
- **Screener:** it stays in the table: leaving it out would hide it from its owners. The mark "stuck since 23 Dec" stands *before* the place; price and place pale; traded a day shows Rs 6.7 crore, not the usual 122 to 142; it never appears as a result of "easy to sell"; the filter "leave out stuck and restricted" is one touch, off at first, with its count.
- **Stock page:** the band first, before the price: "Stuck at its lowest allowed price since 23 December. Most who want to sell cannot." Then the count. The place carries: "worked out from prices at which few could sell; a month ago 8th." No figure on that page may use the price as if it could be had, and the one-year change says "still +93%, on paper".

## My order
**Screener, first five:** all 750 with place and marks · filters with the number left · new highs and lows (user) · what a place is worth · which filter to distrust (folded: past, profit, cloud).
**Phone, 4:** share with sector and mark · place · below its one-year high · traded a day. **Computer, 9:** share and sector · place · a month ago · 6-month change · below its one-year high · ordinary day's move · traded a day · size group · price in times of profit.
**Filters, 6:** sector · size · place · below its one-year high · traded a day · ordinary day's move. (Leaving out stuck shares is a switch, not a filter.)
**First screen must answer:** "Which shares fit my wish, and how many are left?"
**Stock page, first five:** stuck (when so) · how it is doing, own or market · how deep it has been · profit per share and what one pays · place and what comes next (dates, figures about to change).
**First screen must answer:** "How is it doing, is that its own doing, and could I get out?"
