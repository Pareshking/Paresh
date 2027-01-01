# The twelve pages as one site: what the eye meets

State, 2 January 2027, 02:40 IST. **Mended by account A, each measured in a browser:** D3, D4, D5, D8 (the first paragraph of every page), D9, D10, D14 (Portfolio).
**For account B, on its eight pages:** D1 and D2 (weight 1), D6, D7, D8 (its own paragraphs), D11, D12, D13, D14 (Indices, Sectors), D15 (Indices only).
**Left:** D15 on the other pages, when those parts are touched next. D16: a link in the line over the picture would be out of reach (the line goes back as soon as the pointer leaves the picture) and silent for a screen reader; the
names are links in "All columns" below it. The three things an investor does not find went into the questions for the user (S421, row 18).
New in the shared files: `sideways(boxes)` in `theme.js` puts "More columns to the right: push the table sideways." over a table that is wider than its box.

Read on 1 January 2027, prices of 1 January, test server at 127.0.0.1:8612, tree `chain` at 0b52d57e. The tree was being mended while I read, so every find below was looked up again between 20:45 and 21:10 UTC on that state; line numbers can move by a few. Widths 1280 and 390, light and dark. Each mend marked "tried" was put into the open page (no file changed) and measured.
Pictures: `skills/critique/img/` (the number of the find is in the name).

**First impression.** Every page answers its question in the first line, and the twelve read as one site. What falls short is small: a few words that collide, wide tables that do not say they are wide, and paragraphs that run too wide.

## Finds

Weight 1: broken or misleading to the eye. Weight 2: hard to use. Files are under `static/newlook/` unless a path is given.

