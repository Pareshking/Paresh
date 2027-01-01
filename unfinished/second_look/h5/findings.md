# Helper 5: Backtest, and all pages against each other

| No. | Page, place, width | What stands there | What should stand there | Proof | Weight | Places |
|---|---|---|---|---|---|---|
| 1 | Backtest, "When the index fell" (nine falls), all widths | "Each fall runs from the index's own high to its own low." The 2018-19 row: 23 Jan 2018 to 23 Aug 2019, index −11.0% | The Nifty 500 stood higher on 31 Aug 2018 (9,992.00) than on 23 Jan 2018 (9,877.20), and its low was 26 Oct 2018 (8,417.25): −15.8%, not −11.0%. The 2022 row ends 17 Jun 2022 (12,994.75, −18.2%), the low was 20 Jun 2022 (12,950.75, −18.5%) | `site/data/benchmarks.csv`, column nifty500, those dates | 1 | 2 rows, the sentence, and "of 11% to 68%" |
| 2 | Backtest, "Before you change a rule", fold "Every change we show here, and its verdict", all widths | "165 changes ... 32 were worse, of 133 we cannot tell, none was better on paper." | In plain words many were better on paper: 38 of the 165 made more a year than the rule's 27.2% on the same buying day (RSI at most 70: 30.2%, without the 40% most traded 32.0%, sold past place 180: 28.2%), 27 also on the average of five buying days. "Better, on paper" is a verdict with its own meaning (ahead in 90 of 100 pasts in both halves), explained only in the sentence above after a change is pressed. The own test words the same count rightly: "none was better by more than luck" | `site/data/backtest_page.json`, list `chg`, column 7 against 27.1718; own test, line "This is change number 1" | 2 | 1 |
| 3 | Data, fold at the foot, link "The settings as they stood before: Configuration", all widths | The link promises the old settings | It opens the Screener ("All 750 shares, strongest first") under the address /configuration; no settings are shown | Press the link on `/data` (`h5/travel.js`, first line of output) | 1 | 1 |
| 4 | Guide, "Can I always sell at the price shown?", link "How many are stuck today, on Market" | "How many are stuck today" | Market's part (#stuck) tells only the past (27 of 100 free the next day); no count for 1 January stands anywhere on Market. Data has it: 15 shares at their lowest allowed price, 8 of them with a day at one price | `h5/land.js`: all lines of Market with "stuck" or "lowest allowed"; Data, "A price that does not move, or none at all?" | 2 | 1 |
| 5 | Navigation: Dashboard, Actions, Portfolio (and the Screener itself) to the Screener | With "Smaller companies" chosen, "Screener" in the bar opens `/screener` with the Total Market (750) chosen | The chosen list should travel, as it does between Dashboard, Actions and Portfolio (`?list=small`); even a choice made on the Screener is gone after one visit elsewhere | `h5/travel.js`: choose Smaller companies, press Actions, Portfolio, Screener | 2 | 4 pages |
| 6 | "The middle share" over 12 months: Market, Dashboard, every stock page against Sectors, all widths | Market and Dashboard −10.2% (stock pages −10%); Sectors −10.4% in all 18 sectors. The middle healthcare share: stock pages +17%, Market and Sectors +17.8% | Sectors is right: of the 750 companies of 1 Jan 2026 the middle one is −10.44%. The others leave out the six whose code ended since (JBCHEPHARM, HEG, ICICIPRULI, CIGNITITEC, GSPL, MAHSCOOTER): −10.19%, and healthcare 72 instead of 73: +17.45%. Market's sentence "The 12 months are exact: the 750 companies in the index on 1 January 2026" is then not true | `h5/hc.py` from `screener_prices.parquet`, `nse_long_close.parquet`, `membership_history.json` | 1 | Market 4, Dashboard 2, all stock pages |
| 7 | Sectors (title, figure, table) against Portfolio, "Has each holding's sector gained or lost?" | Healthcare over six months: Sectors "rose 10.5%", "+19 points"; Portfolio "20 points better", +19.9. The other 17 sectors agree | Portfolio is right: the middle of the 72 healthcare companies of 1 July 2026 is +11.1% (half way between TORNTPHARM +10.5% and APOLLOHOSP +11.7%), all 750 −8.7%: +19.9 points | `h5/hc.py`, line "2026-07-01 72 median 11.13" | 1 | Sectors 6, Portfolio 2 |
| 8 | Backtest, own test, setting "Above its average line, to buy" (and "to sell"), all widths | "The average line is the mean of its last closes." | The line is an exponential mean, in which recent days count more, as the Guide, Market, Dashboard and every stock page say | Divi's on 1 January 2027: plain mean of the last 50 closes 11,633, exponential 11,813 (stock page: 11,813); 200 days: 8,550 against 9,278 (page 9,292). The bench uses `ewm` in `site/src/engine/owntest/panel.py` | 1 | 1 |
| 9 | Backtest, own test, "How much of each share": more in the calm ones | Beside each other for one test: 27.2% a year, deepest fall -66.0% (exactly the rule) and "on average over five buying days 26.6%, fall -63.5%", "ahead in 76 of 100 ... 23 of 100", "0.6 points ahead, 0.4 behind" | The second group belongs to another test, in which a share may also be up to 10% of the money (26.3%, -64.1%). With the 5% limit, parts by calmness change nothing, as the page says itself under the rule. Tested the right way (calm and 10%) the page answers "run once, nobody can say how much is luck", though that is the one the 76 and 23 were counted for. The list of changes ("Part of the money: by calmness, 76, 23") leaves the 10% out too | `/backtest?test=1~parts_calm` against `/backtest?test=1~parts_calm~maxshare_10`, Apply; `site/src/engine/owntest/changes.py`: "size: by inverse volatility": "parts=calm;maxshare=10" | 1 | 3 |
| 10 | Backtest, own test, list "Nifty Total Market, 750 shares" | "This is change number 1", 27.4% "instead of 22.7%", deepest fall -30.7% against -29.2% | The result does not say that 30 shares are compared with 20; only the setting's own text ("Another list also sets how many shares are held") and a small line, "Held on average 30.0 shares", do. With the 20 shares this site holds from that list it is 23.1% and -36.8%, close to the rule's 22.7%. So most of the gain is not the list's | `/backtest?test=1~list_n750` against `/backtest?test=1~list_n750~shares_20`; Portfolio: deepest fall 36.8% | 2 | lists other than the Nifty 500 (Nifty 50: 4.9 shares) |
| 11 | Backtest, own test with one share, all widths | "Your result: 1 shares" | "1 share" | `/backtest?test=1~shares_1`, Apply | 2 | 1 |
| 12 | Names of the size groups across pages | Dashboard, Portfolio, Market: "small", "middle-sized", "micro"; Screener, Indices, Guide: "Smallcap 250", "Midcap 150", "Microcap 250"; Actions: "Small (Smallcap 250)", "Large (Nifty 100)". The same share has two groups: Kotak "Nifty 50" on Portfolio, Screener and its own page, "Large (Nifty 100)" on Actions; Divi's "Nifty Next 50", "Next 50", "Large (Nifty 100)" | One set of names for a group on all pages | `h5/t_*.txt`, lines with Kotak Mahindra Bank and Divi's | 2 | 7 pages |
| 13 | Backtest, own test, result head | "Cannot tell." over the Calmest 20: 13.6% a year against the rule's 27.2%, Rs 33 lakh against Rs 7.4 Cr (also "Plain return, 12 months": 21.9%, fall -78.7%) | The head should say what the second line says ("Behind before 2010 and since, clearly only since 2010"). "Cannot tell" over a 22 times smaller sum reads as "may be just as good" | `/backtest?test=1~set_calmest`, Apply: before 2010 10.6 points a year behind, since 2010 10.2 points behind, 0 of 100 | 2 | 2 of 11 ready sets |
| 14 | Backtest, "Your own test" open, all widths | The sheet covers the page, but the browser's back leaves Backtest altogether (from the Dashboard: back on the Dashboard). The settings are kept, but the reader does not know it | Back should close the sheet first, as a reader on a phone expects | `h5/words.js` at 390: Dashboard, Backtest, "Your own test", back: address `/` | 2 | 1 |
| 15 | Backtest, "Every change we show here", search "Find a change" | A word without a hit leaves the head of the table over nothing | A line such as the purchases have ("0 purchases found.") | Type zzz (`h5/s0.js`, 390) | 2 | 1 |
| 16 | Backtest, own test, "My tests", "Two side by side", 1440 and 390 | Two saved tests are ticked: both columns show only dashes ("A year, before tax – – 27.2% 13.1%"), with no word why, also after both were run a moment before. Only two ready sets give figures | The figures of both tests, or a sentence that they must be run first. Where one column is filled it can differ from the test's own result: today's rule from January 2020 is 29.4% and -27.8% here, 30.5% and -33.8% in its own result | Save `1~shares_10` and `1~place_180`, tick both, wait 75 s (`h5/side.js`, `side3.js`, `side4.js`, `side5.js`; picture `side.png`). Works for `1~set_december` with `1~set_middle`, not for shares, place, cost, list or RSI | 1 | every own test that is no ready set (6 of 6 tried) |

