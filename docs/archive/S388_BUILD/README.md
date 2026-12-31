# S388: can a drawn page run in the real site's software? Tried on 31 December 2026, 09:20 IST

**Yes, unchanged.** The final Dashboard (its own HTML, CSS and script, as drawn) in a two-page Streamlit 1.68 app on this machine, as one `st.components.v2` component with `isolate_styles=False`: no error, the same height to the pixel as the drawing (15,228 px at 1280; 16,553 at 390), the tabs light at the same places at 1280, the same type sizes. `trial_app.py.txt`, `trial_compare.js`.

Two things of Streamlit's had to be answered, both in a few lines of CSS that go into the theme's "in Streamlit" part:

1. Streamlit scrolls an inner box, not the window; the pages' tabs, links and "what stands where" read the window. `.stApp, .stAppViewContainer, .stMain {position: static; overflow: visible; height: auto}` and `html, body, #root {height: auto; overflow: visible}` give the window back.
2. Streamlit gives `p, ol, ul, dl` a margin below and a size. The theme sets them back: `margin: 0; padding: 0; font-size: inherit`.

At 390 the last two stops of the scroll stood 270 px further down than in the drawing at the same share of the page (10,423 against 10,151): not looked into; to be settled with the first page.

**Not tried:** moving from page to page without a new load, a rerun while a reader scrolls, the reader's saved shares, night, Safari, a phone, Streamlit's cloud with its banner, the speed with data made by the site's own functions, a page that asks the server for something (Backtest). The figures were the drawing's.

## The frame (31 December): tried with the drawn Dashboard, Market and Watchlist

Made after this trial and answering most of its "not tried": `src/newlook/`, `static/newlook/`, the switch in `src/core/new_look.py`. The checks a page's builder runs on his page are in `scripts/newlook_check.mjs`; these are for the frame itself, against a copy of the app with drawn pages in it:

- `tryout.sh FOLDER THEME name=drawing.html ...` makes the copy and serves it; then `TRY=FOLDER node <tool>`.
- `compare.js pages widths light|dark`: place, size, letters and colour of every element, served against drawn.
- `behave.js [group] [width]`: menu, Back, reload, shares kept, new figures under a reader, each fault, memory.
- `nav.js`, `size.js`: a page change in the same session against a plain link; time and bytes, first and second visit.

The 270 px at 390 do not occur in the frame: no element of the Dashboard stands elsewhere than in the drawing (3,900 compared). Their cause was not looked for.

The steps: [1, the frame](step_1_frame.md); [2, the Dashboard with its real figures](step_2_dashboard.md) ([its task](step_2_brief.md)); [3, Watchlist, Guide and Data](step_3_small_pages.md); [4a, the engine of a reader's own test](step_4a_backtest_engine.md); [4b, Backtest](step_4b_backtest_page.md); [4c, its third round, with today's Configuration item by item](step_4c_backtest_third_round.md);
[5, Portfolio and Actions](step_5_portfolio_actions.md); [6, Market, Indices and Sectors](step_6_market_indices_sectors.md); [7, the site's own checks learn the new pages](step_7_checks.md), with the faults they found; [8, those faults mended](step_8_mends.md); [9a, the Screener](step_9a_screener.md); [9b, the stock page](step_9b_stock.md); [10, the way in without the site's prices](step_10_route.md) (S391); [12, the nightly files the pages lacked](step_12_nightly.md) (S389, rows 1 to 8); [11, the figures made at night](step_11_night.md) (S393: a first visit 1.0 to 3.7 seconds, was 3 to 17; memory 276 MB, was 679). **All twelve pages stand on real figures since 31 December, 22:35 IST.**

## The Backtest engine, kept here until January (31 December 2026)

`backtest_page_and_engine_31_dec.patch.gz` holds the engine of a reader's own test, the new Backtest page, their scripts and tests (34 files; `zcat ... | git apply` works on this branch as of 1 January, 01:15 IST, with S389, S391 and S393 in it; a later change to a file it touches needs the patch made again), made on top of
`claude/vibrant-shannon-i0iq0d` (349fdb7e). It goes to `main` with part 5 of that branch's merge plan, after the read of 5 January. Reports: `step_4a_backtest_engine.md`, `step_4b_backtest_page.md`, [the fourth round](step_4d_backtest_fourth_round.md) (S392 done, read to 31 December).
**Two programs for now:** the record and today's page keep `run_backtest`; the new page's own test has `src/engine/owntest/`. With waiting off both give the same result to 11 places, held by a test. One
program again when the record too waits on locked shares (S390, after 10 January).

