# Last look at the joined site (4cc8dca9, files of 1 January 2027), own site on 8731

Left out on the coordinator's word (known, being mended by another): owners' parts on the stock page; value with shares not yet admitted;
style indices with dividends; "of the company alone" said only at the foot.

## Looked at so far
- All 12 pages at 1440 light, every list button, all folds open, text read top to bottom. No script error, no sliding, nothing cut by program check.
  The 404s on `<page>/_stcore/health` and `host-config` are Streamlit's own search for its address; nothing is missing by them.
- Recounted with own code (raw parquet and data/), all equal: index moves over 9 spans and 9 indices; breadth of the 750 (201 beat the index since 30 Sep,
  average -3.1, 428 of 748 20% down, 20/20 highs and lows, 405 rose 340 fell); foreign and Indian money (8 sums, by trading day); values of the size groups;
  Screener files of all four lists: close, 1/3/6/12 months, from the high, traded a day, place, place a month ago, value: 0 of 2,718 rows off;
  Nifty 500 places by an own count of the score; 163/217/261/85 pass; Nifty 500 months multiply to +17.0 and +6.5;
  times of profit: 566 of 577 within 25% of an own simple count, the 11 others explained by one-offs; sector middles (Healthcare 53, Auto 40, Finance 17, Oil 15, Tech 24).

## Finds
1. Market, /market, 1440 (wide only), fold "Smaller shares against large", "How sure?": "what a year brings is known only at its end: thisdescribes, it does not predict."
   Should be "this describes". static/newlook/pages/market/page.js:620, two spans without a space between. Weight 1.

## Cold start and the clock ahead (17:05 UTC)
- Empty cache, server just started, first visit, my machine: Dashboard figures at 12 s, whole page at 30 s; Actions whole at 22 s; the line of the loading picture says what it does, no error.
- Clock on Monday 4 Jan 10:00 IST: Dashboard, Actions, Portfolio word for word as today. Tuesday 5 Jan 08:30: only the four day tiles move on (Tue 5 to Fri 8). Tuesday 10:10 IST, prices of Monday missing: "These prices are one trading day late", every "now" turned to "1 January". No wrong sentence.

