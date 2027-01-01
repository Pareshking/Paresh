# The page of one share: what the data expert would put on it

Closes of 24 December 2026. Three shares throughout: **Sai Life Sciences** (4th of 750, on the Total Market list), **ITC** (262nd of 750, on none), **Ratnaveer Precision** (90th of the 405 smaller companies, on that list; not among the 750).

## 1. "Can I get out?" (first on the page when it applies: Ratnaveer today)
2. **Answer.** Not freely. Ratnaveer closed at Rs 514.55 on 21 December and at Rs 296.45 on the 24th: **-42% in three sessions.**

| Day | Close | Change | Traded | |
|---|---|---|---|---|
| 22 Dec | 411.65 | -20% | Rs 156 crore | fell during the day to its limit |
| 23 Dec | 329.35 | -20% | Rs 22 crore | one price all day |
| 24 Dec | 296.45 | -10% | Rs 6.7 crore | one price all day; the limit itself was cut from 20 to 10% |

Whoever wants to sell waits in a queue. ITC and Sai Life have no such day in their files.
3. **Normal.** In a year, no share of the 50 largest was stuck at its lowest price for a whole day; 7 of the 250 small, 7 of the 250 micro, 21 of the 405 smaller companies were.
Two falls of about 10% or more in a row, the second locked all day: 69 cases since 2016, in 49 different months. In the middle case one more locked day followed, in one of four five or more. Twenty sessions later the middle case stood a further 35% lower; 14 in 100 stood higher.
4. **Does not tell.** Why. No file holds news, and none says what the exchange has asked the company.
5. **Show.** A plain band above everything: "Stuck at its lowest allowed price since 23 December. A sale may not be possible." With the three rows. Daily, while it lasts; then a small mark on the chart. The past cases folded, as counts, never as a forecast.
6. **Sure: 90** on the days, 75 on the past cases (splits taken out roughly; companies that vanished are in). Raw daily prices, `s4.py`, `s6b.py`.

## 2. "How is it doing, and is that its own doing?"
2. **Answer.**

| | 1 month | 6 months | 12 months | Nifty 500, 12 months | Its group, 12 months |
|---|---|---|---|---|---|
| Sai Life | +24% | +87% | +150% | -0.8% | healthcare index +29% |
| ITC | -1.5% | +2% | -27% | -0.8% | consumer goods index -14% |
| Ratnaveer | -26% | +63% | +93% | -0.8% | 250 micro companies +9% |

Over the year's daily moves, market and group together explain 61% of ITC's, 16% of Sai Life's, 11% of Ratnaveer's. ITC moves with its group (which it is a large part of); the other two go their own way.
3. **Normal.** Middle share of the 750 over 12 months: -5%. 21 of 733 rose as much as Sai Life, 136 fell as much as ITC. Moves over 5% in a day, last year: Sai Life 10, ITC 3, Ratnaveer 33.
4. **Does not tell.** The reason for the rest: "its own" is only what is left over.
5. **Show.** Three lines from the same day: the share, its group, the Nifty 500. Touch: the three values of that day. Daily.
6. **Sure: 85.** Price files, index history, `sector_to_index.csv`, `s5.py`. The exchange's capital goods index is live only since June 2026, so Ratnaveer is set beside companies of its size.

## 3. "How strong is it among the others?"
2. **Answer.**

| Place | 6 months ago | 3 | 2 | 1 | Now |
|---|---|---|---|---|---|
| Sai Life, of 750 | 129 | 15 | 40 | 13 | **4** |
| ITC, of 750 | 728 | 709 | 563 | 233 | **262** |
| Ratnaveer, of 405 | 132 | 22 | 10 | 8 | **90** |

Sai Life has been in the best 90 for 47 sessions in a row, since 19 October. ITC was not there on any day of the past year; its best was about 152nd, on 30 November, its worst last, in May.
3. **Normal.** A place between 21 and 90 moves by 40 in a usual month, a top-20 place by 10. A share near the middle by about 90: ITC's climb of 466 places in six months is rare, but it says "no longer falling", not "strong".
4. **Does not tell.** What the company is worth. And 90th of 405 is not 90th of 750: the two must never stand side by side.
5. **Show.** One line of the place over a year, turned so that up is better, with the 90th marked, and "of 750" or "of 405" always written. Daily.
6. **Sure: 85.** Ranking tables (held places), `eng.py` for the days between.

