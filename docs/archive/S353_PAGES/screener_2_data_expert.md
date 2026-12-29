# Screener: what the data expert would put on it

All 750 shares of the Nifty Total Market, closes of 24 December 2026. "Place" = rank by the site's score. Older places are my rebuild (19 of the best 20 match today; 4 to 8 places off within the best 90).

## 1. "This filter would have caught the winners!"
2. **Answer.** Mostly an illusion of the list. Today's 750 are here *because* they rose. Carried back, the middle one of today's members gained far more than the middle one of those who were members then:

| From 24 Dec of | Today's members | Members of that day |
|---|---|---|
| 2022 | +101% | +48% |
| 2023 | +22% | +3% |
| 2024 | -4% | -12% |
| 2025 | -5% | -9% |

Even with the right members a filter catches losers too. Best 100 places at the start of a year, against the next year (7 of 50 expected by chance): 12, 14, 7 and 11 of the 50 best shares; 2, 1, 7 and 3 of the 50 worst.
3. **Normal.** Four separate years. In 2025 the best 100 were no help at all.
4. **Does not tell.** What any filter will find next.
5. **Show.** No "how this filter did" figure on this page, ever. One line in the notes. Changes yearly.
6. **Sure: 90.** `index_membership_history.json`, long price file (companies that no longer trade included), `s4.py`, `s7.py`.

## 2. "Which are cheap?"
2. **Answer.** The table can only say "costs few times its yearly profit", and that filter misleads.
- 136 shares cost under 15 times profit. 53 of them are banks and lenders, which nearly always do.
- 9 of the others earned over half of their pre-tax profit outside their business (Swan Corp, Vodafone Idea, Signature Global).
- **45 shares drop out in silence:** 34 made a loss, 11 have no four quarters of profit per share.
- Bosch would have headed the list at 3.1 times. True figure: 62. One share became 20 on 23 December, the profit per share is of 25 November.
3. **Normal.** Middle of the 705 with a profit: 31 times; half lie between 18 and 53. The 136 "cheap" ones: -15% in a year, middle place 538.
4. **Does not tell.** Whether the price is low for a good reason.
5. **Show.** As a column by choice, never as a ready filter. Head it "price, in years of profit"; never "cheap" or "value". Always print "45 of 750 have no figure". Touching a row: the four quarters added up. Price part daily, profit part each quarter.
6. **Sure: 85.** `quarterly_results.csv`, `corporate_actions_log.json`, `s3.py`.

## 3. "Which are at a record high?"
2. **Answer.** 12 closed at their highest on 24 December. The file flags 74: it counts everything within 5%.
The "record" itself is unsure: for 38 shares the list's high is too low by over 1%, for 27 by over 10% (MMTC 121 in the list, 1,249 in January 2010; JP Power 27 against 141). And 172 of the 750 have been traded for less than five years: their record is the high of a short life.
3. **Normal.** A usual day of the past year brought 17 or 18 record closes (8 days in 10: 5 to 34), so 12 is an ordinary number. Today no share is flagged wrongly: the faulty ones are all far down.
4. **Does not tell.** That a high is a reason to buy or to sell.
5. **Show.** Use the one-year high instead: every share over a year old has it, and the rule uses it. "Highest since it was listed, March 2025" where that is all there is. Daily.
6. **Sure: 90.** `all_time_highs.csv` against both long price files, `s2.py`.

## 4. "How old is each figure in this row?"
2. **Answer.** One row holds figures of four ages:

| Figure | As of | Gaps |
|---|---|---|
| Price, place, distance from the high, market value | 24 December | none; the 12-month change missing for 17 young shares |
| Sales and profit | quarter to 30 September; four companies older | published 31 days after the quarter in the middle case, one in ten after 43 |
| Profit per share | read on 25 November | wrong after a later split: Bosch, Tech Mahindra, Choice |
| Promoters' share | the last change | no row for four shares; 35 stand at 0 because they have no promoter |

3. **Normal.** Until late January every profit figure is of September. From then, for four to six weeks, half the table is a quarter newer than the other half.
4. **Does not tell.** When a missing company will report.
5. **Show.** The date in the column head, once; a pale figure and its own date where one row is older. Touch: the date. Daily and quarterly.
6. **Sure: 90.** Ranking table, `quarterly_results.csv`, `results_filings.parquet`, `promoter_holding.csv`.

## 5. "Strong, and not yet far from its high"
2. **Answer.** The second half of the wish is already in the first. Of the best 100, 97 are within 20% of their one-year high and above their 50-day average. "Within 20% of the high" removes three names.
The wish that does change the list is a pull-back: best 100 **and** 10 to 20% below the high. That gives 7: Cupid (5th), Sky Gold (41st), Sigma Advanced (50th), Shilpa Medicare (55th), Bosch (60th), HEG (81st), Welspun Corp (97th).
3. **Normal.** Of all 750: 324 within 20% of the high, 251 above the 50-day average, 210 both, 282 above the 200-day average.
4. **Does not tell.** Whether a pull-back ends or goes on.
5. **Show.** A live count beside each filter ("97 left"), before it is applied; two filters that say the same show the same count. Daily.
6. **Sure: 90.** Ranking table, `s4.py`, `s8.py`.

