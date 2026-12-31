# The chosen page: repairs, its own phone layout (29 December)

`dashboard.html`, one file, no network. `?day=badweek&list=nifty_1000` opens a view, `?strip=0` hides the preview strip. New days: `nomonth` (a month without a figure), `nolist` (no portfolio yet). Phone below 768 px, computer from 1024 px, between them the computer page in one column. Same words, same figures.

## Repairs, by the brief's numbers
1. "Many shares are weak. The fear index is calm.": two groups, each with its weak and its strong end written at the ends. New lows 47 of 750, about one day in ten.
2. Price against profit stands once, in "What a year's profit costs". 3. Index, average, middle and share beating the index start on each list's first day, printed in the column head; sizes stay on 1 October (2 November), printed above the sentence, with no Nifty 500 gain there.
4. Twin bars: the list beside the market, for the money and for the move; small and micro in one sentence. 5. "last quarter"; Ather, the 17th; Greaves' group loss; "The rule looks at none of this."
6. "since 1 Dec" in the six rows, explained at the table. 7. The question asked most opens the market part. 8. The three wordings. 9. Labels; "How to read it" on 9 pictures, a plain line on the others.
10. The table directly under its heading, the dots after it. 11. One caution on the first screen, linked to the deep fall; December smaller. 12. The day's own change. 13. The four empty places filled; key as drawn; ₹26 lakh put in. 14. Two states. 15. All twelve faults, with your two changes.

## The phone
Tabs end 140 px before the right edge, 57 px high, at every width. Every part: heading, one sentence of at most 25 words, the picture from edge to edge, the rest under one line that says what it holds. Five shares (seven after ticking two), then all 20. Slim choice of list on the way up. Looked-up things in one line with their answer. The deep fall has a screen of its own with its heading above; the dots run into it. 14 px and 44 px kept. 19 to 20 screens.
After your look: "trading limited" in the row, the reason in full when it is opened; the two marks on one spot stand one above the other; the leaders' numbers now say what they are (on top the highest month, below a year ago and now). Found by looking at every screen: a word over two dots at the 20% line, a scale crossed by its own line, the sentence that repeated an opened line's answer; all repaired.

## Warnings moved out of "How sure?" (none dropped)
- Results by month: a gap of 5 points or more comes one month in four or five; dividends and tax left out; Smaller's October → end of the text there.
- Steps: steps exact, years plain history → end of "A few shares carry a year".
- Leaving: only list day counts; 8 in 10, or 1 in 13 → under the table.
- Leaders: no guide to what leads next → last sentence there.
- Weak or calm: describes today; the fear index gave no warning; price covers under six years → the last sentences of the two parts.
- Sizes: exact, before costs, under three months is no skill → last sentence.
- Dots: does not tell you where the index goes next → last sentence.
- Waits: the longest so far, the next can be longer → last sentence.
- Jumpiest: since 2010, what counts as jumpy, they doubled more often → same text.
- Good time: the index not the list, one long rise, no dividends, costs or tax, nobody hits either end → same text.
- Still "How sure?": the live record (it is the caution of the first screen), price against profit, the deep fall.

## Done differently, because it reads better
- "The other 17 … added just under half a point", not 0.5: 2.6 and 0.5 do not make 3.0; the file says 0.47.
- Fast growth: the 87 is in the sentence before, so it is not said again.
- Nothing repeats the 47 or the 257 in the folded text; the fold adds, it does not retell.
- One share is named in the size bars, not drawn as a group.
- Falling steps are pale on the computer too. Republic Day added to "Dates ahead".
- "Is buying strong shares working?" on the computer: the words now fill the column beside the picture.
- The bar of the list choice hid only when nothing in it had been touched; repaired.

## Refused
Moving "Expect deep falls" up; taking anything out. Nothing of the page was removed. "How to read it" lines whose picture explains itself became shorter plain lines.

## Checked
`check.js` 17,424 figures against the facts files, three lists, two widths: none different. `spoil.js`: 20 altered figures, all caught. `days.js` 320 points: the twelve faults, a fall of 5 to 7%, the two states. `full.js`: 7 widths, three lists, nine days, light and dark. `jump.js`: 0. `cover.js`: no dot under a word. `narrow.js`: no sideways scroll from 320 to 480 px. `interact.js`: the bar, five rows, ticks, touch and keys. `gap.js`: the missing close. I looked at every phone screen of the three lists (one of them dark) and the computer page at 1440.

## The phone's tabs, 29 December, after the user's "Bottom mobile menu looks much bright" (S356)
The tabs were white on every part, the dark one included. Now they and the slim choice of list take the colour of the part behind them (`data-on`, set by the last lines of `wire.js`), one step deeper on a light part and one step lighter on a dark one; the progress line is thinner and in the quieter text colour; the space kept free for the tabs belongs to the footer. `tone.js`: five parts, day and night mode, text at least 5.2:1. Every other check again on this build (sha256 5725b67c): no fault. Without its script the bar keeps the first part's colour.

