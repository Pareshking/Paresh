# What single companies teach: results, owners, new shares, listings

Company analyst, prices to 24 December 2026. Series for pictures: `figures.json`. Plan, written first: `plan.md`. Code: `code/run_all.sh` rebuilds everything in about two minutes.

**Method.** To 2009 the 500 most traded shares of the day, then the Nifty 500 of the day; gone companies included. Reaction = the first session that could react (after 15:30: the next one) less the Nifty 500. What follows is counted from the close *after* that session. "Average share" = equal money in every share on that date. No dividends.

**How much I tried.** 36 ideas (3 dropped ones, 33 new), 150 tests, 542 results counting each period. 116 tests claim something about *what comes next*. "Luck x116" is the chance of luck multiplied by 116; under 0.05 passes.

**A hole in the data first.** The results times are wrong for March 2013 to December 2018: the file holds later paperwork, not the announcement (TCS for March 2017: 17 May; it reports in April). Prices do not move on those days. I left all 24 seasons out. Results tests rest on **55 seasons: 2007-09 (11), 2010-12 (13), mid-2019 on (31).**

## 1. The dropped ideas

| Idea | Verdict | Evidence |
|---|---|---|
| **Drift after results day** | **Stands**, small | Best fifth of reactions less worst fifth, next 60 sessions: **+2.8 points** (luck x116 under 0.001). 2007-09 +1.5 (weak alone), 2010-12 +1.9, since 2019 +3.7. Ahead in 43 of 53 seasons. On *other* days, equal moves led to nothing, so it is the results. Shrinking: +4.9 to mid-2022, +2.7 since |
| Is it useful? | As a caution | The good side is +1.2 on the average share, no more than trading costs. The bad side is -1.6. Since 2010, 50 in 100 of the best and 42 in 100 of the worst beat the index: no guide for one share |
| **Fast profit growers after results** | **Cannot be known** | 8 finished seasons. Fastest less slowest fifth: +1.5 points a season, likely range -0.1 to +3.2; ahead in 6 of 8. This rules out a big edge (above about 3 points), not a small one. A firm answer needs about five more years. Most of the news is priced the same day: +0.9 against -1.4 |
| **Founders raise their stake by a point** | **Dead** | From the filing date, next year: +1.1 points to mid-2021, -6.8 since. 38 in 100 beat the index; any share, 43 |
| **Founders cut by a point** | **True, fading** | -12.3 points (2016 to mid-2021), then -3.6. Just misses (luck x116 = 0.052). Where founders themselves sold 5 points or more: -20.6, then -4.3 |

## 2. New insights, best first

### 1. When a company keeps issuing shares, your slice shrinks
**Print:** *"Vodafone Idea is worth 3.6 times what it was in December 2018. Its share price has halved. The number of shares went from 874 crore to 10,834 crore."*
- **Five years:** where the number of shares grew by more than half, 59 in 100 shares lost money and 22 beat the index. Where it hardly grew: 26 and 45. Worse in all 14 five-year spans to 2013-2026. (Splits, bonuses and demergers removed. This is what happened, not a forecast: weak companies often issue shares *because* they are weak.)
- **Looking ahead:** after a year in which the count grew 20% or more, 25 in 100 lost 30% or more in the next year, against 14. 2010 to mid-2018: 30 v 15; since: 22 v 13. Luck x116 under 0.001; also worse than equally jumpy shares (28 v 19). In 1999-2008 it made no difference, but the counts are rough then.
- **Today:** 8 of 475 members (RBL Bank, Aster DM, Sammaan Capital, Gabriel, Coforge, Paradeep, Shriram Finance, Biocon). An issue to buy a good business counts too: a question to ask, not a verdict.
- **Helps avoid:** "the price was far higher once, so it can go back". With ten times the shares, the same company is worth a tenth per share.

### 2. A company that misses its results deadline is a real warning
**Print:** *"Of companies that did not publish results in time, 23 in 100 lost 30% or more in the next year. Of those on time, 13."*
- **Figures:** seasons since June 2019. Lost half: 9 v 3. Worse in 20 of 23 seasons. 2010-12, rougher data: 44 v 32. Against equally jumpy shares: 23 v 12. Luck x116 under 0.001. Deadline: 45 days after the quarter, 60 after March.
- **How sure:** very; the strongest result here. Mostly small companies.
- **Season figure:** 7 small companies were late for September 2026; about 11 more are not in the file. Check each name's year end before printing it: Siemens Energy India looks late but is allowed 60 days.

