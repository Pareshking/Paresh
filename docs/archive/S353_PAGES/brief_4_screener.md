# Brief: layout samples of the Screener (prepared 29 December 2026, night)

Rules, look, sources of the look, deliverables, sizes and command limits: as in `pf_step4/BRIEF.md`; what the finished pages taught: the last part of `ix_sec_step4/BRIEF.md`. What differs is below. You have not seen today's Screener and must not look for it. Paths are relative to `/tmp/claude-0/s/737984279691/scratchpad/studio`.

**A reader** opens it with a wish ("strong and not yet far from its high", "small companies in medicines") or with one name. First screen: **which shares fit my wish, and how many are left?** It is a tool: it must be quick, and calm although it holds 750 rows.

**Content:** the nine rows, columns and filters of `scr_stock_step3/one_table.md` (part "Screener"). **Figures and sentences only** from `work/scr_statistician/approved.json` (C1 to C12; `read_me` first; where it differs from the table, it is right) and, row by row, from `work/scr_statistician/table_750.csv`.

**Placed here by the user, none may be left out:**
- new one-year highs and lows in the last 20 sessions: the sentence, two lists by sector with the date, and the filter (linked from Market);
- "passes both filters" in one touch, with its file, and where its members come from (210 today; linked from Actions);
- the shares of one sector, opened from Sectors: returns, falls, traded a day, the filters;
- growth of sales, profit (without other income: `work/profit_rule/`), profit per share and margin as columns and filters, against the same quarter a year before;
- "Best mix", a practice rule whose record starts in January 2027: a ready wish beside others, with that said;
- three lists to choose from: the 750, the 1,000, the smaller companies.

**Demands**
- **Filters answer before they are pressed:** the count beside each choice. In the sample the filters really work on the 750 rows, in the browser, at once. Sorting too. This page is the exception to "samples without behaviour".
- **Phone first:** four columns (share with sector and mark · place · 6-month change · below its one-year high); filters in one place that never covers the table's last row; the tabs at the bottom left end 140 px before the right edge; a touch on a row opens a short card with the other figures, and the link to the share's page. Nothing moves when touched.
- Computer: nine columns; the head stays in sight; a small line where a picture says more than a number.
- No ready filter of "cheap" shares; no filter says what it would have earned. A mark says what bends a figure ("one quarter made over half the profit"; "38% of this profit is other income", from a quarter up: decided by the user, S363; counted in `work/profit_rule/steady.py`).
- Sector names of the finished pages (Healthcare, Automobiles, Everyday goods, Household goods, Property, Technology, Finance). No colour for gain or loss.
- The chosen filters stand in the page's address, so that a wish can be kept or sent; the file has the rows as filtered.

Three samples, three ideas of order and form: (1) **the table with a filter bar**, the fastest way; (2) **the wish as a sentence** ("small companies in healthcare, within 20% of the high, strongest first"), every word a choice, the table under it; (3) **a map first**: all 750 as dots (strength against distance from the high, or size, or price against profit), a wish is drawn on it, the table follows.

In your notes: where each of the nine rows and each of the user's six points stands; how it looks with 0, 3 and 750 rows; how fast it answers (ms, 750 rows, phone width); what you are least sure of.

## Added on 30 December, 02:55: one file for all three, and the latest finished pages

- **All rows come from `scr_step4/rows.json`** (750 rows, close of 24 December; made by `scr_step4/rows.py`, read its last lines for the fields). It replaces `table_750.csv`: the exchange's own sectors (healthcare 67), growth without other income, short names. Fields: `s` code, `n` name, `sec`, `size`, `place`, `before` (place a month ago), `c1 c6 c12` change %, `vs1 vs6 vs12` against the Nifty 500 in points, `below` its one-year high %, `day` ordinary day's move %, `traded` ₹ crore a day, `close`, `value` ₹ crore, `high`/`low` date of a new one-year high or low in the last 20 sessions, `passes` both filters, `sales`, `profit`, `share` = July to September against a year before in % (profit and profit a share without other income), `profit_why` when there is no figure, `rough` (profit under 20 crore a year ago: write "about"), `keeps` = profit of each ₹100 sold, last four quarters, `keeps_before` the year before, `times` price in times of a year's profit, `times_why`, `other` = per cent of the yearly profit that is other income, from 25 up (over 100: "without other income it made a loss"), `marks`, `lender`, `listed`, `restricted`, `stuck`.
- Counts that change with it, use these: small and micro companies in healthcare 43, of these in the best 100 13; of the best 100, healthcare 21, capital goods 21; new highs in healthcare 30 of 67; shares with a mark or other income of a quarter up 222. All other counts of `approved.json` stand. Every count on the page is counted from the rows, never typed.
- Place is always "of 750"; where the count among those that pass differs, both ("128th of 750, 119th of the 210 that pass").
- For the smaller companies and the 1,000, the switch stands there and shows the right count (405, 1,000); only the 750 has rows in the sample.
- Look: the theme to copy is now `work/indices_page/src/theme.css`, `theme.js`, `page.css`, `common.js`; nearest relatives `work/indices_page/shots/` (the list of 104 indices: how a long list was made calm) and `work/actions_page/shots/`. Look at two pictures of each before you draw.
- The first drawing of a table of 750 must not hold the page: draw what is in sight, or the first 50 with "show more".
- No jump: `cd /tmp/claude-0/s/737984279691/scratchpad/jump && node jump_page.js /absolute/page.html 320,390,1280`; presses: `node /tmp/claude-0/s/737984279691/scratchpad/anchor/press.js 390 /absolute/page.html`. At most **one** browser at a time: other designers share this computer. Save early and often: a limit can stop you.
- Your folder: `work/scr_layout_<number>/`; the page `screener.html`, `src/`, `shots/`, `notes.md` (at most 5 KB).
- About 35 commands. No extras: a sample shows the idea, the finished page comes later.
