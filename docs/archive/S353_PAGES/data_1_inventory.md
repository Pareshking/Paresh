# Data, step 1: what today's page holds (29 December 2026)

Read in the code of `main` on 29 December (`src/ui/views/data_view.py`, with what it borrows from `config_view.py`), not on the live site.
**The page is new since December (S325, approved 24 December) and has no older list.** Its moved parts are recorded in [PAGE_INVENTORY](../../PAGE_INVENTORY.md) and in part 3 of [the list of 28 November](../S238/A_dashboard_actions_config_guide.md); all of them were found again.
The experts do not get this list before step 5. Each number is a row of the before-and-after list the user decides on.
"You asked": there is no requirements file for this page; a date is given where the code records the user's word.

## A. On the page today (39 items)

| # | Item | You asked | Changes |
|---|---|---|---|
| 1 | Shared top: links and menu, prices date (amber "Late:" when behind), market strip | | daily |
| 2 | Shared notices: prices late, shares that cannot be ranked, a system that could not be loaded or has ended | | daily |
| 3 | Kicker "Data" and a headline that answers: "Prices, files and corporate actions are all in order" | 24 Dec | daily |
| 4 | When not: how many files are late and how many actions need a check, each named | | on a fault |
| 5 | When the actions were never checked, or the check is old: only "Every price and file is up to date" | | rarely |
| 6 | Sentence: this page only reports; the settings are on Configuration | 24 Dec | |
| 7 | Links to four numbered sections, each with a heading and one sentence | | |
| 8 | **Prices and sources**, a table: source (prices, market caps, all-time highs, ranked from) | | daily |
| 9 | Latest date of each; for prices also the coverage | | daily |
| 10 | Age in words ("latest session", "today, session open", "1 trading day behind"); hidden on a phone | | daily |
| 11 | Status "Current" or "Late" | | daily |
| 12 | A row for a newer session still being published, when there is one | | some evenings |
| 13 | A row without a date reads "date unknown", or says the all-time high covers two years only | | rarely |
| 14 | **Corporate actions**: a sentence: how many of the last 45 days are in our prices, or which did not arrive | 24 Dec | daily |
| 15 | In it: how many could not be checked, and how many are coming | | daily |
| 16 | Table, "Coming up" (21 days ahead), soonest first | | daily |
| 17 | Table, "Last 45 days", newest first | | daily |
| 18 | Column Stock, with the action in words and what it does to older prices ("÷ 5") under the name | | daily |
| 19 | Column Ex-date | | daily |
| 20 | Column "NSE printed", the day's move; hidden on a phone | | daily |
| 21 | Column "Our price", our move that day | | daily |
| 22 | Column Checked: Adjusted, Check, Not checked, Tonight, Tomorrow, In N days | | daily |
| 23 | A late note when the check is older than the prices: last checked on, later actions unchecked | | on a fault |
| 24 | A note: what a tick means; for a demerger only that the fall was taken out | | |
| 25 | "Not checked yet. The first check runs with tonight's prices" when there is nothing stored | | rarely |
| 26 | A line: how often our own rule has taken a step out (splits or bonuses, possible demergers), the last date, how many are still needed | | on an action |
| 27 | Button "Steps our rule took out, by date", a large dialog with two explanations | | |
| 28 | The dialog's table: date, symbol, move, ratio, looks like, kind | | on an action |
| 29 | **Files the pages read**, a table of every such file (26 on 29 December) in three groups: every market day, week, month, in the order the jobs run | 21 Nov, 1 Dec | daily |
| 30 | Column File, with which pages read it under the name | 1 Dec | |
| 31 | Column Updates (when), with how late it may be and why under it; on a phone only "when", under the name | | |
| 32 | Column Latest (a date, or a month for monthly files) | | daily |
| 33 | Column Status: "Up to date", so many sessions late "as allowed", behind, days old, or "Not checked" | | daily |
| 34 | A note: each file is judged against the prices' session; a page that reads a late file says where its figure ends | | |
| 35 | **Copies on this server**: market caps, sectors, NSE's four sector levels: file name, size, present or missing or "rebuilt when needed" | | rarely |
| 36 | A note: prices are read from the published store, not from a copy here | | |
| 37 | Owner only: "Sync everything behind", greyed with what it needs until set; messages for started, started moments ago, could not start; a link to what it started | 1 Dec | |
| 38 | Foot: date of the prices, the exchange, copyright | | daily |
| 39 | The disclaimer | 24 Dec | |

Not a row of its own: without a session for the prices, the files table (29 to 33) is not drawn and nothing says why (inferred from the code).

## B. Arriving from other pages (none)

[PAGE_MOVES](../../PAGE_MOVES.md): neither "From" table has a row for Data.

## C. What January changes, whatever the design

- The strip's "Near 52W high" wording changes on 7 January (S351, item 1).
- Nothing else in this page's code or in TODO names a January change to it. The monthly files (29) get their first January rows on the 1st to 6th, as every month.

## D. Seen while reading (for step 5, no decision taken)

- **"Late" is defined twice.** The sources table allows 1, 1 and 3 trading days for prices, market caps and all-time highs; the files table gives each file its own rule, 0 sessions for market caps and all-time highs. The same file can read "Current" above and behind below, and the headline counts both.
- **Market caps stand in three tables** (8, 29, 35), all-time highs in two. The prices' date stands in the top line, the sources table and the foot.
- **The headline can say "all in order" while an action reads "Not checked"** (15). On the stored check of 27 December: 10 in our prices, 1 not checked, 1 coming.
- A check that ran and found no action would read "Not checked yet" (25) (inferred).
- Item 26 can say none of the steps is still needed, while the dialog lists them all (54 on record).
- Colours: the tick is in the up colour, "Check" and "Late" amber, waiting grey. A tick here does not mean a rise.
- "Session", "trading days" and "market day" are used for the same thing.
- Words a reader may not know: ex-date, demerger, ratio, session, published store, coverage, "NSE printed".
- The files table says which pages read a file but links to none of them.
- No download, no search, no sorting. Touch today: no chart ([list](touch_today.md)).

## E. Not checked

The page as drawn (live site, phone, dialog, owner's view). Today's actual statuses, so whether any file is late now. The 26 files were counted in the code (17 daily, 1 weekly, 8 monthly), not by running the page. The other systems' views.
