# sim: Sectors, Indices, Market

## Sectors
S437, S438, S439 (commit 6666e45e, tests/test_s437_sectors.py, 14 tests)
- S437, 9 places: the list under its four questions (page.js ASK: strong, most, one, fell), heads inside an open row (1M 3M 6M 1Y; "Lead, 6M"; "1M"; "From 1Y high"; "Deepest fall, 3M").
  Left: "A month ago and now" in an open row holds "a to b" under a head that names both days: they are two days of one thing, not two spans.
- S438, 9 pictures with a reading (c-one, c-prof, c-last, c-lift, c-mon, c-deep, c-forty, c-held, c-share) and the reading of the map.
  c-share as the order words it. Who is counted: read in src/newlook/figures/sectors.py (`moved(px, members of ago[12], ...)`) and counted again from the membership file:
  750 on 1 Jan 2026, 749 with a price, 99 of them left since; healthcare 73, of them 13 left since. 8 below -15% by the exchange's own file too.
- S439, 11 places: "Technology" bold in c-share, c-prof, c-mon, c-one, c-lift; "State-owned banks" first in c-deep and c-held; "Nifty 500" bold in c-deep; two legends by "the colour of the text";
  the frame missing at the start in all nine. Left: c-deep starts at the deepest fall, which the line above it names.
- finds S1, S2, S3, S4 mended with it.
- older tests changed because the order asks for the new sentence: test_s415_second_look_h2 (the year of a sector), test_s422_markets ("a year later" is now "a year after that day").
S437 second word of the owner (10:09), S441, S442 and the finds on Sectors (commit 8855e22e, tests in the same file, 22 in all)
- a day repeated in every row, 3 places: the map's reading ("on 1 Dec" twice), the reading of price and profit, the indices of a sector that began on one day (Consumer Services). A share without a place a month ago: "new" (ten highest places, the table of all, an opened share).
  Left: "since 19 Nov 2020", "since 15 Jun 2026" under indices that began on different days: each its own.
- S441: 1 typed sentence, twice in page.html: "In the years since 2011 between 3 and 24 of 100, usually 14". Counted again year by year with the held file: 3 to 24 is with luck taken out, 14 is without; the middle year with luck taken out is 11; 2026 was missing.
  Now from the figures (sector_counts.explained_by_year). First point of a year's picture "1 Jan 2026 to 1 Jan 2026" is "1 Jan 2026, where the year starts". With the clock in January 2028: all years move on, nothing wrong found.
