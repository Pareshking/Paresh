# Screener: which columns know something, and which only look as if they did (data scientist)

Closes to 24 December 2026. Written as checked; code in `code/` (sf.py, s1.py to s3.py).
**How the past was counted.** Every member of the list *on that date*, ranked each month end with the site's score rebuilt from closes (it equals the held ranks: middle gap 0): Total Market 61 checks since November 2021, Nifty 500 203 checks since January 2010. "Ahead" is against the average member in the same months. The unit is the month, the separate quarter or the separate year. t under 2: chance can do it. Before costs. The two lists overlap since 2021.

## 1. "Which column should I sort by? Does the top of any column do better afterwards?"
**Answer.** The top 50 of each column, held a year, against the average member (Nifty 500, 16 separate years; Total Market only 4, so in brackets no weight):

| Sorted by | Next month | Next quarter | Next year | Lost 30% or more in the year | Gained 50% or more |
|---|---|---|---|---|---|
| The site's score | +0.9 (t 4.1) | +1.8 (2.9) | +10.1 (3.3), ahead in 13 of 16 | 10 of 100 | 21 |
| 6-month return | +0.8 (4.0) | +2.1 (3.1) | +9.1 (2.7) | 14 | 22 |
| 12-month return | +0.8 (3.6) | +2.1 (3.2) | +6.4 (2.1) | 14 | 22 |
| 1-month return | -0.2 | -0.3 | +1.9 (0.6) | 16 | 21 |
| Nearest its one-year high | +0.4 (1.7) | +1.0 (1.5) | +6.6 (2.5) | **8** | 19 |
| Furthest below its high | -1.0 (-2.8) | -2.6 (-2.1) | -13.9 (-4.2) | **31** | 16 |
| Most trading today against usual | 0.0 | -0.5 | -2.1 (-0.9) | 16 | 20 |
| Jumpiest | -1.0 (-3.5) | -2.1 (-2.0) | -5.2 (-1.4) | **31** | 19 |
| Calmest | 0.0 | +0.1 | -2.4 (-0.7) | **5** | 13 |
| All members | 0 | 0 | 0 | 15 | 18 |

**What is normal.** Four columns are really one: 6-month, 3-month and 12-month return and nearness to the high agree with the score by 0.76 to 0.89 (1 = the same order). On the Total Market since 2021 the direction is the same, the certainty is not (score +0.5 a month, t 1.6; +2.7 a quarter, t 3.1).
**Does not tell.** Fifty shares, not one: a single share of the top 50 still trailed the average in about half of all months.
**How to show.** Score as the standing order. One line under a chosen order: "the top 50 by this column: next year ahead in 13 of 16". Yearly.
**Sure: 88.** Long price file, membership history.

## 2. "Which columns still hold in a year, and which are only today's weather?"
**Answer.** How far a share's place in the column is the same later (1 = unchanged, 0 = shuffled), both lists nearly equal:

| Column | A month later | A year later |
|---|---|---|
| Money traded a day | 0.98 | **0.84 to 0.88** |
| How much it jumps about | 0.95 | **0.60** |
| Distance from the one-year high | 0.81 | 0.14 to 0.25 |
| Score | 0.79 | 0.07 to 0.10 |
| 12-month return | 0.92 | 0.05 to 0.09 |
| 1-month return | 0.01 | 0.03 |
| Trading today against usual | 0.06 to 0.09 | 0.08 |

**What is normal.** So a filter on *trading* and *jumpiness* keeps its promise: you get next year what you asked for. A filter on past return describes the past; its place in the column is gone within a year.
**Does not tell.** That returns are worthless (item 1): a weak order can still tilt fifty shares.
**How to show.** Two groups of filters: "what it is" (size, trading, swings, sector) and "how it has done" (score, returns, distance from the high), with one sentence. Changes yearly.
**Sure: 93.** Same files.

## 3. "I built a filter that would have made a fortune. Should I trust it?"
**Answer.** Take off three quarters. I tried 497 filters of one to three conditions (returns, distance from the high, averages, swings, trading, seven sectors) on the Nifty 500 and kept the best ten of each two-year stretch. In the years they were chosen on they led by **27% a year; in the next two years by 7%**. By stretch: 31 then 15, 28 then 17, 30 then 8, 22 then 6, 25 then 3, 28 then -3, 24 then 5. The single best filter turned negative in two of seven.
**What is normal.** Simply taking the top 50 by score gave about as much (+10 in the next year) with nothing chosen.
**Does not tell.** Which filter will be the next winner.
**How to show.** If the page ever shows past results of a reader's filter: never alone. Better show none, and print the sentence "Of 497 filters, the best ten of two years kept a quarter of their lead in the next two". Fixed text.
**Sure: 88.** Seven separate stretches. s2.py.

