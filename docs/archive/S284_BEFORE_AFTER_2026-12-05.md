# S284 before/after: rehearsal 0's four wording faults (5 Dec 2026)

Decided by rule, owner to confirm (TODO S284). Found in rehearsal 0 (`S278_REHEARSAL_0_2026-12-05.md`). No rank, book,
weight or frozen month moves; every change is words. Templates: the S284 addenda at the end of
`S203_TEMPLATES_OTHER_PAGES.md` and `S203_TEMPLATES_DASHBOARD_PORTFOLIO.md`. Tests: `tests/test_s284_check_evening.py`.

**Weak points first.**
- **Two blocks are left out on the check evening (owner to decide).** They are rows 1 and 2 below. Both list what "could
  still change" before a check that has already happened. Their names stay elsewhere on the same page.
- **The rehearsal prices are made up.** The reads below test which sentence a date picks, not any figure.
- **The foreign-flows lines were checked in tests only.** In the sandbox the flows file stops at 4 Dec, so the pages
  showed only the month-turn case (2 Jan), not the 31 Dec case.
- **The 750's risk table has three identical rows on the 31 Dec close (owner, 6 Dec: "B", approved, replacing an earlier "A").** "Since 1 Jan 2026", "Last 12 months" and "2026" cover the same year that evening, so they read alike (sandbox: 226 sessions, 22.7%, beta 0.68 each). From the next session the three windows differ. The old 252-session test gave near-identical rows about a week later. The rows stay (they are true, and hiding one would be a drop), and a line under the table says why they match (row 20). The 226 sessions are S286 (a): the daily curve skips December that evening; with it fixed the rows read 247.
- **Not read:** Watchlist with saved stocks (the sandbox has none; its sentences are covered by tests), and the 1000's
  and the list's stock pages.

## When each state applies

- **Check evening:** the data's last session is the check day, from the check's close until the fill's close. On
  30 Dec 2026 that is from 15:30 IST until 31 Dec 15:30. The list is set; only the fill's prices are still to come.
- **Closed month:** the day is the month's last NSE session or later (`rebalance_calendar.closes_month`).

## Before and after