### 3. The first results of a season look better than the whole
**Print:** *"Of the first third of companies to report, 70 in 100 earned more than a year before. Of the last third, 61. It was so in all nine seasons we can check."*
- **Figures:** September 2026: 77, 75, 66. Middle profit growth: 24% for the first third, 18% for the last.
- **How sure:** nine of nine. **Use:** print it beside every "of the 312 companies so far..." from 12 January. Usual pace for a December quarter: 4% out by 16 January, 42% by 31 January, 69% by 7 February.

### 4. A 10% fall on results day is not a sale
**Print:** *"After a fall of 10% or more on results day, 32 in 100 shares beat the index over the next year. The usual figure is 44."*
- **Figures:** 234 cases. 62 in 100 touched the old price within the year, but 66 stood below it at the end. Behind the average share by 12 points (19, 11 and 10 in the three periods; luck x116 = 0.035). A 10% *jump* was mostly kept: 69 in 100 stood higher a year later; its extra gain is not firm.
- **Today:** this season PI Industries -21%, Thermax -18%, Cummins -16%.

### 5. A small company almost never becomes a giant
**Print:** *"Of the 250 smallest companies in the Nifty 500, 1 in 250 was among the 100 largest five years later. 8 in 100 had moved to the middle. 53 in 100 had left the list."*
- **Figures:** 13 starting years, 2009-2021: never above 1 in 125; leavers 44 to 59 in 100 (some were taken over). Of the 100 largest, 70 stayed there.
- **How sure:** same every year, but only two or three separate five-year spans.

### 6. The index is a changing list; your shares are not
**Print:** *"Of the 500 companies in the Nifty 500 in January 2010, 207 are still in it. The index is up 5.4 times, the middle company 3.5 times, and 1 in 8 has lost nine-tenths."*
- **Figures:** those that stayed: 7.3 times. Those that left: 1.5. 39 in 100 beat the index; 116 rose tenfold. About one in five no longer trades (merged, bought out or failed). Of the 500 of January 2015, 245 remain; middle 2.3 times, index 3.5.
- **Helps understand:** why "today's index members did so well" proves nothing. They are in it *because* they did well.

### 7. Joining the index is a reward, not a push
**Print:** *"Before joining the Nifty 50, 84 in 100 shares had beaten the market over a year. In the year after, 45 did. Of those dropped: 12 before, 47 after."*
- **Figures:** Nifty 500: 71 before, 42 after; dropped 25 and 41. Any share: 44. 839 entries since 2010; 51 for the Nifty 50. Alike in both halves. We hold the date of the change, not of the announcement.

