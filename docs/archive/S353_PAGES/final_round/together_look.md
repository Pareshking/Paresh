# All pages side by side: look, handling, the way (S371 step 7, design critic, 31 December 2026)

**Verdict: one site, one hand.** Letters, colours, margins, tabs, reading line and "Figures" are the same everywhere. What still parts the pages is handling: a share's name, the reader's own list and the search each work differently from page to page.
Pictures: `studio/work/together_look/pics/`. No page was edited. "Table" = against an approved `S353_PAGES/*_5_table.md`.

## Faults, most hurtful first
| # | Page, place | What is seen | Smallest repair | File | Table? |
|---|---|---|---|---|---|
| 1 | Dashboard "If it were decided today"; Portfolio's 20 and 39; Sectors "Its ten highest places" | The share's name leads nowhere, also in the opened row. On Screener, Actions, Watchlist, Guide it opens the share's page; **today's live Dashboard links it too** (`dashboard_home_view.py`, `dh-sym`): a silent drop (01, 01b) | Name = link; on the phone "Its own page →" in the opened row, as on the Watchlist. Portfolio: names in "All columns" | pages; one `.nl` in the theme | no |
| 2 | Guide, search | "Reliance" gives "What draws the charts?", "Laurus" gives "Close", "HDFC Bank" gives "two places for one share"; Enter jumps there (02) | A company's name first: "Reliance: its own page →". The names are already in the page | guide | no |
| 3 | Actions, "Yours" | Watchlist says "Your list works on every page … Actions". It does not: with the shared list filled, Actions shows an empty box, and what is typed there is kept under another name. The button on an empty box shows nothing (only the ear hears "empty") (03) | Read and write the shared list; one visible line; "Your list, on Watchlist →" | actions.js | **the table's "typed once" is not met** |
| 4 | Backtest, tabs | The only page where the lit tab runs backwards: Result, Change, Result, Doubts, Trades, Change, Trades; "Can it be trusted?" stands under "Trades" | "Change a rule" stays the approved button but never lights; `#rule` counts as Result, the last parts keep one tab | backtest | no |
| 5 | Links that promise a part but land at the page's top | Sectors "The sectors of the model's 20"; Guide "How many are stuck today", "Every sale", "The long line", "Their results"; the Dashboard's five name only a page | `portfolio#sectors`, `market#stuck`, `portfolio#trades`, `market#wait`, `portfolio#four`; `market#money`, `portfolio#months`, `actions#moves`, `indices#all`. All these places exist | pages | no |
| 6 | Ways out | Newcomer: no visible link from the Dashboard to the Guide (it shows only when no list exists). "Is it any good?": Portfolio has none to Backtest. Market, Actions, Portfolio, Watchlist, Backtest, Data end without a next page; Screener, Indices, Sectors, Stock end with one or two | The same closing line `.out` on each; Dashboard: "How the rule works, in the Guide →" after the first sentence | pages | Dashboard is final: **ask** there |
| 7 | Stock, stripes | Striped = "other income". On Dashboard, Portfolio, Backtest, Sectors striped = "worked out afterwards, nobody held it". Coming from there, a real profit looks invented | Another pattern (dots, or open with a full rim) for other income | stock | **ask**: final picture |
| 8 | Data by night, yellow rows; Guide by day, bars | Second words 3.3 ("8 Jan, 1 becomes 5"); white on orange 3.4 ("+2.7", "+2.6"; the other three stand above) (05). Smaller: Market night "38" 4.35, Watchlist night "₹296.45" 4.2 | `--onfill` on yellow; all five figures above the bars | pages | no |
| 9 | Share names, phone | Actions: 34 names 19 px high. Screener: 35 names 22 px, in a row where the rest of the row does something else. Theme: "44 px always" | Name's link fills its cell's height | theme `.nl` | no (name/row split approved) |
| 10 | Market, first phone screen | 164 words, five paragraphs before the first box (Dashboard 130, one); first large picture at 1,320 px (the limit of 30 December: 1,250). The page that asks most of a newcomer | Fold "Of the 750 …" and "None of the eight signs …" on the phone | market | **ask**: "one sentence on the first screen" |
| 11 | Market, Portfolio, Indices, Sectors, phone | 3 to 4 lines of small print stand **above** the headline (58, 58, 78, 78 px; elsewhere 19) | Above only the page's name; the sentence under the headline | pages | no |
| 12 | Folds, all but the Dashboard | Question 17 or 19 px, answer 15.5, 16 or 17, answer column at 3 places, 5 paddings; on Market and Portfolio the arrow hangs 5 px low (11) | One rule for `.ask`/`.qa`: 17.5 and 17 on the phone, 19 and 17 on the computer | theme | no |
| 13 | Usual band | Grey on Dashboard, Market, Watchlist; blue on Indices ("20.6 times") and Sectors (opened row), for the same thing (13) | Grey | indices, sectors | no |
| 14 | Sectors, "My share" | The browser's own list with a triangle; the four other share fields have the glass and a drawn list (02) | The Data page's field | theme, sectors | no |
| 15 | Indices, phone tabs | "Value", "Choose"; on the computer "Dear or cheap", "Which one". "Value" is also a style on that page | "Price", "Which one" | indices | no |
| 16 | Screener, top | No page name; title 9 px under the header (others 54 to 71), phone 4 (29 to 35). With four rows of controls it feels like another, older site | `.kick` "Screener" and the theme's space | screener | no |
| 17 | Backtest, type and space | Title 34/52 (39/67), intro 17 (19), 34/72 between parts (56/88); the ground changes nine times, elsewhere three to five | Theme values; `backtest.css` lines 8, 13, 173. About 400 px longer on the phone | backtest | no |
| 18 | Foot | The key has four names: "How each kind of result is drawn", "How this page is drawn", "What the marks mean", "What the colours and marks mean" | "What the marks mean" everywhere | theme foot, pages | no |
| 19 | Headings | A full stop everywhere but on Indices (6 of 7), Sectors (5 of 5), one each on Screener and "What to expect" | Add it | pages | no |
| 20 | Sectors, "Its ten highest places" | A share on the list has an orange **bar**; elsewhere a round dot is a share, a bar the list | Dot | sectors | no |
| 21 | Stock by night, "₹15 of each ₹100" | The ₹71 melts into the ground, only thin curves are left (21) | `--soft` as its fill by night | stock | no |
| 22 | Portfolio, Backtest, files | ↓ means "further down" and "a file" | Its own sign | theme | no |
| 23 | Tabs, computer | Start at 57 px without a choice of list, at 523 to 677 with one: they jump from page to page | One place for all | theme | no |
| 24 | Stock, "More", phone | The box touches the screen's right edge | 16 px | stock | no |

