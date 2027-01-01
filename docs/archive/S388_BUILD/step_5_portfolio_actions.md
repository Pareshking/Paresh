# Build 5: Portfolio and Actions (S388), branch `s388-book`, worktree build4. 31 December 2026

STATE: both pages are built on their real figures and committed; the newest of `s388-small` is merged in; nothing is pushed. Left to do: the list "Not here yet", and a look on the evening of 31 December (point 3).

## Weak points first
1. **The first visitor after a new evening waits while Portfolio's figures are made: 10.9 s** (today's page 17 to 22 s). Making them takes 4 to 10 s; about 6 s of that is one line (how many prices in the lists were restated). They belong to the nightly job later. Once kept: 3.5 s first, 0.8 to 1.0 s again.
2. **Four things are not on the server** and the pages say so in the drawing's shape: the years before 2026, how earlier plans turned out, each day's price limits, founders' holdings. The parts for the years before were seen only with a made-up block of the drawing's figures in my scratch folder.
3. **"Trades done" and the first days of January were acted, not seen:** I moved the date and kept the ranking of 30 December underneath. Look at both pages on the evening of 31 December.
4. **Smaller companies: 17 of 20 leave and 17 come in on 30 December,** 11 of them because the list no longer chooses from those companies. It is what today's page says too, and the page explains it; the owner should hear it before he sees it.
5. A share locked at its price limit is still sold at the close, as in the record. The 20+2 rule is not built (after 10 January, as the owner decided).

## Proof that Actions equals today's page
`bk/prove.py` reads the sections of today's page and my figures side by side. Sell, buy, keep, next in line and the order file are equal for all three lists on both days:

| | Total Market | Nifty 1000 | Smaller |
|---|---|---|---|
| 24 Dec: leave / come / stay | 0 / 0 / 20 | 2 / 2 / 18 | 3 / 3 / 17 |
| 30 Dec: leave / come / stay | 2 / 2 / 18 | 5 / 5 / 15 | 17 / 17 / 3 |

The file of 30 December is `kite_actions_20261230.csv` as today (CUPID 2020, SHREEJISPG 787, GLENMARK 169, CRAFTSMAN 40).
A share without a price keeps its pause mark and names the day of its last price.

## Figures that differ from the drawing, 24 December (all others equal)
Portfolio:
- Live line in October up to 0.33 off, deepest live fall 12.7% (drawing 12.6): the site bends its daily line to the frozen months, as the Dashboard does.
- Above the 200-day average 0.1 to 0.6 lower: the record's own averages, not a second count.
- Sectors against the market 0.1 to 0.2, own-sizes mix -1.6 (-1.5), 50 strongest -13.9 (-14.0), smaller list since 2 November -1.0 (-0.9), January's list left alone +6.5/+7.8 (+6.6/+7.7), practice table's first row +8.5 (+8.7): day counts by the site's prices instead of the study's file.
- What could be sold in a day 20 to 109 crore (19 to 104), smaller 5.9 (5.4), Nifty 1000 21.2 (20): the site's own turnover count.
- The market's finance weight 25.9% (30.5): whole company value, because founders' holdings are not on the server; the page says so.
- Prices restated 326 (312).
Actions: a climber's place counts only shares that pass both filters (Glenmark 55th → 9th; drawing 56th); 4 in line instead of 5; the sum starts at the list's own size, not 10 lakh.

## Not here yet, and what it needs
| Block | Size | Writer | Shown on |
|---|---|---|---|
| Years before 2026, by the rule (block `record_rule` in `data/backtest_reference.json`) | 25 KB, once | the Sunday job "Backtest reference" | Portfolio |
| How often a plan was large, what little room meant (block `checks`, same file) | 6 KB | the same Sunday job | Actions |
| Each day's highest and lowest allowed price and series | 20 KB | the nightly job that reads NSE's closes | both |
| Founders' holdings | 30 KB a quarter | the quarterly shareholding job | Portfolio |

No job was built. The practice books' table stays (S243); Best mix begins with January 2027; no yearly rate of the record before October 2027 (S370).

## The "-" lines (`section_diff.mjs` against today's page)
Portfolio 296, all answered in `docs/archive/S353_PAGES/portfolio_5_table.md` (yearly risk figures wait for October 2027; Combined left out as approved; company names instead of codes). Actions 76, answered in `actions_5_table.md`; three were really missing (held since, size, nearest line) and are back in "All columns".

## Checks
- `newlook_check.mjs`: no fault on both pages.
- Moved dates (31 Dec, 1, 6 Jan), a deep fall, no index close, one list only, no book, 17 shares, holes, a stopped share, no list readable: no error, right words.
- Whole suite on the merged branch: 6,912 pass, 3 skipped. Six checks in `test_nse_prices.py` could not run: they need NSE's closes, which CI fetches and this machine does not hold. 17 tests are mine; one runs the browser's count of your own shares against `exit_watch.assess`. `ruff check .` clean, smoke test passes.

## Times (1280 wide, other builds running beside), and size over the wire
| | New: first / again | Today: first / again | New: first / again | Today: first / again |
|---|---|---|---|---|
| Portfolio | 3.5 s / 0.8 to 1.0 s | 21.7 s / 5.2 to 5.5 s | 3.1 MB / 37 KB | 4.2 MB / 518 KB |
| Actions | 1.6 s / 0.8 to 0.9 s | 4.3 s / 3.7 to 4.0 s | 3.1 MB / 36 KB | 3.9 MB / 252 KB |

The first visit's 3.1 MB is the same on both pages, so it is the site's own programs; each page's figures are 22 KB. In Python, Actions takes about 10 s for three lists outside the site's cache, 1.3 s a list when the site has the book already. Server at most 722 MB with a page open.

## Shared files, each small and in the branch
- `names.py` (own commit): three full names put right, 24 short ones added (MCX, Great Eastern, Nalco). Other pages' pictures show them too.
- `src/ui/views/portfolio_page.py`: `_shadows` is now `shadows`, because the new page reads it.
- `scripts/headless_smoke.py`: the two pages. `tests/test_v1_hardening_regressions.py`: my four forward fills listed with their reasons.
- Do not commit while the smoke test runs: it takes the commit for a new version and fails. One run of the suite's first half also failed 16 tests while I committed; two runs without a commit were clean. I did not look further into that one.

## Pictures, 30 December's data
In `/tmp/claude-0/s/737984279691/scratchpad/bk/`: `q30_1280.png`, `q30_390.png` (Portfolio); `a30_total.png`, `a30_390.png`, `a30_small.png` (Actions).
