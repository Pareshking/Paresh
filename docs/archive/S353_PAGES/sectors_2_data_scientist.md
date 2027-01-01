# Sectors page: patterns, and what is only noise (market data scientist, 29 December 2026)

Closes of 24 December 2026. "The 500" is the Nifty 500 with its members of each date. **Sector names are today's**, carried back: 75% of the 2010 companies have one, 90% in 2018, all now. Results without dividends.

## 1. Is a strong sector likely to stay strong?

- **Answer:** it used to; hardly any more. Rank the sectors by the gain of their middle company over six months. The three best then beat the three worst over the next six months in 85 of 100 starting months in 2010-15 (by 9 points), 68 in 2015-20 (by 4), and only 55 in 2021-26 (by 3): close to a coin.
- **This year it failed outright:** the three best of the half-year to 24 June 2026 (capital goods, metals, power) are among the six weakest since.
- **The index you can buy never showed it:** with the exchange's 11 oldest sector indices the same test finds nothing at 1, 3, 6 or 12 months (177, 58, 28 and 13 separate tries; the best three beat the 500 in 43 to 53 of 100). A sector index is led by its largest companies, and among the three most traded of each sector there was no link either (0.01).
- **What it does not tell:** starting months overlap: 32 separate half-years in all, about 11 in each part. No costs. In the first years a quarter of companies have no sector name (mostly those now gone), which may flatter them.
- **How to show:** a row of sectors, six months ago and now, joined by lines; the crossing lines tell it. Touch: a sector's place at any month end since 2011. Monthly.
- **Sure:** 85. Long price file, dated members of the 500, `lists/classification.csv`, `all_nse_indices_history`.

## 2. A strong share in a weak sector, or a strong share in a strong one?

- **Answer:** the second, though the difference has shrunk. Take companies in the best third of their own sector by gain of the past year. If the sector too was in the best third, they did about 2 points better than the middle company over the next quarter. If the sector was in the weakest third, being strong gave nothing: about half a point worse than the middle.
- **Three parts of the history** (strong sector / weak sector, points a quarter): 2010-15 +2.5 / -1.1; 2016-20 +1.5 / -1.5; 2021-26 +1.7 / +0.8. The first was ahead of the second in 72, 72 and 56 of 100 quarters.
- **A weak share in a weak sector** lagged in 43 of 63 quarters, by 2.3 points.
- **What it does not tell:** 63 quarters; no costs, no dividends; the middle of groups of 30 to 50 companies, not a list you would hold. Strong shares fall together.
- **How to show:** four boxes, two by two; the reader's share lands in one. Boxes yearly; his place weekly.
- **Sure:** 80. Same files.

## 3. How much of my share's movement is its sector?

- **Answer:** less than most think. Of the week to week movement of a company in the 500, about 28 parts in 100 are the whole market, 6 its sector, 66 its own. Even in the most sector-bound one, IT, the sector gives 16 (20 since 2019); metals 13, cement and building materials 11. In capital goods, services, consumer services and textiles it is 2 to 3: the name of the sector says almost nothing there.
- **Rising:** the sector's part was 4 to 5 in 100 until 2019, 6 to 8 from 2020, and 9 in 2026, the highest of 17 years.
- **Over a whole year** the sector explains about 16 parts in 100 of who finishes high and who low (6 in 2019 and 2024, 28 in 2020; 12 this year). 66 of 100 companies end on the same side of the middle as their sector; a coin gives 50.
- **What it does not tell:** a sum of this kind gives about 2 parts in 100 to any extra line, even a useless one: read 6 as about 4.
- **How to show:** one bar per sector in three pieces: market, sector, own. Yearly.
- **Sure:** 88. Same files.

## 4. The market is falling. Which sectors hold up?

