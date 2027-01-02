# Audit of access: keys, screen reader, contrast, large letters, motion (b7/access, 2-3 January 2027)
Site 8641, files 8841. Scripts: $S/axe/a7. Themes of the site: day and night (prefers-color-scheme); no switch of its own. The page is drawn in the app's page itself, no iframe.
## Method so far
axe 4.14.1 (day 1440, 390 as it is and with every fold open), a Tab walk of all 12 pages at both widths, every control pressed by its key, every link to a part of its page pressed, the whole accessibility tree read, text contrast by pixels (con.js/con.py).
Automatic: no fault that is one (axe's Market contrast is false: it cannot see the sea behind `.on-sea`; measured on the picture it passes). No trap on any page, a ring on every stop, nothing covered (1440, 390), one h1 each, no heading level skipped, every picture has words and a slider or a table.
## Finds (A reader cannot / told wrong, B hard, C small)
- A1 Portfolio, Market: "Skip to the first part" leads past the headline and the first answers (#who, #wait: 1753 and 846 px down). page.html, `a.skip`. Mend: #result, #today.
- A? Backtest: who comes by a link is set at "The long line", past the h1 and the table of results (arrive(), frame.js takes the first section[tabindex=-1]; #top has none).
- A? Back: the keys begin at the head of the page and the first Tab throws the page to its top, though the height is restored (frame.js, arrive/land).
- A? Screener 1440: "Prices to the close of…" (#ages): page moves, focus stays in the header (land(): summary is not drawn there).
- ? Screener: chips "Nifty 50"+"50" are heard as "Nifty 5050" (chipB).
- ? Focus lost: Screener drop of the last choice; Backtest "Clear the mark".
