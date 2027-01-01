# Screener, sample 2: the wish as a sentence

**The idea.** The headline is the wish and its answer in one: "**27** small and micro companies in healthcare, within 20% of the high, strongest first." Every underlined word opens its choices, each with the count it would leave; "+ and" adds a word. The table lies under it, and sorting a column rewrites the last words.

| Brief | Where it stands | Form |
|---|---|---|
| 1 which fit, how many | first word of the sentence, first cell of the table head (stays in sight) | sentence, table; "ahead of the Nifty 500" as words and as columns |
| 2 new highs and lows (user) | tab Highs; ready wishes (computer: two buttons) | sentence, bars by sector, each opens names with last day and place; "in the table" sets the wish |
| 3 many shares or one bet | beside the sentence; phone: one line that opens | bars against all 750; touch narrows |
| 4 what a place is worth | one line over the table; tab Worth | bars after 1 to 12 months; table of usual moves folded; each card says its own |
| 5 which words hold a year | "+ and" is grouped that way; tab Worth | bars, five groups folded |
| 6 cost against profit | column with flag; tab Worth | cloud folded, the wish drawn dark |
| 7 can I trust a row | flag in the row, reason in words (computer) or in the card (phone); "leave out young, stuck, restricted"; tab Limits | bars of reasons |
| 8 what would it have earned | under "Keep or send"; tab Limits | two bars, one sentence |
| 9 my share is not here | "Find a name": place, and **which word leaves it out**; tab Limits | words |
| user: both filters, one touch, file | button under the sentence with its count; File gives the rows; the line above says what the filters are, the bars where the 210 come from | `?filters=both` |
| user: one sector | `?sector=healthcare&show=change` | changes, fall, traded, both filters |
| user: growth and margin | Shown: "sales and profit"; choices in "+ and" | columns, also on the phone |
| user: Best mix | ready wish, says its record starts in January 2027 | no list yet |
| user: three lists | switch in the header | 750 with rows; 1,000 and 405 count only |

**0, 3, 750 rows.** None: "No companies ...", then each word with what fits without it (`state_nothing_fits`). Three: a short table, nothing else changes (`state_few_rows`). 750: 50 rows drawn, then "50 more" or "All 750".

**Speed**, phone width, 750 rows, middle of seven: filter 2 ms of work, sort 4, on the screen in the next picture (16). Slowed four times: about 10 and 20 ms, on the screen in 50 to 70. All 750 rows drawn: about 30 ms (130 slowed).

**Checked** (`src/check.js`): 27,088 comparisons with rows.json and approved.json, a second count: 0 wrong; every second promised count was opened and met. What is touched moves 0 px at 390 and 1280. The only chart with a reading line is the folded cloud, which `jump_page.js` cannot see; its 701 readings were tried apart at 390 and 1280. The file of the 210 was loaded and has 210 rows.

**Least sure of**
1. A long wish. Three lines are kept free; five words make four or five lines and push the table down (the touched thing stays).
2. Do readers see that words are buttons? One line says so. The unset words are pale on purpose: they are choices not made.
3. On the phone the table begins at half the screen, six rows in sight. The bar of sample 1 will show more.
4. Two choices of one kind ("5 to 10% and new high") cannot be said; only size and sector take several.

**Found in the data**
- `rows.json` holds three `NaN` (listed: Bagmane, Embassy, BIRET); a strict reader stops there. I read them as "no figure".
- Over 10% new shares: 35 rows carry the mark, C7 says 45. The page counts the rows.
- A lead that rounds to 0.0 needs its sign (-0.0 in the file), else 299 are ahead over a month instead of 301.
- Sorted by what is kept of ₹100, one company above ₹100 stands last and reads "over 100".

**Left out of today's knowledge:** the usual range of highs and lows (52 to 340, 10 to 213), "highs still within 2%" (45), the best 100 by size in words, C12's one and five years. The approved cloud has no figures of its own.
**Not built:** saved wishes with "6 new, 4 gone" (needs a second day), the share's own page, the rows of the other two lists.
