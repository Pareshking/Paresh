# Checks taught the new look (branch s388-audits, build7, local, not pushed)

## Weak points first
- Moved Dashboard sections are on neither page yet (no PAGE_MOVES row is "live"): requirements_dashboard.md.
- New-look Production QA checks less than today's: no load budgets, stock link/Back, deep links, Configuration, loader dates.
- Switch off, partly: same as before for number format, glossary, page dates (Dashboard, Guide, Actions), layout (Actions), hover (stock page),
  link crawl (Guide, Data). Requirements 44/44 and portfolio QA pass. Today's production_qa.py was cut at 200 s by my limit (told "today", no end).
- Link crawl (on): run with --cap 12, 750 only; not re-run after blob downloads were skipped.

## Faults found in the new pages (not mended)
- Sections missing: backtest#expect (from Portfolio), market#stuck, market#wait (Guide), market#mine (Watchlist).
- Portfolio: "Read the falls one by one": reading does not change under the pointer (412, 1400).
- Numbers: paise/decimals: Portfolio 214 (Rs 126.72, 292.05 ...), Data 15 (2,805.00 ...), Guide Rs 293.10, 403.00, 9.97, Dashboard Rs 9.7, Actions Rs 1.5.
  2-decimal %: Data -4.25, -4.02; Guide 0.22; Actions 3.86. Long dates: "24 December 2026" Guide, "31 December 2009" Data, "30 December 2026" Portfolio.
- Glossary: "Total Market" without Nifty (the list switch: Dashboard, Data, Portfolio, Actions); "the market" before an index is named (all six);
  "this month" (Dashboard, Portfolio); "50-day average"/"200-day average" (Dashboard, Guide, Portfolio, Actions); "Midcap 150", "Smallcap 250",
  "Microcap 250", "crore", "one year" (Guide); "Micro/Small/Large" without Cap (Actions); "Market" column head (Dashboard).
- Data page shows "Triveni Engineering &amp; Industries" (escaped twice).
- Ends with no stated rule: Dashboard "to August 2026"; Portfolio "January to September 2026", "November 2021 to December 2025", "to November 2026".
- Layout: Portfolio headings 12 px off their numbers (15+ columns, "Month"/"List of" 31 px), names in 3-5 lines (412; Actions 1400 too);
  pictures using under 4/5 of width (Dashboard 3, Guide 2), judge by eye.

## Done (one commit each)
number_format, glossary, page_dates, layout, chart_hover, production_qa + portfolio_production_qa (switch on: both pass),
requirements table, link_crawl. Shared helper scripts/_newlook.mjs. 741 tests of the touched tools passed, ruff clean.

## Left
Nothing of the three checks. Not done: a full today's production_qa.py run; all pages with the switch off; CHANGELOG/TODO rows.
