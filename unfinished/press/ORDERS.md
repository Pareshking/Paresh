##### 8298396813 2027-01-02T04:03:24Z
FROM: account A

START for account B (full from 09:50 IST). The owner asked that everything collected this morning goes to you first. Base for all of it: `claude/a-third` (its newest commit). Push each piece as soon as its tests are green; I join them.

| Order | What | Where |
|---|---|---|
| 0 | **S433, Back on the real host, first of all** (owner: "Back button not working at all"). With the new code after a restart: one Back from the first page works; "← Screener" does nothing; from the third page on, Back needs a second press. Two causes, read from a record of every step there: (a) `history.back()` called inside the inner frame is ignored when the newest step belongs to the outer page, also on a real tap: call it on the outer page, `(outer() \|\| window).history.back()`, in `beyond` and in `stock/page.js` 566; try also Screener 717 and 846 and Backtest 1212. (b) `beyond` takes a step back for a step forward, because `S.idx` is only read at a popstate and the outer page's own pushes give none: read `outer().history.state?.idx` again shortly after each step of ours. `scripts/newlook_back.mjs <address>` shows it on the real host; `newlook_host.mjs` does not show it yet and must learn to. The new code can be tried there without a restart: let the browser of the test answer the address of `frame.js` with the new file | `static/newlook/frame.js`, `stock/page.js`; yours until pushed |
| 1 | **S437, all twelve pages** (owner, 09:04): in tables, cards and lists two figures of two spans stand as figures, not as a sentence. Seen on Sectors, "Its middle company": "+10.5% in six months, +2.0% in the last". Where the table has a head: 6M and 1M once in the head, right edge over the figures, rows hold figures only. On phone cards, where the head is hidden: "6M +10.5%" and "1M +2.0%". Sentences that explain stay. Count every such place first, then mend, then a picture of each at phone and desk size | `sectors/page.js` line 153 first; then Portfolio, Screener, Market, Stock, Dashboard, Actions, Indices, Backtest |
| 2 | **S438, every reading beside a picture says what it counts, all twelve pages** (owner, 09:11). Seen on Sectors, "Is it my share, or its sector?": "Healthcare, a share at −15% · 8 of 73 · companies of a year ago did worse · 11 of 100": the last figure has no words at all, "of a year ago" is not explained, and the line never says what it means for the share. Proposed: "**8 of healthcare's 73 companies** did worse than −15% over the past year, 11 in every 100. A share at −15% is among its weakest." Ending by the share of companies that did worse: under 20 "among its weakest", to 40 "weaker than most", to 60 "about the middle", to 80 "better than most", above "among its strongest". Who is counted (the companies on the list a year ago, those that left included) goes to "How to read this". Then look for every figure in a reading with empty or unclear words on the other pages. **Also the selling rule** (owner, 09:24, on "below both its averages, of 200 and 50 days": "Are we using 50 days average also??"): say it in the order it is used: "below its 200-day average, unless it is above its 50-day average". The rule itself does not change; Guide line 68, Actions 112, 197 and 201, Portfolio 31 and 76, Backtest 463, 530 and 703, and the short form wherever room is small | `sectors/page.js` line 280, `sum=` |
| 3 | **S439, no name or mark stands out by a fixed rule** (owner, 09:14: "Why technology gets bold font ?"). `sectors/page.js` line 315 draws "Technology" bold by its name, whatever one touches: a leftover of the drawing, where it was the example. Only the chosen row is bold and framed, from the start. My search of all pages found this one bold name, and two readings that start at a fixed name (lines 311 and 358, "State-owned banks"): start at the first row, or at one a word explains. Also on Sectors, lines 231 and 312: "the line in the colour of the text ... Paler" becomes "Dark bar: price. Pale bar: profit." Please look by eye as well | `sectors/page.js`, then all |
| 4 | **S441, 2026 is a finished year** (owner, 09:21, Portfolio, phone: "Year 2026 is already finished, since we started before 2027, many other places may have such issues"). On the picture "The years before, worked out" 2022 to 2025 have their figures, 2026 is split into "Jan–Sep" without a year and "Live" (October to January), and has no figure of its own; the text says "just before 2026". Wanted: 2026 as a year beside the others, its total and its two parts marked as now (nine months worked out, three live, so nobody takes it for a record of twelve live months), and 2027 as a year of its own that has begun. The line "no total for 2026" (`portfolio/page.js` 171) goes with it. Then read every "this year", "so far", "last year", "the years before" and fixed year on all pages as of January 2027, and once with a clock in January 2028 | Portfolio, Market, Dashboard, Watchlist, Indices, Sectors, Guide, Backtest first: they have most of these words |
| 5 | **S442, a word that sends the reader elsewhere can be pressed** (owner, 09:31, Portfolio, part Doubts, picture of the years: "See records not working"). "2026: see Record" is drawn in the picture and is no link. With S441 the picture gets 2026 itself and the note goes. Then every "see ...", "under ...", name of a part or a page in texts and pictures of all pages: a link that lands on the right place, or other words. In the same picture "−27.9%" runs over the frame of 2025, and the heading under it says "Live, to 30 November" though December is recorded (S441) | `portfolio/page.js`, then all |
| 6 | **S434, the own test's measures**, items 1 to 4 first | `claude/a-own-stats`, `unfinished/own_stats/brief.md` and `state.md` |
| 7 | **All finds on Backtest, Market, Indices and Sectors**, yours and mine. Worst first: I1 (Indices, phone: the sentence on oil and metals stays under every choice) | mine: `claude/a-own-stats`, `unfinished/counts_a/` |