## Measured, 390 / 1280 px, breaches only
| Thing | Dashboard | Breach |
|---|---|---|
| Title px | 39 / 66.6 | Backtest 34 / 52.5 |
| Page name, intro (1280) | 17, 19 | Backtest 15.5, 17; Screener no page name |
| Space round parts | 56 / 88 | Backtest 34 / 72; Stock 36 / 88; Portfolio 45 between parts on the phone |
| Header, phone | 45, with choice 99 | Market 49 |
| Tabs, phone | 0 to 250 of 390, 57 high | none: 140 px free on all twelve |
| Reading line | 15 / 15.5 | Screener's map 17 on the computer |
| Fold question | 17.5 | Market, Screener, Indices, Sectors, Backtest 19; the rest 17 |
| View switch | 44 high | Screener 40 |
| Smallest text | 14 | none (one line of Stock 14.2) |
| Line of the list | 3.5, narrow 3 | Backtest's lead 2.25 |
| Date, phone | "Thu 24 Dec 2026" | the others "Thu 24 Dec": the Dashboard is the odd one |
| Section headings, body, notes, buttons, chips, corners, side margin | 31/39.7, 17, 15.5, 48, 44, theme, 16/77 | none |
| Contrast under 4.5, every fold open, day and night | none | fault 8; two greyed-out buttons on the Screener (allowed) |
| Wider than the screen, folds open | 0 | none |
| Targets under 44 | none | fault 9; Backtest selects 42, "place 90" 39; Sectors "Power" in the text 26 |

## The five journeys
- **Newcomer, why the list exists:** first sentence good, then no link; menu, last entry, Guide. Faults 6, 2.
- **Owner, evening of a check:** best of all. The Dashboard turns yellow, one link, Actions wears the same yellow head, sum, orders. The tab says "Orders", then "Done".
- **Types a share's name:** nothing on the Dashboard; five fields on five pages, four answers. Screener works at once. Faults 1, 2, 14.
- **"Is this any good?":** Dashboard "How sure?", the deep falls, Backtest: honest and unbroken. From Portfolio the road stops.
- **After a month:** the Watchlist counts from the last visit, "Three of your 7 need a look": right. Actions "Moves" does the rest.
- **Way back:** Guide from Watchlist has "Back to where you were": copy it. Stock always says "← Screener", also when one came from Watchlist or Actions. Menu: same eleven names, same order, on all.

## Not faults
Three pictures of "against random lists" (Portfolio strips, Backtest dots, Indices columns) answer three questions. The dark ground stands early on Backtest, Stock, Data, Guide because the big picture stands there: it works.

## Best: do not mend away
1. The headline that answers, with its coloured underline, and the yellow head on the day something is due.
2. The large pictures that run over the edge: the wall of shares into the fall (Dashboard), the long wait (Market), the price above its selling line (Stock).
3. One way to read every picture: line above, finger on it, "How to read it", "Figures"; and the plain "How sure?".

**Show first: the Dashboard** (on the phone). Second: a share's page, Sai Life.

## Not checked
Safari, Firefox, a real phone, a screen reader; 320, 360, 768 px; the other days of each page except the check evenings, the evening after and "last visit"; touch targets inside the opened rows of Sectors. Links in the drawings are partly stand-ins: fault 5 was read from their addresses and words.
