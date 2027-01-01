# Build 7b: the stock page on its real figures (S388). Branch `s388-stock`, worktree build6, last commit 3be62727. 31 December 2026, 22:38 IST

STATE: all six steps are done and committed. The page works for every share the site knows. Nothing is pushed, nothing on GitHub was touched, no server or browser of mine runs.

## Weak points first
1. **Of the five answers one (money) is empty for every share and one (who holds it, can I sell) is half empty.** Money in and out, loans, owners, the hour of a result, what a company makes, the parts of a business and a day's price limits are not on the server. Each has one line that says what is missing; the shape of the figures stands in `stock.NOT_HELD` for S389, and the drawing's pictures are in the page: with its figures for Sai Life laid in, all of them draw. The sentences beside them still have to be written in `stock_words.py` when the figures come.
2. **The first visit is slower than today's page: 15 to 23 s against 10 s,** for the first share after a restart or a new evening. Most of it is reading the three lists, as on the Screener. After that 0.6 to 1.3 s a share (today 1.6 to 1.8 s), 2 to 3 s for the first one of another list. A cure is a night job or a warm-up after the Screener; I built neither.
3. **A share locked at its limit is not marked.** The page says "It can be sold" of a share that may be locked today. S383 and S389 need the same daily file.
4. **The sentences made by rule (about 60 rules) were read by me alone:** the main ones for about 110 shares, all of them for Sai Life and most for ITC, Ratnaveer and Kotak. Short names come from the shared list and some are poor: "Pine" (Pine Labs), "The Anup", "Asset" (Asset Reconstruction), "Grauer". One line each in `names.py`; I left them.
5. **Of the 1,160 shares on no list, most have no price here** (19 of 20 looked at for the Screener): name, code, sector and the reason only.
6. **Highs and "first this high" before October 2024 are of one close a week for shares the exchange's long file lacks** (mostly smaller companies). The all-time high of some shares stays uncertain until S368.
7. Memory: 750 MB for a cold server and one share; 1,150 MB at its highest after Screener, Watchlist and a dozen shares in a row.
8. January was acted with moved dates and made-up prices. Look at the page on the evening of 31 December.

## Found on the way, and mended
- **Eleven of the twenty smaller companies the test holds are no longer in that list** (they came into the Nifty 1000). My page said "does not hold it" of them. It now says: held since, no longer one of the smaller companies, sold at the close of 31 December. **The accepted Screener has the same gap, not mended:** its smaller list says "The list: 20 shares by a rule", and "On the list" finds 9, without a word on the other eleven.
- **The ranking's own closes are one a week before October 2024.** My picture took them for days, so its averages of the longer spans were wrong and ITC's highest close was 489.98 instead of 480.47. History older than 13 months now comes from the exchange's long file.
- Without a record to read, or with a list missing, the page said "does not hold it" and "on none of our lists". It now says that this is not known.
- "Add to watchlist" marked the share as held. It no longer does.

## Against the drawing (24 December's data: Sai Life, ITC, Ratnaveer, Kotak)
Equal: the parts of Rs 100, price to profit and growth, rule prices, places, periods, highs, sectors, weekly places (Sai Life 54 of 54 weeks; Ratnaveer within 1 place, Kotak within 10). Different, and why:
- Traded a day 187 v 177 Cr (Sai Life), 18 v 7 on Ratnaveer's worst day: the site counts both exchanges, as on the Screener.
- ITC earns 8% less in two years, drawn 7%: today's number of shares. Middle share of six months -8.38 v -8.47: another day's members.
- History from 2008, drawn 1996. By year: 3 years, drawn 8 to 12: the site's results file begins in 2023.
- "Next result by 14 February": the last lawful day; the drawing took last year's day. 23 January for Kotak is announced.
- "NSE files it under Pharmaceuticals" stands where the drawing says what a company makes.
- Weekly places of the Nifty 1000 begin in November, of the smaller companies in September: the lists are not known before.

Times of profit and growth come from the functions the Screener uses, so they are the same figure; I did not compare the pages share by share again after today's changes.

## Shares read (30 December's data)
20 ranked, 22 listed, 20 new, 20 renamed, 7 gone (all there are), 18 odd ones, the 11 above and 20 held: no failure in the figures; at 390 and 1280 with every fold open no script error, no "NaN", no sideways scroll. This was on pages with the figures laid in; live in the browser I opened about 20. Nine shares on 12 moved or spoiled states (31 Dec, 1 and 6 Jan, a fall of 24%, no index close, one list, no book, holes, no volume, no results, no long file, no calendar): no script error.

## The "-" lines of section_diff (70, Sai Life)
All answered by the approved table (rows 8 to 50) but these, for you or the user:
- **The span "6 months" is gone;** row 37 keeps "the same four" (6 months, 1, 3 years, all), the drawing has 1, 3, 5 years and all. I followed the drawing.
- Row 48: "opens by itself when a data check fails". The line stands in "How old each figure is", but nothing opens.
- Rows 45, 46: the sector's eight best go to Sectors. I did not look whether they stand there.

## Checked
Smoke run: passes on the final code (22:33 IST). Whole suite on the last figures' code: 7,009 passed, 6 errors (the exchange's closes are not cached here, as before); after it only words and one label changed, 258 tests of the new pages pass. 47 tests are the stock page's: each list in its order, each sentence with its opposites, every place for a sentence filled. `newlook_check`: no fault, 320 to 1280, day and night (also a share of another list, one on none, one that is gone; not finished for Tata Motors, which became two). A press moves nothing. `wrap.js` finds only the drawing's quiet styles, `miss.js` nothing. Contrast: only words on a drawn dark ground are flagged, seen by eye. Keys: only the arrow on the price picture was tried.

## Shared files
`frame.js`: a step in the history remembers the page it came from (the back link). `app.py`: the tab says "ITC", not "Stock link". `newlook_production_qa.py` opens `stock?stock=ITC`. `headless_smoke.py` opens the page. The list of forward fills has three more. New: `lib/stock_words.py`, `lib/stock_past.py`.

## Pictures (30 December, 2x)
`studio/s371/round/stock_built/`: `sailife_390_first.png`, `sailife_390_whole.png`, `sailife_1280_first.png`, `sailife_1280_whole.png`, `sailife_1280_night_first.png`, `sailife_1280_night_whole.png`; the same four of `20microns` (on no list); `blissgvs_1280_first.png`, `blissgvs_1280_whole.png` (still held, but out of its list).