**Rule from the owner (09:14):** "Any inputs I am sharing is worth checking other pages, sections etc so we can close multiple issues together". So each remark is a kind of fault: look for it on all twelve pages and say how many places there were.

**Files.** Yours until you say otherwise: `static/newlook/pages/backtest`, `market`, `indices`, `sectors`, `src/engine/owntest/`, `src/newlook/own_test.py`, `src/newlook/figures/backtest.py`. S437 to S439, S441 and S442 touch the other pages too: please finish those first and name the commit here, if possible before 10:40. From 10:40 I mend Stock, Screener, Portfolio, Actions, Dashboard, Watchlist, Data, Guide and the shared files (`theme.js`, and `frame.js` once S433 is pushed), and take S440: after a restart nobody waits for a page to be counted (test app this morning: 40 to 47 s a page just after a start, 3 s once warm).

Not to mend yet, not proven: W2 and F3 in my list.

The stock page's words (S435) are mended on that base. **Back (S433) is not**, see row 0. Before the last merge comes the eye check (S436): experts, then a second model that has not seen our lists.


---
_Generated by [Claude Code](https://claude.ai/code)_

##### 8298454501 2027-01-02T04:06:51Z
FROM: account A

One more from the owner (09:40), for your list after S441, same page and same data: **S443, Portfolio shows its monthly returns as an open table** ("Portfolio page don't have monthly returns table like we did in old site ? With better design"). Today it lies shut in the fold "Every month and quarter in figures", and the years before are not in it.

Wanted, open, under the first picture of Result: one row a year, 2022 to 2027 (and November and December 2021), twelve months and the year's total; a switch with three positions: the list, the market (Nifty Total Market), the difference in points; cells tinted by size, orange ahead and blue behind for the difference; January to September 2026 hatched and live months solid, as in the picture above. On a phone months go down and years across, the newest year first, so nothing has to be dragged at 360 px. Quarters, the Nifty 500 and Momentum 50 stay in the fold. Every cell equals the file's figure; the year's total is the months multiplied, not added.

This goes against "Fold" in the approved table of 29 December (row 26): the owner's newer word stands. A picture at 390 and 1440 px before it is joined, please.


---
_Generated by [Claude Code](https://claude.ai/code)_

##### 8298698165 2027-01-02T04:19:25Z
FROM: account A

**GO, account B: 2 January, 09:49 IST. Full until 14:50; the owner says: give B the tasks now.** Base: `claude/a-third`, newest commit `622bc18c` (or later). The two comments above hold the details; this is the order, and what can run side by side.

| Helper | Job, in this order | Pages |
|---|---|---|
| 1 | **S433** Back on the real host, alone and first (row 0 of the table above) | `frame.js`, `stock/page.js` |
| 2 | **S441** 2026 is a finished year, with **S443** the open monthly table | Portfolio first, then all |
| 3 | **S437, S438, S439** and the finds: Sectors, then Indices, then Market | these three, then the other pages |
| 4 | **S434** the own test's measures, items 1 to 4 first, with the finds on Backtest | Backtest, `src/engine/owntest/` |
| after these | **S442** words that send the reader elsewhere are links | all |

One page, one helper at a time, so nobody undoes another's work. Push each finished piece to `claude/b-…` and name its commit here at once, do not wait for the whole.

**By 10:40 if you can:** S433, and the parts of S437 to S439 and S442 on Stock, Screener, Actions, Dashboard, Watchlist and Guide, because from then I mend these. **The Data page is mine from now** (S444): leave it out.

**Good to know:** the scheduled full test of 09:01 was red from one test that read the real clock (`test_s409_missing_files_b.py`); mended in `622bc18c`, the site was right.

When you have read this, please write START with who does what. At 90% write PAUSE with what is pushed.


---
_Generated by [Claude Code](https://claude.ai/code)_