## 4. "How far is it below its high, and which high?"
2. **Answer.**
- **Sai Life:** at its highest close ever, which means since 18 December 2024, two years.
- **ITC:** 27% below its one-year high (Rs 406.60, 24 December 2025). Its highest close was on 26 September 2024; our two files give Rs 490 and Rs 480 for it, because they treat the hotels split-off of January 2025 differently. So: "about 39% below".
- **Ratnaveer:** 42% below a high that is three sessions old. No record date in our file.
3. **Normal.** Middle share of the 750: 23% below its one-year high. ITC is worse off than 6 in 10; 10 in 100 are down as much as Ratnaveer.
4. **Does not tell.** Whether it comes back.
5. **Show.** One bar from the year's low to its high with today's mark. "Highest since it was listed in December 2024", never "record high", for a share younger than ten years. For 38 of the 750 the listed record is too low: print it only where both files agree within 1%. Daily.
6. **Sure: 90.** `all_time_highs.csv`, both long price files, `s2.py`, `s7.py`.

## 5. "Is the company earning more?"
2. **Answer.** Quarter to September against a year ago:

| | Sales | Profit | **Per share** | Shares in issue, one year |
|---|---|---|---|---|
| Sai Life | +23% | +17% | +16% | +1.5% |
| ITC | +4% | -18% | -19% | none |
| Ratnaveer | +35% | +60% | **-1%** | **+58%** |

Ratnaveer is the lesson: the company grew, its owners' slices did not, because it issued new shares (some of them 7 for every 40 held, in August).
3. **Normal.** Middle of the 750: profit +21%, per share +20%. Of 703 companies 25 raised their share count by over 20% in a year without a bonus or split.
4. **Does not tell.** Debt or cash. Ratnaveer's figures are of the company alone, not of a group; so are those of 88 of the 750.
5. **Show.** Small columns for up to 13 quarters, per share as the main row, total profit beneath. Touch: the figure and the day it was published. Quarterly.
6. **Sure: 90.** `quarterly_results.csv`, `share_counts_since_1998.csv`, `s1.py`, `s5.py`.

## 6. "Is it expensive?"
2. **Answer.** Price in years of profit (last four quarters, per share): **ITC 20, Ratnaveer 29** (it was 50 on 21 December), **Sai Life 127.**
3. **Normal.** Middle of the 705 with a profit: 31. Healthcare: 46; everyday goods: 33. Only 25 cost as much as Sai Life, which itself cost 64 in November 2025.
ITC shows how this figure lies. Right after its results it read 27, then **16, 15, 15, 11.5**, then 18. The price had not halved: the quarter to March 2025 held Rs 15,391 crore of other income, twenty times the usual. For a year ITC looked cheap and was not.
4. **Does not tell.** "Cheap" or "dear": not a word for this page.
5. **Show.** One figure with its group's middle beside it, and its own past as a line, with a break marked "one-off in this year". Rule for the mark: one quarter's profit over three times the usual (67 of 715 companies in the last seven quarters). Price part daily, profit part quarterly.
6. **Sure: 85.** `quarterly_results.csv`, `s8.py`, `pe.csv`.

## 7. "When does the next news come, and how much does it move?"
2. **Answer.** None of the three has named a date for its December results. Last year they came on **29 January (ITC), 31 January (Ratnaveer), 5 February (Sai Life)**, always after the close or on a day without trading.

| | Results so far | Usual move on the next session, less the market | On an ordinary day |
|---|---|---|---|
| Sai Life | 8 | 4.3% (largest +11.0%) | 1.3% |
| ITC | 14 | 1.5% (largest +3.5%) | 0.7% |
| Ratnaveer | 14 | 3.7% (largest +14.9%, -12.7%) | 1.5% |

3. **Normal.** Two to three times an ordinary day, in either direction: Sai Life rose after four and fell after four.
4. **Does not tell.** The direction. Eight results are few.
5. **Show.** "Expected around 5 February, as last year; not yet announced", replaced by the real date once filed. The past moves as eight small bars. Daily check, changes quarterly.
6. **Sure: 85.** `results_filings.parquet` (its dates of 2013 to 2018 cannot be used), `board_meetings.csv`, `s7.py`.

