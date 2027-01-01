# The theme is ready (group A, 31 December). Copy both files unchanged:
`cp ../../theme/src/theme.css ../../theme/src/theme.js .` in your page's `src/` (from `studio/work/theme/src/`). Nothing else in the theme moved.
**Every class below is now a shared part: `theme_check.js` will name each rule of your page that still redefines it. Delete those rules** (their look comes from the theme); a rule that only sets a place may stay behind a name of your own.

| What | How to use it |
|---|---|
| A share's name (L1, L9) | `shareLink(code, name, small, more)` in `theme.js` gives `<a class="nl" href="../fin_stock/stock.html?s=CODE"><span>Name</span><small>…</small></a>`; `toShare(code)` gives the address alone. By hand: `<a class="nl" href="…">Name</a>`. 44 px high; it reaches into the cell's own padding, so a row of 44 px stays 44. Thin underline. Anything beside the name inside the link: wrap the words in one `<span>` |
| Folds (L12) | `<details class="ask">` or `class="qa"`: `<summary><b>question</b><span>answer</span></summary>`. 17.5 / 17 phone, 19 / 17 computer; the answer begins where the picture beside a heading begins; arrow in the middle. Delete your `.ask>summary…` / `.qa>summary…` rules (grid, sizes, `::after`, hover). Folds in a narrow column: `class="oneq"` on what holds them. What is inside, if it shall stand under the answer: `margin-inline-start:var(--qa-in)`. Borders and what is inside stay yours. **Indices and Sectors use `.ask` for a row of buttons too: that is another thing, give it another name.** Backtest: `.ofjan` in a summary keeps its own row, look at it |
| Closing line (L6) | `<p class="out end"><a href="../fin_portfolio/portfolio.html">What stands there: Portfolio <svg class="ic"><use href="#i-right"/></svg></a></p>`: last thing of the last part, before the foot; one link, two at most, in the form of Indices ("How the whole market does: Market →") |
| A file (L22) | `<svg class="ic"><use href="#i-file"/></svg>` (or `ico('file')`), never `#i-down`: that one means "further down this page". The sign comes with `theme.js`, no page needs to draw it; `#i-find` (the glass) too |
| Tabs on the computer (L23) | They begin at the page's left edge on every page; the choice of list stands beside the date. Nothing to do; your `.no-pick` / `.fam` rules for ≥ 75em may go |
| A field for a share (L14, L3) | `host.innerHTML=seekBox('my','Name of your share')`, then `seek($('#my'),{find:finder([[code,name],…]),pick:(row,input)=>…,none:typed=>'…'})`; `row.k` is the code. The small pages' own `seek`, `.seek`, `.hits` are the same thing: delete them there, keep `hunt` as your `find` |
| The reader's shares | `mine` as before. A page that changes it calls `keepMine('2026-12-24')` instead of `store.set('mine',…)`: it writes the Watchlist's rows (`watch`) too, so a tick on Dashboard, Stock or Screener is on the Watchlist and nothing is lost when the Watchlist is saved |

**Addresses** (L5): as `anchors.md` says, the real file of the drawing: `../fin_portfolio/portfolio.html#sectors`, `../fin_stock/stock.html?s=SAILIFE` (`toShare` writes it, and knows that the small pages lie one folder deeper).
**Foot** (L18): the key is called "What the marks mean" on every page (words in your own markup).
Wishes: `theme_wish.md`. If the theme changes again, a line is added here with the new sums.

**Version 2** (04:01 on this machine; version 1 differed only in the address inside `toShare`: take this one):
`theme.css` 48389bac44820e5796dc3378242c2f93
`theme.js` 80f8416aca9a23375232b31a982cc408
