# Build, step 2: the Dashboard with its real figures (S388), 31 December 2026

Branch `s388-build`, not merged. The switch is off: readers see today's page. The drawing is the user's final one, figures of 24 December.
Compared with it on 24 December's prices, all three lists; then read as a stranger on 30 December's.

## Weak points first

1. **A new machine, or one with changed new-look code, waits.** The first list stands after 14 s, the whole page after 37 s (today's page: 10 s). With kept figures: 3.5 s after a restart, 0.6 to 0.9 s on each later visit (today 1.4 s; on a busy machine, side by side, 0.8 against 2.2). A change of the page's script or words alone costs nothing. Figures of older code are never shown, because the script may not know their form.
2. **Memory** 1.0 to 1.2 GB at its highest while the figures are made (today's page 0.6; the site's guard stands at 1.8).
3. **"Not here yet" stands in 16 places**, 17 for the smaller companies (table below).
4. Checks that read the page itself (number, glossary and requirement audits) know today's look only. `headless_smoke.py` knows the new one.
5. Not tried: the real cloud, Safari, a real phone.

## Where every part of today's page went

`node scripts/section_diff.mjs`, `/?look=today` against `/`: 217 lines gone, 70 new, in these groups. Numbers: [the 39 items](../S350_PANEL_2026-12-28/comparison_39_items.md), approved 29 December.

| Of today's page | Where |
|---|---|
| The book this month, last month, five momentum indices (1 to 3) | Stay, new words; the five as a range with one named |
| What happens on the check day, the holdings nearest a sale (10, 11, 14) | Stay |
| Places 3 months ago, 1 month ago, now, and their trail (12) | Stay, in each share's row |
| "Rising in" (17) | Actions |
| Strong, turning, weak sectors (8, 13); weight by sector (7) | Portfolio; one sentence stays |
| "Momentum is ahead", top 50 and ranks 51 to 100, by month, signals with their history (18 to 22) | Market; one line each stays |
| "4 point to a stronger month" (23) | Goes for good |
| Money flows (24 to 28) | Market; one sentence stays |
| Index and shares above their averages (29 to 31) | Market; the dots stay |
| Sizes over 12 months (33); momentum by size, and 1, 3, 6 months | Stay; Market |
| "What it is", "Show the table" (37) | A line under each picture, and "Figures" |
| Menu buttons, "At a glance" | The new menu; the first screen |
| "It was ₹38 once. Can it go back?", "When have strong shares led?" | **Still here** until the Guide and the Backtest have them |

**None of the right-hand pages is live yet**, so nothing of today's page may be switched off before they are (rule at the top of `PAGE_MOVES.md`).

## Not here yet, and what each needs

| Figure | Data | Who would write it | Read by |
|---|---|---|---|
| The fear index | India VIX by day since July 2010, 160 KB | the nightly index sync (NSE's index file has its close) | Dashboard, Market |
| Which share stood all day at its lowest price, where nobody can sell | each day's highest and lowest price, or only the days at the limit, 20 KB | the nightly NSE closes | Dashboard, Actions, Market |
| A company by its number of shares, then and now | shares by quarter, 60 KB | the quarterly Screener job | Dashboard or Guide, Stock |
| The rule's way down and back by week, its waits, how many shares change, months to tell skill from luck, what the best three make of a month, how often a month's gap is 5 points | a block `on_past_prices`, 10 KB, in `data/backtest_reference.json` | the Sunday job that runs these rules already | Dashboard, Portfolio, Backtest |
| How much more a share moves on its results day | the hour each result was filed | nobody holds it | Dashboard |
| Shares back at an old high when the index is; the rule since 1999 | prices before 2008 | not on the server | Dashboard, Backtest |
| Results of 233 of the smaller range's 464 companies (30 December, nearly all new to the January list) | their results pages, read once | the Saturday results job: today it reads a company that lacks the newest quarter only when a results meeting is dated, or from 21 January (quarter end + 21 days); a company new to a list has to be read at once (added by the coordinating session, 31 Dec; look at the run of 2 January first) | Dashboard, Stock, Screener |

Not one of these was added: a data job is touched after 5 January at the earliest.

## For the next page

- **`src/newlook/lib`** holds the counts (its `__init__.py` says which file has what): the three lists (`systems.all_of`), one list's line, months, steps and falls (`book_figures`), the market beside it (`market_figures`), profit and price to profit (`profits`, `price_to_profit`), names and sectors in plain words (`names`). Look there before writing a count.
- **`lib/kept.py`** keeps a page's figures until its data or code change, shows the last ones under their date while newer are made, and a first part on a new machine. Four lines a page.
- **A joined price frame must go through `past_prices.one_block`**, or a ranking of past days takes seven times as long.
- **Move the date and the data first**, before the comparison with the drawing: 31 December, 1 and 6 January, a fall of 24% and of 42%, no index close, one list only, no book, few prices, holes. That found eight faults the drawing's own day could not show: a month's steps that did not add up, a heading of 24% over a table of 42%, a share without a close said to have lost money.
- The site's tests hold rules a new count must meet: one `metrics.drawdown`, `CRORE` from config, the population's spread, forward fills on a list. Run all of `pytest` early.
- `?look=today` opens today's form of a page beside the new one. The lists in an address: `total`, `nifty1000`, `small`; older words are understood.
