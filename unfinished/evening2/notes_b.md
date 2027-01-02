# Part B, helper b: Screener, Stock, Watchlist, Data, Guide (w6_n5b, branch b6/n5b)
Tools: n500/b/build.sh WT NAME PAGE..., stock.sh WT NAME, cmp.py PAGE..., pieces_cmp.py PAGE (old = w6_join, new = mine; file port 8832, pid in b/http.pid)
DONE: everybody.LISTS has the 500 last (old positions stay); guide (OWN_SHARES, of500, two500, usual3[3]); stock_words names + "four groups/portfolios"; stock "other" names it, "counted"; data sizes 4 long; version.LISTS names ind_nifty500list.csv (without it the night left out every page that reads the lists); tests that counted three.
COMPARED: screener, guide, data, watchlist, market, sectors, indices: nothing of the other three lists moved; only additions.
OPEN: stock old/new, own tests, ruff, wider tests.

## For the drawing (static/newlook/**), nothing of it is done
No array changed a position; the 500 is the LAST entry (index 3) everywhere.
- theme.js: listWord n500 -> nifty500; listAsked 500, n500, nifty500, nifty_500 -> 'n500'. frame.js:374 the same word.
- Screener: DATA.lists.n500, DATA.meta.old.n500, .equal.n500, .away.n500 (when any), .nobook may hold "n500"; each share's `ago.n500`, "~months".n500. Tables of words with tm/n1000/small: page.js 44, 237, 395, 624, 629, 675, 680, 700; radio in page.html:13. Counting sentences: 460, 461, 605 (comment), 629 (both halves), 641, 697 (nobook.length===3 -> 4), 826; page.html:32. `out=L.k==='n1000'` (553) stays: the 500 has a size for every share.
- Stock: META.lists.n500 = [pass, of]; DATA[s].other has one more row ["the Nifty 500", place, of] (page.js:490 writes it as it is); META.main is never n500, META.plan may be "n500". page.js 475-478, 511, 512 (LISTQ, DASHQ: ?list=nifty500 / nifty_500), 484, page.html:221 ("three groups").
- Watchlist: a share's plan rows [3, leaves, why, line, place] = the 500's portfolio; page.js:49 LISTS needs 'the Nifty 500' as 4th, else "the paper portfolio of undefined". D.lists[3], D.sizes[3]. Counting: page.js:145, page.html:32. "off" words of the engine for it: "not in the 500 from ..." (actions.off_list_reasons).
- Data: D.sizes[3]=0, D.of[3]=500, D.faults.tally[3]=[0,0,0,0]; D.held counts its portfolio too (44 -> 50 on 1 Jan files). Names by group: 71, 153 (a 4th only if NSE's 500 ever had a share the 750 has not).
- Guide: D.usual3[3] (Rs 165 Cr), D.of500, D.two500 (14 shares shared with the first portfolio). page.js:167 "What are the three portfolios?", "the third", "neither other group".
- Backtest page.js:776 "The three paper portfolios".

## State 13:47 UTC: all done and committed (8cc2fb2a). Stock compared on 804 shares (a quarter).
Left for others: tests/test_s388_portfolio.py (3 cases, helper a). stock_words.py `_held` still says "before the live record began ... worked out afterwards" (the other three lists). watchlist.plans: "Nifty 1000" in off[s] also catches "not in the Nifty 1000" of the 1000's own portfolio, so the page would say it belongs there now (older fault, not touched).
ind_nifty500list.csv and track_record_500.json are in no app pack (src/loaders/app_pack.py, 36 files): the site reads the checkout's.