### 8. New issues bought on day one
**Print:** *"Bought at the first day's close, 53 in 100 new issues were lower a year later. After three years 26 in 100 had lost half or more; of ordinary shares, 13."*
- **Figures:** 573 since 2008. Beat the index: 40 after one year, 31 after three (any share 44 and 41). Lost half: 36 for 2010 to mid-2018, 10 since (any share 18 and 5). 18 in 100 doubled in three years; of others, 23. The six-month date when early owners may sell: no fall to speak of (-0.1%).
- **Season figure:** 133 in the last 12 months, 51% below their first close. (The data book's 59% of 179 uses a wider count; I kept only listings with over Rs 40 crore traded on day one, to leave out companies arriving from the BSE.)

### 9. Results day: expect a jolt, not a rise
**Print:** *"Since 2019, on results day 1 share in 6 has moved more than 5% against the market. On an ordinary day, 1 in 100. Only 43 in 100 beat the index on results day; 46 do on any day."*
- **Good profits do not ensure a good day:** profit up 25% or more: 54 in 100 beat the index. Profit down: 35. (Nine seasons.)
- **This season was rough:** 115 of 495 moved over 5% (23%, usual 17%); 27 moved over 10%, the largest share since the December 2008 quarter, among seasons we can measure.
- **How sure:** plain history; 2007-09 and 2010-12 look alike (21% and 12% moved over 5%; ordinary days 2.5% and 0.9%).

### 10. TCS reports first and tells you nothing about the rest
**Print:** *"In 51 seasons, the other IT shares later reacted in the same direction as TCS 26 times. A coin toss."*
- Also true for Infosys, Wipro and the other large ones (47%). **Use:** 12 January, when TCS opens the season.

### 11. Buying for the dividend earns nothing
**Print:** *"On the day a dividend comes off, the share falls by about the dividend."*
- 636 dividends of 1% or more since October 2024: average 1.9%, average change -2.0% against the index. You swap price for taxable cash.

### 12. Moved to "delivery only"
**Print:** *"Of shares moved to the delivery-only group, 29 in 100 lost 30% or more in the next year; of ordinary shares, 17."*
- Both halves (37 v 23, 26 v 14), 4,565 moves. Most of it is that such shares are jumpy: equally jumpy ones, 25. The label tells you what you hold.
- **Today:** 167 of 3,013 shares. Among the reader's lists: Sigma Advanced Systems, Raymond, Bliss GVS, Kabra Extrusion.

### 13. The smallest of the 500: more falls, no better usual result
**Print:** *"Of the 100 smallest companies in the Nifty 500, 21 in 100 lost 30% or more in a year; of the 100 largest, 9. The middle result was the same: +8% and +10%."*
- 28 v 11, then 15 v 6. More doubled (9 v 2), so the *average* was 5 points higher, but that is within luck.

### 14. Good results days repeat, a little
**Print:** *"After four good results days in a row, the next was good 52 times in 100. The usual figure is 44."* After four bad: 41. Luck x116 = 0.002. A company's record helps slightly; it promises nothing.

## 3. Clear answers for a "myths" box

| Belief | Answer |
|---|---|
| Bad results come out on Friday night | No. Profit was down at 33 in 100 weekend reporters and 33 in 100 of those in market hours. The reaction is 0.4% worse |
| Someone always knows before | Not in the price. Shares that rose most in the two weeks before results reacted like those that fell most |
| A later date than last year means trouble | A little: profit was down at 39 in 100, against 32. Reaction 0.25% worse. Not firm |
| Hold through results for the bump | 0.3% over seven sessions, in every period: less than the cost of trading |
| Costly shares are punished harder | No. When profit fell, the costliest and the cheapest fifth fell the same (1.2%) |
| Strong shares are punished harder | No on average, but they jolt more: 10 in 100 fall over 5%, the middle 7. After a bad day a strong share goes on to be ordinary (-1.2 points, within luck) |
| A good season lifts the market next | No link (54 seasons) |
| Founders owning a lot is safer | No steady link, 2016-25 |
| Buy what everyone trades | The 20 most traded trailed the index by 4.5 points over a year, in every period. Not firm |
| A sudden crowd in a share | They had risen 31% that month. After that: no edge in 3 months or a year |
| Rs 1 lakh crore is a milestone | 91 in 100 slipped below it again within a year. 118 companies are above it today |
| The ten giants lead | They trailed the index in 12 of 17 years. Not firm |
| A company buying back shares does better | +6 points, both halves, but not firm among 116 tries |
| New shares are most of the market's growth | No: about 1% a year of the rise in the 500's value since 2010 |

## 4. For a page that changes
Every evening of a season: how many reported, how many moved over 5%, how many beat the index (9), with the early-reporter note (3). Once a quarter: missed deadlines (2), founders' changes (since 1 October: 25 cuts, 8 rises of a point or more in the 500), share counts (1). Weekly: new issues below first close (8), moves to delivery-only (12). The largest reactions of the season with their dates are in `figures.json`.

## 5. What looks wrong in the data
- **Results times, March 2013 to December 2018:** see the top. The file's own check covers September 2026 only. Board-meeting dates for those years would repair it.
- **Missing filings:** a fifth of the 500 have none for June 2022 and for the March quarters of 2009, 2010 and 2011. Absence is not proof of silence.
- **"Late" in bulk:** 46% of companies for March 2021 (the regulator extended the date) and 10 to 33% in most seasons of 2011-12 are paperwork, not trouble. Left out of the main figure.
- **Share counts do not mark demergers:** set beside adjusted prices, a demerger looks like a buyback. Fixed in `code/r12.py`.
- **8 November 2026** was the short Diwali session: Finolex Cables' +20% "reaction" came in it, and it has since lost 19%.
- **Not checked:** nothing was compared with an outside source; profits are as published today, not as first printed.
