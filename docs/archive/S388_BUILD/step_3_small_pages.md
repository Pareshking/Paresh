# Build 3: Watchlist, Guide, Data, and a lighter Dashboard (S388), branch `s388-small`

All three pages stand with real figures; all four use the theme's version 3. Committed, nothing pushed. My server and browser are stopped.

## Weak points first
1. **Three faults were found late, by looking and not by a test; all mended.** Data lacked the split of BNAGROCHEM (16 November): the exchange's monthly file of closes leaves that share out. The Guide drew two young shares over the text above its picture. On Data "One at random" slid up to 72 px from under the finger.
2. **267 of Data's 1,463 closes have no second copy here.** 1,196 were held against the exchange's own file, all equal. The page says so. The other exchange was not asked.
3. **On a warm server the new Data page is slower on the first visit:** 1.5 s against 1.1 s today. The second visit is about the same.
4. **After a restart with nothing kept, a second reader waits 20 to 30 s** without any figure, while the first gets the head after 4 to 14 s. Measured with the tests running beside it.
5. **Not here yet,** said in its place. Guide: the fall since 1999, dates of the deepest fall, the old rules' fall, the year 2025, how often a stuck share can be sold. Data: shares at their limit, closes before 2008, what the exchange traded in January 2010, how many old split-offs are left in the history. File, size and writer of each: `NOT_HELD` in `src/newlook/figures/*.py`.
6. **Configuration must stay** until its rules, limits and score stand on Backtest and Screener.

## Checked
All three: against the drawing on 24 December, then read on 30 December.

| | Watchlist | Guide | Data |
|---|---|---|---|
| Second visit | 0.8 to 1.1 s | 0.7 to 1.5 s | 0.9 to 1.0 s |
| First visit, warm | 1.45 s | 1.4 to 1.5 s | 1.5 s |
| Phone slowed 4 times: figures there to first screen | 0.46 s | 0.83 s | 0.84 s |
| Ours on the wire, first visit | 183 KB | 113 KB | 130 KB |
| Python for the figures | 5.5 to 8 s | 22 s, then 4 s | 7.5 to 12 s |

- 0 faults: `newlook_check.mjs`, theme check (colours, sizes), touch and keys at 390 and 1280, nothing cut or overlapping at 320 to 1280, nothing outside its picture, no press moves the page.
- Contrast was not measured apart: every colour comes from the theme.
- `headless_smoke.py` passes: switch off, owner, on; it opens these three pages too. `ruff check .` clean.
- Data: 1,464 ranked and 1,207 other shares asked for one by one, 16 states, 19 anchors: no error. Its owner part, with a test key: only the owner sees it.
- Watchlist: a reader's list survives the switch both ways.
- Theme version 3: the three pages are the same to the pixel at 390 and 1280, `c-due` and `c-late` too (the frame had waited for the letters before). Links to a part, Back and reload end where they should.
- Whole test run: 6,901 passed, 1 skipped, 2 failed: two tests of the Dashboard's day and hour read words from its own script that now stand in the theme. Mended; that file and the frame's were run again (51 passed), the whole not.
- **The thirty failures:** not a fault of the pages. Their messages show parts of `src` loaded twice (two copies of one function), so a test changed one copy and read the other. That fits Streamlit, which throws loaded modules out when a source file changes: I was editing and committing in that folder meanwhile. The runs left alone have none. While the tests run, leave the folder alone.

## The Dashboard, lighter
| Slowed 4 times, from the figures being there | Before | Now |
|---|---|---|
| First screen, phone 390 | 1.64 s | **0.57 and 0.79 s** (two rounds, middle values) |
| First screen, 1280 | 1.75 s | **0.88 s** |
| Longest task, phone | 1.42 s | 0.28 and 0.34 s |
| All drawn, phone | 1.58 s | 1.03 and 1.34 s |

Others used the machine meanwhile; single visits took up to 1.5 s. It uses the shared theme now instead of its own copy of it (130 lines less). The same before and now: every pixel (three lists, 390 and 1280; two lists, 320, 768, 1024, and 24 December), 3,562 readings, every choice of list, question and order at three heights, a turned phone, 16 links to a part, Back, reload.
**"874 Cr shares" is only in the drawing.** The built page says "Not here yet" there, so nothing was changed. When the numbers of shares come, write "crore shares".

## Every "-" line of `section_diff.mjs` against the approved table
| Today | Where it is now |
|---|---|
| Watchlist: "Your watchlist is empty", Save | "No list here"; "Your list works on every page" with its button |
| Guide: the five steps, filters, the book, weighting | "How the rule works" and the fold "The rules in full" |
| Guide: windows, return over swings, ranked against others | fold "The sum, for those who check it" |
| Guide: NSE's and MSCI's momentum indices | fold "How is this different from other momentum indices?" |
| Guide: 30 closes for a 50-day average | gone: no place before 63 days, so it never decides |
| Guide: a new listing waits; the high is read from closes | folds "Why is my new share not there?" and "What are the two averages ...?" |
| Guide: acting on it, the basket | Actions (approved, items 38 to 41) |
| Guide: weighting by swings, to try | Backtest (approved, items 18 to 20, 36, 37) |
| Guide: questions | folds and words; "Does the trend change it?" is "Does it move to cash?" |
| Data: sources, latest, age, status | "A file can be old and still be on time"; ticks, "Personal", "only reports" go (approved, 8 to 13) |
| Data: corporate actions, their table | "Changes", both moves; a tick only where one is missing (22, 24) |
| Data: steps our rule took out | fold "What if a split reaches us uncorrected?" |
| Data: files, copies on this server | the owner's part; a reader gets one line (Decision 4) |
| Configuration: lists last synced, 751 and 750 | Data, fold "Which companies are in it?" |
| Configuration: the rest | today's page, linked from the owner's part; score, rules, limits: Backtest and Screener (weak point 6) |

## Figures of Data that differ from the drawing (24 December)
| Figure | Drawing | Page | Why |
|---|---|---|---|
| Prices | 1,155 | 1,209 | the Nifty 1000's 54 more shares are in |
| Highs wrong | 42 of 750, 97 of 405 | 40, 95, 17 of the 54 | four highs lie before 2008, not on the server |
| Shares touched | 143 | 156 | follows from both |
| Changed days | 172 | 183 at least | the 54 more shares; BNAGROCHEM came in after this comparison |
| Two files differ | 5 shares, 2 to 3% | 6, 2 to 9% | Veranda, of the 54 |
| "On a list" | BLS E-Services | none | the drawing took the best 20 by place, the page the paper lists |
| Shares in January 2010 | 765 | 790 | another count: every share in our file |
| Code changes a year | about ten | 36 | counted from the exchange's list |

## Changed in shared files
- Frame: a page's rows are fetched share by share; it takes the theme's queue, and the mark `newlook-whole` says when the last picture is drawn (`newlook_check.mjs` waits for it). No page has `own_theme` any more; the option is left for `newlook_from_drawing.py`. `names.py`: "Limited." goes with its point.
- `config_view.sync_time_ist` is public now. Smoke test and the list of reviewed fills name the three pages.

## Needed in shared files
- Frame: the first part of a page kept for the next reader (weak point 4).
- Stock's links to the Dashboard can use `nifty1000` and `small` now (its builder).
- `names.py`: "JAI Balaji", "SKY Gold", and shorter names for TMPV, TMCV, HEGRAPHITE.
- `data/backtest_reference.json`: the Guide's missing past figures.

## Pictures, 30 December
`/tmp/claude-0/s/737984279691/scratchpad/small/pic_{watchlist,guide,data,dashboard}_{390,1280}.png`
