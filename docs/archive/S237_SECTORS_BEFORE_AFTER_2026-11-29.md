# S237 Sectors full-page redesign, before and after (29 Nov 2026)

Preview on real data (closes of 27 Nov 2026), local run on the working branch, no PR until the owner approves (owner, 29 Nov:
"Go ahead with Sectors preview"). Inventory: `docs/archive/S238/D_market_indices_sectors.md` §3 (S0-S9). Machine check:
`scripts/section_diff.mjs`, main against the preview.

| # | Section or figure | Before (main) | After (preview) | Status |
|---|---|---|---|---|
| S0 | Market strip | header strip | same | kept |
| S0a | Grouping picker, top right | above the page | same place | kept |
| S1 | Kicker "Sectors" | kicker | date line "Sectors · end of day, 27 Nov 2026" (G1, as Indices and Market) | changed |
| S1 | H1: the sectors ahead on both, the two furthest behind and the gap | statement H1, name lists coloured | the question "Which sectors are leading the 750?" (G6), then the same sentence as the answer's first line; only the gap ("18 points") coloured (G2) | changed (moved under the question) |
| S1 | Lede: count ahead on both, the month's Nifty Total Market and 750 returns, sector indices beating their sector, late closes, "Price returns, to the close" | 3-4 sentence lede | the count joins the answer; the rest in one note line under it, word for word | kept (split) |
| S1 | Table of contents, 7 links | text links | the same 7 as pills (as Indices and Market) | changed (form) |
| S2 | "Which sectors lead" heading: counts ahead and behind on both, the sector that fell furthest | both clauses coloured | the two counts coloured, the words plain (G2) | changed (colour) |
| S2a | Lead tick strip: 6M lead 3M ago, 1M ago, now (strip, triangle), 1M, 3M, 12M, the 750 against Nifty Total Market first | tick strips | same tick strips (owner, 29 Nov: "tick will continue there") | kept |
| S2a+ | Each sector's 6-month lead over the 750, week by week | not shown | 19 tiles under the strip: lead now (coloured), usual range, a 3-year weekly line with the middle half shaded and zero dashed; note that each sector is today's stocks throughout | **added** |
| S2b | What would change the answer; link to the Dashboard's Size | kept | same | kept |
| S2c | how(): method, worked example, grouping switch; How to read it; Show the table | kept | same | kept |
| S3 | "Broad or narrow" heading | the verdict clause coloured | the count of narrower sectors coloured; "Only X is narrower" plain (no figure) | changed (colour) |
| S3a | Gap tick strips (stocks 3M, index 3M, gap 3M, gap 1M) | tick strips | same | kept |
| S3b | 12-month pairs chart, one sector at a time | kept | same | kept |
| S4 | "NSE's sector indices" heading | leader and laggard clauses coloured | the two returns coloured ("up 26.7%", "down 12.5%") | changed (colour) |
| S4a | Sector index table: 1M-12M, From 52W high, P/E | table | same, with a 12-month weekly line beside each index and each sector's own stocks (desktop; hidden on a phone, as Indices #20) | **added** (the line) |
| S4x | NSE-only line under a TradingView grouping | kept | same | kept |
| S5 | Month by month: heading, table, Run, 12 months summed, worked example | run clause coloured | the run's count coloured when it is a figure ("each of the last 6"); table unchanged (sign colour only, row 9) | changed (colour) |
| S6 | Sector leadership map: heading, scatter, chips, table, worked example | both clauses coloured | no colour (the clauses carry no figure) | changed (colour) |
| S7 | Inside each sector: heading, sortable table with the 200D strip | "Services has the most, 71%" coloured whole | only "71%" and "12%" coloured; the first row reads "The 750" (was "All ranked stocks", against row 14) | changed (colour, label) |
| S8 | Stocks in a sector: picker and Screener table | kept | same | kept |
| S9 | Foot and data-quality footer | kept | same | kept |

section_diff: 2 parts missing, the old H1 (its sentence now opens the answer under the question) and the kicker "SECTORS"
(now the date line). 97 parts added (the tiles and the lines).

## Weak points, not checked

- The lead lines are 3 years, not the whole record: each sector is today's ranked stocks throughout (survivorship), so a
  longer line would flatter the sectors whose losers dropped out. Said on the page. The usual range is of those 3 years.
- An index younger than 12 months (Nifty Commercial & Transport Services, Nifty Hospitals, from 15 Jun 2026) draws its
  short record across the full width of the cell.
- Outside check (tipsheet.markets/markets, read 29 Nov): Nifty Pharma 1M +10.3%, 3M +7.9%, off high −0.4% match ours
  exactly; Nifty IT 1M +1.8% matches. Their 1Y (Pharma +27.5%, IT −11.0%) is above our price returns (+26.7%, −12.5%)
  by about the dividend yield (Pharma 0.5%, IT 3.5%); their table is on a total-return series. NSE's own site returned 403.
- The design-critique and accessibility skills were not run; the tiles' lines carry alt text and every coloured figure
  carries its sign or word, so colour is not the only cue.
- S236 F9 (one sector, two names) is a rule for the other pages (Dashboard, Actions, Market, Screener); on Sectors every
  name goes through the same short-name map, so nothing changed for it here.
- Not changed, inventory notes: the two footers (S9), the grouping control above the date line, the "Inside each sector"
  200D share also on Market (no link between them).