## What stands on two or more pages

"Agree" = same figure, rounding and date on every page named. Places by "all 750" (Screener, Sectors, stock page) and by "those that pass" (Dashboard, Actions, Portfolio, stock page) differ on purpose and say so.

| What | Pages | Value | Result |
|---|---|---|---|
| Nifty Total Market, close 1 January | Dashboard, Market, Indices | 13,299; 3.6% under the record of 26 Sep 2024 | agree |
| Nifty 500, close | Market, Indices | 23,613 | agree |
| Total Market: month, 3, 6, 12 months, since 30 Sep | Dashboard, Market, Indices, Portfolio, stock | -2.7, +7.4, +2.0, -0.9, +6.3% | agree |
| Nifty 50, Smallcap, Microcap returns | Market, Indices, Portfolio | +11.7% since 30 Sep; +5.9% and +7.7% in 12 months | agree |
| Price to profit of the indices | Dashboard, Market, Indices | 22.2; 20.6; 32.0; 24.5 | agree |
| Middle share, 12 months | Market, Dashboard, stock, Sectors | -10.2 / -10 / -10.4% | **differs, No. 6** |
| Middle healthcare share, 12 months | stock, Market, Sectors | +17 / +17.8% | **differs, No. 6** |
| Healthcare, six months | Sectors, Portfolio | +19 / +19.9 points | **differs, No. 7** |
| Shares above the 200-day average, highs and lows today | Dashboard, Market | 38 of 100; 20 and 20; usual 55, 23, 6 | agree |
| Healthcare shares with a new high in 20 days | Market, Screener | 30 of 67, 1 new low | agree |
| Shares that pass the filters | Dashboard, Actions, Guide, Screener | 217 of 750 | agree |
| The record: since live, January, Oct, Nov, Dec, Jan to Sep, 2025, worst fall | Dashboard, Portfolio, Guide | +2.2, -0.5, -4.3, +8.5, -1.1, +44.4, -27.9, -12.7% | agree |
| Deepest fall of the rule on past prices | Dashboard, Guide, Portfolio, Backtest | 66% since 1999; 36.8 / 37% since 2021 | agree |
| Next check and trades | Dashboard, Actions, Guide, Portfolio, stock | Thu 28 and Fri 29 January | agree |
| The rule: 20 shares, place 90, 20% under the high, both averages, 5%, 15%, 40%, March and September | Dashboard, Actions, Guide, Portfolio, stock, Backtest, its file | same | agree |
| What an average line is | Guide, Market, Indices, Sectors, stock, Backtest | recent days count more / "the mean of its last closes" | **differs, No. 8** |
| Costs, tax, smallest sum | Guide, Portfolio, Backtest, Actions | 0.3% (0.22% statutory), 20.8%, Rs 2.8 lakh | agree |
| Sales that rose, random lists | Guide, Portfolio, Actions, Backtest | 24 of 64, 2 of 8, 11 of 16; 61 of 100 | agree |
| Divi's, Kotak, Bank of Baroda: price, place, times profit, profit | Screener, stock, Dashboard, Portfolio, Actions, Watchlist | 13,097; 1st; 112. 519.10; 30th; 24. 286.80 | agree |
| Price below which Divi's is sold | stock, Watchlist | 10,632, 19% lower | agree |
| Profit growth of the middle company | Market, Indices | +23% | agree (743 of the 746 held have both quarters) |
| Healthcare: companies, part of list and market | Dashboard, Portfolio, Sectors, Screener | 67; 26%; 8% | agree |
| Shares with a short history | Guide 20, Screener 19, Dashboard 748 of 750, Actions 2 | 19 have under 252 closes, 2 under 126 | agree (Guide counts days on the NSE only) |
| Names of the size groups | seven pages | | **differs, No. 12** |
| Changes better than the rule | Backtest, two places | "none on paper" / "none by more than luck" | **differs, No. 2** |

