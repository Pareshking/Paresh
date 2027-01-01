# Task: mend what the site's checks and the readers found in the new pages (S388)

Read first: `BUILD_PAGE.md` (the rules for every page), `build_checks.md` (faults found by the audits), `docs/PAGE_MOVES.md` "The build". Work in `scratchpad/build7`, branch `s388-audits`; first
`git merge claude/amazing-hopper-kwcpmz` there (all pages but Backtest, Screener and stock are in it). Commit there, push nowhere. The switch stays off by default. The drawing wins over a house rule only where the
owner approved the drawing's wording; else the house rule wins. Nothing leaves a page.

1. **Links between the pages.** In a browser, open every link of every new page (ten pages; Backtest from build3, Screener from build6): the part it names must exist and stand under the header. Known: `backtest#expect` from Portfolio,
   `market#stuck`, `#wait`, `#mine`, `portfolio#months`, `#sectors`, `#trades`, `#alone`, `#years`, `#luck`; `screener?fresh=high|low` from Market. List what waits for a page not merged yet.
2. **Data:** "&amp;" is shown for "&" (Triveni Engineering).
3. **Portfolio:** the chart "Read the falls one by one" does not follow the pointer; table heads stand 12 px off their numbers (31 px for "Month" and "List of"); long names take three to five lines at 412 px (Actions too, also at 1400).
4. **Numbers:** a price or an amount is in whole rupees unless it is the figure an order needs (then two decimals, as on today's page) or under ten rupees; a percentage has one decimal. Name every exception you keep, with its reason.
5. **Dates:** 30 Dec 2026 in tables and labels, "30 December" in sentences: as the approved drawings do; teach `page_dates` what they allow instead of changing sentences. An open end ("to August 2026") says why it ends there.
6. **Words:** the list switch may say "Total Market" (approved); teach the glossary check that; elsewhere the first mention is "Nifty Total Market". The other words of `build_checks.md`: compare with the drawing, mend only what the drawing has differently.
7. **`newlook_check.mjs`** should also see a part that failed to draw (`docs/archive/S388_BUILD/miss.js` finds it) and a wrapper caught by a rule for `span` (`wrap.js` there): put both into it.
8. **Production QA of the new look:** add what it lacks against today's: the first screen's time, a stock link and Back, deep links with a part's name, Configuration reachable.

End with a table: fault, page, mended how or why not. Report to `studio/s371/round/build_mends.md`, weak points first.