- **Answer:** medicines, IT and everyday goods, as a habit and not by luck. In the 15 months since March 2012 when the 500 fell 5% or more, medicines did better than the 500 in 14, everyday goods in 12, IT in 11 (by 4, 2 and 5 points in the middle case). Property did better in 1, government banks in 2, cars in 3.
- **All 70 falling months, both halves** (part of the market's fall they took, to June 2019 / since): medicines 36% / 42%, IT 18% / 60%, everyday goods 54% / 65%; property 220% / 158%, government banks 219% / 149%, metals 136% / 138%.
- **The price of shelter:** in rising months the first three gained only 50 to 89% as much; and it can fail for years: IT fell 44% to 1 July 2026 and everyday goods 36% to 23 October 2026 while the 500 was never more than 19% down.
- **What it does not tell:** 15 months in about eight falls. No dividends. IT has become less of a shelter since 2019.
- **How to show:** one row per sector, two bars: in falling months, in rising months. Touch: the 15 months. Quarterly.
- **Sure:** 90. `all_nse_indices_history` + `recent`.

## 5. The sector is down. Or is it one company?

- **Answer:** ask that of telecom (Bharti Airtel is 74% of the sector's value in the 500), construction (Larsen & Toubro 73%), oil and gas (Reliance 54%), services (Adani Ports 42%), building materials (UltraTech 41%).
- **This year (24 December to 24 December, by company value):** construction -7%, but **-31% without Larsen & Toubro**, and its middle company -28%. Oil and gas -14%, but -4% without Reliance (middle -1%). Household durables +1%, -10% without Titan. Consumer services +2%, -9% without Eternal. Services +8%, +1% without Adani Ports.
- **The even ones,** where the sector figure can be trusted: capital goods (largest 11%), financial services (12%), cars (13%), medicines (15%).
- **What it does not tell:** full company value; the exchange's indices count only freely traded shares and cap the largest, so their figures differ. Start values are worked back from today's (new shares issued in the year are ignored). One year only.
- **How to show:** three marks on one line per sector: whole, without its largest, middle company. Weekly.
- **Sure:** 82. `lists/market_caps.csv`, long price file, members of both dates.

## 6. I hold banks, property and finance. Is that spread out?

- **Answer:** no. Taken against the market, month by month, banks and financial services lead and lag together (0.92; 1 = always), government banks go with banks (0.60) and property with government banks (0.37). The real opposites are medicines and banks (-0.58) and IT and banks (-0.55): when one leads, the other usually lags.
- **It lasts:** the order of all 55 pairs was nearly the same in the two halves (link 0.86). It is one of the steadiest things in our files.
- **What it does not tell:** 11 indices since 2012; it says who moves against whom, not who earns more.
- **How to show:** the reader taps the sectors he holds; the page answers "these move together" or "these balance each other". Yearly.
- **Sure:** 90. `all_nse_indices_history` + `recent`.

## 7. How long can a sector stay down?

- **Answer:** longer than most people can wait. Media has not made a record since 15 January 2018: 107 months, 56% below it now. Government banks waited 95 months (January 2015 to December 2022) and were once 75% down. Medicines 73 months, property 58, cars 47, metals 39, IT 35. The 500's longest wait in the same years: 27 months, the present one.
- **Now:** IT is 31% below its record (24 months), everyday goods 28% (27 months, its longest), property and energy 20% (30 and 29 months). Medicines, banks and financial services are within 3% of theirs.
- **Usual:** property and government banks spent about 60% of all days since 2012 more than 20% below their record; banks 9%, everyday goods 8%.
- **What it does not tell:** starts in February 2012, so older records (property and others in 2008) are not in it. No dividends: government-owned and metal companies pay more than most.
- **How to show:** one line per sector, how far below its record, daily since 2012. Touch: date and depth.
- **Sure:** 92. Same files.

## 8. My share is in the best sector and still falls. Is that odd?

- **Answer:** no. Medicines are the best sector of the past year: its middle company gained 22%, and 77 of 100 rose, but the lowest quarter gained 1% or less and 23 of 100 fell. In IT, where the middle company lost 26%, 18 of 100 still rose; in construction (-28%) 25.
- **Normal since 2011:** in the year's best sector about 86 of 100 companies beat the market's middle company; in the worst about 16. **Both halves:** 86 and 85; 11 and 24.
- **Inside a sector** the middle half of the companies is spread over 33 points in a usual year (29 now); the best and worst sector are 63 points apart (50 now).
- **What it does not tell:** the best sector is known only afterwards: this is no way to choose one.
- **How to show:** one line of dots per sector, the middle marked; touch a dot for the company, type a name to find yours. Weekly.
- **Sure:** 90. Long price file, members of 24 December of each year.

## 9. Medicines are far ahead. Am I too late?

- **Answer:** the figures say neither yes nor no. A sector whose middle company is 25 points or more ahead of the market's over a year has happened 51 times since 2010 (medicines now: 31 ahead). A year later that sector was ahead again in 31 of the 51, by 5 points in the middle case. For medicines themselves: ahead in 2 of 5, and far behind twice (-27 after August 2013, -23 after March 2020).
- **A lead this wide is ordinary:** the best sector is usually 35 points ahead; it was less than today 40% of the time.
- **A place among the three best is short:** 2 months in the middle case, 6 or more in one of four, 19 at most (capital goods, to December 2023).
- **Both halves:** 13 of 23 and 18 of 28 ahead a year later.
- **How few sectors hold up now:** in only 3 of 17 do most companies stand above their 200-day average (medicines 82 of 100, cars 60, services 54); half of the sectors is usual, and it was lower in only 20% of months.
- **What it does not tell:** the 51 cases share a few market stretches. Not whether medicines are dear.
- **How to show:** one sentence, and a line of the lead with the 51 earlier cases as marks. Monthly.
- **Sure:** 80. Same files.

## 10. Does a sector have its season: cars before the festivals, IT in January?

- **Answer:** as a rule, no. Of 132 pairs of sector and month (11 indices, 12 months), 48 of 100 pointed the same way before and after mid 2019: a coin. The link between the two patterns is -0.01.
- **The few that repeat** (government banks ahead in October and November, IT behind in April) are what 132 tries turn up by chance; IT in April may also be its yearly results. Not a rule to trade.
- **What it does not tell:** 7 years in each half; monthly figures against the 500; no dividends.
- **How to show:** one sentence under "sayings that do not hold". Yearly.
- **Sure:** 85. `all_nse_indices_history` + `recent`.

## A reader would ask; our data cannot answer

- Why a sector rises or falls: no news, orders, prices of oil or metals, rules or rates.
- Which sectors foreign or Indian funds bought: flows are held for the whole market only.
- How the sectors looked with the names of then: only today's names are held.
- The exchange's own weights in each sector index, and a true history before February 2012.
- Thirteen of the 37 sector indices start in June 2026 or later: no past to judge them by.

## Tried, and failed or too weak

- **My own first version of item 1:** with one set of starting months the best three won in 75 of 100, "in both halves". With every starting month it fades from 85 to 55. The lucky start is struck.
- **Foreign money and sectors:** to 2021 banks and property rose with foreign buying (link 0.36 to 0.45) and medicines, IT and everyday goods lagged; since then the link is gone for all but property (0.31).
- **Buying the three worst sectors:** no better than the best (items 1 and 9).
- **Last year's order as a guide to next year's** (15 years): link about 0.1.

## Not checked

- Whether today's sector names fit older years; companies without a name (a quarter in 2010) were left out, not traced.
- Company values were worked back for item 5; not compared with the exchange's index weights.
- Sector index levels against a second source; changes in the indices' own rules.
- Costs, dividends and taxes, everywhere. Price against profit by sector: left to the others.