## How close my own count comes (Backtest)

| | Page | Mine |
|---|---|---|
| Nifty 500, a year and deepest fall, 28 years one by one | 13.1%, -68.0% | 13.07%, -68.02% (21 Sep 2001), every year equal |
| The rule from the page's own weekly line | 27.2%; old rule 23.9%; after tax 23.1, 19.5, 12.5% | 27.17, 23.92; 23.08, 19.55, 12.51% |
| The rule run again from raw closes, `h5/own.py` (without the sector limit and the 15% cap) | 27.2%, -66.0%, 17 Sep 2001 | 28.6%, -65.5%, 17 Sep 2001; 94% of the shares on the month's lists are the same; most years within 1 to 4 points, 2009 and 2021 10 to 13 higher |
| Begun at the end of 2009 | 23.4% | 25.6% |
| Own test, 10 shares | 24.6%, -69.5% | 26.9%, -71.1% |
| Own test, 5 shares | 18.5%, -76.7% | 20.4%, -73.4% |
| Leaving for the index when behind | 20.8%, stay 25.1%, index 12.4% | 20.8, 25.1, 12.4% |
| Chance dealt out again, 90 of 100 pasts | 15 to 41%, lead 8 to 21 points | 14.6 to 40.9%, 7.8 to 21.3 |

