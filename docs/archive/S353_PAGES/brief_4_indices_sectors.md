# Brief: layout samples of two pages, Indices and Sectors

Rules, look, sources of the look, deliverables, sizes and command limits: exactly as in `pf_step4/BRIEF.md`. What differs is below. You draw **both pages**, as two files that read as sisters: `indices.html` and `sectors.html`, each with its own `shots/` folder. You have not seen older pages of this kind and must not look for them.

**Indices.** A reader who owns an index fund, or measures his own shares against an index, asks: which index is mine, what is it doing, and is there a better one?
**Sectors.** A reader who holds shares asks: which sectors are strong now, is it most of their companies or only one, and is it my share or its sector?

**Figures and sentences** only from `work/ix_statistician/approved.json` (29 entries: I1 to I15, S1 to S14); read first what no one may write. Order of questions: `work/pf_fund_manager/` one table for the two pages, saved as `ix_sec_step4/one_table.md`. Where the statistician differs, he is right.

**Must have a place, none may be left out** (the user's decision), all on Indices: five indices on the latest day · where each stands against its own past, now and a month ago · which style leads and which trails · dear or cheap against its own past · whether a month above its ten-month average is worth anything.
**Open question for the user:** should the Nifty 500 join these five, or take the place of the Total Market? Draw them so that a sixth row fits without a new layout.

**The same thing in one place.** The Market page tells how the whole market does; the Dashboard tells the 20 shares; Portfolio shows sector strength for the shares held. A figure on two pages must be the same, and one of the two should only point to the other.

**Never:** a verdict such as "strong uptrend"; a past of an index from before its first public day; "cheap" or "dear" against years before April 2021; a hint that a leader stays a leader; an index whose companies changed on 30 September without saying so.

**Dense page, calm page.** Both hold many rows of the same kind. Show first the few that answer the question; the whole list one touch away, sortable. A row of figures without a picture is allowed only in that list.

## Added on 29 December, evening: what the three finished pages taught

Nearest relatives, look at two pictures of each before you draw: `work/market_page/shots/`, `work/portfolio_page/shots/`, `work/actions_page/shots/`. The theme to copy is `work/actions_page/src/theme.css` and `theme.js` (the same as `work/theme/src/`).

- **Phone:** the page's tabs sit at the bottom left and end 140 px before the right edge; a table with more columns than fit says so ("Swipe for eight columns"); no heading breaks into more than three lines; every name whole or in a short form that is still a name.
- A chart's reading line stands above it, has a fixed height and is filled from the start; nothing moves when a chart is touched.
- A figure of another date than the page's own carries its date beside it. Places and levels "a month ago" name the day.
- Any part of today's knowledge you leave out goes into your notes with its reason. The user decides removals, not you.
- One picture for one question. If a table answers it faster, use the table.
- Two pages, one budget: make the first screen and the two strongest sections of each page fine, the rest clear and complete. Both pages must be complete.
