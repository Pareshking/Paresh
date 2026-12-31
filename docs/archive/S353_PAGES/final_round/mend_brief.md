# The last repairs before the build: all pages as one site (S371, step 7)

Two readers held all twelve pages against each other. Read their papers first: `together_figures.md` (rows F1-F22, the open list, words, colours) and `together_look.md` (faults L1-L24) in `/tmp/claude-0/s/737984279691/scratchpad/studio/s371/round/`, and `one_profit.md` there (the one count of price to profit, S387; code `studio/work/one_profit/one_profit.py`). Pages under `/tmp/claude-0/s/737984279691/scratchpad/studio/work/`. You own only the pages of your group; nobody else edits them; you edit no others.

| Group | Pages | Its rows |
|---|---|---|
| **A** | the theme (`theme/src`), Dashboard (`fin_dashboard`), Portfolio (`fin_portfolio`), Actions (`fin_actions`) | F2 (head of the Dashboard's table), F5, F6, F8's sentence stays, F12, F13, F15, F18, F20, S387 on the Dashboard; L1, L3, L5, L6, L9, L11, L12, L18, L19, L22, L23 |
| **B** | Screener (`screener_page`), Stock (`fin_stock`), Watchlist, Data, Guide (`small_pages`) | F1 to F4, F10, F14, F21, F22, S387 on all of them; L2, L6, L7, L8, L9, L16, L18, L19, L21, L24 |
| **C** | Market (`fin_market`), Indices (`fin_indices`), Sectors (`fin_sectors`), Backtest (`backtest_page`, with `parts_s386` and `parts_s385` put in) | F7, F8, F9, F11, F16 to F20; L1 (Sectors), L4 to L6, L8, L10, L11, L13 to L15, L17 to L20 |

Everyone: the open list's point 8 and the words below, on their own pages.

**The theme comes from group A, first, within about 20 minutes,** and is announced by the file `theme_ready.md` in the round folder (what changed, which class to use). In it: a share's name as a link that fills its cell to 44 px (`.nl`), one rule for folds (17.5/17 phone, 19/17 computer, arrow in the middle), the closing line to the next page (`.out`), a file's own sign instead of ↓, the tabs at one place on the computer, the field for "my shares" with the drawn list. B and C begin with what does not need it, then take the new `theme.css`/`theme.js` unchanged into their pages. Nobody else changes the theme: what you need more, write into `theme_wish.md` for A, or solve it in your page. The three groups end with the identical theme file.

**Decided by the coordinator (do not ask again):**
- Price to profit: the recipe of `one_profit.md` on every page. The Screener's column stays "as filed" (the owner's decision) and says so; without other income stands beside it in the opened row; "not clear" with its reason where the recipe says so. The Dashboard's table says "without other income".
- **"The rule" chooses the list,** not "the test"; "test" stays for what was tried on the past. The two rules for selling: **"the rules from January 2027"** and **"the rules until December 2026"** (Backtest's approved words) on every page; the Guide says once that the check of 30 December 2026 was the first by the new ones. The other words: the column "Keep" of table 3, except where the owner approved the very sentence (`docs/archive/S353_PAGES/*_5_table.md`, quoted words): then leave it and name it.
- The thick coloured underline is a colour's key only; on the Screener the buttons get a small arrow instead.
- Blue is the market or an index; a sector, a company and a sector's middle company are ink (Sectors, Indices). The usual band is grey everywhere.
- Other income on the Stock page is dotted, not striped: stripes mean "worked out afterwards".
- Market's first phone screen (L10): what its approved table wants there stays; the rest folds. Nothing goes.
- Dashboard: "How the rule works, in the Guide →" after the first sentence; date on the phone as on the others.
- "On paper, no real money" once, in full, on the first screen at 390 and 1280 of Actions, Portfolio, Screener, Watchlist, Sectors, in few words where there is space already.
- Links lead to the part they promise; the names of the parts are in L5; if a part has another name on another group's page, write it into `anchors.md` in the round folder and read that file before you finish.

**Nothing is removed.** A repair that would drop a figure, a sentence with a meaning or a part of an approved table is a question: write it down, leave the page as it is.

**Checks before you finish, on every page of yours:** its own figure check(s) in `src/` with new figures added to it, two spoiled ones caught; from the scratchpad `cd jump && node jump_page.js /ABS/page.html 390,1280` = 0; `node anchor/press.js 390 /ABS/page.html` = 0 (Dashboard 1, known); Sectors also `node studio/s371/round/map_touch.js /ABS/sectors.html`; the page's `theme_check.js`; contrast by day and night with all folds open; nothing wider than the screen at 320, 390, 1280; every changed sentence read again in place; before and after pictures of what you changed, looked at. The other two lists where the page has them. Keep the last version as `*_before_mend.html` in `tmp/`.

One browser at a time per group, commands under a minute, stop only what you started; no git, no web, no other agents. Save early; keep a running note `mend_A.md` / `mend_B.md` / `mend_C.md` in the round folder: a table with row, page, before, after, done or why not (8 KB at most), then "questions for the owner", then "not checked". Final answer in at most eight lines, weak points first.
