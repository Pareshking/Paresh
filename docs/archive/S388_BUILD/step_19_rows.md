# To-do rows against the built pages (S388), 1 January 2027

Branch `s388-rows`, nothing pushed, no data file touched, `src/ui` and the switch untouched. Own test server on the closes of
31 December 2026; 390 and 1280 px, day and night. "By hand" = NSE's or BSE's own file, or the filed quarters, counted outside our code.

## Weak points first
1. **The Nifty 1000 list will not change to its own index.** The rule (PAGE_MOVES, S372) says NSE's Nifty 1000 from 1 January 2027. `figures/dashboard.py` line 216
   asks for a record that *begins* in 2027; this one began on 2 November 2026, so it is never true. `figures/portfolio.py` (`YOUNG`) has no change at all. Right for
   the closes of 31 December, wrong from the first close of January. Not mended, because it needs a decision, see "To decide", 1.
2. **One evening seen.** Closes of 31 December (30 December by an earlier helper). Month's end, a list day at a real close and a late morning were played by tests and
   by the browser's clock, not lived. S367 and S369 ask for real days: 6 January is the first.
3. **The owner's buttons on Data (S383) are not built,** so the old Configuration page must stay reachable and S366 cannot close.
4. **Light tabs over a dark picture, once (S356).** Dashboard on a phone by day: the picture under "Expect deep falls" is dark and stands in a light part, so for about 450 px of scrolling the
   light tabs lie on it. `theme.js` line 251 knows parts, not pictures: it would have to count a dark picture's plot as a part, and forget it again on the way up. Seen too late to mend and check on 11 pages.
5. **The Guide does not say "89%" and "47% in cash" (S378).** It says how many shares passed (none, ten). The fall since 1999 is coded but its file is not on this
   server, so the sentence was not seen with its figure. Backtest was not looked at (it is being built elsewhere).
6. **Market, Screener and Backtest were read, not changed:** other helpers work there. What they need is in the last section.
7. **The phone was a phone-sized window,** 390 px. 320 and 430 px, a real thumb and a real iPhone's bars were not tried. S356 asks for the user's phone.
8. S357 asks "answers today, answers in the new one". I counted the pictures that answer and matched today's 35 by their subject; values under the finger were not
   compared with the old chart's.

## The rows
Tests are in `tests/test_s388_rows.py` unless another file is named. (m) = mended here; its test was run on the old code and fails there.

