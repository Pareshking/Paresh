# Screener, step 6: one combined page (30 December 2026)

You draw the page that goes to the user. Not a sample: it answers to touch, by day and by night, at every width. Paths are relative to `/tmp/claude-0/s/737984279691/scratchpad/studio`. Your folder: `work/screener_page/` (write nowhere else). Take parts of the three samples as code: `work/scr_layout_1/src` (the frame), `_2/src`, `_3/src`.

**What it is for:** 750 shares, one wish, one list. A reader comes with a wish ("small healthcare near its high") or with a name. Quick, calm, never a tip.

## Read first
1. `scr_step6/table.md`: every row's "Recommended", "New, for the user" (all six approved), "Settled for step 6". **It is decided.** `scr_step6/mix.md`: which part comes from which sample, and the open points settled.
2. Data: `scr_step6/rows.json` (750), `rows_1000.json`, `rows_405.json`; how each field is made: `scr_step6/rows.py` over `scr_step5/best_mix_24_dec.py` and `scr_step4/rows.py`. Words and warnings: C1 to C12 of `work/scr_statistician/verdicts.md`. Below, "Fields".
3. `work/theme/THEME.md`; theme to copy: `/home/user/Paresh/docs/archive/S354_THEME/src/theme.css` (it has the new `--mktp`), `theme.js`; models of look and behaviour: `work/actions_page/`, `work/indices_page/` (`common.js`, `page.css`).
4. Look at `work/theme/dashboard.html`, whole, at 1440 and 390 px, before you start.

