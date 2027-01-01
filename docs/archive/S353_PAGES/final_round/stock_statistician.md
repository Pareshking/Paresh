# Stock page, read by a statistician (30 December 2026)

Every state, span, overlay, tab and fold read at 1280 and 390 (the switch is `?co=`, not `?s=`). Then fed other real shares through the page's own steps: Tech Mahindra (1:1 bonus), NLC India (tax -186 of 100), Swiggy (losses), Eternal. Rerun: `stock_tmp/feed.py`, `fed.html?co=TECHM`. "750": of its 623 to 629 companies that are not lenders.

**The four real shares are nearly clean: 1, 2 and two readings in 6 are false today. The rest of 3 to 9 is false for the next share or evening.**

| # | Where | It says | True, and how counted | Print | |
|---|---|---|---|---|---|
| 1 | Ratnaveer, Sales, by quarter | "No per cents under them: the profits are too small." | +5, +23, +19, +35% stand right under the bars | In Sales: "The change is on the same quarter a year before." | **must** |
| 2 | Kotak, a share, by year | "Held for each share only since the listing." | Listed long ago (our prices: 1997); we hold three years of results | "We hold three years." | **must** |
| 3 | All shares | 188 headings and sentences typed in `words.js`; about 30 dates typed in `stock.js` | I set Kotak's last close to 434: the picture says 434, the headline "closed at ₹510" | Fill each from data, with its opposite | **must** |
| 4 | Five steps, a loss (`inr` drops the minus) | Swiggy, after tax: "₹1,134 crore, a year before ₹1,151", "profits are too small for per cents" | Both are losses. 69 of 629 would read so. From profit to loss it prints "-106%", the bars below "to a loss" | "a loss of ₹1,134 crore, a year before 1,151" | **must** |
| 5 | Held share under both averages, first screen | Kotak at 434, line 436: "18% below its high; the test sells at 20%" | The test sells it. Of the 210 that pass, the averages are the nearer line for 115. Past 90th is not looked at either | "Below both its averages: the test sells it at its next check." | **must** |
| 6 | Quarter with tax under 0 or over 60 of 100 | It is taken as filed, yet called "without other income" and compared. NLC: after tax "+200%" | Before tax, without other income: -64% (562 to 202). 78 of 629 in this quarter or its twin. **On the page now,** "Of ₹100": Sai Life April to June 2025 "+₹15.6", like for like +17.8; Ratnaveer January to March 2025 "+₹0.3", about +3.8 | "as filed; not compared", as for a one-off | **must** |
| 7 | Times of profit after a split or bonus | Tech Mahindra "19 to 15 times" | 39 to 29: price after the bonus of 30 November, profit a share from before. Bosch 4, true 80. The settled list (`part4_shown_750.csv`) has the same fault | Divide by today's shares | **must** |
| 8 | Place, two weeks or more outside | "nullth, 18 Dec" | 463 of the 750 failed on 18 and 24 December | The last week with a place, or none | **must** |
| 9 | Ranked, but under 12 months of prices | The page stops with a script error | 17 of the 750, 40 of the 405. With 12 months but no earlier place: "it was ." | A state between young and full | **must** |
| 10 | ITC and Ratnaveer, "Two of the last four quarters beat the year before" | ITC: under it "nothing is compared with it" | ITC's second is January to March, against our estimate at the usual tax; the picture shows one. Ratnaveer's second is 1.71 against 1.68, from whole crores; the page calls 2.58 against 2.61 "about the same". A quarter without a twin counts as not beaten | ITC: "One of the three quarters that can be compared beat the year before." Ratnaveer: "For each share, one of the last four quarters clearly beat the year before." | should |
| 11 | Ratnaveer, July to September, "for each share about the same" | True, but only through tax: 13 of 100, a year before 23 | Before tax ₹2.96 against 3.40 a share, about an eighth less; less at every rounding | Add: "Before tax about an eighth less: tax took 13 of ₹100, a year before 23." | should |
| 12 | "Other income" | Sai Life October to December 2025 "₹0.00"; Tech Mahindra "-₹218 crore" and "of the profit it was -8%" | Our column is other income less one-off costs. Below 0 in one of the last four quarters: 208 of 629; the per cent makes no sense for 80 of 623 | "other income less one-off costs"; no per cent when under 0, over 100 or in a loss | should; **must** for others |
| 13 | ₹100 of sales | NLC "₹-5 tax", Swiggy "₹-16 stays with its business" | 86 of 623 have a part below 0 | No picture; the settled words: "It loses ₹16 on each ₹100 it sells." | **must** for others |
| 14 | Young share | "Until then nothing is filed"; "from its fourth the times stand here" | Results to September carry the half-year's money in and out (exchange rule, from memory). Its three quarters are not in a row: the fourth makes no year | "A half-year is filed; the first whole year comes in May." "Once four quarters in a row are held." | should |
| 15 | ITC, money | "The rest went to its owners as dividends" | The rest is 45,580; the fold says 51,735 went to lenders and owners. "The rest: dividends" is typed for every share | "All the rest, and about ₹6,000 crore more, went to owners and lenders." | should |

Could: on the phone, ITC and Kotak, "All": the blue line is named "Market" but is the Nifty 500.

## Counted again
About 210 figures by my own scripts (`stock_tmp/rc*.py`): prices, lines, places, weeks (20, 42, 0 of 54), falls, trading, results days, quarters, parts of ₹100, times, today's index figures, the six others that fell alike. All agree but two:
- Healthcare's middle share over 12 months: 19.8 (72 shares found), page 21.
- Stuck before: 47 cases, 33 stuck again, middle -32%, 9 higher; page 40, 33, -38%, 6. Same direction; the page does not say among which shares.

## Promised in the approved table, not on the page
Rows 2 and 54 to 59 (changed code, no price that day, off the list, file missing): named in `notes.md`. Part 4: 216 of the 750 are not to be shown, each with its reason; the page has words only for "stuck" and "young".

## Not checked
Cash flows, loans, bank money, ITC's parts and owners other than founders against filings; 40 and 71 in 100; 41 in 100; 60 and 14 in 100; years before 2023; companies whose year ends in December (the code says "Year to March").