## Three wordings, 29 December (user: "yes, make these three wording changes on the Dashboard")
1. "Middle share below its **one-year** high", and under the picture: "The first line can improve without shares rising, because a high drops out after a year. The middle share's price is 9.1% lower over 12 months." On still prices the 21% would read 17% in three months, better than the usual 18%.
2. "its average price over **about** 200 trading days, **with recent days counting more**": the 39% shown and the sell rule use that average; the plain one gives 42%.
3. "₹20,500 Cr, net, **counted by trading day; ₹14,600 Cr of it was new share sales**". Newspapers count by reporting day: about ₹32,000 Cr. The figure comes from `facts/facts_f.json`.
Every check again on this build (sha256 be56ee34): 17,442 figures, none different; no picture moves; no fault at seven widths.

## The header after a jump to the top, 29 December
Found by the first Market designer: after a jump from a lower part to the very top the header kept that part's colour. Mended here and in the theme; `header.js`: 80 jumps between all parts, none wrong. The checks a script change can touch were run again: figures, pictures that move, all pages at 390 and 1440 px, all controls: no fault.

## Not checked
Safari, Firefox, a real phone, a screen reader, real readers. "Every trade must be delivered, so it cannot be bought and sold on the same day" (Sigma) is my wording of the file's "restricted, delivery-only group since 11 December": please have it confirmed.

### Modern Web Guidance
- **`form-factor-adaptation`**: the page leaves room under a focused control for the tabs ("Set `scroll-padding-bottom` (or `scroll-padding-top` for a top bar) on the scroll container to at least the bar's height, including its safe-area padding").
- **`content-first-noise-reduction`**: the choice of list hides on the way down ("bring it back as soon as they scroll up"); by a small script, since the CSS query is not everywhere yet, and by its offset, not a transform, because the fixed tabs live in it.
- **`search-hidden-content`**: folds are `<details>`, so find-in-page opens them ("The `<details>` element has searchable and accessible text by default").

## 29 December, later: the rule on past prices comes from the site's own engine (user: "Yes")

Fourteen figures and sentences changed; each before and after is in [the list](../../S353_PAGES/dashboard_engine_check.md), the figures in `facts/facts_h.json`, which `build.js` reads last. The fall: 37% (July 2024 to March 2026), ₹63,000, back only at the end of November 2026.
The longest wait: 26 months. The 62 boxes became 76. Under the heading: "It takes years to tell skill from luck" (that line has 25 words at most); under the boxes: "About six years if the lead stays as large as on past prices, far longer if it is smaller." On the phone the word "live" moved down, because the corrected line hangs deeper beside it.

## Corrected on 29 December, after "final": the smaller companies

A share they held was renamed on 1 December (SHUKRAPHAR is SHUKRAMED). The experts' count left its price still that day and booked a sale and a purchase. With its own price: since 1 October -7.1% (was -7.4), December +0.4% (was +0.1), below its high -10.4% (was -10.7), 15.4 points behind (was 15.7), everything else in December took 1.9 points (was 2.2); the share itself +2.9% (was -2.0). The live site printed the right figures all along. Total Market and Nifty 1000: not a word differs. All checks of `src/all.sh` pass; the script is `src/fix_renamed_share.py.txt`.

**29 December, night: the site's one profit rule** (user: "With your recommendation"). "What stands behind the 20 prices" counts growth without other income; profit as filed stands beside it when a dot is touched. [Figures, exceptions, checks](../../S353_PAGES/profit_rule/README.md).

**30 December: opening "Figures" no longer moves the page.** At three spots the page jumped by about 310 px (`overflow-anchor` stood on `html` only; now on `body` too, in the theme file). `S354_THEME/src/press_test.js`: 42 presses on the phone, 11 on the computer, each opened and shut.

## The index, "stuck", one average, 30 December (S372, S373, S377)
The market is the Nifty Total Market; the smaller companies stand beside the Nifty Microcap 250. `src/count_index.py` counts every figure that depends on the index and writes `facts/facts_i.json` beside the older facts (`build.js` and `check.js` read it last); each method first gave the approved Nifty 500 figure. In the page `LISTS[k].ix` holds a list's index: full name, name in a picture, word in a sentence. A line has four columns: day, list, its index, market; the four days are always the market's. "Stuck" is one price all day at the limit; "at its limit" only closed there. List of changes: `../../s371/final/dashboard_mended.md`.
On the phone "Show all 20 shares" no longer pushes the rows down when the choice of order appears above them.

## Ten facts and names brought in line with the other pages, 31 December
`src/count_next.py` counts them, for every list, and writes `facts/facts_j.json` (read last by `build.js` and `check.js`); each method first gave the approved figure. `src/recount_next.py` is the second count, by the repository's own files and other code. `spoil.js` has 30 new cases, each a figure set back to what stood before.
- Sizes start at the close of 30 September for the Total Market list; the other two lists keep their own first trades. The list's side of 1 October is an estimate and the page says so.
- Sector names are the Sectors page's set, copied by script; a name that is missing stops the build and `check.js` compares the two sets.
- A share's price in times of profit is the Stock page's (by the share, other income out); the middle companies are the site's one count; a loss is among the dearest. A share with a loss has no dot, and the page says which.
- Money by size is what the index weighs, from NSE's closing levels since the review of 30 September: between two reviews the Nifty Total Market is so many units of each of its five parts (largest error 0.08 in 10,000). 54.6 for the Nifty 50; the count by founders' holdings gave 52.8. The step stops when a review lies in between: then the first day in `count_next.py` moves on. The five whole numbers add up to 100.
- Waits go by week ends, as the Backtest counts them.
List of changes: `../../s371/round/dashboard_next_done.md`.