| Row | State | Evidence | Left, and who decides |
|---|---|---|---|
| S356 phone's tabs and bar take the part's colour | **Nearly: one place left; then the user's phone** | A script read both bars every 360 px on 11 pages, day and night: lowest contrast 5.2 (day) and 6.3 (night) for the tabs, 4.6 and 5.7 for the top bar; one step (1.14 to 1.24) from the page behind; no word under 4.5 | Dashboard by day, "Expect deep falls": weak point 4. 320 and 430 px not measured; no test holds the contrast |
| S357 charts answer touch | **Done but no test** | Table below: each of today's 35 charts outside Backtest has one that answers by pointer or finger and by arrow keys; nothing on a page moved while it answered | The user: the exceptions named below. Backtest: with its page |
| S363 profit that is not from the business | **Done now (m)** | It was on the Screener's card only; the stock page now says it from a quarter of the profit up. Read: Hind. Unilever "costs 33 times, as on the Screener; 28% of that profit is other income", PVR Inox 46%, ITC (11%) says nothing. By hand 27.8%. The share was cut off, not rounded (27 for 27.8): mended | "A gain on paper" still unsaid: our file does not tell it from other income; needs the filing's own line |
| S366 Configuration leaves the menu; one list of own shares | **Partly** | Gone from the menu (`pages.py`). In the browser seven shares were pasted once on the Watchlist and two ticked "I hold": Actions, Screener and Dashboard showed them at once, the stock page's star reads the same list; `test_the_readers_old_list_is_found_once_and_never_changed` | The old address still opens the old page, because the owner's buttons have no other place (S383). The Screener's fold: its helper |
| S367 always the latest close | **Waits for 5 to 7 January** | No figure or date of the drawing is typed in a page (tests `test_s388_dashboard.py` and each page's own); date on top of all 11; with the browser's clock at 5 January every page but Market says in words that closes are late | Real evenings. Market on a phone shows only a sign: its helper |
| S369-1 six shares counted wrong | **Done** | Price to profit by hand 61.1, 32.6, 67.6, 16.4, 26.4, 56.4: equal; test with the six | |
| S369-2 odd tax quarters | **Done** (test added) | ITC's January to March 2025 (8% tax): the stock page says a one-off seems to be in it and compares nothing; growth before tax stands beside growth after tax. 79 of the 750 had a tax under 10% in one of the two July to September quarters | |
| S369-3 "close to a sell line" in two ways | **Done** | The words are gone; one count, `book_figures.nearest`, for Dashboard, Actions, Portfolio; test | |
| S369-4 what "first 90" counts | **Done** | Guide, Stock, Screener, Dashboard, Actions and Portfolio say "among those that pass" and the held ones | |
| S369-5 "stuck" | **Done** | 27 of 100 after a day at one price, 61 when it still moved: the same pair on Market and Guide; the stock page says which of the two it is | |
| S369-6 places of earlier months | **Done** | "counted over today's 750" stands in the stock page's line of places | |
| S369-7 what "late" means | **Done** | Nine the next morning, in `theme.js` (`overdue`) and Data (`lateBy`); a page read at 12:00 on 5 January says two days on both | |
| S369-8 "Near 52W high" | **Done** on the new pages | No such words in the text of any of the 11 | Today's table in `src/ui` keeps it until it goes |
| S369-9 "Oil, Gas" and "Oil Gas" | **Done now (m)** | One sector for both spellings, in the loader and in the pages' names; no double in any page's text | |
| S369-11 SHILCTECH, PICCADIL, WAAREERTL | **Waits for S368** | Data's list is of highs that are too low; these three are not named | S368 |
| S369-12 repeated days | **Done** | Three price files counted: no day twice; `test_a_holiday_the_raw_file_repeats_is_no_session` | |
| S369-13 links that land wrong | **Done but no test** | 21 addresses with a part (all that the pages print, without Backtest's two), each in a fresh phone-sized browser, with and without motion: 42 of 42 headings stand below the bar | |
| S372 each list beside its own index | **Done now (m), but see weak point 1** | Every index figure on Dashboard, Portfolio, Actions, Market, Guide, Indices counted again from the index files: equal. Two sentences named the wrong index for the smaller companies, both mended: Actions "Since the last change", Dashboard "last four trading days" (and the line of a list wholly in cash) | The Nifty 1000 from January: "To decide" 1 |
| S373 one 200-day average | **Done now (m)**; Kwality 6 Jan | By hand from the record's closes since 30 September 2024: Ather 43.14%, Sai Life 46.06% above, ITC 0.36% under; Screener, Portfolio, Actions, stock page equal within 0.04. The Guide's picture of ITC ended ₹0.45 higher than its own sentence: mended; the stock page's line now comes from the same count | Kwality (S369-14) |
| S374 Tata Motors (cars), (trucks) | **Done now (m)** | "Tata Motors" typed on Screener, Watchlist, Data, Guide gives both by these names. Sectors said "Tata Motors" and "Tata Motors Passenger Vehicles": mended | |
| S377 words used two ways | **Done** | "50 largest": on no page. "Stuck" = one price all day at the lowest allowed: Market, Guide, Screener, stock page; Shreeji on 31 December by NSE's file: open, high, low and close 685.95. Months under water: one count (the weekly file's) | The Dashboard's sentence appears only with that file |
| S378 cash, and the fall of two thirds | **Partly** | Weak point 5 | The coordinator: is "none passed at the end of October 2008" enough, or is 89% to be said? |
| S383 buttons on Data; a page while it loads | **Partly** | Loading picture, a line after 4 seconds, "Load again", last good figures under their date: built, tests `test_the_last_good_figures_stand_in_under_their_date`, `test_a_page_whose_figures_fail_says_so...`. The owner's buttons: **not built** | The grey places are kept for each page, not each share |
| S387 one count of price to profit | **Done** | Table below | |

### S387: ten shares, price of 31 December over the last four quarters' profit a share
NSE's close and the filed quarters, by hand, beside what the page prints. "Without" = without other income, after its tax; lenders as filed.

| Share | By hand: filed, without | Screener (filed) | Dashboard (without) | Stock page |
|---|---|---|---|---|
| Kotak Bank | 24.2, lender | 24.2 | 24.2 | 24 |
| Sai Life | 123.2, 129.4 | 123.2 | 129.4 | 129; "with it 123" |
| Glenmark | 65.4, 50.7 | 65.4 | 50.7 | 51 |
| Craftsman | 66.7, 76.1 | 66.7 | 76.0 | 76; "with it 67" |
| PVR Inox | 26.2, 48.2 | 26.2 | 48.3 | 48; "with it 26" |
| Sona BLW | 86.2, 95.4 | 86.2 | 95.5 | 95; "with it 86" |
| Gland | 45.1, 53.7 | 45.1 | 53.7 | 54; "with it 45" |
| Laurus Labs | 108.3, 110.9 | 108.3 | 110.9 | 111; "with it 108" |
| Divi's | 103.3, 111.6 | 103.3 | 111.6 | 112; "with it 103" |
| ITC | 19.6, 22.0 | 19.6 | not in its list | 22; "with it 20" |

Greaves (the fault of 31 December): 106.8 filed, 90.6 without, on Screener, Dashboard and stock page. The Guide prints only the middle of the 20: 83 without, 76 filed;
by hand 83.4 and 76.4. Allied Blenders is 96.4 on the Dashboard and 93.3 by hand: one quarter's tax was 63%, which the code sets aside by a rule of its own.

### S357: today's charts and the new ones that answer
| Page today | Charts that answer today | In the new page |
|---|---|---|
| Market | 9 | share above the average (`c-breadth`: 200 or 50 days; 6, 12 months, 3 years, since 2009), new highs less lows (`c-net`, `c-hilo`), sizes (`c-against`); the 10-month average on Indices (`c-yard`, `c-ten`) |
| Portfolio | 3 | `c-year`, `c-below`, `c-strip`, `c-days` |
| Indices | 12 | price to profit and its past, the map, profit by quarter, styles, years, falls: 26 pictures, all answer |
| Sectors | 2 | the map and the breadth: 46 pictures, all answer |
| Stock | 1 | 13, all answer; 6 months to since listing |
| Dashboard | 8 | `c-live`, `c-lead`, `c-waits` and six more; flows (`c-flow`), sizes and the long line on Market, the sector map on Sectors. Top 50 against places 51 to 100 stands as figures in a Market table, not as a chart |

**Do not answer, for the user to know:** plain pictures with every figure printed on them: Dashboard `c-invest`, `c-lift`, `c-save`, `c-bet`, `c-jumpy`, `c-b1` to `c-b4`; Market `c-you1`
to `c-you3`, `c-stuck`. None of these exists today. **Shorter than today:** new highs and lows by day show 260 days (today up to all years); Indices lost 3 and 5 years (approved,
ix_sec_5 row 8); Sectors lost the 20, 50 and 100-day averages and 1 and 3 months (approved, row 30).

## To decide
1. **The Nifty 1000 list from January (coordinator, then the user).** NSE's Nifty 1000 is in our file from 16 November 2026 only, the list's record from 2 November. Recommended: results of
   January and later stand beside the Nifty 1000; "since 2 November" uses the Nifty Total Market to 31 December and the Nifty 1000 from there, joined, and the page says so in one line. The
   two differ little: −3.11% and −3.07% in December. To be built in `dashboard.py`, `portfolio.py`, `actions.py` (it takes the index from `dashboard.INDEX`) before the first close of January is shown.
2. **S378:** is "none of the 500 passed at the end of October 2008" enough on the Guide, or is "89% in cash" to be said as approved on 30 December? It needs the past run's own figure in the page's file.
3. **S366 and S383:** the owner's buttons need their place on Data; then `/configuration` can lead to the Screener's fold and the Backtest's rules.

## For the helper of Market and Screener (nothing changed there)
- Market: late closes are said only in the corner, and on a phone only by a sign ("Close of Thu 31 Dec"). The other ten pages have a sentence at the top (`lateTop` in `theme.js`).
- Screener: the card's and the marks' "other income" share is now rounded, not cut off (`lib/shares.py`): Hind. Unilever 28, was 27. No change in its own files.
- Screener: `?list=nifty1000` was read (1,000 shares, its own order); `?list=small` was not read to its end (my script ran out of time).

## What was changed
| Commit | What |
|---|---|
| 7c3c6f9e | Actions, Dashboard: the smaller companies beside the Nifty Microcap 250 in every sentence (S372); "Oil, Gas" and "Oil Gas" one sector (S369-9) |
| 10ebdf2d | Guide and stock page: the 200-day line from the record's own closes (S373); stock page: other income named from a quarter up, and the share rounded (S363) |
| b156574c | Tata Motors (cars) and (trucks) from one table of names (S374) |
| this one | a test for ITC's one-off quarter (S369-2), this report |

**Checks run on the last code:** the whole list of tests named for this step (672 pass, 1 skipped), `ruff check .` clean, `scripts/newlook_check.mjs` on all 11 pages without Backtest: no fault.
**Not checked:** the whole `tests` folder; Backtest; the owner's view; the smaller companies' Screener; 320 and 430 px; a real phone; a figure's value under the finger against today's chart.