- S442: 5 kinds of links (share, indices#all, portfolio#sectors, market, finer kinds), each pressed at 390 and 1440, all land right. No word without a link found.
- finds: S5/F1 mended for this page (back.js: list, question, row, folds, height, also after a reload); the rest of F1 (folds of the other parts) belongs to frame.js. S6: 18 picks at 390, 412, 360 clear; at 320 two still touch "all 750" (Oil and gas, Technology). Second list S1 (empty box), S2 (no word about the missing lines) mended.
- press lists: 005 "Close of Fri 1 Jan: CANNOT PRESS" at 390 is the tool's: a real touch opens the part (small.js). The other signs are the open suggestion list, links that leave, close buttons.
- pictures: press/w6_sim/final_sectors_390.png, final_sectors_1440.png

## READY Indices: 27d9f439
(commits e86bbe67 I1/I2, 22b4c841 join of c3ffa82a, 4cc0e1c4 S437 S438 S439, ff451844 S441 S442, 27d9f439 the finds; new tests in tests/test_s437_indices.py, 25; all new-page tests 1915 passed before the last small words, the 392 that touch Indices after them)
- **Finds**: I1 (the sentence on oil and metals only under its own picture, its second sentence names the Nifty Total Market), I2, I3, I4, I5, I6, I7 (Python: rounded before it is packed), I8, I9; second list I1 to I10. I10 (Back into an open fold) is frame.js: account A.
- **S437, 9 places**: head of the six sizes (1M 3M 1Y), the list (1Y 6M 3M 1M), table of best and worst, heads of the styles (computer and phone; on the phone card "1Y −3.9"), opened size: "on 1 December" three times is a small table with 1 Jan and 1 Dec once in its head; opened style: the market's change stood under both figures, now a table under "1Y"; unit of the quarters. No places of shares on this page.
  Left: "since 5 Jun 2024" under an index (each its own day); "change, deepest fall" in one cell of the table of years: two kinds, not two spans, the head says both.
- **S438, 13 kinds of reading** (year of an index, opened style, records, lag, wait, best and worst, own past, dear, price, whole record, profit and quarters, chance lists, years and falls, style indices, best five, ten months): three had a figure with no word at all.
- **S439, 12 pictures** had no frame at the start; six started at a fixed name (Total Market, Momentum 30, Smallcap 250, high of the Nifty 50, and two at 2027). Now the first row, or the one the headline names (c-profit: Nifty Total Market; c-dear: the one size that costs more, if it is one). All names of c-yard were bold on a computer; one bold line in the table of years. Legend "the colour of the text" is Dark/White.
  Left: the six sizes ringed in the picture of the records (the words under it say so); Total Market in strong blue (the page's colour for the market, said at its foot).
- **S441**: three pictures opened at 2027, a year of one day (now 2026 until July, the page's own rule told_from); "2027 to 1 January." as half a sentence; "the best five of 2026 are not here: the year after is not over". Clock in January 2028: nothing wrong.
- **S442**: 4 places without a link (two are links now, `#clever`; two are other words). 8 kinds of links pressed at 390, 6 at 1440: all land right.
- **Sentences for a day (A, 10:58), 3**: "In December 2026 about 65 indices had a fund" (shown without the file) says now that it was not counted and why; "rests on two great falls" only while it is so; "The exchange changed how it counts" under records of one count is gone. Checked with the held file and true: 40.4 to 33.2 on 31 March 2021 (price −1%), Bank index 25 September 2019, yield 1.02 to 1.28 on 9 October 2026, −19% from 26 September 2024 to 28 February 2025. The selling rule is not told on this page.
- press lists: "JUMP" at closing rows is the tool's (jump.js: the pressed line stays at 300 px in all eight, both widths); Save grew the page by 33 px on the phone: mended; the picture of the price moved by a line at each choice: mended (one index of 146 still takes a fourth line).
- older tests changed: test_s415_second_look_h2 (start of the years), test_s422_markets ("ahead of the Nifty 500"), test_s389_index_funds (the dated count is gone).
- pictures: press/w6_sim/final_indices_390.png, final_indices_1440.png; dark and 360: dk2.png

## READY Market: 9654ac80
(commits e74144c1 S437 S438 S439, 9654ac80 S441 S442 and the finds; tests/test_s437_market.py, 17; nptests.sh 2332 passed)
- **S437, 5 places**: the table of the sizes said "months back 1 3 6 12" (now 1M 3M 6M 1Y); the head "then" is the day, "1 Dec"; "to November" stood in every row of the strongest (now once, "To the end of November"); "now" in each of four panels; "points" four times in their reading (now once, in its head). Places of shares: none on this page.
  Left: the table "What changed" (each head has its day; foreign money of 31 Dec keeps its own), "1 month, from 1 December ..." (each row its own day), "of 100" and "rose" (a unit, no span).
- **S438, 33 readings**: 27 changed. Worst: "170 shares", "points −11.9", "price of the middle one −41.0%", "foreign ... in the table". A fallen share ends as on Sectors ("A share down 25% is weaker than most").
- **S439**: 19 pictures had no frame at the start, 5 started at a row no word explained; all names of rows were bold; 4 marks without a word (strong blue in the first picture, in the ten falls, in the companies of 2010; "the colour of the text" is Dark/White); "caught up" bold in a table.
  Starts that are not the first row: the one size that costs more, the quarter, November and the leader of three months: each is named in the line above it. The newest fall says "newest".
- **S441**: the picture of the years opened at 2027, a year of one day (now 2026 until April, the page's own rule). No finished year is hatched (tested). Clock in January 2028: nothing wrong.
- **S442**: 9 words without a link, all links now; 11 kinds pressed at 390, 6 at 1440, all land right.
- **Sentences for a day (A, 10:58), 9**: "ten years, one deep fall", "only three separate five-year stretches", "nearly twice as fast" (1.9, counted each day), "The deepest fall was in March 2020", "when prices were dear", "both ruinous ones before 2010" are from the figures now; "four or five great falls" is "the same few"; "holds no deep fall" is "begins after the fall of 2020"; "Up to 2026 worked out" says 27 December 2026, from when the exchange's own limits are held. The nine signs say that they were counted once, to December 2026. The selling rule is not told on this page.
- **Finds**: M1 (heading and sentence are the Nifty 500's in the view since 2009; the picture now holds 26 September 2024 itself: 1 line of Python, figures/market.py), M3, M4 (11 tables); second list M1, M2, M3. Left: M2 (the heading over the years names its own year, 2026, the picture its own), M5 (Back into a fold) is frame.js, F2 is theme.js, F3 left as told.

## READY words: **3e7a6936** (branch b6/b-sim; before it 76cd6aa7, and the merges of b6/b-joined 005749ea and claude/a-third f9be915b)
- 76cd6aa7: which of the two is counted. Market 4 sentences ("By the middle share", "By index"), Indices 1 ("In an index the largest companies count most"). No figure changed. 2026 is not hatched, only the year that runs (tested).
- 3e7a6936, S447: places in the code, counted by hand: Sectors about 20, Indices about 12, Market 10. "List" stays in 4 plain uses (what an index is; the exchange's own list) and in the legal words.
- Sectors: place of 750 from the figures (heading of the ten highest places, head of the long table, opened row). New in figures/sectors.py: out["filters"], the two filters' numbers from Rules().
- Study findings that had no date: Sectors 1 ("Since 2013"), Market 2 ("Since 1999", "since 2010"). Day-sentences on Sectors: none found beside the finding without its date; the selling rule does not stand on the three pages.
- Heights set side by side with the version before at 360, 390, 1440 px: no block of words taller (the long table of all companies, which stays shut until opened, was not in that count: its head "Place of 750" takes two lines).
- Older tests changed for the new words: test_s388_recount_a, test_s409_missing_files_b, test_s422_markets, test_s437_indices. nptests 2464 passed.
- Pictures: press/w6_sim/final_market_390.png, final_market_1440.png; words: ten.png, n12.png; dark: mk_dk.png.