## 4. "These 750 have done splendidly over three years. Look at the list!"
**Answer.** Today's list is made of those that did well enough to be in it. Three years to 24 December 2026: today's members **+68%** on average (middle share +22%), the members of three years ago **+27%** (middle +3%). Over one year +8% against +2%, over five (from December 2021) +252% against +117%. 190 of the 751 of three years ago have dropped out; their middle share lost 23%.
**What is normal.** Any "average 3-year return" over a screen of today's names carries this error, and more so in small companies.
**Does not tell.** Nothing is wrong with today's figures of a single share.
**How to show.** Do not print averages of past years over today's table, or over a filter's result. If a filter's result needs a past, use the members of the time.
**Sure: 95.** Membership history, long price file.

## 5. "It was 180th last week and is 260th now. What happened?"
**Answer.** Most likely nothing. How far a place moves (middle case; one in ten moves more than the second figure):

| Place | In 1 session | In 5 | In 20 |
|---|---|---|---|
| 1 to 20 | 2 (8) | 5 (25) | 16 (104) |
| 21 to 100 | 9 (29) | 21 (69) | 46 (186) |
| 101 to 300 | 20 (57) | 44 (120) | 88 (237) |
| 301 to 500 | 25 (69) | 56 (142) | 107 (246) |
| 651 to 750 | 7 (26) | 17 (70) | 40 (210) |

And places in the middle say nothing about what follows: next month against the average, places 1 to 200 +0.4 to +0.6, 201 to 500 about 0, 501 to 750 -0.3 to -0.5.
**What is normal.** Scores in the middle are packed, so a small price move jumps a crowd.
**Does not tell.** The reason for a real change.
**How to show.** Five groups rather than 750 places: top 20, top 100, upper, middle, lower; the exact place on touch. A change is printed only if it is larger than usual for that place. Daily.
**Sure: 92.** near.parquet (60 checks), panel.

## 6. "Strong, but not yet too far up: does that exist?"
**Answer.** Yes, and it is the one wish in the brief that the past supports. Among the 100 strongest, those **3 to 10% under their one-year high** did better in the next month than those right at it: by 0.8 points (Nifty 500; 0.8 before 2021 and 0.9 since, t 3.3 and 3.1; ahead in 62% of 203 months) and 0.7 (Total Market, t 2.1). After a year nothing of it is left (+9.8 against +9.9). Strong shares 10 to 20% under the high: no gain in the month (+0.2; -0.7), and 14 of 100 lost 30% in the year against 9.
Today of the 100 strongest seven are 10 to 20% under: Cupid, Skygold, Sigma, Shilpa Medicare, Bosch, HEG, Welspun Corp.
**What is normal.** Of 100 strong shares about 45 stand within 3% of the high, 35 at 3 to 10%, 15 at 10 to 20%.
**Does not tell.** 0.8 points is an average over fifty shares and less than one share's ordinary day and a half.
**How to show.** Distance from the high as a bar with three zones; the filter as "at its high / a few percent under / well under". Daily.
**Sure: 80.** I tested four zones here, not one; both halves agree. s3.py, s4.py.

## 7. "Which of these could halve on me?"
**Answer.** How much a share jumps about is the one column that has told. The Nifty 500 in five groups by daily swing over six months, a year later:

| | Calmest | 2 | 3 | 4 | Jumpiest |
|---|---|---|---|---|---|
| Lost 30% or more | 6 of 100 | 10 | 13 | 18 | **27** |
| Gained 50% or more | 14 | 18 | 19 | 20 | 19 |
| Middle share | +9% | +7% | +6% | +2% | **-6%** |

Since 2021 on the 750: 5, 7, 10, 12, 17 lost 30%; gains rose too (14 to 24).
**What is normal.** Today a share of the 750 moves 2.1% on an ordinary day; one in ten under 1.5%, one in ten over 3.1%.
**Does not tell.** A calm share can fall 30% as well: 6 of 100 did.
**How to show.** Column "ordinary day's move" in percent, and a filter in three steps. Daily, moves slowly. (The Dashboard has the two end groups; the Screener needs the column.)
**Sure: 90.** The page needs it more than any return column.

