# Sectors page, seen by a fund manager

Prices to 24 December 2026. My questions: what does a sector cost me when it goes wrong, for how long, is it really a sector or one company, and is everybody already in it. I did not open the other three lists.

**About the labels.** Each company carries today's sector label. Of the Nifty 500 of January 2010 a quarter have none (they are gone), of 2018 11%. Where I could, I used the exchange's sector indices instead: they hold the members of their day (11 since Feb 2012).

## 1. Which sectors held up when the market fell?

1. **Question.** "I am afraid of a fall. Where is it safest?"
2. **Answer: the ten falls of 10% or more of the Nifty 500 since 2012, high to low.**

| Sector index | Fell less than the 500 in | In the crash of 2020 (500: -38%) | In the last one, Sept 2024 to Feb 2025 (500: -19%) |
|---|---|---|---|
| IT | 9 of 10 (twice by a hair) | 7 points better | 7 better |
| Everyday goods (FMCG) | 8 of 10 | 12 better | **5 worse** |
| Pharma | 7 of 10 | 15 better | 4 better |
| Autos, energy | 6 of 10 each | 7 worse, level | 7 and 13 worse |
| Banks | 4 of 10 | 8 worse | 8 better |
| Metals | 3 of 10 | 9 worse | 1 better |
| Government banks | 2 of 10 (once by a hair) | 10 worse | 2 better |
| **Real estate** | **0 of 10** | 8 worse | 11 worse |

3. **Normal.** The two ends are steady: real estate was hit harder every single time. The safe end is not: **everyday goods, the classic shelter, is now in the deepest fall of its record** (-36% in October 2026; -28% now), without any crash around it. IT did the same: it held in the market's falls and then lost 44% on its own (July 2026). **A shelter from the market is no shelter from itself.**
4. **Does not tell.** Ten falls, one of them deep. Counting only the six falls of 15% or more gives the same order: real estate 0 of 6, everyday goods, pharma and IT 5 each. "Fell less" is not "did not fall". No dividends.
5. **Show.** Sectors down, ten falls across, a filled dot where it fell less. Touch gives both figures. Changes only with a new fall.
6. **Sure: 90.** `indices/all_nse_indices_history`, `nifty_500` in the same file.

## 2. How long can a sector stay under water?

1. **Question.** "My sector is down 30%. It always comes back, does it not?"
2. **Today.** Below their highs: media -56% (since Jan 2018, 107 months and counting), IT -31%, everyday goods -28%, real estate and energy -20%, metals -17%. Pharma, banks: within 3%.
3. **Normal, since Feb 2012.**

| | Worst fall | Longest wait for a new high | Years ended in loss |
|---|---|---|---|
| Media | -73% | 107 months, still open | 44% |
| Government banks | -75% | 94 | 42% |
| Pharma | -53% | 73 | 37% |
| Real estate | -59% | 57 | 45% |
| Autos | -62% | 47 | 23% |
| Metals | -64% | 39 | 38% |
| IT | -44%, July 2026 | 35 | 33% |
| Everyday goods | -36%, Oct 2026 | 27 | 22% |
| Banks | -48% | 25 | 20% |
| *Nifty 500* | *-38%* | *27, still open* | *20%* |

   The market waited 27 months at most; six of these nine sectors have waited three years or more. "The market always comes back" is true of the market.
4. **Does not tell.** The file starts in 2012: real estate, metals and government banks had higher prices in 2008, so their true wait is longer. No dividends.
5. **Show.** One small picture per sector, hanging from its high; sorted by months waited. Touch: date and depth. Daily.
6. **Sure: 92.** Same file.

## 3. Am I buying a sector, or one company?

1. **Question.** "I want telecom. What do I get?"
2. **Today (full value, the 750).** Largest company's part of its sector: Bharti Airtel **74% of telecom**, Larsen & Toubro **69% of construction**, Reliance **54% of oil and gas**, UltraTech 40% of building materials, Adani Ports 39% of services, TCS and Titan 31% each. The broad ones: capital goods 10%, financials 11%, autos 13%, healthcare 14%.
   What it hides, 2026 to 24 December: construction -8%, **without Larsen -32%**. Consumer services +2%, without Eternal -8%. Oil and gas -15%, without Reliance -7%.
