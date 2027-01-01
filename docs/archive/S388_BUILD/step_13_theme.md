# S354: the Dashboard stands on the theme file (branch s354-dashboard-theme, 3 commits, not pushed)

## Weak points
1. **Merging.** The Dashboard's `page.css` is written anew (the 16 other files have small changes). A helper who adds a rule to the old one gets a conflict: take
   mine and add his rule by hand, with the theme's names. A helper who writes a colour or a size as a value now fails `tests/test_s388_theme.py`.
   In `page.js` 23 lines are touched, in `page.html` 6 (one class each), none of them where the fear index or the lowest price stand today.
2. **Four weights of letters** are still numbers in the Dashboard's script (600 three times, 650 once); so are 39 on the other pages (Actions 13, Market 10,
   Portfolio 10). The theme has names for them; the test does not ask for it. Left, so as not to touch more lines tonight.
3. **Two names more in the theme** (`--fx-264`, `--fx-376`): sizes only the Dashboard uses, for figures of ten per cent and more in narrow places.
   No page changes by them. They belong to the list "between two steps"; the wish to merge those steps stays as it was.
4. **Only chromium.** Safari's and Firefox's engines were not tried here (`newlook_browsers.yml` runs them).
5. The words `.later` and `.how` stay in the Dashboard's file: nobody else uses them. `.nb` (no line break) stands in seven other pages' files too and
   could move into the theme; that means touching all of them, so not tonight.
6. Two phases (evening of a new list, buying day) and two faults (index missing, no list) were made by changing the figures in the browser: today's do not have them.

## Size
| | before | after |
|---|---|---|
| `page.css` | 55,286 bytes | 28,187 |
| colours written out in it | 71 and 13 as rgb() | 0 |
| sizes of letters written out | 110 | 0 |
| in `page.js` | 8 colours, 20 sizes | 0, 0 |
| rules that repeat the theme | about 1,000 declarations | 0 |

## What was done
- Rules, colours, sizes, weights, corners: the theme's. The falls' picture wears `.night`, the tabs `.tab-a/b/c`, two pictures `.stack`, one table `.tbl`.
- The script used the theme's functions already; two of its own (`bar`, `PAT`) were called by nothing and are out. `cr` stays: it says small sums in lakh.
- `own_theme` is out of `pages.py`, `frame.py`, `frame.js` and `newlook_from_drawing.py`: one way of loading for all pages.
- Market (12 places) and Portfolio (12): sizes in pictures by their names, or the test could not hold for all pages.
- `tests/test_s388_theme.py`, all eleven pages: no colour, no size of letters, no name the theme lacks, no rule copied from the theme. It tries itself on 17 wrong lines.
  The one thing allowed as a number: a size worked out from the picture's width. The Backtest page in its patch passes it too.
- `.row .nl{margin-block:-.3rem}` stays the Dashboard's own (theme: -.45): its rows are lower, with the theme's the touch areas of two names would overlap.

## The proof: before (first commit) against after, same server, same figures (close of 31 December)
| Full pages, pixel by pixel | pairs | differing pixels |
|---|---|---|
| 320, 390, 768, 1280, day and night: Total Market plain; all folds, tables and rows open, second questions, shares ticked; Nifty 1000 open; Smaller open | 32 | 0, but for the one place below |
| 1920, day and night; and 340, 375, 412, 820, 1024, 1240, 1440 by day, two lists open | 16 | 0, but for the one place below |
| Late prices, evening, buying day, index missing, no list, other hours | 48 | 0, but for the one place below |
| Print, and the reader's own colours | 8 | 0 |
| Tabs, slim bar and the tabs' filling over seven parts, six screens | 42 | 0 |
| Market and Portfolio, 320 to 1280, day and night | 16 | 0 |

Beside the pixels, by day: place, size and every computed style of all elements (3,800 to 7,100 a page, 32 pages): equal but for the place below.
One pair (340, Nifty 1000) showed three table heads 1 px higher; the old page taken a second and third time equals the new one: the browser's rounding.

## The list of differences: one
**Smaller companies, screens under 359 px, the head of the first table ("The list, Microcap 250, 5 momentum indices"): 13.5 px, now 14.** The theme's smallest size is 14
and the Dashboard went below it. The head still stands in one line; all below it is 0.8 px lower. Pair: a picture of the pair, on the old machine (320 px, before left).
With 13.5 put back for a trial the pages are equal to the pixel, so nothing else hides behind it.

## What must keep working
- Every chart answers to finger (390, 320), mouse and arrow keys (1280), Total Market and Smaller, all folds open; 0 px of movement anywhere on the page.
- The tabs end 140 px before the right edge at 320 and 390.
- `newlook_check.mjs`: "no fault" for dashboard (with it: a second run draws nothing again), market, portfolio, on a server started anew with the new code.
- Tests: `test_s388_*`, `test_page_dates`, `test_doc_references`: 327 passed, 1 skipped; `ruff check .` clean.
Tools: on the old machine (shot.js, scroll.js, touch.js, pix.py, sty.py).