## 8. "Show me the cheap ones."
**Answer.** The bottom of the price-to-profit column is a list of odd profits. Of the 50 lowest today (up to 8 times a year's profit; middle of all: 30), **26 have a reason to look twice**: in 6 one quarter made over half of the year's profit, in 19 over 40% of the profit before tax was other income, in 7 profit has fallen (of all 750: 39%). 34 of the 50 are lenders, metals, oil or power. Vedanta shows 2.8 because the profit is of the company before it was split up and the price of what is left. Vodafone Idea shows 3.2 on a year that is really a one-off.
**What is normal.** 35 of 733 made a loss and have no figure at all.
**Does not tell.** Whether low price-to-profit pays: 13 quarters of profits are two or three separate years, too few to test, and I did not.
**How to show.** Never the word "cheap", no preset "low P/E". The figure with a mark where one quarter, other income or a split-up made it. After each results season, price daily.
**Sure: 85** on the counts (net profit over market value; profit per share differs in 87 of 739). quarterly_results.csv, ranking table.

## 9. "I took ten from the top. Am I spread out?"
**Answer.** Less than it looks. In the usual month the largest sector gives 6 of the top 20 (one month in ten: 10 or more) and 21% of the top 100, against 14% of all 750. Today healthcare and capital goods have 21 each of the 100 strongest, though healthcare is 67 of the 750. 70 of the 100 are small or micro companies (as in the whole list: 500 of 750).
The brief's second wish: **small companies in medicines**: 43 in the list, 13 of them among the 100 strongest, three in the top 20: Sai Life, Akums, Rubicon.
**What is normal.** A list sorted by strength always leans to what has just run; the sector changes within the year.
**Does not tell.** Links that are in no sector name.
**How to show.** Over every filtered table one line of counts: "23 shares: 9 healthcare, 6 capital goods, 8 others". Touching one narrows the table. Daily.
**Sure: 92.** Today's sector labels are used for the past too.

## 10. "Up 30% in a year: is that much?"
**Answer.** Better than most: the middle share of the 750 lost 5% in twelve months.

| Today | One in ten below | Middle | One in ten above |
|---|---|---|---|
| 1 month | -12% | -3% | +12% |
| 6 months | -30% | -7% | +33% |
| 12 months | -35% | -5% | +60% |
| Under the one-year high | 42% | 23% | 3% |
| Ordinary day's move | 1.5% | 2.1% | 3.1% |

13% rose over 50%, 15% lost over 30%.
**What is normal.** These middles move with the market; they must be today's, not a fixed scale.
**Does not tell.** Whether it goes on (item 2: hardly).
**How to show.** In each column a faint tick at the middle of all 750; no red and green. Daily.
**Sure: 95.** Ranking table.

---

## Columns and filters

**Phone, four:** name with sector · place, as a group (item 5) · 6-month return · under its one-year high.
**Computer, nine:** those four · ordinary day's move · traded a day · size group · 12-month return · price in times of yearly profit (marked when odd). Left out on purpose: 1-month return, volume against usual, exact score: they hold nothing even a month later (0.01 to 0.09), or repeat (score).
**Filters, six:** sector · company size · place (top 20, 100, all that pass) · distance from the high (three zones) · traded a day at least · ordinary day's move at most.
**What would mislead:**
- *"Above the 200-day average" and "within 20% of the high" on top of "top 100"*: 100 and 97 of 100 pass anyway (above the 50-day: 93). Three ticks, one wish. Say so beside the filter: "changes 3 of 100".
- *"At all-time high"*: the flag in our table marks 74 shares; it means within 5%. At their one-year high are 14. And for at least 38 of the 750 the all-time high itself is too low (traps.md).
- *"Volume shock"*: top 50 by trading against usual: -0.5 points in the next quarter, -2.1 in the year, both chance; the order is gone within a month (0.06).
- *"Fallen most" as bargain*: the 50 furthest below their high trailed by 14 points in the next year, in 13 of 16 years, and 31 of 100 lost another 30%.
- *Low price to profit*: item 8.

---
## A reader would ask, our data cannot answer
- Which filter worked for real people? Nobody's trades are here.
- Is it cheap against its own past? 13 quarters are too short.
- Debt, cash, order books, promoters' pledges: in none of the files.
- Which shares are about to be moved by news?

## Ideas that failed
- "Young shares do worse": -1.8 points a year, t -0.8. Chance.
- "Thinly traded shares pay more": +1.1 a year, t 0.5; on the Total Market -0.5 a month. No order.
- "Buy the month's worst": nothing in the next month, -1.3 in the quarter (t -1.8).
- "Calm shares beat jumpy ones" as a return: on the Nifty 500 yes by the month (t 3.5), since 2021 on the 750 no. As *risk* it holds in both (item 7).
- A better mix than the score: I stopped. That is item 3.

## Not checked
- Costs and taxes of acting on any column. The rows of item 1 are before both.
- Whether the four return columns together say more than one.
- Price to profit against later returns. The 750 without eight quarters (17).
- The Nifty 1000 and smaller-company tables: no members of past dates.