3. **Normal.** In 180 sector-years since 2016 leaving out the largest company moved the result by 4 points in the middle case (14 in oil and gas, 13 in telecom, 10 in construction); it turned a gain into a loss, or the reverse, in 11. The sector's sum beat its middle company in 74% of them, usually by 5 points.
4. **Does not tell.** The sector's index may weigh the companies otherwise; we hold no index weights. Today's labels.
5. **Show.** Beside every sector result, two more: without its largest company, and its middle company. Bar of the largest one's part. Monthly.
6. **Sure: 86.** `lists/market_caps`, share counts x closes, `classification`.

## 4. How much of my share's result is its sector?

1. **Question.** "My share fell 20%. Was it the sector?"
2. **Answer.** Mostly not. Of all the differences between shares of the Nifty 500 in a year, their sector explains about **15 parts in 100**. In 2026: 13.
3. **Normal.** From 3 (2019) to 25 (2020), never more in 17 years. It still tilts the odds: in sectors whose middle company beat the index, 66 of 100 shares did; in the others 31.
4. **Does not tell.** Today's labels; sectors with fewer than eight companies left out. A broad label ("financials") hides that a lender and an exchange are different trades.
5. **Show.** One sentence and two bars: 66 and 31. The reader's sector named if he picks one. Yearly.
6. **Sure: 88.** `adjusted_close_2008_on`, dated Nifty 500.

## 5. This sector led, that one lagged for years. Does it turn?

