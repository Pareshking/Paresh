# Market, one new part: draw it on the finished page (29 December 2026)

The Market page is finished and approved by the user. **Change nothing on it except this one part.** Work only in `work/market_page_2/` (a copy; the original in `work/market_page/` stays). Folder: `/tmp/claude-0/s/737984279691/scratchpad/studio`. How the page is built and checked: `market_page_2/notes.md`, `src/build.js` (words), `src/market.js` (pictures), `src/theme.css`, `theme.js`, `src/market.css`. Read only the parts you need, by search: the fold `id="usual"`, one chart with a line and a mark (the three pictures by size), one row of buttons, `check_*.js`.
**Figures and sentences only** from `work/s361_stat/approved.json` (`read_me`, claims Y1 to Y5, `table_by_size_and_year`, `large_and_other_companies_2010_to_2026`). What no one may write: `work/s361_stat/verdicts.md`.

## What the user decided
"The middle share by size and by year" stands on Market, **open, in place of the fold "How did the middle share do?"** (`id="usual"`). Everything that fold says today stays on the page: it becomes the fold **under** the new part, same words and figures, heading "And over one, three, six and twelve months?" or better.

## What to draw
1. **Question** in the reader's words, and a headline that answers it for 2026, first four words the finding (Y1's second half; "2026 so far, to 24 December"). One sentence under it: the index of the small companies rose 7.1% while their middle share fell 11.2%, so an index says little about the usual share.
2. **The picture: one row a size,** the largest at the top, "all together" last and apart. In each row a thin line from the worst to the best tenth, a mark at the middle share, a small tick for the index of that size, the zero line through all rows; at the right "35 of 100 rose". Touch or arrow keys on a row: every figure of the row in the reading line above the picture. One scale for all years if it stays readable, else a scale per year that says so.
3. **Choosing the year:** a strip of 17 small bars, 2010 to 2026: the middle share outside the 100 largest less that of the 100 largest, above or below zero; touching a bar shows that year in the picture above. So the strip is both the second finding and the buttons (no separate row of buttons). 2026 hatched: not finished. Before 2017 the rows are only Nifty 50, Next 50 and "the other 400"; from 2017 Midcap 150 and Smallcap 250; from 2022 Microcap 250: **the rows that did not exist say so in words; no row jumps in height.** The part starts on 2026. The headline and its sentence speak about 2026 and do not change with the year; the reading line names the year.
4. **Under it, two lines:** "7 of 17 years better, 10 worse: no more than chance"; and Y2 with its caution, or Y4, whichever a reader understands at once.
5. **"Figures" fold:** the table of the chosen year (companies, worst tenth, middle, best tenth, rose of 100, index); below it the middle share of all years by size.
6. Note: members of the last day before each year; dividends not in; Nifty 500 and "all five" are different sets, never joined.

Colours: as the page: blue is the market, no colour for gain or loss, hatched is not finished. Nothing moves when touched; the reading line has a fixed height. Phone (320, 360, 390, 412): no sideways scroll, rows readable, bars of the strip at least 16 px apart and hit areas of 24 px or more high; at 320 bars may be thinner if the hit area is not. Names: "50 largest", "next 50", "middle-sized", "small", "micro", as elsewhere on the page.
The page's own sentence "small companies led in 8 of 14 years" (by another index) stays; if a reader could take the two for a contradiction, add at most ten words in the new part (Y5).

## Check and deliver
`check_figures.js` (extend it to the new part), `check_touch.js`, `theme_check.js`, the jump check `/tmp/claude-0/s/737984279691/scratchpad/jump/jump_page.js market.html 320 390 1280`. Nothing else on the page may differ: compare the text of every other part with the original (a short script) and print the result.
Pictures at sharpness 2, of this part only: `shots/part_1280.png`, `shots/part_390.png`, `shots/part_390_2017.png` (another year chosen), `shots/part_1280_open.png` (fold open); each under 6000 px high. Look at each yourself; mend what looks poor (overlapping words, a crowded row, an empty half).
`notes_part.md`: at most 1.5 KB: what stands where, what you were unsure of.
No git, no web, no other agents; `/home/user/Paresh` is read-only. Commands under a minute. Reply in at most eight lines: headline, checks with counts, the weakest point.
