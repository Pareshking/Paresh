# The new pages with fresh eyes, beside the approved drawings (S388), 1 January 2027

**Pages done:** Dashboard, Market, Stock page (SAILIFE, ITC), Screener, Portfolio, Actions, Sectors, Indices, Watchlist (empty, and with seven shares), Data, Guide. Each by day at 390, 1280 and 1920 px, by night at 390 and 1280. **Left:** nothing; what was not looked at stands at the end.
How: beside its drawing, every fold opened, every choice pressed once, a program that looks for words over words, dots and lines.

## Mended, worst first
- **Away and Back left a reader up to 759 px too far down.** Firefox brings him back by itself, softly, and its way was added to the frame's jump. The frame does it alone now and jumps to a height, not by a way. Safari forgets "leave it to the page" with every tap on a tab, so the frame says it again wherever he rests. `newlook_check.mjs` plays both browsers' part; with the old frame it fails each time.
- **Light tabs on dark pictures, phone (S356):** "Expect deep falls" on the Dashboard, the price and "₹100 of sales" on the stock page, Bosch on Data. A picture tells the tabs where it is dark; the check looks there from above and below.
- **The Guide says how much lay in cash (S378):** 89% at the end of October 2008, 47% at the end of March 2020, counted from the month ends in `data/backtest_page.json` (not on this branch: without it the old sentence, how few shares passed, stays).
- **Stock page, computer: "How old each figure is" was missing.** The fold was shut by the page itself, and the computer has no line to open it by. It stands open there again, as drawn.
- **Stock page:** no name in the menu was marked; Screener is, as drawn. In "How its place is made" the words stood on the table's last line: room between them. "₹509 Cr" is one bold figure.
- **Dashboard, phone:** "Below: sold at the check" lay over the dots; it now takes the side of the line with room (or its short form). The mark of the last four days was cut by the screen's edge. "market 19% down" stood on a scale line.
- **Dashboard:** the fear index had lost "today" and "usual" beside its figures. The large sentence "₹1 lakh would have been about ₹63,000" stood on the −30% line; it stands between two lines.
- **Market:** the end label of the medicine picture ran into the words above it; a dotted line went through a heading, year lines through "Indian institutions"; "+" stood alone at a line's end.
- **Market, "Does any sign say what comes next?" on a phone:** the names had 42% of the width and ran to six lines; they have half. At 320 px a table was 32 px wider than the screen.
- **Screener, phone:** in rows with a name of two lines the last line stood on the row's rule, 2 px above it: it has room.
- **Actions, computer: the foot had lost its two headings** ("How old each figure is", "What the marks mean"), its light table and the marks themselves: only words stood there. They are back as drawn; the words are the same.
- **Actions:** "Done: two left, two came in." stands in one line on the computer, as drawn; the line above it too. "These are the closes the list used" follows the orders. Boxes for buy prices stand in one row.
- **Portfolio, 360 px: the tables of Nifty 1000 and Smaller were 13 px wider than the screen;** "0.0%" was cut. They fit from 320 px.
- **Portfolio, phone:** the table of months ended exactly at a column, with no sign that it goes on: a piece of the next column shows again, as drawn.
- **Portfolio:** "1  Nov 2026" in the practice table read as a date; it is two columns now. The years before had a box without a roof on the computer. "−5%" lay under the lines on a phone.
- **Sectors, Indices: the dark part began 17 px under its edge, every other part 73 to 90 px** (as drawn, but no other page does so): it has the room the dark parts of the other pages have.
- **Sectors, Indices, the sortable tables:** the headings stood at two heights, the sorted one with its arrow on a line under it. All end on one line over their figures.
- **Indices, phone:** the headline took a fourth line because of the heading rule below; the rule now never costs a line.
- **Watchlist:** the "0" of the scale lay on the blue edge when the market stood near 0; it stands beside it. Upright lines went through the names in the calendar.
- **Data, the long tables** ("All 212 changed days", "What if a split reaches us uncorrected?", the lists on disk): words stood at the right edge of their columns, and the table was so wide that a phone showed two columns and no sign of more. Words begin at the left, a piece of the next column shows.
- **Data, the owner's part** (seen with an owner's answer drawn in my browser only; nothing was sent): a heading stood nearer to the table before it than to its own; the log ran across the whole screen. Both mended.
- **Guide, the picture of 750 shares:** two labels had lost the rim that keeps words clear of dots, so dots went through them. They have it again.
- **"What the marks mean", every page:** the words began at up to four places; now at one, and a second line under them, not under the mark.
- **Narrow phones:** the Dashboard's 20 rows and Indices' six broke words or touched at 320 to 360 px; the columns fit. Portfolio's three small facts stood apart by chance.
- **Names of two lines, every table:** the last line stood on the row's rule. One line in `theme.css` (`.nl`).
- **Headings everywhere:** a sentence's first short word no longer ends a line ("... swapped. In / November"), a short last word no longer stands alone. One line in `theme.js` (`HEAD`).