| No. | Weight | Page, width, look | Place | What stands there now, measured | The smallest mend |
|---|---|---|---|---|---|
| D1 | 1 | Indices, 1280, both looks, fold "78 of 104 indices have set a record" open | `#c-map`, first band; `static/newlook/pages/indices/page.js:150` (`head=HD(sub)`) | The heading "Own record in the last month: **12**" runs from x 109 to 374; the market's line at x 372 and two squares stand on its last figure, so the number cannot be read. Cause: a band without a second line of words leaves 8 px for its heading. The phone is right | Give such a band the height it has on a tablet: `head=!s&&!up&&b<2&&!sub?40:HD(sub)`. Tried: no mark on the heading; that band grows by 32 px |
| D2 | 1 | Screener, 1280, both looks, first screen | `.tb thead small`; `static/newlook/pages/screener/page.css:63` | The heads of the last two columns touch: 1.0 px between "profit, as filed" and "20 trading days, ₹ Cr". It reads as one line, "as filed20 trading days". 7 px at 1366, 11 px at 1440 | `font-stretch:80%` to `75%`. Tried at 1280: 8.9 px |
| D3 | 2 | Watchlist without a list, 390 | `.stops a[aria-current=true]`; `theme.js:282` (`rootMargin:'-45% 0px -54% 0px'`) | At the very top of the page the second tab, "My list", is marked; "Shares" is the part in view. `#mine` begins at 362 px and the mark changes at 380 px. The other eleven pages, and this one at 1280, mark the first tab | While the page stands at its top (`scrollY<10`), mark the first tab. Or start `#mine` 24 px lower on the phone |
| D4 | 2 | Actions, 1280, fold "All columns" open | `#all .wideform`; `static/newlook/pages/actions/page.css:108` and `:110` | The table is 1,170 px wide in a box of 1,124: "Middle-sized (Midcap 150)" is cut at the edge and no word says that it can be pushed (the phone says "Swipe for all ten columns"). The head "Share" starts 11 px left of the names under it (77.8 against 89.0) | `.ac .wideform :is(th,td){padding-inline:.45rem}` and `.ac .wideform thead th:first-child{padding-inline-start:.45rem}`. Tried: 1,124 in 1,124, head and names both at 85.0. Between 768 and 1,279 px it still needs the sentence of D5 |
| D5 | 2 | Backtest, 1280 and 390, fold "Every purchase, with a search" open | `#f-all .scroll`; `static/newlook/pages/backtest/page.html:200` | 1,604 px in a box of 1,124 (phone: 1,220 in 356) and no hint: four of the twelve columns are out of sight. Portfolio says it over each of its wide tables: "More columns to the right: push the table sideways." | The same line with the same switch as `static/newlook/pages/portfolio/page.js:17` and `:586`, best moved to `theme.js`, for D4 and D5 |
| D6 | 2 | Stock, 1280, the five answers | `.five li:last-child .fl`; `src/newlook/lib/stock_words.py:1076` | One sentence is torn by an empty line: "₹351 Cr a day", 26 px of nothing (the other headings take two lines), then "is traded. No founder controls it." Read alone the second part has no subject. On the phone it is whole | Let the small text stand alone: "Traded on a usual day." in place of "is traded." |
| D7 | 2 | Stock, all widths, first paragraph | `[data-t=intro]`; `src/newlook/lib/stock_words.py:190` | "The whole company costs ₹3,72,543 Cr." All other pages write such sums "₹447 lakh Cr" (Market), "₹2.97 lakh Cr" (Guide), "₹1 lakh Cr" (Screener's map), as the owner's rule asks (PAGE_DESIGN §3a rule 2, GLOSSARY row 5: not "₹1,22,000 Cr") | From 1,00,000 Cr up: "₹3.73 lakh Cr". It belongs in `crore()`, `stock_words.py:81`, so that every later sum follows |
| D8 | 2 | 1280, both looks: Sectors, Market, Stock, Dashboard, Indices | See the next column | Lines far over the site's own measure of about 80 characters (PAGE_DESIGN §2a), on five pages. Sectors first line 158 a line, 1,111 px (`static/newlook/pages/sectors/page.css:119`); Sectors note under the list 150, 977 px (`:151`); Market 122, 982 px (`static/newlook/pages/market/page.css:38`); Stock 115, 1,119 px (`static/newlook/pages/stock/page.css:55`); Dashboard 114, 1,104 px (`theme.css:173`, no limit); Indices 112, 946 px (`static/newlook/pages/indices/page.css:5`). Backtest, 44rem, is easy to read | `max-inline-size:48rem` for the paragraphs of 19 px (`.intro` in `theme.css:173`, `.evening`, `.across>.say`, `.no-pick .intro`), `46rem`, the site's own width of a note, for `.oneline` and `.foot1`. Each grows by one line |
| D9 | 2 | Backtest, 1280 and 390, fold "Whose weights are these" open | `#weights .lk.on-link`; `static/newlook/pages/backtest/page.css:179` | The three links "cannot tell" are 45 px high inside running text, so the line that holds one stands 36 px below the one before instead of 25.5: it looks like a new paragraph. The rule at line 179 asks for `display:inline`, which a `<button>` does not obey | `#weights .lk{min-block-size:0;padding-block:0}`. Tried: 71, 97, 71 px become 51, 76, 51. Keep the finger's height with `::after{position:absolute;inset:-.6rem 0}` |
| D10 | 2 | Dashboard, 1280, "Is now a good time to put money in?" | `#p-good>.rest>.more`; `static/newlook/pages/dashboard/page.css:295` | Three paragraphs in two columns: the third ("An index fund holds…") stands alone, 114 px under the first, because the second is twice as long. It looks like a leftover | `@media (min-width:64em){#p-good>.rest>.more>:nth-child(2){grid-column:2;grid-row:1/3}}`. Tried: the columns end at 7,640 and 7,628 |
| D11 | 2 | Sectors, 1280, an opened sector (Healthcare) | `.se .c1`, `.se .c2`; `static/newlook/pages/sectors/page.js:201` and `:205`; `.on20`, `static/newlook/pages/sectors/page.css:158` | The left column ends 498 px before the right one: half of the width is empty. In "Its ten highest places" the names with the orange dot start at x 758, the others at 741: two left edges in one column | Put "Over other spans" (`.spn`) last in `.c1` instead of `.c2`. Tried: 2,892 against 2,922. And `.se .ten th[scope=row]:not(:has(.on20)){padding-inline-start:calc(.62rem + .4em)}`. Tried: all names at 758 |
| D12 | 2 | Data, 1280, "The sum, line by line" | `.steps li`; `static/newlook/pages/data/page.css:73` | The five steps of one sum do not stand on one line: two figures at y 1,374, three at 1,353, because two labels take two lines | In the same rule add `.steps li{align-content:space-between}`. Tried: all five end on one line |
| D13 | 2 | Market, 390, "Who bought (+) and who sold (−), net" | `#who .tbl tbody th`; `static/newlook/pages/market/page.css` | The row names have 93 px: "Since January 2021 to November 2026" and "Since the record October 2024 to November 2026" take five lines beside one line of figures (PAGE_DESIGN §3: three lines fail). The last two rows are 110 and 113 px high | On the phone `#who .tbl tbody th{font-stretch:85%;inline-size:7.4rem}` and `#who .tbl :is(th,td)+:is(th,td){padding-inline-start:.3rem}`. Tried: rows of 70 to 73 px, still 358 px wide |
| D14 | 2 | Portfolio, Indices, Sectors, 1280 and 390 | `#four`, `#behind`, `#lift` before `.stop`; `theme.css:139` | Where the folds end, two equal rules stand with nothing between them: 36 px apart (phone 20). In a list of folds that looks like a fold that did not load. Market and Dashboard have one rule | `#four,#behind,#lift{border-block-end:0}`: the rule of the closing line then closes the list. Tried on Portfolio: one rule stays |
| D15 | 2 | 1280, both looks | `.part` with words left and a picture right | Columns that end far apart, against about 100 px in PAGE_DESIGN §8. Picture longer: Indices "Twelve of 24 did" 502, Data "Nine of the last ten splits" 374, Sectors "Construction lost 9%" 311, Stock "The middle company of everyday goods" 274. Words longer: Dashboard "17 of 20 earned more" 316 | Two are cheap. Indices: open with its own choice "A short list" in place of "All 24". Dashboard `#p-back`: the paragraph "Other income left out, Ather lost…" says which dots are missing; set it under the picture. The others only when those parts are touched next |
| D16 | 2 | Portfolio, all widths | `#c-hold`; `static/newlook/pages/portfolio/page.js:423` | No name leads to its share: 0 links to a stock page until a fold is opened (Dashboard 20, Actions 8). Pressing a name in the picture of the 20 only fills the line above it. The theme's own rule (`theme.css:216`): a share's name, wherever it stands, leads to its page | In the line above the picture, make the name a link with `shareLink()` (`theme.js:211`), as it is filled for each share anyway |

## Two ways for one thing (no weight: seen only when the pages lie side by side)

- **Field to find a share:** 44 px high on Sectors (and the one for an index on Indices), 46 on Screener and Backtest, 52 on Watchlist, Data and the Guide's second. The Guide's first, 62, is the page's main thing. One height, 52 (`.seek input`, `theme.css:256`), would do.
- **Heads of tables:** quiet, 15.5 px, weight 400 in `.tbl` (Market, Sectors, Stock); full ink, 17 px, weight 600 in the tables of `.scroll` (Data "All changed days", Backtest "Every purchase", "All 165 changes").
- **The periods of a picture:** above it on Stock (6 months to All), under it on Market (6 months to the end of 2009). Above is better: on the phone the reader has passed the picture when he meets them.
- **A table that is wider than its box:** "push the table sideways" (Portfolio), "Swipe for 19 columns" (Portfolio, phone), "Swipe for all ten columns" (Actions, phone), nothing (Backtest). See D4, D5.
- **Night, Stock, "What is paid for it?":** the field "Now" is 568 by 215 px of near white (#EAF5F3), 12% of the screen and by far the brightest place of the site at night. It can be read; if it is found too bright, `color-mix(in srgb,var(--ink) 80%,var(--bg))` for `#c-area .now`.

## What an investor looks for and does not find, or finds late (only said, nothing proposed)

- **A share by its name, on a wide screen.** The phone has "Find a share" in its menu; from 1,200 px on it is hidden (`theme.css`, `.is-wide .to-find`). Dashboard, Actions, Portfolio, Market, Indices and Stock then have no field for a share: from ITC to another company the way leads over the Screener.
- **The one-year low on the page of a share.** The highest close is told, the lowest of the year nowhere, folds included.
- **What a company is worth, in the Screener.** It stands in the picture (Map) and as the name of an index; not in a column of the Overview, nor in an opened row.

## Passed on (wording)

Backtest, "How each was checked": the marks now say "Weak point", the line beside the heading still "three soft spots" (`static/newlook/pages/backtest/page.js:742`).

## Good, leave alone

- The first line of each page is an answer, not a title, and the largest thing on the screen; the eye meets it first on all twelve.
- One frame: header, tabs, closing line, folds, "How sure?", "How to read it", "Figures", footer and legal words are drawn the same everywhere.
- The phone: nothing is wider than the screen, no text under 12 px, no words over each other, chips and choices 44 px high, the tabs leave the right 140 px free. Wide tables move inside their own box.
- The dark look: the three grounds can be told apart, orange and blue keep their meaning, grey notes stay readable. No part was forgotten.
- Rows of the Screener on the phone: name, place, distance and change in two lines, without a push sideways.
- Backtest: figures first, doubt beside them; its first paragraph has the right width (44rem).
- While I read, three faults were mended and looked at again: on Actions "Honasa Consumer" under its dot and "1.9%" across the frame of the picture, at 1280, and the same name at 390.

## Not looked at

- Widths between 390 and 1280 and over 1440 (only the Screener's heads at 1366 and 1440); other browsers; print.
- By eye at 390 with all folds open: only measured (width, overlaps, size of text). Watchlist at 390 in the dark was not looked at; neither was the second half of Actions, Screener, Indices, Data and Guide there.
- At 1280 in the dark some middle pieces of Indices, Sectors and Backtest. At 1280 in the light with folds open: only measured, and the folds named above.
- Watchlist with shares in it, Actions with the reader's own shares, the Screener with filters set, the sheets and dialogs, the other two lists (Nifty 1000, Smaller companies), any share but ITC.
- D15: the parts of Sectors and Stock are measured, not judged by eye a second time.
- Left to the others: accessibility, the marks and axes inside charts, wording.