## 8. "Why does your past price differ from mine?"
2. **Answer.** We restate old prices after a split, bonus, rights issue or split-off.
- **ITC:** hotels split off on 6 January 2025. Dividends of Rs 14.50 in the past year are **not** in our -27%; with them it is about -23.5%.
- **Ratnaveer:** rights issue, 7 for 40 at Rs 264, on 25 August 2026.
- **Sai Life:** nothing since it was listed.
3. **Normal.** Dividends: 0.4% of the price a year in the middle case; 92 of the 750 paid over 2%, 22 over 4%.
4. **Does not tell.** What the holder of a split-off share got for it: that is a separate share.
5. **Show.** Small marks on the chart at those dates; touch: what happened, the printed price of that day beside ours. One sentence on dividends under the returns, with the share's own figure. When it happens.
6. **Sure: 80.** `corporate_actions.parquet` (from October 2024 only), `corporate_actions_log.json`, `s7.py`.

## 9. "Who owns it, and are they selling?"
2. **Answer.** Promoters' share: **Sai Life** 34.5% (35.2% in June 2025). **ITC** none: it has no promoter, and the page must say so instead of "0%" or a blank. **Ratnaveer** 55.5% when listed in 2023, 42.6% a year ago, 45.5% in May, **38.7% in September.**
3. **Normal.** In a year 533 of 730 companies hardly changed (within half a point); 46 fell by over 5 points, 25 rose by over 2.
4. **Does not tell.** Why. A smaller share is not always a sale: with 58% more shares in issue, Ratnaveer's promoters hold a smaller part of more shares (about 3.2 crore against 2.3 crore a year ago). Nothing here on funds, foreigners or pledged shares.
5. **Show.** One line of steps with the filing dates; the share count beside it. Quarterly.
6. **Sure: 85.** `promoter_holding.csv` (a row only when it changes), `share_counts_since_1998.csv`.

## 10. "Is it on your list, and what would take it off?"
2. **Answer.** **Sai Life:** on the Total Market list since 2 November; 6.5% of it, its largest. **ITC:** on no list; as an outsider it is stopped twice, by its place (262nd) and by being more than 20% below its high. **Ratnaveer:** on the smaller companies' list, 5.9% on 1 December, -33% since; past the 20% line now, so by the rule it leaves on 30 December, if it can be sold at all on the 31st.
3. **Normal.** 20 of 750 are held.
4. **Does not tell.** That the reader should do the same.
5. **Show.** One sentence and a link to Actions. Monthly, and on any day a line is crossed.
6. **Sure: 90.** `holdings_december_2026.csv`, `detail/holdings_now.csv`, `facts.md`.

---
## When a figure is missing or a share is too young
**One rule:** say what is missing, why, and from when it will be there. Never a dash alone, never a zero, never a figure of a shorter period under a longer heading.

| Case | How many of 750 | The words |
|---|---|---|
| Younger than a year | 18 (17 ranked on 3 or 4 periods instead of 5) | "Listed in March 2026. Its place rests on 6 months; a full year in March 2027." |
| Younger than five years | 172 | "Highest since it was listed", not "record" |
| Loss over four quarters | 34 | "It made a loss: no price in years of profit." |
| Fewer than four quarters of profit per share | 11 | "Not enough results yet." |
| No promoter | 35 | "It has no promoter." |
| No promoter filing in our file | 4 | "Not in our file." |
| A trust, not a company | 3 | "A property trust: other rules for results." |
| Results older than September | 4 | the quarter's own name in the head |
| Smaller company (405) | all | "Ranked among 405 smaller companies"; no record-high date in our file; own sector names |

Sai Life: profit per share starts with the quarter to December 2024, so no price-to-profit before November 2025. Ratnaveer: prices from September 2023.

## Three short lists
**Asked, but our data cannot answer**
- Why it fell. For Ratnaveer this is the only question that counts, and we have no word on it.
- Debt, cash, pledged shares, funds and foreigners.
- Orders waiting at the limit: how long the queue is.
- What the company's shares would be "worth".
- Which daily limit applies tomorrow: seen only after it was reached.

**Tried and dropped**
- A single "health" mark for the share: it hides exactly what differs between these three.
- Splitting a year's gain into market, group and own part in points: for Sai Life the split depends on the day it starts; the share of daily moves is steadier.
- Results-day averages with a sign: four up, four down.

**Not checked**
- Profit and share counts against the companies' own filings.
- Which of the two adjusted prices of ITC in 2024 is the right one.
- Whether Ratnaveer traded elsewhere on 23 and 24 December: the other exchange is not in these files.
- Results before April 2023 and the older history of ITC's price in years of profit.
- The date 2 November for Sai Life's first purchase comes from the site's list, not from me.
