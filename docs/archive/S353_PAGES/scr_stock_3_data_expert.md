# Second round, Screener and Stock page: data expert (closes of 24 December 2026)

## Known differences, settled from the files

| What | Figures | Which I defend, and why |
|---|---|---|
| **Stuck two days running** | 47 (-37%), 69 (-35%), 251 (-13%), 422 (28 of 100 higher) | Two groups, not a dispute. Recounted once with one definition: one price all day, 1.8% or more down, two days running, usual trading Rs 5 crore (20 days, ending before the trouble), each streak once, since 2010, splits out. **All: 367 cases, 218 shares, 126 months: stuck again next day 63 of 100; a month later middle -16%, higher in 24 of 100.** **Already down 25% in three sessions, as Ratnaveer: 45 cases, 36 months: 78, -40%, 17.** Print the second for Ratnaveer, the first below it. My 69 goes. Any share, any month: 0%, 51 |
| **Under 15 times profit** | 135, 136; warnings 55, 32, "26 of 50" | **136** (profit per share, splits taken out; market value over profit gives 141). A warning says *the figure is odd*, not that business is poor, and other income is a bank's trade. So: one quarter over half the year (11), over half from outside the business, lenders apart (9), split up within the year (4: HEG, Genus Power, India Glycols, Vedanta), over 10% new shares (4): **19 of 136**. "Profit fell" is a fact for its own column |
| **Ratnaveer's multiple** | 29 (mine), 33 (three others) | **33.** I was wrong: my sum used the old, smaller number of shares. Rule: over 10% new shares in a year (44 of the 750) means market value over profit; otherwise profit per share. The two differ by over 10% for 63 of 705 |
| **At a record high** | 74 flagged, 12 true | **12** (highest close in all our price files). The flag means "within 5%": never print it. 14 are at a one-year high |
| **Rupees traded a day** | Sai Life 157 (Dashboard), 96 over 60 sessions; Ratnaveer 142 or 122 | **Middle of the last 20 sessions, exchange's traded value.** It gives the Dashboard's figures exactly (Sai 157.2, Madhya Bharat 9.7, Kotak 734.9). 60 sessions is steadier but differs by half or more for 57 shares, just those whose trade has changed. Under Rs 10 crore: 144. For a stuck share print the last day beside it: Rs 6.7 crore |
| **The best filter of the past** | 1.9 to 0.5 a month; 35 to 12 a year; 27 to 7 a year | One finding, three counts: a quarter to a third is kept. Print **27 to 7**: seven separate two-year stretches and the ten best together, so one lucky filter weighs least |
| **How far a place moves** | four tables | The data scientist's: 60 checks, ranks equal to the held ones. Mine goes |

**Not settled:** Market and Dashboard say 47 of the 750 closed at a one-year low on 24 December. The 47 stands in `breadth_daily.csv`. From the closes I get 43, whatever the window (248 to 252 sessions, 365 days); the 14 highs agree. Healthcare: Market has 68 companies, the ranking file 67. The list on the Screener must come from the same code as the sentence, or a reader will count 43 names under "47".

## A share that cannot be sold
Ratnaveer is still 90th of 405: the score sees last year's rise. In my rebuild each further 10% down costs it about 40 places; 35% lower it would still rank ahead of four in ten. On 24 December three of our shares were stuck (Ratnaveer, AGI Infra, Hubtown), all among the smaller companies, none of the 750.
**Screener:** it stays in its row, never dropped in silence. Place, price and distance from the high are pale, with "stuck since 23 Dec". The filter "leave out marked shares" removes such rows, and "traded a day" counts their last day, not their usual one.
**Stock page:** the band stands above the price: "Last price Rs 296.45. Nobody could be sure to sell at it." The place carries "counted on a price that was no market". No multiple and no "worth" figure in the first screen.

## Screener

| Item | Verdict | Why, in one line |
|---|---|---|
| 1. This filter would have caught the winners | **merge** (data scientist 3 and 4, strategist 2 and 3, fund manager 6 and 10) | Four counts, same files, one sentence where a filter is saved |
| 2. Which are cheap | **merge** (fund manager 7, strategist 8) | Mine adds: 45 shares without a figure must be named, Bosch 62, not 3.1 |
| 3. Which are at a record high | **change** | Replaced by the user's part below; "record" goes to the Stock page |
| 4. How old is each figure in the row | **keep** | Nobody else has it. Dates in the column heads |
| 5. Strong, and not yet far from its high | **merge** (data scientist 6, strategist 4 and 5) | Mine adds the count beside the filter: "takes away 3 of 100" |
| 6. Small companies in medicines | **merge** (strategist 9) | Same 43 and 13. Mine adds: sector names from one file only, 381 of 405 smaller companies carry foreign ones |
| 7. Is 60th better than 85th | **strike**, use data scientist 5 | His ranks are exact |
| 8. Will I find them next month | **merge** (strategist 6) | 60 of 100 still there after a month (his, exact ranks), not my 54 |
| 9. Which are growing | **change** | One column, growth per share; the lesson itself is told on the Stock page |
| 10. My share is not here | **keep** | The search must answer: ranked elsewhere, not ranked, or renamed (57 of the 750) |