## The page
**First screen.** The headline is the wish in words, its words open the choices; under it the search and one bar of ten filters; ready wishes as chips; the count; the table with its first eight rows at least, computer and phone. A switch for the three lists (Total Market 750, Nifty 1000, Smaller companies 405) as on Actions. No wish set: "All 750 shares, strongest first."
**Filters:** index or size, sector, place, within x% of the high, change over a period, ahead of the Nifty 500, sales growth, profit growth, price in times of profit, money traded a day (with "1.5 times its usual or more"), marks (without, only), "fails a filter". The open one's choices stand at a fixed height, each with the count it would leave. Set filters stand as chips with a cross. Everything is in the address; back from a share comes to the same list and row.
**Table:** nine columns on the computer, four on the phone; four sets: **Overview** (place, a month ago, sector, size, from the high, 6 months, profit growth, times of profit, traded), **Returns** (1, 3, 6, 12 months, and one line over them with the Nifty 500's own), **The test's rules** (price, place among those that pass, a month and three months ago, to its 50-day and 200-day average, from the high, deepest fall in 12 months, room before the rule sells, held), **Growth** (sales, profit, profit a share, what it keeps of ₹100, times of profit). Each head: its name, its date or period, sortable by touch, its explanation on the head. Fifty rows, then "50 more" and "all". A mark (one small sign) says "a figure here is bent": touch names the reason. **184 of the 750 carry one,** 19 of the best 100: use `marks` as it stands, count it, never type it.
**In order of place with no other wish set:** two marked rows. Under the 20th of those that may be bought: "The rule buys from the rows down to here." Under the 90th of those that pass: "Below this row a held share is sold; above it too, if it is more than 20% below its high or below both its averages, of 200 and 50 days."
**A row opens into a card** (the name itself goes to the share's page): twelve figures; the year's price as a small picture; the test's five rules for it with the distance to each, in words ("out: 2.1% under its 50-day average"); if held: "held since …; falls 4.5% more and the test sells"; `below20`: "at the same price it would stand 11% below its high in 20 sessions, not 27%". Marks named. Link to the page.
**Table or Map:** the same wish as a map: size, price and profit, sales and profit. Every dot a share, touch names it; those that fit in colour, the rest pale. The computer's map uses the whole width.
**Many shares, or one bet?** only when a wish is set: how the shares split over sectors, and for the best 100 now and a month ago (capital goods 10 to 21, finance 15 to 10).
**Folds below:** highs and lows of the last 20 sessions by sector; what a place is worth; "My share is not here. Why?" with search over those not ranked and a true count (17 of 750 scored on three or four periods); how a place is made; **the settings of the lists** (this fold replaces most of the Configuration page: the three lists, dates, which prices, filters, the limit; words in `four_step5/mix.md` and `/home/user/Paresh/docs/archive/S353_PAGES/four_pages_5_table.md`, "Configuration").
**States:** `?state=none` nothing fits (which wish to drop, how many come back) · `?state=kept` a kept wish: "since your last visit 6 new, 4 gone" · `?state=late` the closes are a day late · `?state=small` the 405 · a stuck share (Ratnaveer, in the 405) looks pale and says "could not be sold on 24 December".

## Fields that need care
`place` = of all 750; `pp` = among those that pass, held shares counted as the site does (210 pass, 212 have a `pp`); `room` = how far the price can fall before the nearest price line of the rule, for a held share only; `line` which one; `times` with other income as filed, `times` above 200 reads "over 200"; `loss_without_other`; `ahead1/6/12`: use them, not the sign of `vs`; `mix`, `mix_buy` Best mix, in its own order, "practice, not the live rule". Growth is without other income (one rule on all pages). Missing: "–" with its reason, never 0. `traded` is missing for 83 of the 405 in this data set only: "–".

## Rules
- Blue = the market and its parts (dots, bars of all shares); **orange only for "on our list"** (held); ink for words, axes, the reader's own wish; no colour for gain or loss; hatched or dashed = worked out afterwards. Nothing told by colour alone.
- Every figure names its period or date. No score as a verdict, no "strong", "cheap", "growing", no target, no advice. "The test sells", never "sell".
- Tabular figures, right-aligned, one unit in each head, nothing repeated in the cells. Rows at least 44 px high to touch. The head stays in view while scrolling. Keyboard: arrows move through rows, Enter opens.
- Nothing jumps when a filter opens, a row opens, or a set of columns changes. Changing a wish redraws in under 100 ms.
- Phone: tabs at the bottom left, ending 140 px before the right edge (List, Map, More); no sideways drag of the page. The filter bar opens as a sheet from below with the live count on its button.
- One sentence under a heading: 25 words at most. Phone: at most 110 words a screen outside table rows and folds.

## Stay close to the Dashboard
Measured on 30 December: the finished pages kept the frame and lost the Dashboard's colour and its large scenes. So: headline at `--f-h1`; the map is the page's large scene, over the whole width, on one of the theme's darker grounds, reached by scrolling too (below the table's first 50 rows, not only behind the switch); in the table small bars in blue (place now and a month ago; from the high) where they are read faster than a number. `node /tmp/claude-0/s/737984279691/scratchpad/drift/one.js /absolute/page.html` prints your figures beside the Dashboard's: coloured part at least 1.0%; put them into `notes.md`.

## Order of work
1. First screen, table, filters, card at 1440 and 390 px, saved as `screener.html`. 2. The four sets, map, one bet. 3. Folds, states, the two other lists, night, 320, 768, 1024, the checks. Save early and often: a limit can stop you.

## Before you say done
`theme_check.js` 0 faults · every count and every figure against the rows (your own `check_figures.js`, with a spoil test: change ten values, all ten must be found) · every filter alone and thirty random pairs against a count by a second way · jump `cd /tmp/claude-0/s/737984279691/scratchpad/jump && node jump_page.js /absolute/page.html 320,390,1280` 0 · presses `node /tmp/claude-0/s/737984279691/scratchpad/anchor/press.js 390 /absolute/page.html` 0 · nothing wider than the screen at 320 to 1440 · every link lands on an open answer · no word cut off, no label on another. Look at your own pictures critically, twice.

## Deliver
The page (one file, no network), `src/`, `shots/` (computer_01…, phone_01…; card, map, each state; one by night), `notes.md` (at most 5 KB: rows of the table you changed or left out, with the reason). No git, no other agents, no web. `/home/user/Paresh` is read-only. About 110 commands, each under a minute, at most two browsers at a time. Reply in at most twelve lines.