1. **Question.** "IT has been bad for so long. Is its turn near?" (The Dashboard says the year's best sector seldom leads again; this is the other half.)
2. **Answer.** No timetable in either direction. After three years, the three worst of 12 sector indices beat the Nifty 500 over the next three in 6 of 9 cases, by 1 point on average (from -33 to +33); the three best in 4 of 9, 4 points behind on average.
3. **Normal.** Leads are short: a sector among the best three by 12-month gain was still there half a year later in 46% of cases, a year later in 25%; by luck alone 27%. The middle stay is two to three months, the longest 19. Now: pharma (+39%), media, government banks.
4. **Does not tell.** Nine starts that overlap are about three separate stretches. Half-year figures share months with the start, so part of the 46% is built in.
5. **Show.** One sentence. A strip of the best three month by month since 2013. Monthly.
6. **Sure: 85.** Same index file.

## 6. Is everybody already in it?

1. **Question.** "Everyone talks about capital goods. Am I late?"
2. **Today.** Compare a sector's part of all trading in the 500 with its part of the value:

| | Of trading (21 sessions) | Of value (30 Sept) | Usual part of trading | Higher now than on |
|---|---|---|---|---|
| Consumer services | 6.2% | 3.9% | 3.2% | 95% of days |
| **Capital goods** | **12.4%** | 8.9% | 4.7% | 93% |
| Power | 4.2% | 4.7% | 3.0% | 84% |
| Healthcare | 7.6% | 7.2% | 6.2% | 70% |
| Oil and gas | 4.2% | 7.5% | 7.2% | **2%** |

3. **Normal, since 2016.** Every large sector has had its crowd: healthcare 16% of trading in Oct 2020, IT 15% in Oct 2020, metals 15% and chemicals 5% in May 2021, capital goods 19% in June 2025.
4. **Does not tell.** Crowds can grow for years: capital goods' part of the value rose from 2.8% (March 2020) to a record 8.9%. New companies listed in it lift both figures. Not a sell sign.
5. **Show.** One row per sector: today's mark on its own range since 2016. Weekly.
6. **Sure: 84.** `traded_value_2008_on`, dated Nifty 500, share counts.

## 7. It has become a giant of the market. Then what?

1. **Question.** "This sector is now the biggest it has ever been. Good or bad?"
2. **Today.** At a record part of the 500's value (30 Sept): capital goods 8.9%, metals 5.6%, services 2.4%. At their lowest since 2015: everyday goods 5.4% (13.2% in March 2020), oil and gas 7.5% (14.1%). IT 6.1% (15.7% in Dec 2021).
3. **Normal.** 14 times since 2017 a sector reached a new record part and three years have passed. It then trailed the 500 in 7 and led in 7. **But of the four that were already large (8% or more), all four trailed:** autos from Dec 2017 (-37 points in three years), financials (-12) and everyday goods (-25) from June 2018, IT from Sept 2021 (-45). The winners were small ones growing: capital goods from 4.2% (+85), chemicals from 2.2% (+75), consumer services from 1.5% (+61). Capital goods is now one of the large.
4. **Does not tell.** Four cases is an anecdote with numbers; the line at 8% was drawn after looking. "Record" counts from 2015 only.
5. **Show.** Lines of each sector's part of the market since 2015, the record marked. Quarterly.
6. **Sure: 62** for the pattern, 88 for the shares of value.

## 8. All my shares are in one sector. What does that risk?

1. **Question.** "I work in IT and own ten IT companies. How bad is that?"
2. **Answer.** Ten shares from one sector against ten from anywhere, at random, 64 starts since 2010: a loss of 20% or more in a year came in 11.5% of cases against 8.8%; 20 points or more behind the index in 12% against 8%; over three years 27% against 22%. A chance of +50% is about the same (17% and 15%). So: more risk, no more reward, but **less difference than people fear, because most of a share's fate is its own (item 4).**
3. **Normal.** The average hides the bad choice: real estate, media or government banks at the wrong time (item 2).
4. **Does not tell.** Random companies, equal money. Today's labels: companies that vanished without one are missing from the one-sector lists. Your salary may hang on the same sector; that is not in here.
5. **Show.** Two bars a row, three rows. Yearly.
6. **Sure: 80.** As item 4.

## 9. Which sectors are selling me new companies?

1. **Question.** "So many new issues in this field. Is that a good sign?"
2. **Today.** Of the 750, consumer services has the most new blood: 29% of its value was listed in the last three years (15 of 43 companies); then capital goods 15% (24 of 121), consumer durables and autos 10%. Chemicals 0.3%, real estate 1%. Among all listed companies with a label, capital goods brought 79 in two years; its usual two-year number since 2015 is 27.
3. **Normal.** Not testable: too few finished waves. My experience says owners sell when buyers are generous; our data cannot prove it.
4. **Does not tell.** "New" includes parts split off, and companies coming from the other exchange. 253 of the 631 new names have no sector label, so counts are too low. Earlier years miss those that have left.
5. **Show.** One bar per sector: part of its value that is under three years old. Quarterly.
6. **Sure: 72.** `lists/listed_equities`, `market_caps`, `classification`.

## 10. Where are the founders cutting their stake?

1. **Question.** "Do the people who know the business best sell?"
2. **Today (year to 30 Sept 2026, Nifty 500).** Stake down by a point or more: metals 35% of companies (6 of 17), power 24%, financials 23%, healthcare 20%. None in chemicals, construction and building materials. All sectors: 13%.
3. **Normal.** Only metals stands far above its own past (17%); consumer services far below (7%, usual 23%). Metals is also at a record part of the market (item 7).
4. **Does not tell.** 10 to 20 companies a sector: one or two decide the figure. A stake also falls when the company issues shares.
5. **Show.** Sorted dots, usual as a small line; count beside the percentage. Quarterly.
6. **Sure: 70.** `promoter_holding`, companies with a founder's stake only.

---

## A reader would ask; our data cannot answer

- Which sectors foreign or Indian institutions buy: no split by sector.
- Why a sector rises: orders, prices of oil or metal, rules, rates: none held.
- Sector results before 2012 with the members of the day; the great falls of real estate and metals in 2008.
- How heavy each company is inside a sector index.
- What a sector fund costs.

## Tried, and failed or too weak

- **"In some sectors shares get stuck more often."** Power has 34 long stuck spells per 100 company-years, IT 13, autos none; but five companies make all of power's and three all of IT's. It is about companies, not sectors.
- **"The worst sector of the last year rebounds."** The three worst led in 6 of 13 years, the three best in 5. Rank of one year against the next: no link (0.01).
- **"A sector's price for its profit tells when to buy."** Not tried in depth: under six years since the counting changed; left to the others.
- **Defensive sectors as a rule.** See item 1: worked for years, failed this time for everyday goods.

## Not checked

- Labels of companies that changed business; sectors here have 14 to 121 companies.
- Whether a sector index changed its rules or its cap since 2012.
- Item 3's figures against the exchange's index weights.
- Founders' cuts one by one: sale, new shares or family.
