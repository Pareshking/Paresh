# Audit of access: keys, screen reader, contrast, large letters, motion (b7/access, 2-3 January 2027)
Site 8641, files 8841. Scripts: $S/axe/a7. Themes of the site: day and night (prefers-color-scheme); no switch of its own. The page is drawn in the app's page itself, no iframe.
## Method so far
axe 4.14.1 (day 1440, 390 as it is and with every fold open), a Tab walk of all 12 pages at both widths, every control pressed by its key, every link to a part of its page pressed, the whole accessibility tree read, text contrast by pixels (con.js/con.py).
Automatic: no fault that is one (axe's Market contrast is false: it cannot see the sea behind `.on-sea`; measured on the picture it passes). No trap on any page, a ring on every stop, nothing covered (1440, 390), one h1 each, no heading level skipped, every picture has words and a slider or a table.
Letters at 200%: browser font setting 32 px at 1440 and 390 (every fold shut and open), page zoom 200% of 1280 (viewport 640). Cut (cut.js), lying on each other (over.js), pictures in axe/a7/big. 1440 and page zoom: nothing cut, nothing covered; 390 at 125%: nothing; 390 at 150%: 7 pages are pushed sideways by 1 to 133 px; 390 at 200%: see A6, A7, B.
Motion: every smooth scroll, slide, draw and page change is off with prefers-reduced-motion (read in code: theme.css 107, 365, 385, 478, 526; data 100; screener 235; theme.js 272; dashboard 382, 398; backtest 717). Left: the bar of a running test on Backtest grows (that is the news itself), the tabs' ground changes its tone.
Contrast of text by pixels, day and night, 1440 and 390, 12 pages: no fault. Lines and marks (tok.py): orange at least 3.07 and blue at least 4.84 on every ground, a part of the market at least 3.21; only the pale dots "does not fit" on the Screener's map 2.1 to 3.1 (C).
## Finds (A reader cannot / told wrong, B hard, C small)
A, all mended, tests in tests/test_s461_access.py:
- A1 Portfolio, Market: "Skip to the first part" led past the headline and the first answers (1753 and 846 px down at 1440). 6190c51c
- A2 Screener: a choice and its count were heard as one number: "Nifty 5050", "over 10044". 6190c51c
- A3 Backtest: who came by a link was set at the long line, below the h1 and the table of results. 6190c51c
- A4 all pages: after Back the focus was on nothing, the next Tab threw the page to its top (Dashboard 2304 -> 0). Now on the link it was left by; only when left by keys. Tried on 12 pages, 1440 and 390 (back_*.txt). f6f68f3b
- A5 Screener 1440: "Prices to the close of ..." moved the page, the keys stayed in the header. f6f68f3b
- A6 Sectors, 390 at 200% letters: the list was cut at the edge and could not be pushed: +19 read "+1". 371b724e
- A7 Indices, Portfolio, Screener, 390 at 200%: figures lay on each other (Indices' six sizes unreadable; Portfolio's months lost a minus). 10c500a5
B:
- All pages, 390 at 200%: header "Close of" lies on the page's name; the tabs at the foot run into each other (Dashboard, Portfolio). theme.css 324, 351. Mend: in `@media (max-width:19.9em)` hide `.asof .slim`, let `.stops` take the whole width.
- 7 pages, 390 from 150%: the page is pushed sideways for tables (59 px Dashboard, 47 Portfolio, 133 Indices folds). Mend: wrap those tables in `.scroll`.
- All pictures: their letters do not grow with the browser's letter size (page zoom does it). theme.js draws them in px. Mend: take the size from the root.
- Dashboard 1440 at 200% letters: the marks of the scale of two pictures ("-10%", "-20%": c-dots, c-fall) stand left of the screen. Figures are in the table. Mend: a margin in rem.
- Screener: taking away the last choice leaves the keys on nothing (page.js, `refocus(document,'#chosen button')`); next Tab lands nearby. Mend: else focus `#list`.
- Screener, "What if the months counted otherwise?": presets and steps change the answer without a word. Mend: say the result line in #say.
- Backtest, "Clear the mark": the button goes, the keys with it (next Tab nearby). Mend: focus the picture's slider.
- Backtest, "What did it hold on my date?": month and year change the list silently; "Find a change" shows a count that is not said. Mend: #say.
- Watchlist: its card is one live region, read whole at each step of the slider. Mend: aria-live on the name alone.
- Screener with the system's own high-contrast colours (forced-colors): the dot "in the portfolio" is not drawn in the rows nor in the head; only who listens hears it. theme.css 529. Mend: add `.dk` to the list with `forced-color-adjust:none`.
- Stock: the switch of the period changes the picture silently. Mend: #say, as on Market.
C: see the end of this file.
## C
- Watchlist, "Copy your watchlist": only when the browser refuses its clipboard the keys fall on nothing (page.js 212, the spare textarea). Allowed, it stays and "Copied: six codes" is said.
- Phone: the menu button is named by the page alone ("Dashboard"), not "menu". All pages, page.html `.menu-btn`.
- Screener map: dots of shares that do not fit 2.1 to 3.1 to 1 (--mktl at .55), by night 2.4. page.css 141.
- Figures tables with an empty column head: Actions fig1 col 6, fig4 col 2; Guide fig5, fig4 col 1. Actions, company dates: no column heads.
- Indices: two regions "Figures: Total Market", two "Figures: Smallcap 250".
- Find fields: aria-activedescendant stays after a pick (theme.js, seek).
- Sectors, "My share": the field is named twice; Backtest #sum has two labels.
- Sectors rows: "+19 +7" said without what they are. Portfolio, falls: "41.0%Oct 2024" run together.
- Dashboard: a label says "With all of all savings".
- Guide: the answer is said twice (live card and #say).
- The app's own <main id=stMain role=none> round the page's main (axe, minor).
- Screener, 390 at 125% and more: the sector's name in a row is cut with dots; it stands whole in the row's card.
- Orange and blue have nearly the same lightness by night (1.09): who sees no colour at all tells the two lines apart by their names at the end, not in between.
## After the mends
Pictures of all 12 pages at 1440 and 390 before and after: not one pixel differs (cmp.py); the 195 chips of the Screener stand where they stood (chipw.js).
Pressed again by keys: page to page, skip, Back (12 pages, both widths), the Screener's row, its link and Back, reload, a mouse's Back (no ring, no focus), page zoom 200% (no trap, nothing covered), Actions' box for own shares (wrong name, put, change, forget, undo: all said, keys kept).
Tests: tests/test_s461_access.py 44 pass, 11 of them fail on 50996a1b. All tests of the new pages: 2527 pass, 1 fails on 50996a1b too (test_s393_night, data/reference/nse/shares_filed.csv is not in the repo). ruff clean.
A slip on the way: the first form of the commit for A2 used a name the Screener's script already had and the page did not load; seen in the browser, mended in the same commit, and a test now reads every page's script as the frame puts it together.
## Not checked
No real screen reader (NVDA, VoiceOver, TalkBack): the tree the browser gives was read. Chromium only, not Firefox or Safari. The fold-open tree at 390 was read for run-together names, not line by line. Names of colours apart for the colour-blind by eye: not done. The old pages and the sign-in of the host: not part of this.
