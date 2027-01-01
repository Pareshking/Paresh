# Build 7: the Screener built, the stock page's figures begun (S388). Branch `s388-stock`, worktree build6. 31 December 2026, 21:10 IST

STATE: the Screener stands on its real figures, committed. Of the stock page only the figures of one share are made (`src/newlook/figures/stock.py`); it has no page folder, so the site shows today's stock page. Nothing is pushed; no server or browser of mine runs.

## Weak points first
1. **The stock page is not built.** Its words are typed for four companies (`stock_sentences.md`: about 60 rules to fill by code). The site holds no money in and out, loans, owners, hour of a result, nor a sentence on what a company does: parts 4 to 6 and two of the five first answers will say "Not here yet" (list below).
2. **For nearly all of the 1,160 shares in none of our lists the site has no price** (19 of 20 looked at). Their page can give name, code and reason only, as today's.
3. **"Highest ever" is certain for 403 of 1,209 shares** (drawn: 1,022): the site's list of highs knows nothing before 2008. The others say "not certain" and give the highest since our closes begin. S368 settles it.
4. **Four columns of today's download are missing:** the place among those that pass one, two, three and six months ago. They take 10 s to count; for the nightly job, or the owner lets them go. Also left out: the outside site's own sector words and "ATH source".
5. **A locked share is not marked:** the page says "Not here yet"; the server does not hold a day's limits.
6. **The first reader after a new evening sees the Total Market list after 13 to 17 s, all three after 30 to 37 s** (today's page 19.5 s, same busy machine). A second reader meanwhile has the first list in 1.4 s. The usual counts of 61 months cost 13 s more, once for each new price file; they could move to the nightly job.
7. January was acted with moved dates and made-up prices. Look at the page on the evening of 31 December.
8. Not measured: "press 0", "jump 0", contrast inside pictures. The drawing's script and colours are unchanged there. The comparison with the drawing was by figures and by eye, not point by point.

## Proof against today's page (30 and 24 December, three lists each)
- **Places, places among those that pass, who passes, who is on the list: 0 differences** in 750 + 1,000 + 464 and 750 + 1,000 + 405 shares. On the 24th the file came from the page with its figures laid in, not from a server.
- **The download, 35 columns share by share: 0 differences** but two on purpose: names as the new pages write them; no 200-day average under 200 sessions (2, 2 and 42 shares). Maharashtra Scooters stands under its new code BAJAJNIV.
- **"Count the months otherwise": six sets of weights x three lists, every place equal to the engine's** (`rank_with_weights`), read off the page of 30 December.
- Scripts in `b6/`: `proof.py`, `own.py`, `ownb.mjs`, `states.py`, `drive.mjs`, `drive2.mjs`, `two.mjs`, `layout2.js`, `con.js`.

## Against the drawing (24 December): why a figure differs
Places now, one and three months ago, held: none. Traded a day: the site's own count, up to 15% off. 200-day average -0.1 to -0.6: the record's own. Times without other income: 79 differ, the site's one count (Greaves 90, drawn 93). Growth a share "not comparable" for ICICI AMC and Boro Renewables. "More shares in a year": only where the profit a share fits today's number of shares (20 fewer, 9 more). Usual counts from the site's own past places: rose 53 in 100 (drawn 55), pass 275 (280), better in 40 of 61 months (41). Shukra Medtech on the list since 2 November (drawn 1 December). Since 30 December the smaller list has hardly a share of the 750: no map of times there, its headline speaks of worth.
Not built: the flag "traded once a week" (4 shares); "a part split off" at Tata Motors (cars).

## The "-" lines of section_diff
63, all answered by the approved table: rows 3, 9, 10, 13, 15, 34, 35, 37 to 41. None is open.

## Speed and size (30 December's data, machine shared)
After a restart with figures kept 4.0 to 5.2 s; again 0.8 to 2.0 s (today 4.1 s); 160 to 250 KB again (today 4 MB). A row opened: 0.05 s. Memory peak 640 to 890 MB on my server. The page's figures 145 KB packed; a card for each share, the names and the months come when asked for.

## Checked
Smoke test: passes (15:39 UTC, final code). Whole suite: 6,925 passed, 2 failed (both mended since, those files run again), 6 errors (NSE's closes are not cached here; the same as before). 15 new tests. `newlook_check`: no fault, 320 to 1280, day and night. Layout: 418 looks at 320, 390, 768, 1280, no fault. Words' contrast day and night: only switched-off buttons lie below 4.5. Moved dates and spoiled data (31 Dec, 1 and 6 Jan, a fall of 24%, no index close, one list, no book, 17 shares, holes, no volume): no script error, no "NaN". Mended on the way: a list that cannot be read stopped the page; a link to the smaller list landed on Total Market while the page was being made.

## Shared files (own commits)
`static/newlook/frame.js`: a page with steps of its own is not drawn anew on Back. `lib/price_to_profit.py`: a count for one share alone. `lib/pieces.py`: a first part for a second reader too (Watchlist, Guide, Data could use it). New: `lib/shares.py`, `lib/usual_counts.py`. Wanted: Zensar "Technolgies" is the exchange's slip, one line in `names.py`.

## The stock page: what stands, what is next
Stands: `one(ground, code)`, 0.2 to 0.5 s and 6 to 80 KB a share: which share an address means, price and picture lines, ordinary day, highs, places in each list, five periods, room before a sale, thirteen quarters, times of profit, dividends, splits. Read: 20 ranked, 20 listed, 20 new, 8 renamed and 7 gone (all there are): no failure; where the Screener has the share, close, high, averages, growth and times are equal. "No price since" and a renamed share's old code are in it, the words are not.
Next: (1) `figures(site)` with the ground kept for the day (`asks: ["stock"]`); (2) weekly places of 54 weeks (`rank_history`, kept); (3) rule line, next check, meetings (`data/results_calendar.csv`); (4) page folder, then the typed words by code; (5) against the drawing: Sai Life, ITC, Ratnaveer, Kotak; (6) twenty of each kind in the browser.
**Not on the server** (`stock.NOT_HELD`; no job writes any; sizes are my estimates): money in and out by year 0.3 MB; loans, bank, interest by half year 0.2 MB; owners by quarter 0.5 MB; hour of each result 0.4 MB; a sentence on each of 1,200 companies; parts of a business; each day's price limits 0.1 MB a day.

## Pictures (30 December's data)
`studio/s371/round/screener_built/`: 1280.png, 1280_dark.png, 390.png, 390_open.png, 390_dark.png, small_1280.png.
