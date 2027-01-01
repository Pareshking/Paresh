# Indices and Sectors, round two: market data expert (29 December 2026, prices of 24 December)

## Indices

| Mine | Verdict | Why |
|---|---|---|
| 1. Style indices after launch | **merge** (strategist 1, data scientist 1, fund manager 2) | One finding. Strategist's table against the parent list is the fairest; my dividends beside it. |
| 2. Last year's best index | **merge** (fund manager 1) | Same answer four times; his pairs of bars per year. |
| 3. Which index for my shares? | **keep**, with strategist 10 | Nobody else measures the luck band (5 to 8 points a year either way). |
| 4. Does the fund give the index? | **merge** (fund manager 4 and 5) | His "can I sell it" and the day of 4 June 2024 are better; mine adds what is lost: 0.6 points a year, 0.9 for style funds. |
| 5. Dividends left out | **change** | No item of its own: a pale piece on every bar (data scientist 10). |
| 6. What is inside? | **merge** (strategist 7) | Same weights (53 and 29 for the ten largest). His picture. |
| 7. How far each falls | **change** | Market has large and small. Keep style, state-owned and Next 50 only. |
| 8. The same thing twice? | **merge** (strategist 4) | Keep one line of mine: Total Market and Nifty 500 were never over 1.0 point a year apart. |
| 9. Joining the index | **merge** (data scientist 8) | Same result; folded. |
| 10. Why so many new ones? | **merge** (data scientist 3) | One line of mine: 19 began in 2024, the year of the record; 12 have trailed since. |

**New A. "The Nifty 500's record is 27 months old. Is that so for every index?"** No. Of 104 indices with over two years of life, 22 made a record in the last month (banks, finance, healthcare, Nifty 50 Equal Weight, Smallcap 50) and 47 in 2026: the Nifty 50 on 2 January, Midcap 150 on 13 August. 49 have waited as long as the 500 or longer, 38 of them since the same week of September 2024; Media since January 2018. *Show:* one dot per index by date of its record, touch for the name. Daily. *Sure:* 92. `all_nse_indices_history` + `recent`.

**New B (a part already decided). "It is above its ten-month average. What is that worth?"** Less risk, not more gain. The Nifty 500 ended 68 of 100 months above it since March 2000 (321 months, 48 changes of side).

| Next month, average | After a month above | After a month below |
|---|---|---|
| 2000 to 2012 | +1.9% | 0.0% |
| Since 2013 | +0.95% | **+1.5%** |

Owning it only after months above: 13 times the money against 18 for always, but the worst month-end fall was 29%, not 61%. Since 2013 it cost gain (2.9 against 5.1 times). No dividends, no interest on idle cash, no costs. *Show:* folded under the five-index table. *Sure:* 90.

**The table of five, ready** (now / on 24 November, %; Market's +7.3% for the 500 is of 30 November: choose one day for both pages):

| | On 24 Dec | From 10-month average | From 200-day average | From one-year high |
|---|---|---|---|---|
| Nifty 50 | -1.0 | +5.6 / +6.3 | +5.3 / +5.6 | -4.0 / -3.7 |
| Next 50 | -0.9 | +1.8 / +3.3 | +1.3 / +2.8 | -4.2 / -3.4 |
| Midcap 150 | -0.9 | +0.6 / +2.1 | 0.0 / +1.5 | -5.3 / -4.2 |
| Smallcap 250 | -0.5 | +3.7 / +3.8 | +3.2 / +3.3 | -3.5 / -4.7 |
| Microcap 250 | -0.3 | +1.7 / +4.2 | +1.2 / +3.8 | -8.1 / -7.1 |

*Trap:* this 200-day average counts all days alike; Market's counts recent days more. Print one kind.

## Sectors

| Mine | Verdict | Why |
|---|---|---|
| 1. Strong: the industry or one company? | **change** | Market has the middle share over 12 months. Add the index beside it, and 6 months and 1 month (below). |
| 2. Will a leader go on leading? | **merge** (data scientist 1) | See below. |
| 3. Dear or cheap against itself | **merge** (strategist 8) | Market has medicines only. Leave out metals, realty, media, oil, autos: figure breaks. |
| 4. My share or its industry? | **merge** (strategist 2) | His slider answers the reader; the split stays folded (data scientist 3). |
| 5. How long can one stay down? | **keep**, with fund manager 2 | Next to Market's 27 months: Media 107, state banks 95, Pharma 73. |
| 6. Shelter in a fall | **merge** (strategist 6) | He has "after the low" too. |
| 7. Do profits decide? | **strike** | Market says it, by company. |
| 8. Right industry or right company? | **merge** (strategist 2) | One line. |
| 9. Grown and shrunk | **merge** (strategist 10) | Same count. |
| 10. Which sector figure can I trust? | **change** | A quiet line under each sector: companies, largest one's share, index since when. |

**New. One measure of sector strength for this page and Portfolio.** *Method:* the middle company of the sector among the 750, all members of the starting day, price change over 6 months and over 1 month, less the middle of all 750 (now -8.4% and -2.5%). *Why not the sector index:* the 20 shares are ordinary companies, not giants; six sector indices began in June 2026; textiles has none. The index stands beside it on Sectors only (the two orders agree at 0.83).
*Today, points against the middle of the 750 (6 months / 1 month):* Media +28 / -4 (8 companies), **Healthcare +22 / +8**, Autos +14 / +3, Consumer Services +9 / +2, Realty +8 / -1, Textiles +7 / +8; last: Construction -15 / -2, Cement -13 / -8, Metals -10 / -1, Power -9 / -1. Finance -1 / -2, IT +3 / 0. *Watch:* strong here means "fell less" unless the sector's own change is printed too; start-day or today's members move one sector by up to 5 points (Services). It says where a sector stands, not what follows. *Sure:* 90. All 19 sectors: `sector_strength.csv`.

## Where we differ

- **Style indices:** all right, recounted. By price: 9 of 24 (five years, launch day known), 10 of 27 (with three older than the file), 13 of 31 (three years or more). With dividends: 12, 13 and 16. The last one or two sit on the line, hence 12 against 13 and 15 against 16. Print **13 of 31 by price, "about half with dividends"**.
- **Five best of a year:** ahead in 4 (December to December, no broad ones), 5 (all kinds), 6 (mine: three best, dividends in) of 13. Print "4 of 13" with the method; the message is the same.
- **Leading sector:** by index no at every horizon (mine, 51 of 100, data scientist's 11 indices). By middle company it did lead on, and faded: 85, 68, 55 of 100. Print both in one sentence: "not in anything you can buy; among usual companies once, hardly now".
- **Falls:** I count 14 since 2012 (a new fall can start after each 10% rise), the strategist and the fund manager 10 each; I did not trace their starting rule. The picture is the same (property never held up). Use one of theirs and print the rule.
- **Industry's part in a share's moves:** 7 in 100 (mine, corrected for the extra line) and 9 (data scientist, not corrected). Print "under a tenth".

## My order

- **Indices, first screen:** *"Which index is mine, and has it made a new high?"* 1. New A with the table of five. 2. Style indices after launch. 3. Can I buy it and sell it again. 4. Which index for my shares. 5. Last year's best. Folded: ten-month average, price against profit (from April 2021 only).
- **Sectors, first screen:** *"Which industries are strong, and is it most of their companies?"* 1. Strength, with index beside. 2. My share or its industry. 3. Does a leader go on. 4. Profit against price. 5. How long down, and shelter.