## Not sure

- Backtest: the rule since 2010 without waiting at price limits is 24.6% under the long line and 24.4% in "What earlier tests found"; two older counts, perhaps of different days.
- Dashboard with Smaller companies or Nifty 1000: "the Total Market list's rule fell 66% at worst since 1999"; that run is on the Nifty 500's shares, said only in a fold lower down.
- Screener, ready choices "New high 127, New low 149" name no span; Market and Dashboard say 20 and 20 for today. After pressing, the title says "in 20 trading days".
- Backtest, "A start in": choosing a month changes the sentence, but the picture beside it stays at "Start at the end of Feb 2000", and the slider does not move the month boxes.
- Backtest, "Most wrong": "the share sold did most better than", "most worse than": meant is probably "best against".
- The own run from raw closes is 1.4 points a year higher than the page's; the left-out sector limit and 15% cap may explain it, not proven.
- The three clouds of random picks, the 165 changes' "of 100 pasts", and the page's 25.5 to 28.4% for other buying days are only read, not counted again.

## Reached

| Page | What was done |
|---|---|
| Backtest 1440 day | all words read; about 120 figures counted again; both sets of rules; before and after tax; three hold-a-day buttons and letting go; all 15 sliders at both ends and the middle; sum box with 8 entries; start month (9) and list month (4) boxes; all 10 choices of the purchases; both searches; three files; the five words of the rule with all 35 options; about 60 own tests, among them the lowest and highest number of shares, cost, place, review, high; 11 of the 12 ready sets run ("today's rule" has nothing to run); save, My tests, reload, address opened again, Esc, back |
| Backtest 390 day | the same script of sliders, boxes, choices, searches and files; rule words; save and My tests; back. Ready sets and the long row of own tests not run again at 390 |
| Backtest 1024 day and night, 1440 and 390 night | width and contrast by script (none under 4.2 to 1); no pictures looked at |
| Dashboard, Actions, Portfolio | words at 1440 for all three lists; compared; links, list and share travel; 390 by script; night contrast by script |
| Screener, Market, Indices, Sectors, Watchlist, Data, Guide | words at 1440; compared; every link to another page has its target; the links with a choice (new high, new low, sector, industry, list) pressed; 390 and night by script |
| Stock pages | Divi's, Kotak, Bank of Baroda, Cupid, Gland, Laurus, Sai Life: words at 1440; links; Divi's also night |
| 390, all twelve pages, folds open | no page wider than the screen, smallest text 12.5 px (one star on Indices), only tables slide inside their own frame |
| Travel | a share put on the watchlist and ticked as held shows on the stock page, Watchlist, Screener, Actions and Dashboard; day or night follows the device on all pages (there is no button for it); the list travels except to the Screener (No. 5) |
| Backtest, My tests, 390 | Rename, Delete with its question, Copy link, Copy all my tests and that link opened again, Open, Two side by side (No. 16) |
| Not reached | the ready sets and the row of own tests at 390; the last of the 571 controls one by one (own limits and weights were tried in samples); links to outside pages (not opened); Safari's engine; night colours by eye |

## Mended by helper 5 (commit 76165220, branch b5/s415-h5)

Rows 8, 9, 10, 11, 13, 14, 15, 16, all in `static/newlook/pages/backtest/page.js`, tests in `tests/test_s415_second_look_h5.py`.

- Row 9: no new figure is needed in `data/backtest_page.json`; the figures were right, the page tied them to the wrong setting.
- Row 10: 30 shares stay. `settings.py` means 4% of another list, at least 5; the page now says so.
- Row 13: "Plain return, 12 months" keeps "Cannot tell.": it is behind both times but clearly in neither (20 and 24 of 100). Also kept where one part is just at the line (the rules until December 2026: 11 of 100).
- Three tests failed before this change and still do, none about Backtest: `test_s388_dashboard.py::test_two_lists_side_by_side`, `test_s388_page_faults_b.py::test_the_gone_of_a_kept_choice_may_be_on_no_list_any_more`, `test_s388_rounded_once.py::test_a_figure_with_two_plain_decimals_is_a_price_or_is_printed_as_sent` (`then(r)` in `portfolio.py`).