(A suspicion taken back: the Dashboard's link "What it bought and sold, on Portfolio" has an address for every list, but it is hidden in the three lists whose Portfolio page has no such part, page.js:931. No fault.)

## Find 2 (weight 2): stock page, "we have this group of companies only since October" is not true for the group, only for the share
Seen at 1440 and 390, each after a fresh load, in two sentences of the part "Is it among the strongest":
- /stock?stock=STYLAMIND (Total Market), under the picture, "How to read it": "...we have this group of companies only since October." The same group shows 54 weeks on /stock?stock=ITC, HDFCBANK, IDEA. membership_history.json: Stylam joined the Total Market on 30 Sep 2026 (and was in it from 29 Sep 2023 to 30 Sep 2025); the group is held since Oct 2021.
- /stock?stock=MANAKSTEEL (smaller companies), visible text: "We have this group only since December." /stock?stock=GUJENERGY, same group: "We have this group only since September." /stock?stock=BAJAJNIV, same group: "only since October". Three beginnings for one group. nanocap_membership.json: first month 31 Aug 2026, in force from 1 Sep, so September is right; Manaksia Steels joined on 30 Dec 2026.
How many: of the 468 smaller companies only 157 were in the first month; 311 joined later (232 of them on 30 Dec) and name a later month than September. In the Total Market the 53 that joined on 30 Sep and the few after them, where the picture of the weeks is drawn.
Should stand: "it is in this group only since October" (for the share), and the group's own month only where the share was there from the group's first week.
Cause: src/newlook/figures/stock.py:1103-1104 takes away the weeks before the share stood in the list; static/newlook/pages/stock/page.js:182 (`few`, p[0][0]) and src/newlook/lib/stock_words.py:636 (week[0][0]) then read the first week left as the beginning of the group.
Right as they stand: the Nifty 1000 "only since November" (its list begins 30 Oct 2026) for a share that was in it from the start.
Refuted on the way: JB Chemicals (gone since 16 July 2026) "The Nifty Total Market fell 0.9%" is right, for its own year 16 Jul 2025 to 16 Jul 2026 it is -0.85.

## Find 1, second proof
Picture taken at 1440 (n500/last/f1_1440.png): "what a year brings is known only at its end: thisdescribes, it does not predict." Weight 1. At 390 the second half is hidden and the sentence ends on "its end: this" in the source; it is not shown there.

## Find 3 (weight 1): Watchlist, opened share, row "From its 200-day average": the whole answer is the word "at"
Seen at 1440 and 390 with ITC (close 297.25, average 297.26; picture n500/last/at390.png). The rows beside it read "1.6% above", "18.3% below". A reader cannot tell what "at" means. Should stand: "level with it" (the Guide says "level with its 200-day average" of the same share). static/newlook/pages/watchlist/page.js:170 (gapW).

## Sweep of 120 more stock pages (random of the 1,202 not yet read; 390 and 360, folds open)
No script error, no failed request, nothing wider than the screen, no "undefined"/"NaN"; median 0.6 s a page (warm).
1,749 figures of these pages compared with the ranking files by program (n500/last/cmp.py): close, company value, changes over 1, 3, 6, 9 and 12 months, place and number in its list, 50-day average (line, pass, distance), one-year-high line: all equal, but for one rounding (GTL Infra: 6.4% under its average, page "7% below", because the line is shown as 1.03 at a price of 0.96; not counted).
The distance from the highest close ever: against NSE's long closes all equal; the field ATH of the ranking files is an older figure which the pages do not use.
Twelve sector middles of the smaller list by NSE's sectors: equal. The same sector's middle differs between lists, as the page says (each in its own list).

## Text on top of text, by program (n500/last/over.js; proved first with an overlap made on purpose)
Every text box of a page against every other, folds open to the third level, pictures drawn: 1440, 390 and 360, all twelve pages, all lists where a page has them, and seven stock pages. Nothing lies on anything.
Two false alarms on the way, both refuted: Sectors at 360 and 390 (contents of closed inner folds were counted; the picture sec390_tap.png is clean) and Screener at 360 ("Consumer services" runs under the price only in the box model; on the page it is cut with "...").

## Find 4 (weight 1): the ordinary day of a share with missing days differs between the Screener and its own page
Screener (its file, column "Ordinary day %", and the opened row, "An ordinary day is ...") against the stock page ("In the last year half of its days moved less than ..."):
UEL 2.3 against 2.8; SWANDEF 1.3 against 1.8; RELINFRA 2.0 against 2.2; EMBDL 1.7 against 1.9. Only these 4 of the 1,218: shares with more than ten days without a price in the year. CCAVENUE and KICL (4 and 7 such days) are equal, and so are 116 of the 117 others of the sweep.
Own count for UEL: over the days with a price 2.86; with the empty days filled, so counted as no move, 2.25. So the Screener counts a day without a trade as a day without a move; the stock page is right.

## The same share on its own page and in the Screener's file, 120 shares
Equal: times of profit 49 + 9, "as filed" beside it 34, its own business's profit a share 50, money traded a day 120, highest close 117, ordinary day 116 of 117 (find 4).
"Keeps ₹x of each ₹100" differs by design: the Screener says "other income counted" in the opened row, the stock page "its business".

## Closing count (2 January 2027, 17:30 UTC)
Pages: all twelve with every list button, at 360, 390 and 1440, light and dark; about 21 stock pages read through, 120 more by program. About 1,000 presses; 158 addresses followed, all links' share codes checked against the price file. Figures: about 150 by hand recount, about 2,400 more by program on the stock pages.
Cold start, by this machine: Dashboard figures at 12 s, whole at 30 s; Actions 22 s; Portfolio 18 s; with the kept cache 10/22 s and 2.5 s.
Clock ahead (4 Jan 10:00, 5 Jan 08:30 and 10:10 IST): no wrong sentence. NEWLOOK_TODAY does not exist at 4cc8dca9; the clock was moved in the server and the browser instead.
No find of weight 3. One of weight 2 (find 2). Three of weight 1 (1, 3, 4).
