# The middle share by size and by year (29 December 2026)
**Where.** `#bysize`, in Shares, after "highs or lows". Words: `src/build.js`; pictures: `sixRows()` and `yearBars()` in `src/market.js`; figures: `data.py` from `approved.json`. The fold `#usual` stands under it, only its heading is new: "And from one month to five years?"

**How it works.** A press or an arrow key on a bar chooses the year; a pointer passing by only reads. On a wide screen the two lines stand beside the bars, on the phone under them. "Figures" (at the bars) opens both tables.

**Choices**
- One scale for all years, cut at +130%: four rows run past it (2014 two, 2017, 2023) with an arrow and their figure.
- To 2016 the third row is "The other 400"; the fourth, "Middle-sized, small", and micro say "no list yet".
- Y2 with its caution, not Y4: the bars show it.
- The last row is "All 500" to 2021, "All 750" from 2022.

**Checks.** `check_figures.js` (new part cell by cell), `check_part.js`, `check_same.js`, `part_shots.js` for the pictures.

**Unsure**
- The middle share is a dark dot, the index blue, as blue is the index on the whole page (changed by the coordinator; the headline and its sentence too, with "Smaller shares against large").
- The headline speaks of 2026 while another year is shown; only the picture's heading says so.
- Half of the picture's width is empty in calm years: the price of one scale.
- On the phone the table of all years scrolls inside its frame.
- `check_touch.js` names `c-small` (390) and `c-stuck` (1440): the page before does too.

**Approved by the user on 29 December 2026** ("With your recommendation"): this part is on the final page, [market.html](market.html).
