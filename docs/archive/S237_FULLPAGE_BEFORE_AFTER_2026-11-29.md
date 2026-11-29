# S237 full-page redesign: Indices and Market, before and after (29 Nov 2026)

Preview on real data (closes of 27 Nov 2026), local run on branch `s237-full2`. No PR until the owner approves.
Machine check: `scripts/section_diff.mjs`, main against the preview.

## Indices

| Section | Before (main) | After (preview) | Status |
|---|---|---|---|
| First screen: Nifty 50 P/E against its record | approved 28 Nov | same | kept |
| Valuation: heading, note | kept | same | kept |
| Valuation: P/E percentile tick strips, six indices (P/E 3 months ago, a month ago, now, percentile, month-ago triangle, P/B, dividend yield in the readout) | tick strips | same tick strips (owner, 29 Nov: "tick will continue") | kept |
| Valuation: each index's P/E as a small weekly line with its usual range | not shown | six tiles under the strips: P/E, cheaper/dearer than on X% of days, usual range, line | **added** |
| Valuation: Nifty 500 P/E since 2012 (old basis grey, new ink, band) | its own chart in Valuation | the first chart of "Valuation, the whole record", where the Nifty 500 is picked first; same line, same breaks, same band | **moved** (one chart, not the same line twice) |
| Valuation: the six indices' table (P/E, P/B, div yield, percentile now, a month ago, 3 months ago) | under that chart's "Show the table" | under its own "Show the table" in Valuation | kept |
| Valuation, the whole record (S241): any index's P/E, P/B, dividend yield | picker above the section label | label, then picker, then the answer | changed (order only) |
| Earnings: heading, table, profit and revenue by quarter, chart | kept | same (the preview's sign tint taken out after approval: INDICES_REQUIREMENTS #11, no heat colours) | kept |
| Styles: six styles against their parents, tick strips, 3M / 1M / now, yield gap | tick strips | same tick strips | kept |
| How long a style can lag: relative line, drawdown, table | kept | same | kept |
| Calendar years: table by style | kept | same (the preview tinted these cells too and this list did not say so; taken out after approval, #11) | kept |
| Size, year by year: four panels | kept | same | kept |
| Every index: three family tables, 1/3/6/9/12M, From 52W high, P/E, notes | tables | same, with a 12-month line beside each index | **added** (the line) |
| Footer | kept | same | kept |

section_diff: 3 parts missing, all of the moved Nifty 500 chart (its label and two legend names), which reappear in the whole-record section. 104 parts added (the tiles and lines).

## Market

| Section | Before (main) | After (preview) | Status |
|---|---|---|---|
| First screen and breadth feature (approved 28 Nov) | kept | same | kept |
| Nifty 500 breadth since Dec 2009 (S241) | kept | same | kept |
| Are most stocks taking part? Verdict, scale, what changed, what would change it | kept | same | kept |
| The evidence (breadth): table of measures, range bar, now, vote | open table | one tile per measure: name and rule, now and vote, its record as a small line with the middle half shaded, percentile, 12 months ago; the table folded under "Show the table" with every column | changed (table folded, tiles added) |
| Behind the answer (breadth): index against breadth, net new highs weekly, the day's highs and lows | kept | same | kept |
| Is Nifty Total Market in an uptrend? Verdict, scale, changes | kept | same | kept |
| The evidence (trend): table | open table | tiles as above; the table folded | changed |
| By size table, notes | kept | same | kept |
| Behind the answer (trend): 10-month average, size against the market | kept | same | kept |
| Today's charts: settings, participation, new highs against new lows, stocks making new highs and lows | kept | same | kept |
| Footer | kept | same | kept |

section_diff: 3 parts missing, the evidence table's column heads ("The evidence", "Where today sits", "Vote"), still in the folded table (the check does not read closed folds). 24 parts added.

## Not checked, weak points

- Checked against an outside source: the P/E levels on 27 Nov, Nifty 50 20.9, Nifty 500 22.4, Nifty Smallcap 250 32.2, match tipsheet.markets' valuation page. Its percentiles differ (Nifty 50 "higher than 71% of readings since 1999" against ours, cheaper than on 79% of days since 31 Mar 2021) because it counts across NSE's 2021 change of earnings basis and we do not.
- Not checked: the evidence tiles' percentiles and the small lines (they read the same series as the table).
- The design critique and accessibility review skills were not run on these screenshots.
- The Every-index 12-month lines are tiny (about 100 px); for an index younger than 12 months the line is short.

## After approval (owner, 29 Nov: "Approved")

- The sign tint on the calendar-year and quarter tables was taken out: it broke INDICES_REQUIREMENTS #11, and this list named only the quarter tint.
- The test suite found one more silent drop: the note under the Nifty 500 P/E chart saying why the Nifty 500 and not Nifty Total Market ("NSE's P/E for Nifty Total Market starts at its launch, 15 Oct 2021") was lost in the move. It is back, under "Valuation, the whole record". `section_diff.mjs` did not catch it because it sat in a closed fold.
- Market: the range-bar sentence moved into the fold, beside the table it explains.
