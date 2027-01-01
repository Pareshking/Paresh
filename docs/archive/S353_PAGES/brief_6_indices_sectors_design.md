# Indices and Sectors, step 6: one combined page each

You draw **one** of the two pages that go to the user (your task names it). Not a sample: it answers to touch, by day and by night, at every width. The user has approved the table of 93 items, the mix and "Settled for the design" (29 December, "With your recommendation"). Paths are relative to the studio folder `/tmp/claude-0/s/737984279691/scratchpad/studio`. Your folder: `work/indices_page/` or `work/sectors_page/` (write nowhere else). Take parts of the three samples as code: `work/ix_layout_1/src`, `work/ix_layout_2/src`, `work/ix_layout_3/src`. The second page starts from the first one's `src/`: the two are sisters.

## Read first
1. `ix_step6/table.md`: every row's "Recommended", then "Settled for the design" and "The new parts". **It is decided.** Do not add back what goes, do not leave out what stays. `ix_step6/mix.md`: which part comes from which sample.
2. `work/ix_statistician/approved.json` (I1 to I15, S1 to S14, `read_me`): figures and sentences come from here. Figures for the list and the folds that it does not hold you count yourself from `data/indices/` and `data/companies/`, by one script `src/data.py`, and mark in `notes.md`: the statistician checks them after you.
3. `work/theme/THEME.md`; as models of look and behaviour the finished pages `work/market_page_2/market.html` and `work/actions_page/actions.html` with their `src/` and `shots/`. `ix_sec_step4/BRIEF.md` and `pf_step4/BRIEF.md`: their rules hold.

## Both pages
- **One profit rule** (user): growth of profit is without other income, after tax; banks as reported (`work/profit_rule/profit_xoi.parquet`, rule in `work/profit_rule/count.py`). Nifty 500's middle company +21%, the 750's +22%. Price in times of profit stays the exchange's.
- **Names:** Healthcare, Automobiles, Everyday goods, Household goods, Property, Technology, Finance. The same on both pages.
- Every heading names its window and what it measures (middle company, equal weights, or the exchange's index). Prices without dividends: said beside every year's figure.
- No past of an index from before its first public day without a mark; every index in the list with its first day. Momentum and quality: **both** indices of each, by name, with their first day (young momentum +4.4 against the Nifty 500 over 12 months, old -3.2; quality +0.4 and -7.8).
- Price in times of profit only since April 2021. **Dividend yield was counted anew on 31 March 2021, 9 October and 27 October 2026** (F100): draw the breaks, no usual range across them.
- The strip under the menu goes; the date of the prices, "Late" and "not investment advice" stay.
- At most four tabs, at the bottom left of the phone, ending 140 px before the right edge.

## Indices
First screen: the headline that answers, the table of six (Nifty 50, **Nifty 500**, Total Market, Midcap 150, Smallcap 250, Microcap 250; day, week, month, three months, year), a row opens; beside it one picture of all indices (folded on the phone). Then: which style leads (against the Nifty 500 and against the index it picks from; fold: how long a good one stays behind) · best three and worst three, then every other index as a sortable list, **all 147 of today's two pages** (110 and the 37 of sectors), each with first day, price to profit, price to book, yield, from the high, 1, 3, 6, 12 months; the row opens to its line · against its own past, now and a month ago (sentence and table open, picture folded) · dear or cheap for its profit: the picked index large ("20.7 times, usually 21.0 to 22.9"), six rows now, one and three months ago, its line; folds: whole record since 2012 with the change of March 2021 drawn, price to book, yield, with and without financials; profit growth of the six, whole index and middle company, in short; fold with bars by quarter; "so far" only in the results season · do clever indices beat the plain one; last year's best (fold: calendar years) · which index to measure against (one sentence: usual fall inside a year, by size, **the same years for all**; fold: charts and table) · fold: a month above the ten-month average.

## Sectors
First screen: the headline that names the leaders, the map (then and now, "pick a sector" only, 200 days), then the list with four buttons; on the phone the list first. The switch sector or industry; groups under ten companies marked; "ahead over both" a mark; "Breadth" as "2 of 12". The opened row carries: other spans, the line of its lead counted with each day's members, its index against its companies over 12 months, the finer kinds (Finance opens into banks, lenders, brokers), the line of 12 months, then and now with the two that lifted it most, in the best 50, middle share, leaders, **the ten best shares by place now and a month ago**, "all 67", and folded until the Screener has them: returns, falls, volume, filters. Then: a whole sector or one company, with the mark "the big companies did better" · my share, or its sector: a dot per company, with a slider · do profits explain it · does a lead last (short, open; under it a fold: month by month as shaded squares, no sum) · fold: who did the lifting · fold "Falls": how deep, how long, down 40%, held up in falls · fold: sectors too young, how to read it. One sentence: the 750 against the Total Market with the companies of the first day (0.9 points). "A strong share in a weak sector" goes. Healthcare below a fall of 15%: 8 of 73 companies.

## Rules
- Colours: blue only the market, orange only the model's 20, no colour for gain or loss, none for a warning. Hatched or dashed = worked out afterwards; full = recorded.
- **Touch:** every chart gives its date or name and all values by finger, pointer and arrow keys; one reading line, fixed height, always filled. "Figures" under every picture. **No jump** when touched, pressed or a list changes: `cd /tmp/claude-0/s/737984279691/scratchpad/jump && node jump_page.js /absolute/page.html 320,390,1280`.
- "-15%; without Reliance -6%": "without the largest" never alone. Marks "?" become "over +50%". Worst falls carry their years ("61% since 2000", "38% since 2012").
- No forecast, no advice; a leader is never said to stay one. Fewer than ten cases: the count. One sentence under a heading: 25 words at most. No vendor, no logo, no size range from memory ("101st to 250th").
- Every row of the table you leave out or change goes into `notes.md` with its reason: the user decides removals.

## Order of work
1. Within about 45 minutes the open parts at 1440 and 390 px, with touch, saved as `indices.html` or `sectors.html`; write `READY.txt`. 2. Then folds, night, 320, 768, 1024, the checks. Save early and often: a limit can stop you without warning.

## Before you say done
`theme_check.js` 0 faults · every printed figure against its source (`check_figures.js`, with a spoil test) · jump 0 · nothing wider than the screen at 320, 360, 390, 430, 768, 1024, 1440 · every link lands on an open answer · no word cut off, no label on another. Look at your own pictures critically, twice, both widths.

## Deliver
The page (one file, no network), `src/`, `shots/` (computer_01…, phone_01…, scale 2, one by night), `notes.md` (at most 5 KB: where each row of the table stands; every chart and what touch gives; figures you counted yourself; what you are least sure of).
No git, no other agents, no web. `/home/user/Paresh` is read-only. About 100 commands, each under a minute, at most two browsers at a time. Reply in at most twelve lines.