**The user's part: new one-year highs and lows, last 20 sessions** (27 November to 24 December). **137 of the 750 made a high, 111 a low, none both.** Highs: healthcare 30 of 67, automobiles 17 of 49. Lows: power 8 of 23 (no high), construction 8 of 23, metals 7 of 27. 89 of the best 100 are among the highs, none among the lows. Of the 137 highs 45 still stand within 2% of it: so the date must be in the list. Three of the highs belong to shares under a year old: "since listed". Open: sentence, two counts, filter. Folded: the list with sector and date of the last one. Market links here. The word is "one-year", never "record".

**New (one).** *"Which rows need a second look before I trust them?"* **184 of the 750**, one in four, carry something that bends a figure: one quarter made over half the year's profit (84), over 10% new shares (44), split, bonus, rights or split-up within a year (35), a loss (34), scored on 3 or 4 of 5 periods (17), no four quarters (11). One small mark on the row; touch says which. With fund manager 9 (restricted, stuck). Files: `quarterly_results.csv`, `share_counts_since_1998.csv`, `corporate_actions.parquet`, ranking table.

**First screen answers:** "Which shares are strongest today, and what narrows them to my wish?"
**First five:** the table with place and dates in the heads (4) · filters with the number left (5, 6) · highs and lows · the mark (new) · what a filter's past is worth (1).
**Phone:** share with sector · place · 6 months · below its one-year high. **Computer:** those four · place a month ago · size · ordinary day's move · traded a day · price in times of profit (marked).
**Filters:** sector · size · place · distance from the one-year high, with "new high / new low" · traded a day · leave out marked shares.

## Stock page

| Item | Verdict | Why, in one line |
|---|---|---|
| 1. Can I get out | **merge** (all four) | One band, my recount above |
| 2. How is it doing, its own doing | **merge** (all four) | Use the sector's middle share against the middle of the 750, as every page does; not my sector indices |
| 3. How strong among the others | **merge** (strategist 8, data scientist 9) | Mine adds "of 750" or "of 405", always written |
| 4. How far below its high, which high | **merge** (data scientist 3 and 10) | His calendar point leads: ITC is 27% under today, 11% in a month at the same price |
| 5. Is the company earning more | **keep**, with strategist 6 | Per share first: Ratnaveer +60% and -1% |
| 6. Is it expensive | **merge** (strategist 7, fund manager 6) | Sai Life 127, Ratnaveer 33, ITC 20; ITC's one-off year |
| 7. When does the next news come | **keep**, with fund manager 8 | Mine adds last year's dates: 29 January, 31 January, 5 February |
| 8. Why does your past price differ | **change** | Becomes the block "about these figures" (new, below) |
| 9. Who owns it | **merge** (fund manager 9) | His sum is right: 45.5 divided by 1.175 is 38.7, no sale |
| 10. Is it on your list | **change** | One sentence, link to Actions |

**New (one).** *"What must I know about these figures?"* One short block per share, only the notes that apply, before the first table:
- **Sai Life:** "Listed 18 December 2024: every figure covers two years."
- **ITC:** "Hotels split off on 6 January 2025, earlier prices restated. Dividends of Rs 14.50 are not in the -27%. Its high of a year ago leaves the count in January. No promoter."
- **Ratnaveer:** "Stuck since 23 December. New shares: 58% more in a year. The company alone, not a group. Ranked among 405 smaller companies."

451 of the 750 need no such note, 225 one, 74 two or more (under five years listed counts as one). Files as in the Screener's new item.

**First screen answers:** "What is it, how is it doing, and is that its own doing?" When it is stuck: "Can I get out?" comes first.
**First five:** the band, if it applies · 2 with the notes · 3 · 4 with the calendar · 5 with 6.

**Not checked:** why the lows differ (43, 47) · the 45 cases one by one · AGI Infra's and Hubtown's news · the places at lower prices come from a rebuild that puts Ratnaveer 68th today, not 90th, so only the steps count.