| # | Page, section | Before | After | Status |
|---|---|---|---|---|
| 1 | Actions, "What could still change" (check evening) | "Holdings close to a line · could still change to a sale" with its list | Not shown; one sentence: "The list is set: it was ranked at the 30 Dec close. Only the prices change before the trades fill at the 31 Dec close. …" The same holdings stay in the Hold table (closest to a sale first) and in the Hold tile ("3 close to a rule") | **left out on the check evening (owner, 6 Dec: "A")** |
| 2 | Actions, "What could still change" (check evening) | "Next in line · would come in if a buy drops out or another holding breaks a rule" | Not shown here; the names stay in the Buy section's row, relabelled (row 6) | **left out on the check evening (owner, 6 Dec: "A")** |
| 3 | Actions, "What could still change" (check evening) | "before the 30 Dec close" | "before the 31 Dec fill"; the results and corporate actions before the fill are kept | changed |
| 4 | Actions, subtitle (check evening) | "What the model book would trade at the next rebalance, if today's prices hold." | "What the model book trades at the 31 Dec close, ranked at the 30 Dec close." (My holdings: "Your holdings under the record's rules, ranked at the 30 Dec close.") | changed |
| 5 | Actions, header tiles (check evening) | "0 sessions away · fills Thu 31 Dec"; Sell "break a sell rule at today's close" | "checked at the 30 Dec close · fills Thu 31 Dec"; "break a sell rule at the 30 Dec close" | changed |
| 6 | Actions, Buy section row (check evening) | "Next in line" | "Ranked next, not bought" | changed |
| 7 | Actions, Sell head (check evening) | "6 at today's close" / "none at today's close" | "6 at the 30 Dec close" / "none at the 30 Dec close" | changed |
| 8 | Dashboard, section 2 head (check evening) | "6 sells and 6 buys at the 30 Dec check, 0 sessions away. 3 more holdings are on the edge." | "6 sells and 6 buys at the 30 Dec check; they fill at the 31 Dec close." The holdings near a rule are on Actions (row 1) | changed; **the "on the edge" sentence is left out on the check evening (owner, 6 Dec: "A")** |
| 9 | Dashboard, section 2 (check evening) | kicker "What happens on 30 Dec"; "Would be bought"; "Next in line"; "would change"; results "before the 30 Dec check" | "What happens on 31 Dec"; "To be bought"; "Ranked next, not bought"; "change"; "before the 31 Dec fill" | changed |
| 10 | Dashboard, brief (check evening) | "6 holdings would be sold at the 30 Dec check" | "6 holdings are sold at the 31 Dec close" | changed |
| 11 | Stock page, rules heading (check evening, a sell) | "A holding would be sold if this holds at the 30 Dec check: …" | "It is sold at the 31 Dec close: at the 30 Dec check it was 71st among the qualified, past the top 40." | changed |
| 12 | Stock page, calendar sentence (every day) | "The rules are checked at the month-end close, next on 30 Dec 2026" | "The rules are checked once a month, next at the 30 Dec 2026 close"; check evening "The rules were checked at the 30 Dec 2026 close" | changed (S284 b) |
| 13 | Watchlist, title and plan (check evening) | "The book holds it and would keep it / would sell it at the 30 Dec check"; "If today's prices hold, the model book would buy X and sell Y at the 30 Dec check. Z is next in line." | "… sells it at the 31 Dec fill"; "The model book buys X and sells Y at the 31 Dec fill, ranked at the 30 Dec close." "X is ranked next, not bought." | changed |
| 14 | Portfolio, holdings note and table head (every day) | "Sell rules, checked at each month-end"; "(the rules are checked at month-end)" | "Sell rules, next checked at the 28 Jan close"; check evening "checked at the 30 Dec close (the trades fill at the 31 Dec close)" / "(the rules were checked at the 30 Dec close; Actions has the trades)" | changed (S284 b) |
| 15 | Dashboard, brief and section 1 (closed month) | "The book is up 0.4% so far in December"; "Nifty Total Market is up …"; "indices range from" | "The book was up 0.4% in December"; "Nifty Total Market was up 10.2% in December"; "ranged from" | changed (S284 c) |
| 16 | Dashboard, section 1 kicker and tile (closed month) | "The book, month so far · Dec"; "The month in progress counts as it stands" | "The book, whole month · Dec"; "December counts at its close" | changed |
| 17 | Dashboard, momentum tiles (closed month) | last tile "Month so far"; note "The month so far uses the ranks of the last month-end." | "December"; "December uses the ranks of the last month-end." | changed |
| 18 | Dashboard, foreign flows (closed month) | "have bought … so far in December"; "are net sellers"; "Bought so far in December"; "December so far has bought back" | "bought … in December"; "were net sellers"; "Bought in December"; "December bought back" | changed |
| 19 | Portfolio, month tile, returns row, systems-table head (closed month) | "Month so far · Dec" | "Whole month · Dec"; Production QA's pattern reads both | changed |
| 20 | Portfolio, risk table (whenever two or more windows cover the same sessions: every 31 Dec, and the record's first year-end) | the three rows alike, nothing says why | the rows kept; under the table: "Today these windows cover the same sessions (1 Jan to 31 Dec 2026), so they read the same."; when only some match, "Today the rows “Last 12 months” and “2027” cover the same sessions (…)" | added (owner, 6 Dec: "B") |
| 20 | Portfolio, calendar, years table, FY, month bars (closed month or year) | "2026, so far"; "2026 · Dec so far"; "December 2026, so far" | "2026"; "December 2026" (FY 2026-27 stays "so far" to March) | changed |
| 21 | Portfolio, risk note (every day) | "Worked out from 248 sessions, so a rough guide until the book has a year" on 1 Jan 2027 (252-session test) | shown while the book spans less than a calendar year; gone from the 31 Dec 2026 close for the 750 | changed (S284 d) |

## The checks that read these words

`v1-full-validation` also runs on a daily schedule (04:53 IST). That run lands on the 31 Dec check morning and on 1 Jan's closed month, so a requirement marker that pins the everyday wording would turn main red on launch morning. The markers below now accept both wordings. Each row is pinned in `test_s284_check_evening.py`.

| Doc, row | Before | Added |
|---|---|---|
| Actions 1 | If today's prices hold | ranked at the |
| Actions 5 | sessions away\|session away | checked at the |
| Actions 9 | Next in line | Ranked next, not bought |
| Dashboard 1 | The book, month so far | The book, whole month |
| Dashboard order line | 1 · The book, month so far | 1 · The book, (the order check takes no alternatives) |
| Dashboard 11 | Would be bought | To be bought |
| Dashboard 15 | Next in line | Ranked next, not bought |
| Dashboard 24 | Foreign investors have bought | have sold, bought, sold ("have sold" failed in any selling month, before S284) |
| Portfolio 21 | Month so far | Whole month |
| Portfolio 32 | also the last 12 months and each year\|>Window< | Last 12 months (the table, read as text) |
| Portfolio 45 | from January 2027 also the last 12 months | Last 12 months: the table replaces the promise from the 31 Dec 2026 close (S284 d) |

`headless_smoke.py`, which checks the Dashboard and Portfolio docs, read `\|` as part of the text, so an escaped alternative failed the everyday wording. It now reads `\|` as `scripts/_requirements.mjs` does (`marker_found`).

The date audit (`scripts/_page_dates.mjs`, rule 9 of the number audit) failed Actions on the 1 Jan session, for the 750 and Nano: "Jan 2026 to Dec 2026: a short record…" ends before the session. This comes from S245, not S284: the last trade now fills on a month's last session, so from the next session until the next fill the swaps line's span ends in the month before. The span names trade months, not a data end, and each trade is measured to the session. It is now an `ALLOW` entry (S284), on Actions only, tested on fixtures (`test_page_dates.py`). Without it main would fail from the 2 Jan scheduled run on most days of every month.

Run on the sandboxes: Actions 30/30, Dashboard 44/44, Portfolio 48/48, Watchlist 29/29 and Stock 54/54 on each of 30 Dec, 31 Dec and 2 Jan. CI's number and glossary lists (16 pages, 412 and 1400 px): clean on 30 Dec and on 2 Jan with the entry above, but for the Screener's "Late: Market caps are to 4 Dec", which is the sandbox's stale file (rehearsal 0, harness gap 4).

**Not changed, named:**
- the Hold tile's "N close to a rule";
- the watchlist table's "Next in line" status word;
- "today's close" on a day that is not a check evening, where it is true;
- the momentum factor table's month-ends (a separate measure);
- the "FPI net … month so far" signal name.

## Read in the sandboxes (rehearsal 0's worktrees, the new code)

| Clock (IST) | Data to | Pages read | Result |
|---|---|---|---|
| 30 Dec 20:00 | 30 Dec | Dashboard, Actions, Portfolio, Watchlist: 750 and Nano at 1400 px; Dashboard, Actions, Portfolio: 750 and Combined at 412 px; ABDL's stock page | rows 1-14 as above; 0 page errors; no sideways scroll |
| 31 Dec 10:00 | 30 Dec | Dashboard, Actions, Portfolio: 750 and Combined at 1400 px | the same check-evening wording; no "today" for the check |
| 31 Dec 20:00 | 31 Dec | Dashboard, Actions, Portfolio: the four systems at 1400 px; the 1000 at 412 px; ABDL at 412 px | rows 15-20; Actions on the 28 Jan check ("19 sessions away", correct) |
| 2 Jan 09:00 | 1 Jan | Dashboard, Actions, Portfolio: 750 and Combined at 1400 px | flows "bought … in December"; no year note on the 750; Combined keeps it (63 sessions) |
