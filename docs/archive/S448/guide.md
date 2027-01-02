# Guide: what is not `match`

`pj` = static/newlook/pages/guide/page.js, `fg` = src/newlook/figures/guide.py

This page is the cleanest of the seven: almost every number of the rule comes from the code (`RU`, filled from live_config: 50, 200, 20%, 90, 20, 40%, 15%, 5%, 0.3%, 0.22%, 63, 126, the five weights, the old rule).

| # | The page says | The code does | Verdict | Text / code | Write instead |
|---|---|---|---|---|---|
| 0 | "Both "earned more" and "times its profit" leave out other income ...; banks, insurers and holding companies count as filed." | True of "times its profit" and of a growth a share. The growth of a company's profit ("earned more", the Screener's column Profit, the counts of the 750) takes only lenders as filed: of an insurer and a holding company it leaves other income out. HDFC Life: as filed +16.5%, the Screener's Profit +0.3% | DOES NOT MATCH for insurers and holding companies; the sentence says what should be | pj:175 / profits.py:90, 124-125; price_to_profit.py:155-168 | keep the sentence, mend the count (see Screener, row 0) |
| 1 | Table of ages: "The list of 20: Bought at the close of 31 December 2026, on paper" | The list was made that day; only two of the 20 were bought then, the others between 2 March and 1 December. Dashboard says it right: "Bought or kept on 31 Dec 2026" | DOES NOT MATCH | pj, table of ages / portfolio figures `held[...]['d']` (earliest 2026-03-02), dashboard `changed.sold` 2 | "The list of 20: as it stands since the close of 31 December 2026, on paper" |
| 2 | "Does it move to cash? Only when fewer than 20 pass" | Places also stay empty when those that pass stand in sectors that already hold 8 of the 20, and between March and September a little money stays over (0.2% on 1 January, as the same answer says) | half true | pj:166 / backtester.py:360-387 (`fits`), 870-882 (`cash`) | "Not by choice: only when fewer than 20 can be bought" |
| 3 | "Compared over the same days, neither rule was clearly better." (rules until December 2026) | Fixed text. No code works it out, and no span is named | typed by hand | pj:161 / none | name the days: "Compared on the prices of ... to ..., ..." |
| 4 | "Tried on prices since 2010, those sold many shares that went on rising." | Fixed text, no count behind it | typed by hand | pj:68 / none | same, with the count, or leave out |
| 5 | "Ratnaveer closed at its lowest allowed price on all eight trading days from 22 December 2026 to 1 January 2027, 60% down in all; on seven of them it had no other price all day." | Right today (₹514.60 to 206.00, −60.0%), but the sentence is fixed while the numbers after it ("27 of 100 ... 61") are counted | typed by hand | pj:173 / fg:382 (`stuck_before`) only for the next sentence | fine as a dated example; do not let it grow old: "for example in December 2026" |
| 6 | "On 31 March 2021 ... from 40.4 to 33.2 times in a day on which its price fell only 1%"; "Tata Motors is left out of three quarters"; "over a third of the Microcap 250's in 2025" | The first is right (data/nse_indices_history.parquet: 40.43 and 33.20, close −1.0%). The other two are fixed text beside a rule that stands elsewhere | typed by hand | pj:177 | keep; take the two exceptions from the code that leaves them out (index_counts.py) |
| 7 | "over 1, 3, 6, 9 and 12 months", "3 the most that counts", "about 50 or 200 days", "1,000" | `MOMENTUM_MONTHS`, the clamp of the z-score, the two averages: right, typed | typed by hand | pj:63, 161-163, 167 / config.py:214, calendar_momentum.py:523 | as now |
| 8 | "The Nifty200 Momentum 30 and MSCI's momentum indices use only 6 and 12 months, half and half, and leave out the latest month." | Nothing in the code; it is about others' rules, without a source or a date | not provable here (not looked up outside) | pj:168 | add where it was read and when |

The selling rule's two sentences (known, step a) stand on pj:68, 161, 163.

`match` worth knowing: "past the 90th place among those that pass both filters, and shares of the list that are past no other selling line" is the one wording of the place that is complete: use it on Dashboard, Actions and Portfolio, which leave out the 20% line. "In the first 34 places the two agree" is right. "0.22% to the state and the exchange" is `STATUTORY_COST_BPS`. The formula (natural logarithm, divided by the spread times the root of the days, pulled in at 3) is what calendar_momentum.py does. "the first opening at the last close on or before the same date" too.

Counted again: HDFC Bank 175th of all and 161st as the rule counts; the two orders agree to the 34th place; 20 of the 750 have less than a year of prices; 217 of 750 pass.

Read: about 105 sentences on the screen and about 70 templates. Not match: 9 rows (about 14 sentences). Not checked: what the law says on tax, the licence of the charts, the iPhone's week, item 8.
