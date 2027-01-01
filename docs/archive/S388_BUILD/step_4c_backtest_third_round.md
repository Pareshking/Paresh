# 4C, the Backtest page, third round (31 December 2026): asked points done, the lawful tax is on

Worktree `build3`, branch `s388-backtest`, all committed, pushed nowhere. My server (8670) and browser are stopped.

## Weak points first
1. **A visit to Backtest still makes the site read all its prices, though the page needs none of them.** Until that run ends, a reader's own test cannot start. Alone it takes 1 s; beside two readers who each turn a page every 10 s, the first visit after a start took **27 s**; with a page turned every 1 to 4 s it did not start within **90 s**, and the site's process stood at 91% of a processor. Mended tonight only on the page's side: it gave up after 20 s ("The site does not answer"), now it waits up to 90 s until it is first heard and says "The site is busy; it starts as soon as there is room". **The real remedy is in `app.py`:** open the page's address (the router) before the prices are read, and end the run there for Backtest. That touches every page's start, so I did not do it alone; it needs a word from you. (Guide, Data and Watchlist may gain the same way; not looked into.)
2. **Memory grows with pages turned, without any test:** 1,421 MB after two minutes of two readers turning pages quickly (guard 1,800). This is the site's own run, not the bench.
3. **Configuration cannot leave the menu yet:** four gaps want a yes or no (table below).
4. **"What to expect" does not follow the switch of the tax:** it is dated 31 December and has its own tax rule (each year's gains at 19 to 20%), in whole points only.
5. **Words of mine nobody has read yet:** the busy line of point 1; one sentence on the tax in the fold of ten questions: "What a deal costs lowers its gain, all but the tax on the deal itself, as the law has it."
6. **Not looked at:** a real phone, the live machine, two tests at once beside other readers, contrast of 870 words in tables that scroll sideways (same colours as those measured).

## Done, point by point
- **Lists by number:** no second wrong place in `page.js`; four tests hold the order inside every list of the file.
- **Verdicts name the years:** "Behind before 2010 and since, not clearly." and the like; one test.
- **Foot at 320 px:** wraps instead of being cut; 320, 360 and 390 px, every state, the foot keeps its height.
- **Contrast, day and night, 390 and 1,280 px:** 1,720 and 1,860 words of the page against the pixels under them, and every word of the own test: **none under the line** (4.5, large words 3). Marks under 3 are grounds, grid lines and the light part of the orange stripes, each with a dark edge or a figure beside it.
- **A phone four times slower:** first words 2.2 to 2.7 s, first screen drawn 2.7 to 3.2 s, whole page 5.7 to 6.8 s; second visit 1.9, 2.4 and 4.6 s. Longest pause 0.3 to 0.4 s; nothing jumps. (Portfolio, same phone: whole at 3.0 to 3.8 s.)
- **Memory with a test beside two readers:** highest 1,339 MB with a page turned every 10 s (three tests, all answered); guard 1,800.
- **`span` that catches a filled-in figure:** `wrap.js`, `miss.js` and a check of 104 rules on the open page and sheet: none spoils a figure; nothing to mend. The 19 places it names are the grey second lines of the folds, as drawn.
- **Whole suite, three parts at once, 4 minutes:** 7,206 passed, 3 skipped. One fault was mine (`_LAST` not named in `test_pull_memory`): mended and passed since. Left as before me: the F-number used twice in `DATA_CORRECTNESS.md` (`test_doc_references`), and six of `test_nse_prices`, which need a file that is not here.
- **The lawful tax is on,** in one place (`NET = "law"` in `src/engine/owntest/account.py`). The figures were built anew (to 30 December): only after-tax figures moved, by 0.1 to 0.2 points a year. Since 1999: 23.2 to **23.1%**, older rules 19.7 to **19.6%**; since 2010: 20.1 to **20.0%** and 16.3 to **16.1%**. The studies hold no after-tax figure, so nothing stands on the old count. A test holds that page, tables and own test use one count, and that the file says which. No other new page shows an after-tax return.
- After it: `newlook_check.mjs` no fault; the live rules and three own tests through the page equal the engine called by hand.

## The four sentences for a mix nobody tried before (point 5; not changed)
| Sentence | Real example, run through the page |
|---|---|
| "**Higher, on paper.** 32.7% a year instead of 26.1%." | Nifty Smallcap 250, April 2016 to December 2026 |
| "**Lower, on paper.** 26.4% a year instead of 27.2%." | 25 shares, held at most 12 months, July 1999 to December 2026 |
| "**About the same, on paper.** 27.1% a year instead of 27.2%." (less than 0.75 points apart) | 30 shares, stop 15% below what you paid, July 1999 to December 2026 |
| "This mix was run once, on one past and one buying day, so nobody can say how much of the gap is luck." | Stands after each of the three |

One thing to weigh: Smallcap 250 reads "Higher" by 6.6 points from ten and a half years; the sentence on luck follows at once, but the head word alone is what a reader keeps.

## Today's Configuration page against the new page (point 2; nothing removed)

"Own test" = the reader's own test on Backtest. "Screener (build6)" = the new Screener on its own branch, not merged here. **Missing** = no place in the new look yet.

| Item | On Configuration | Where it stands now |
|---|---|---|
| 1 to 3, 49, 50 | Shared top, notices, foot, disclaimer | The frame, on every page |
| 4, 9, 10 | Title, links to four sections, what each sets | Goes with the page; the own test has nine groups and a search |
| 5, 16 | Lists in effect; the switch of the list | The switch on each page (`?list=`) |
| 6, 24, 25, 26, 28 | The five weights, their bar, the way back, "normalised to 100%" | Screener (build6), fold "What if the months counted otherwise?"; for Backtest: own test, "Strongest over which months", five own numbers that must make 100 (Configuration scales them instead) |
| 27 | Note when all five are zero | Not needed: neither place lets all five be zero |
| 7, 8, 30 | "Live" or "Yours", and what differs | Own test: chips of each change in the foot, "The live rules, nothing changed" |
| 11 to 13, 15 | When the lists were synced, how many shares, a sync that failed | Data, fold "Which companies are in it?" |
| 14 | Link to Data | Menu |
| 17, 18 | A list's rule, since when its record runs | Portfolio; Screener (build6), fold on the lists |
| 19 | Six indices to rank | Screener (build6), "Size" (it filters; it does not rank anew within the choice). Own test: "The list", one at a time. **A mix of several indices ranked together: missing** |
| 20 to 23 | Index files on disk; the owner's two buttons | Today's Configuration, linked from Data's owner part: **no new place yet** |
| 29 | Seven one-click sets | Three of seven: Live rules, Until December 2026, Best mix. **Missing as a set: Recommendation, Near-high 90%, Skip 5 days, Loose exits + skip 5.** Each can be put together by hand from settings that exist |
| 31 | Holdings 1 to 100; kept to place 1 to 750 | `shares` 1 to 200, `place` 1 to 750 |
| 32 | Average to buy, to keep, 2 to 400 days | `buyavg`, `keepavg`, 5 to 400: **2, 3 and 4 days missing** |
| 33 | Within 0.5 to 95% of the one-year high, to buy and to keep | `buyhigh` 0 to 90, `keephigh` 3 to 90: **to keep nearer than 3%: missing** |
| 34 | Within a % of the all-time high, to buy and to keep | `ever` for buying. **For keeping: missing** |
| 35 | Years of prices before that rule applies | **Missing: fixed at three years.** The two also differ: the own test leaves a younger share out; Configuration holds a share to the rule at once when its whole life is on file, and lets the others pass until then |
| 36 | Never buy a Nifty 50 / Nifty 100 share | `large` |
| 37 | Sharpe or plain return | `divide` |
| 38 | Leave out the last 0 to 63 days | `skip`, 1 to 60: **61 to 63 missing** |
| 39 | "The Backtest opens on these" | Other by design: the page always shows the live rules; own settings live in the own test and its link |
| 40 | How it was tested; "each figure flatters" | Fold "What earlier tests found, the five that failed too" |
| 41 to 43 | Seven ideas: how to set each, two results, where it stands | The same fold, all twelve ideas. **Not repeated:** how to set each; after tax (+5.1 to +5.3; 0.5 to 0.7 goes in tax); trades 23% of the book a month against 40%; medians over the 21 lists and sizes (+2.4, +0.1, +2.8); deeper fall in 11 of 21; 25 / 30 shares with the later sale (25.1 / 25.0); one-month span by halves (+0.7, -0.5) and on the 750 (+2.1) |
| 43 | Five that failed | The same fold. **Not repeated:** upper band +0.8 on top of skip 5; strength against the index: fall 3 to 12 points shallower, cash at 6.5%; other markets: where the gain is earned |
| 44, 45 | Most in a sector 15 to 50%, in a share 2 to 15%; the record's own limits | `sector` 5 to 100%, `maxshare` 1 to 100% (and `grow`); the record's limits in "The rest of the rule" |
| 46 | Note: share limit above the sector's | Said under `maxshare`: "the sector's limit rules" |
| 47 | Note that every share sits at its limit, with the figure to raise it to | One fixed sentence for 5% and 20 shares. **A note that follows the reader's own numbers: missing** |
| 48 | Least trading, 1 to 500 Cr a day | `mintrade`, 0.01 to 1,000 Cr |
| 51 | Settings last for the visit | More: kept in the browser and in the link |

**Before Configuration may leave the menu (S366):** items 20 to 23 need a place; the four sets of 29, the keeping side of 34, and 35 need a yes or no. The rest are ranges nobody is likely to use, or words.