## 6. "Small companies in medicines"
2. **Answer.** 43 small and micro companies in healthcare; 13 of them in the best 100, led by Sai Life (4th), Akums (14th), Rubicon (17th), Piramal Pharma (22nd), Acutaas (24th).
3. **Normal.** 13 of 43 is a lot: 100 of 750 would give about 6. Healthcare is the strongest large sector just now.
4. **Does not tell.** What the company makes: "healthcare" holds hospitals, drug makers and laboratories. A finer name exists for all of them (`classification.csv`, four levels).
5. **Show.** Sector, then size, each with its count. The sector names must come from one source: for the 750 two of them differ between our files, but for the 405 smaller companies **381 differ** ("Non-Energy Minerals" for a steel pipe maker). Daily for places, twice a year for sizes.
6. **Sure: 90.** Ranking tables, `classification.csv`, `s4.py`.

## 7. "It is 60th, that one is 85th. Is that a difference?"
2. **Answer.** Hardly. How far a place moves in the middle case (one in ten moves further than the second figure):

| Place today | In a day | In a week | In a month |
|---|---|---|---|
| 1 to 20 | 2 (7) | 4 (18) | 10 (84) |
| 21 to 90 | 8 (23) | 17 (57) | 40 (173) |
| 91 to 400 | 19 (56) | 45 (122) | 94 (248) |
| 401 to 750 | 17 (56) | 39 (127) | 84 (251) |

3. **Normal.** See the table: past year, 252 sessions.
4. **Does not tell.** Which way it will move.
5. **Show.** Whole places, no decimals of the score. Beside the place a small line of the past year. Sorting by "climbed most this month" mostly sorts this noise in the lower half: offer it for the best 200 only. Daily.
6. **Sure: 80** (my rebuilt places add a little movement of their own). `eng.py`, `s4.py`.

## 8. "I found seven shares. Will the same filter find them next month?"
2. **Answer.** About half of them. Best 100 with both filters gives 95 names today; on average over the past two years 54 in 100 were still there a month later, 32 in 100 after three months.
3. **Normal.** The number itself moves: 95 today, 91 a month ago, 51 two months ago.
4. **Does not tell.** What the leavers did.
5. **Show.** After filtering, "new since last month" as a small mark on the row. A saved filter names its date. Monthly.
6. **Sure: 80.** `s7.py`.

## 9. "Which are growing?"
2. **Answer.** Profit for the quarter to September: middle company +21% on a year ago, +20% per share. But for 64 of 681 companies total profit grew over 10 points faster than profit per share: new shares were issued and each owner's slice is smaller. For 34 the gap is over 25 points. 195 companies grew over 50%; 13 of them started from under Rs 10 crore.
3. **Normal.** One quarter's growth over 50% is one company in four: not rare, not proof.
4. **Does not tell.** A one-off: a quarter three times the company's usual one occurred at 67 of 715 in the last seven quarters.
5. **Show.** Growth **per share**, with "from a loss" and "from almost nothing" as words, not percentages. Touch: both quarters in rupees. Quarterly.
6. **Sure: 80.** `quarterly_results.csv`, `s3.py`, `s8.py`.

## 10. "My share is not here."
2. **Answer.** This table holds 750 of the 2,676 companies on the exchange's list. About 460 more are ranked in our other lists; 1,471 are ranked nowhere. Three rows are property trusts, not companies. And 57 of today's 750 once had another short name: someone typing ETERNAL's or V2 Retail's old name must still find it.
3. **Normal.** The 750 change twice a year by 34 to 59 names, and by one or two in between.
4. **Does not tell.** That a missing share is a bad one: it is mostly small or new.
5. **Show.** The search box answers in words: "ranked among the smaller companies, 90th of 405", "listed, not ranked", "now called ...". Never an empty table. Twice a year.
6. **Sure: 85.** `listed_equities.csv`, ranking tables, `index_membership_history.json` (symbol changes).

---
## Columns and filters
**On a phone, four:** company (sector in small print under it) · place · below its one-year high · change over 6 months.
**On a computer, nine:** company · sector · size group · place · place a month ago · 6 months · 12 months · below its one-year high · traded a day.
Left out on purpose: the score itself (no meaning alone), four more return periods, market value beside a size group, "persistence", the "volume" word (490 of 750 say "Low").
**Filters, six:** sector · size · best 90 / 200 / all · distance below the one-year high, as a range from-to · above or below the 200-day average · traded a day, at least. (53 of 750 trade under Rs 5 crore a day, 143 under Rs 10 crore; of the best 90, one.)
**The one that would mislead most:** "price under 15 times profit". 136 hits: 53 are lenders, 9 live on income from outside their business, one (Bosch) was wrong by a factor of 20, and 45 shares vanish without a word. Second: "at its record high": 74 flagged, 12 true.

## Three short lists
**Asked, but our data cannot answer**
- Debt, cash flow, return on capital: in no file.
- What a company actually sells, beyond four levels of labels.
- Who else holds it (funds, foreigners): only promoters.
- Is a share due to be dropped from the index?
- Forecasts of profit.

**Tried and dropped**
- "Shares the ranking found early": it needs today's winners first, and that is item 1's trap.
- A quality filter from four quarters of results: 83 of 710 profitable companies earned over half of the year's profit in one quarter.
- A "volume" column: two of three shares say "Low" on 24 December, the session before a holiday.

**Not checked**
- Profit per share against the companies' own papers.
- The sector names of the 750 against the exchange's own today.
- The other lists (Nifty 1000, smaller companies) beyond the sector names and the counts given.