## For the owner (nothing done)
- Market, "Which sizes led": the words say the Nifty 50 is 2.5 points behind, the picture −2.6%. Two ways of counting (points, and one divided by the other); a reader sees an error.
- Stock page: "first this high on 23 Dec 2026" beside "highest close 24 Dec 2026": right, but hard to understand when the price is near its record.
- Portfolio, "And the sectors it does not hold?": its columns have no headings (as drawn): "6.2%" under "17 companies" is not explained there. A row of headings as in the fold above would do it.
- Actions, "All columns": sorted by the room to the nearest line, but the first column shows the room to the 20% line, so 18.7% stands between 14.7% and 15.5%. On a phone it looks like a mistake.
- Indices: on 31 December the Nifty 50 costs "20.7 times" in the part itself and "20.6 times" in "The whole record since 2012" (20.65, rounded two ways). Momentum 30 is "−23.9%" under its best lead in one picture, "−23.8%" in the next.
- Watchlist, the calendar: with one date known among seven shares it draws seven rows of which six are empty. It fills when last year's days of results are held.
- Data, "A price that does not move": sorted by the last days at one price, which the table does not show; Reliance Infrastructure (16 and 9) stands in the middle and looks out of order (as drawn).
- Screener, "My share is not here": 750, 467, 44 and 1,161 do not add up to the 2,669 of its own sentence; the missing 251 (in the Nifty 1000 only) stand in the small print.
- Headlines on wide screens: they grow to 90 px, as approved, but the page stops at 1,264 px. From 1,536 px on two lines become three (Market, Data, Indices) or four (Portfolio: "afterwards." alone). A limit of about 75 px would keep two.
- Portfolio, "How much money could the list carry?": "the darker one is the smaller" is true by day, false by night. "The full one" would hold for both.
- Portfolio, phone: at the very top the light tabs lie over the dark card "The years before" for about 120 px.
- Screener, computer: where a name takes two lines its flag stands at the column's end, far from the name (Diamond Power Infrastructure).
- "Not here yet" stands in six pictures (2025, the years since 1999): they wait for the Backtest's figures; known.

## Not looked at
- A day with trades, late prices, an empty list: only the evening of 31 December. Backtest: not on this branch.
- Real Firefox, Safari or a phone: only Chromium is here. "Away and Back" is green in all three engines on GitHub (run 53094018754, d27289a7).

## Other days than 31 December (S401, branch s401-days)

Made-up closes in a sandbox of its own, the night's writers run on them, the page's clock set to the hour. Tests: `tests/test_s401_other_days.py`, each fails on the code before it.

| Day | Read | Mended |
|---|---|---|
| Mon 4 Jan, evening | 13 pages; `newlook_check` no fault but the stock page at 320 px | "since 1 January" without its year; selling rules "decide for the first time" in the past; "It is usual" under a loss; "-0.0 points"; +27% beside 28% (cut, not rounded); a bar narrower than nought |
| Mon 4 Jan, 23:59, Monday's closes missing | Dashboard, Actions, Portfolio, Market, Screener, Indices | "Fri 1 Jan, tonight", "If decided tonight"; "45.01 of the 750 shares"; random lists without the day they end; stock page 320 px wide |
| Sat 2 and Sun 3 Jan, evening (go-live) | all pages, Backtest and two stock pages too; `newlook_check` no fault | Friday's closes called "today" (`NIGHTOF` in theme.js: today's until six the next morning); "-1.0% in the year, 0.0% deepest fall" on Indices; "Reported today" on a stock page |
| Tue 5 Jan, 10:00, a day without closes | nine pages | "1 trading day late" where a count reads in figures, not words |
| Thu 28 Jan, evening of the check, and Fri 29 Jan, 11:00 | all pages | "Under the rules from January usually about five would have changed" beside a change those rules had made; "The list rose 0.0%" |
| Fri 29 Jan, evening of the trades; Sat 30 Jan | all pages, all three lists | "Three live months are finished and a fourth is running" on its last evening (Portfolio: four); a share 19.98% below its high counted among "20% or more down", with "can fall 0.0%" before it leaves; December missing in Market's table of who bought and sold, from 4 January until the exchange posts the Indian figure of the month; "Bought or kept at ${DAYEND}" on the smaller list, left by the mend of Saturday: `newlook_check` and a test now look for it on every page |
| Mon 4 Jan with the index files of Friday | eight pages | Friday's level of the market stood as Monday's under two pictures on Portfolio; "carried on with the indices to 4 January" on Market |
| Fri 26 Feb, a made-up fall of 37%, three shares left | all pages | Portfolio named another "nearest" share than Actions (the averages were nearer than the 20% line); "on about 1 day in 1"; 38 lines one on the other in the month's picture; "1 of 100 are"; the Dashboard six pixels wider than a phone |
| The same day with no share left | nine pages | Portfolio: "Prices to the close of" without a day, over four steps to parts that were not there; "Of the 0 it holds, none is up" in the Guide |

The night (`newlook_night.py`): with the five practice ledgers of 1 January all ten pages and 3,213 shares are made; with the nine of 1 February all ten pages. Before the mend Portfolio was left out.

Left: Tuesday 08:30 was not read apart; `newlook_check` was not run on 28 January; the other two lists were read on 29 January only. In a month without a share the Dashboard and Portfolio of the Total Market list show two sentences and no way to the other two lists (Actions has one): the owner's choice. Missing, old and empty files: account B. For B as well: `figures/market.py`, the third figure of `out["gap"]` rows, is cut to two decimals and rounded again on the page (`newlook_check`, 26 February). Without `nse_market_caps.csv` Screener, Guide and Dashboard are not made: the last figures stand.