**Tax on gains, looked up on 31 December 2026:** the securities transaction tax may not be taken off a gain, brokerage may (Income-tax Act 2025, section 72, before: proviso to section 48; [a tax adviser's page](https://taxconcept.net/income-tax/can-you-deduct-brokerage-and-stt-from-capital-gains-a-tax-expert-explains/)). Its rate for a share delivered, a side: 0.075% from 1 October 2004, 0.1% from 1 June 2005, 0.125% from 1 June 2006 ([table](https://tradingqna.com/t/how-has-stt-changed-historically-what-has-been-its-impact-on-traders-exchanges-and-brokerages/125582/3.md)); back to 0.1% a side from 1 July 2012, buyer and seller, by the Finance Act 2012 ([an exchange's notice of 20 June 2012 with both rates](https://www.cse-india.com/upload/CSE%20Notices%20&%20Circulars/2012/Notice200612.htm)); what changed on 1 June 2013 was the rate of fund units and futures, not of shares ([law tables](https://www.taxmann.com/bookstore/bookshop/bookfiles/STTCTTELRsamplechapter.pdf)). The engine's four dates (`SECURITIES_TAX`) are these. **The lawful count goes on with the next making of the page's figures** (after tax 23.1% a year in place of 23.2%).

## Next round, from the reports (after the launch)

- **GitHub looks at every push of this branch** (1 January): the pages in Chrome's, Firefox's and Safari's engines (`newlook_browsers.yml`), the night's figures (`newlook_night_try.yml`), S389's files (`nightly_files_try.yml`), the whole suite by hand (`v1-full-validation.yml` on this branch). The three `*_try` / `*_once` workflows and `newlook_browsers.yml` go out, or onto pull requests, with the first merge.

- **Seen on the closes of 31 December (Dashboard, Actions, Portfolio, Screener, two stock pages, Market):** every page follows the new day by itself; the list's day (−1.1%) and December (−1.1% against −3.1%) equal the live
  site's; no error, no page wider than the screen. Two things to mend: (1) **rounded twice:** figures come with two decimals and are shown with one, so Cupid's −32.152% reads −32.1% and not −32.2%; about one figure in
  forty is off by 0.1. Send four decimals wherever a page shows one, on all twelve, with a test. (2) **Stock page on the evening of a sale:** "The rule does not hold it" of a share it sold at that very close; say so.
- [x] **S354, the Dashboard onto the theme file,** 1 January, 01:40 IST: its own copy is out (`page.css` 55 KB, now 28), `own_theme` is gone from the registry and the frame, and `tests/test_s388_theme.py` keeps all pages free of colours, sizes of letters and copies of the theme. The picture is the same to the pixel, day and night, 320 to 1920 px, but for one head of a table (13.5 px, now the theme's smallest, 14).
- **S393, first:** the live site's own speed and memory, [read on 31 December](live_speed_31_dec.md): figures made at night (done, off); last evening's figures are shown until the new ones are made (begun 1 January: prices of one day beside an index of the day before gave −7.4% and −7.9% for one month, GitHub run 53020127176); a reader's own test waits while pages are being made; then each page opened once on the live site with the switch on "owner".
- [x] **Screener,** 31 December, 23:20 IST: a wish for "On the list" says how many more shares the rule holds that left the list, where they are now and when they are sold (30 December: nine shown, eleven in the Nifty 1000).
- [x] **Stock page,** the same evening: "6 months" is back (row 37); the fold of checks opens when a day has no price (row 48); four short names; the averages' labels keep off the level's line. Left: the sector's eight best looked for on Sectors (rows 45, 46).
- **Backtest:** S392 is done. Left: the nightly file of days at a price limit (S395; without it a test does not run), its figures built again when the single price file is out, four head words for the user ("Higher in this one run" for "Higher, on paper"), and a mix of several indices (described in the fourth round, not built). **Stock page:** its ground kept on disk, or its first reader after a restart waits about 3 s longer than before S391. **Memory:** two pages made for the first time beside an own test reached 2,059 MB (the bench's guard: 1,800). **All pages:** a second reader for the sentences of a falling year, a new year and missing files; Indices' heads off their numbers and long names on a phone.
- **Money, loans, owners on the stock page (S359, S389):** the Saturday job downloads each company's whole page and reads one table; the five others are on it ([proven for three companies](../S353_PAGES/stock_data_held.md)). A reader for them, a store, and one full read of about 1,250 pages in the normal Saturday job of 9 January, 09:53 IST (user, 31 December, 22:47 IST: "yes, do the full read in the 9 January Saturday job"); about an hour at the usual pace, so the pages go live after it. A few companies checked against their annual reports first.
