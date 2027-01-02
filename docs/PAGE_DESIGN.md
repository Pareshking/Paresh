# Page design: what the Dashboard taught, to apply to every page

Owner, 20 Nov 2026: "after dashboard, we will improve other pages also for all
the improvements we did so make a notes of each improvements we did including
checking data etc so it will be more useful when it comes to page design."

This file is that note. Read it before redesigning any page, with
`docs/DATA_CORRECTNESS.md` (data) and `docs/THEME.md` (tokens). Each rule says
where it came from, so a later change can tell a decision from a habit.

Mock-ups the owner has seen: Dashboard v7 (approved 20 Nov, built in PR #570),
v8 with interactive charts and line bars (claude.ai artifact
`Mn1juwLgZq1RjyT83XWQep`, approved and built in PR #572). Each later page's
mock-up and approval is recorded in its row of section 7 and in TODO S151.

---

## 1. The order of work on a page

1. **Read the page as a fund manager first.** Write down the 3 to 5 questions
   a reader comes with ("is the book ahead?", "what do I do on the 30th?",
   "is momentum working?"). Every section answers one of them; anything that
   answers none goes.
2. **Check the data behind every figure before drawing anything** (section 5).
   Most of the Dashboard's fixes were data, not design: RRG and Sectors
   disagreed, breadth history was flattered, a signal was counted the wrong
   way.
3. **Mock-up with real data**, never placeholders (owner, 19 Nov: "Remember to
   use real information for mock up"). One page, desktop and phone, light and
   dark. Show what was removed and why.
4. **Owner approves the mock-up; then build.** Mock-up first, always (owner,
   19 Nov).
5. **Before sharing a new version, run the page's requirements list** (for the
   Dashboard, `docs/DASHBOARD_REQUIREMENTS.md` with
   `node scripts/check_dashboard_requirements.mjs <page>`; every redesigned page
   gets its own list, built from every owner message, not only the last
   version). **Also list everything the previous version had and
   check it is still there.** v8 lost the strong/weak cards, the leadership
   numbers, the size table and five notes from v7; the owner caught it (20 Nov:
   "confirm nothing is missing from previous dashboard"). Then run the audit in
   section 8.
6. **Verify on the running app**: Chromium at 412 and 1400 px, no element past
   the right edge outside a scroll box; `scripts/headless_smoke.py`; full tests.
7. **Press every control in every state** (user, 2 Jan 2027: "One have view, other don't", S432): list the
   switches, tabs, chips, folds and sheets from the code, put each in each state on a phone and a computer,
   and compare: what has a picture or a figure in one state has it in the other, or says why not; the control
   stays where the finger is.
8. Record what changed in `CHANGELOG.md`, what is left in `docs/TODO.md`, and
   any new rule here.

## 2. Content

| Rule | Why / source |
|---|---|
| Open with a one-paragraph verdict that says what the page concludes, then numbered sections in the order a reader asks | Owner, 19 Nov: "dashboard must be insightful, not showing same data but inference from that data" |
| Every section heading is a sentence that states the finding ("November's lag is momentum's, not this book's"), with the key words coloured by what they mean | Owner liked v6 headlines; tipsheet.markets pattern |
| No figure twice on a page; no section that repeats another page — link to it ("The plan, share by share, on Actions →") | Owner, 19 Nov: "no duplicate", "don't show repeated information" |
| Everything visible: no "More" buttons that hide content a reader needs | Owner, 19 Nov: "people required to click it. Let's everything is there" |
| A reading that moves shows **3 months ago, 1 month ago, now** side by side | Owner, 20 Nov: "A month before values will add great information and 3M" |
| A rank in a trail means "how today's rule ranks it on that day" and says so; it can differ by a place from what the site showed then | Owner chose this, 20 Nov (option 1, not stored ranks) |
| Compare against the right benchmark and name it: live record against Nifty Total Market (the 750 we rank); 2010+ history against the Nifty 500; frozen track-record months stay as recorded, the other benchmark shown beside | Owner, 20 Nov |
| A claim about what a reading means for next month must be **tested** on our record (section 5.6), and say Pass or Not confirmed; failures stay on the page | 20 Nov, S150 |
| Say "describing is not forecasting" wherever signals are shown; the live rules stay fully invested | Standing caveat |
| No source line on the page: the footer gives the data date only (sources stay in docs/DATA_CATALOGUE.md) | Owner, 20 Nov: "Let's not show source" |
| The disclaimer is the last thing on every page, drawn once by `app.py` (`page_kit.disclaimer`), never by a page; it does not say "education" (SEBI, 8 May 2026: a 30-day lag on prices for those "engaged solely in education") | Owner, 24 Dec 2026: "Add proper disclaimer at bottom" |
| Write for an investor: no internal names ("peer index", "spreads file"), short plain sentences, numbers with units | Owner feedback on v5 copy |

## 2a. One type system for every page (benchmarked against tipsheet.markets, owner 21 Nov 2026: "Want everything corrected")

| Rule | Measured before |
|---|---|
| A page title answers the reader's first question, in the serif, with the page's name as a small kicker above it ("Portfolio" / "The book is up 46.1% since 1 January, 45.5 points ahead of the market.") | Portfolio and Actions titles were the page's name only |
| Section headings in the serif (Source Serif 4, 400), 30 px, 24 px on a phone, on every page | Dashboard serif 30 px; Portfolio and Actions IBM Plex Sans 24 px bold |
| Tile figures in the serif at 30 px, regular weight; mono stays in tables, where it lines figures up | Dashboard sans 24 px semibold; Portfolio mono 24 px |
| Notes 13.5 px, ledes 17 px, tables 13.5 px (frames too) | Notes 12 px; holdings and trade-history tables 12–12.5 px |
| Prose no wider than about 80 characters a line; a note of five lines or more flows in two columns on a wide screen, so lines stay short and the right half is not left empty; titles up to about 36 characters a line | Notes ran 1,240 px on a desktop; a 70-character cap then left half the desktop empty (owner, 21 Nov: "Why paragraph and title are having blank space?") |
| "What it is · how to read it" in plain sight on a wide screen, folded on a phone; "Show the table" stays folded | Folded everywhere |
| A bar chart with a long history shades its usual range and names it. Today's pages: the middle half of all months. New pages (user, 31 Dec 2026): 8 in 10 of all days or months, everywhere; "usual" alone is the middle one | No usual range on any bar chart |

## 2b. A restored or new section is built to the redesign's shape (S239, owner 28 Nov 2026)

Owner, 28 Nov: "Ensure you design it such a way that when it comes to page re-design (which is still pending) we have those
sections ready as per benchmark." So a section built now is not redone in the full-page redesign (S237); the redesign only
places it. Decided by benchmark (tipsheet.markets' valuation, breadth and flows pages, S237 G1-G3, G6), owner to confirm.
The owner's rules below each line stand over the benchmark.

1. **One function, its data in, its parts out.** `section_<name>(data) -> list` (Dashboard-style parts: HTML, `Chart`,
   `Cols`). It reads nothing global and assumes nothing about the section above or below it, so the redesign can move it.
   No data, no section: it returns `[]`, never an empty frame.
2. **A heading that answers, with the figure in it** ("The top 50 lead ranks 51-100 by 6.9 points"), sentence case. On
   Market, Indices and Sectors a short question kicker above it (G6). Colour on the figure and its sign only, never on the
   sentence (G2).
3. **History where we hold it: one line, its usual range shaded, the highest and lowest labelled** (G3), from
   `src/ui/record_line.py` (`facts`, `chart_spec`); the spec states its `"range"` (S193 H). Several series on one scale as
   one chart, not one chart each. A figure with no history (a 90-session correlation) stays a table.
4. **No tick strips in new work.** The owner's line bars (§4.2) stay where they are until he decides S240; a new chart
   is lines or plain bars.
5. **The detail folded under it:** "What it is · how to read it" and "Show the table" (`how()`), the table holding every
   figure the chart draws. A section the owner asked to be folded stays folded (Portfolio's correlations, 13 Oct).
6. **No source line** (owner, 20 Nov: "Let's not show source"; the S237 G4 lines were reverted on 28 Nov).
7. **On the list.** Each section has its row in `docs/PAGE_INVENTORY.md` and a requirement row with a marker in its
   page's `docs/<PAGE>_REQUIREMENTS.md`, so `section_diff.mjs` and the requirement check see it if it is dropped later.

## 3. Tables

| Rule | Why / source |
|---|---|
| One figure per cell; numbers right-aligned in IBM Plex Mono with tabular figures; headers right-aligned over numbers | Owner, 20 Nov: the size table is the model ("Clean tables like first image required everywhere") |
| No sentence fragments inside number cells; a note under the name in small muted text instead | Owner rejected the v6 signals table |
| Numbers and words follow the 8-rule sheet below ("Numbers and words, the 8 rules"): whole rupees for every price and moving average, returns to one decimal. Display only. Checked on every page at 412 and 1400 px by `scripts/number_format_audit.mjs` in CI | Owner, 22 Nov 2026 (S173) |
| Sentence case for headers and labels; capitals only for the small kicker over a section | Owner, 20 Nov: "Fonts, typography, capital letter etc required" |
| Group rows with a heading row (Strong · 69.8% · what it means), not with colour alone | v7 strong/weak table |
| Colour only the cell that carries the meaning (now, the value that crossed a line); past columns muted | v7 |
| Wide tables scroll inside their own box; the page never scrolls sideways | Phone check |
| A heading sits exactly over its column: right edge over numbers, centre over centred cells; a sort arrow goes before a number heading so the text keeps its edge; a cell that holds several figures (rank 3M · 1M · now) gives each its own fixed column under its own heading | Owner, 20 Nov, Portfolio ("headings and columns not aligned") |
| Row labels do not wrap: the label column is `nowrap`, number headings may wrap instead | Owner, 20 Nov ("This year, since start" took four lines at 412 px) |
| A bar track is at most about 340 px wide; on a phone the bar stays in the row, the column that the bar's mark already shows is hidden | Owner, 20 Nov ("Using full horizontal page is not a good idea") |
| An odd last tile in a two-across grid on a phone takes the full row, so no empty grey cell | Owner, 20 Nov ("lots of unnecessary white space") |

### 3a. Numbers and words, the 8 rules (owner-approved 22 Nov 2026, S173)

Names, units and rounding: `docs/GLOSSARY.md` (S193 item D, owner 23 Nov 2026) is the reference; where it is more specific than the rules below, it wins.

Owner, 22 Nov 2026: "price etc, Moving averages etc should be in round numbers, return only with Max one decimal
values like 11.1% not 11.11%"; the same day, whole rupees "including below ₹100", and the sheet below approved.

| # | Rule | Example | Where it is made | Checked |
|---|---|---|---|---|
| 1 | Whole rupees for every price and moving average, at any level; returns to at most one decimal | ₹2,906 · ₹70 · +11.1% | `formats.price`, `pct`, `pts`; `pxf`/`sg` in `static/dash_charts.js`; `fmts.price` in `lw_chart.py` | audit: a ₹ figure with decimals, a % with two or more |
| 2 | Large sums in crore as Indian readers say them: ₹38,000 Cr below a lakh crore, ₹1.22 lakh Cr above; an amount under a crore in lakh (₹34.1 lakh). Not raw rupees, not "₹1,22,000 Cr" (owner, 22 Nov 2026: those were "completely opposite to what I asked"). Exception: a table column headed "Market cap, Cr" keeps exact crore in one unit (₹2,97,404 · ₹1,840) so rows line up and compare (owner, 25 Nov 2026, S189 item 10); so do the Stock page's results columns ("Sales, Cr", "Net profit, Cr": 95,132 · 1,091), whose EPS keeps two decimals as reported (₹17.31; EPS is not a price) (owner, 25 Nov 2026, "Go ahead") | ₹1.22 lakh Cr · ₹34.1 lakh | `dashboard_home_view.cr`, `actions_page._lakh` | audit: a lakh or crore amount is a unit, not paise, so it is not flagged |
| 3 | Dates as "20 Nov 2026", or "20 Nov" in a tight column where the year is plain | 20 Nov 2026 | `formats.date`; the chart tables (`how`) pass every cell through it and keep a date on one line | audit: ISO, slashes, "Nov 20, 2026" |
| 4 | A true minus (U+2212) and an explicit + on changes | −4.2%, +13.9% | `formats.signed`; `fmts.num` on every chart axis | audit: a hyphen used as a minus (the + is not checkable from text) |
| 5 | "–" (en dash) for missing data, with the reason in a footnote | – | `formats.DASH` and every table's empty cell | audit: "nan"/"None" as a value, "—" alone in a cell |
| 6 | One word per thing: "sector", "pts", "50D/200D EMA", "Nifty Total Market" | above its 50D EMA | the glossary (S173 (a)) | audit: "DMA", "ppt", "percentage points", "50-day EMA", "Total Market" without "Nifty" |
| 7 | Footer "Data to <date> · <source>"; the source is the exchange, NSE (owner, 22 Nov: "Ok for NSE"), never the vendor or an internal path (owner, 20-21 Nov: "Let's not show source") | Data to 20 Nov 2026 · NSE | `formats.data_to`; the Backtest names "NSE's long price file" | audit: no such line (the Guide shows no data and is exempt), or a vendor named |
| 8 | Weights to one decimal; ranks and counts whole | 4.8% · #12 · 750 | `theme` weight formats | audit, as rule 1 (ranks and counts not checkable) |

Not covered, by decision: ratios (beta 1.02, P/B 3.17, Sharpe −0.14), correlations, index levels (196.4), bps,
chart-scale notes ("Each line is 0.25%") and statutory rates as the law writes them (stamp duty 0.015%).

**Display only.** Stored data, the CSV exports, the Kite basket (market orders, quantities from exact prices) and
every calculation keep exact values (`tests/test_number_formats.py`). One consequence, accepted with the rule: the
trade blotter's whole-rupee entry and exit no longer reproduce the return beside them (₹158 → ₹168 reads +6.3%; the
trade made +6.8%, from ₹157.65 and ₹168.40).

**Wording only, not a conflict of values:** "50-day EMA" and "50D EMA" are the same average (the same 50 sessions,
the same figure); `BACKTEST_REQUIREMENTS.md` (21 Nov) had asked for the long form in sentences, and rule 6 (22 Nov) asks
for one spelling everywhere, so every page now writes "50D EMA" and that row is updated to say so. `SCREENER_REQUIREMENTS.md` row 24 ("no source named") and rule 7
are both met by naming the exchange only.

## 4. Charts

### 4.1 Every chart

- **Values under the pointer.** A crosshair (or highlighted bar or row) and a
  readout of the date and every series' value, **above the plot**, for a mouse,
  a finger and the arrow keys alike; no floating box under the pointer repeats it
  (S193 H3). Vertical swipes still scroll (`touch-action: pan-y`). Line and bar
  charts step with the arrow keys; row charts (month, breadth by size, line-bar
  rows, the book by sector) take Tab row by row. At rest the readout shows the
  latest values ("Latest · 20 Nov 2026"), so a screenshot is complete. Exempt:
  sparklines and rank trails in a table, whose numbers sit beside them.
  (Owner, 20 Nov: "Tipsheet website charts you can touch / pointer and get values".)
- **A headline that says what it shows**, then the chart as evidence.
- **No end labels.** A chart's values sit in the readout over each pane and follow
  the pointer, so the lines use the whole width (owner, 20 Nov: "currently half of
  it is just to show the number"). A bar chart may name its last bar on the mark
  ("Oct", "Today"); that is a label on the bar, not a margin. A readout is one line
  where it fits. A month is named once on a date axis.
- **Faint grid**, axis numbers small and muted, the latest point emphasised. The
  chart kit draws a gradient area under the main series; the stock price is a
  line with no area.
- **Chart text is 12 px at least** (axis numbers, labels, chips), and every size is
  a step of `tokens.TYPE` (S193 I).
- **Folded under it:** "What it is · how to read it", and "Show the table".
- Light theme only (S193 G); colours from tokens only, one colour per series.
- **Two kits.** `static/dash_charts.js` (SVG in a frame, `src/ui/dash_charts.py`)
  draws every chart but one; Lightweight Charts (`src/ui/lw_chart.py`) draws the
  stock chart, where dragging pans and pinching zooms.
- Height: line charts follow their width (about a third) so a desktop chart is not
  a thin strip; the breadth panes, the bar charts and the stock panes have fixed
  heights; the sector leadership map is about half its width.
- A chart frame clips sideways (`overflow-x: clip`) and its chip rows wrap: a chip
  past the edge scrolled the whole frame sideways when tapped, leaving the table's
  rows looking blank (owner, 20 Nov).

**The range a chart opens on (S193 H; owner, 23 Nov 2026: "Go with your
recommendation on all", "12M").** The default follows the question, and each
time-range chart states it in its spec, `range: {default, why, chips}`, never by
the order of its chips:

| Why | Opens on | Charts |
|---|---|---|
| `lately`: how it has moved recently | 12M (labelled "12M", glossary 6) | breadth and the 200D EMA share (Dashboard, Market; chips 6M · 12M · 3Y); net new 52W highs each week (12M · 3Y); share above each average and new highs against new lows (3M · 6M · 12M); size indices against the Nifty 500; a sector against its NSE index; the stock chart (6M · 12M · 3Y); Dashboard's foreign flows each month |
| `record`: a book's, a rule's or an index's whole history | all of it | Portfolio's ₹100 since start and the book's lead by month; Backtest; a style against its parent; momentum's lead every month (the system's whole record, from Dec 2021 on the 750); Indices' Nifty 500 P/E (chips 3Y · 5Y · All) and each size index by calendar year |
| `fixed`: a stated exception, with its reason in `range.note` | as stated | **Market's Nifty 500 against its 10-month average opens on 3Y**: twelve monthly points against a ten-month average show almost no history of the line crossing it. **Portfolio's day by day opens on its last 20 sessions**, the window the "Last 20 sessions" tile counts; a year of daily bars is too thin to read, and the record is in the Since tile and the ₹100 chart |

- **One period picker, in the chart.** Range chips sit in the frame and redraw it in
  place; the data for the longest chip is sent once (the stock chart: three years,
  relative strength set to 100 again at the chosen range's start, and the heading's
  relative-strength words follow the chip). No Streamlit control picks a period.
- **Exception: Market's Chart settings** (average EMA or SMA, which averages, by
  index, the new-high window, % or count) stay Streamlit controls and rerun the
  page: each changes what is measured, not the dates shown, and sending every
  combination (2 averages × 5 periods, 3 windows × 2 forms) on each load would
  compute the breadth history some 16 times to save a rerun few readers make.
- **Checked:** `tests/test_s193_h_chart_ranges.py` (every spec states its range;
  lately is 12M, record is all, fixed says why) and `scripts/layout_audit.mjs`
  (a chart opening off its stated range, a chart with no readout at rest, or a
  Streamlit period picker fails the run).

### 4.2 Line bars (owner's "IIIIIIIII" chart, 20 Nov)

For a few values on one scale (returns this month, size against the market,
breadth by size):

- Straight vertical lines, **two colours only**: ink where filled, light grey
  (`--rule`) where empty. Owner, 20 Nov: "simple straight lines and all in two
  colours ... light gray for empty area and dark black for filled area".
- **Negatives must work** (owner, 20 Nov: "Yes it must be there"): a dark zero
  line; a fall fills leftward from it. Use one scale for every row and every
  period shown, so rows and months compare.
- Each line is a stated step (0.25% for monthly returns, 0.5 pt for gaps,
  2.5% for shares); say it on the chart. A month whose returns would need more
  than 65 lines at 0.25% (520 px at the 8 px pitch) takes 0.5%, then 1% or 2%
  (`dashboard_home_view._month_scale`; Nano Cap's November was 68 lines).
- The last line fills part of its height, so values less than a step apart
  still differ; the exact figure always sits at the end of the row.
- Markers in the same two colours: a small muted triangle for "a month ago",
  dashed lines for thresholds (40% / 60%).
- The number at the end of a row may carry the up/down colour; the lines do not.
- A fixed pitch, not stretched to the page: a 4 px line every 8 px on a
  computer, closer on a phone, the value right after the bar (owner, 20 Nov:
  "Look at the gaps in chart"). Lines evenly spaced with no extra gap: pick the step so a
  row holds 40 to 60 lines (owner, 20 Nov: "chart lines should be closer";
  2.5% steps looked sparse, 2% is right for a 0-100% share).
- Where earlier readings matter, show them as numbers beside the bar (3M ago,
  1M ago, now) rather than only on tap: everything visible.

### 4.3 Which chart for what

| Question | Chart |
|---|---|
| A few returns on one scale, this period | Line bars (4.2) |
| How a value moved over months or years | Line with area, crosshair, range chips in the chart; opens on 12M, or the full span for a record (4.1) |
| Two related series (index and breadth) | Two panes, one crosshair |
| Monthly flows or monthly leads | Bars from a zero line, up colour and down colour, the latest labelled, a threshold line where a test defines one |
| Industries' relative strength | RRG scatter, held industries filled and sized by holdings, quadrant lists beside |
| Composition of the book | Stacked bar or one mark per 1%, grouped by status |
| A rank over time | A three-point trail beside the numbers, the cut-off dashed |

## 5. Data checks before a figure ships

Each of these caught a real fault on the Dashboard. Run the relevant ones on
every page.

1. **Survivorship.** Any history over "the stocks" must count the members of
   each date, leavers included (`src/engine/pit_breadth.py`,
   `data/breadth_history.csv`). Today's members back in time made breadth
   look about 5 points broader and flipped two signal tests (S150, 20 Nov).
   A list that cannot be point-in-time is labelled ("size lists are NSE's as
   of today").
2. **Units.** A first EW-vs-market figure set a fraction beside a percent
   (20 Nov). There is one window return, `peer_index.window_return`: a
   fraction, or a percent when the call says `as_percent=True` (S264 C02-004);
   the Dashboard and the ETF check ask for the percent. Check the unit at
   every boundary.
3. **One source, one date.** Every index figure on a page ends on the same
   session from one source; the old strip mixed 18 and 19 Nov (S148). Drop
   rows for a session that has not closed (`session_is_complete`; Screener
   served a pre-open Nifty 50 dated 20 Nov at 08:20 IST).
4. **Same number as the owning page.** A figure shown on two pages comes from
   the same function with the same inputs: the Dashboard's book weights come
   from Portfolio's `build_portfolio_tracker` with Portfolio's clipping
   (34.4% vs 29.8% before, 20 Nov).
5. **The construction behind a comparison.** RRG and Sectors disagreed because
   one compared industries with the cap-weighted Nifty 500 and the other with
   an equal-weighted peer index; both now use the equal-weighted index of all
   ranked stocks (S147). RRG's 100 is the benchmark, not the cross-section
   average (JdK method).
6. **Test a signal before it is shown.** Rule fixed before looking: next-month
   lead differs by at least 1 point between on and off months, in the claimed
   direction, same sign in both halves (`src/engine/signal_tests.py`). Report
   n and say in-sample.
7. **A second, independent source.** Each momentum index is checked nightly
   against an ETF that tracks it (tolerance 1.5 pts); Screener's Nifty 500
   was checked against NSE's own close.
8. **Say what was not checked**, on the page where a reader needs it and in
   the PR.

## 6. Streamlit traps met on the Dashboard

- **The host's own marks lie over the bottom right of the window, on phone and computer:** 137 x 46 px for a
  visitor, 139 x 41 px for the owner ("Manage app"). Nothing to press and no words stand there where they cannot be scrolled away: fixed
  parts, sheets, the end of a page. One measure, `--mark` in `static/newlook/theme.css`; `scripts/newlook_check.mjs`
  looks in three browsers (user, 2 Jan 2027: "Button hidden", "Add check", S431).
- A `<style>` block whose CSS comment contains tag-shaped text (`<p>`) is
  dropped whole by DOMPurify; 119 KB of CSS vanished (19 Nov).
- The theme forces `h1`–`h6` font and colour with `!important`; page headings
  need `.dh .dh-h1 { ... !important }`.
- Style-only `st.html` goes to the event container; content renders through
  the Markdown chunk, which loads later.
- `app.py`'s code reloader needs view imports at the top, before
  `mark_loaded()`.
- `st.html` runs no script: interactive charts go in a frame. The Dashboard's
  charts are `src/ui/dash_charts.render(kind, spec)`: `st.iframe(height="content")`
  sizes to what it draws; the kit is one cached file, `static/dash_charts.js`,
  addressed by its hash. A page is then a list of HTML parts with charts between.
- `st.html`'s cleaner drops inline `<svg>`: draw small static marks as an
  `<img>` with a `data:image/svg+xml` source and the theme's colours written in
  (`tokens.resolve`); `var(--…)` does not work inside SVG attributes anyway.
- On touch, a lifted finger fires `pointerleave`: keep the reading instead of
  resetting, or a tap shows nothing.
- Cache keys must include the revision of any data file read inside the
  cached function (`_past_stamp()` for breadth history).
- `st.html`'s cleaner drops `<header>` (and everything in it); use a `<div>`
  (Portfolio, 20 Nov: the title, tiles and section links vanished).
- The CI check (`scripts/headless_smoke.py`) runs without a browser, so text a
  chart frame's script builds is invisible to it: pass every label a reader
  sees (column headers, filter names) in the spec from Python. The spec's JSON
  writes non-ASCII as `\uXXXX`; the check reads it back as text.
- A view switch that reruns the page (a segmented control) hides the other view
  from the checks and costs a reload; switch views inside one frame instead.

## 6a. One series, one definition (S154, 20 Nov)

- The book's value over time is `src/ui/book_series.py` on every page; never
  `record['equity_curve']` raw, which ends at the last month-end.
- A past rank is `dashboard_insights.rank_trails` (rank among stocks that pass
  the rule's filters on that date; "Out" when it fails one) on every page.
- Drawdown terms (`src/engine/portfolio_report.py`): below its peak, largest
  fall from a peak (with peak, low and recovery dates), worst day, worst
  month-end. Never "worst fall, daily".

## 7. Pages: done, and still to do

This table is of the pages visitors see today. Since 1 January 2027 a new look of all twelve pages is on `main` behind the switch
`NEW_LOOK`, off (S388, [PAGE_MOVES](PAGE_MOVES.md)); Configuration is not among them (S366).

Updated 22 Nov 2026 from `git log` and `docs/TODO.md` (S151, S174). A page is
done when it is built from an approved mock-up, its requirements list passes and
CI runs its layout audit (`v1-full-validation.yml`).

**S151 counts the data-heavy pages only** (owner, 22 Nov 2026: "Only data-heavy
pages count for S151"): the stock page, Watchlist and Backtest / Track record.
When the last of them merges, the data audits S163-S166 start. Backtest merged in
#593 (22 Nov), so the stock page and Watchlist are what is left. Configuration and
Guide follow later.

| Page | State | Requirements list | In CI's layout audit |
|---|---|---|---|
| Dashboard | Done 20 Nov (v8, #572, #573) | `DASHBOARD_REQUIREMENTS.md` | Yes |
| Portfolio | Done 20-21 Nov (#574) | `PORTFOLIO_REQUIREMENTS.md` | Yes |
| Actions | Done 21 Nov (#576, #580) | `ACTIONS_REQUIREMENTS.md` | Yes |
| Market (was Breadth; /market, /breadth redirects) | Done 21 Nov (#582, renamed #590, #592, #596) | `MARKET_REQUIREMENTS.md` | Yes |
| Sectors | Made over 21-22 Nov (#593): 13 owner decisions, NSE's sector indices mapped (`archive/SECTORS_INDEX_MAP_PROPOSAL.md`), leadership map kept; first pass #583 | `SECTORS_REQUIREMENTS.md` | Yes |
| Screener | Done 21 Nov (#584) | `SCREENER_REQUIREMENTS.md` | Yes |
| Indices | New page, done 21 Nov (#587) | `INDICES_REQUIREMENTS.md` | Yes |
| RRG | Removed 21 Nov (#587, S169); `/rrg` is not redirected (owner: "not required") | `archive/RRG_REQUIREMENTS.md`, kept as history | — |
| **Stock page** | Mock-up v1 (artifact `KXDKW9mkJUVJWANSzAS3gH`) reviewed 22 Nov: keep today's price chart with its relative-strength pane, and its readout must not jump on hover; v2 to follow. Prices checked against NSE and BSE (S182) | `STOCK_REQUIREMENTS.md` | No |
| **Watchlist** | **Built 22 Nov** from mock-up v1 (owner: "Watchlist approved"; artifact `3FST6Ls42b3u8kTHF8RbSt`; S182) | `WATCHLIST_REQUIREMENTS.md` | Yes |
| Backtest | Made over 21-22 Nov (#593): 7 owner decisions, mock-up v1 approved; the track record is on Portfolio | `BACKTEST_REQUIREMENTS.md` | Yes |
| Configuration | Not started | to write | No |
| Guide | Not started; must lose every mention of RRG and Breadth as a page name | to write | No |
| Every page's index strip | One source, one date (S148) | — | — |

## 8. The audit before a mock-up or page is shared

Owner, 20 Nov: "Ensure to have colours, text, typography, formatting etc
audited first before you share it with me." Run it in a browser
(the Dashboard used a Playwright script over the rendered page):

- **Fonts by role:** headings Source Serif 4; text IBM Plex Sans; every figure
  in a table, tile or readout IBM Plex Mono with tabular figures.
- **Signs:** a minus is U+2212, never a hyphen (axis labels included); a gain
  carries "+".
- **Units:** "crore" in headlines and sentences, "Cr" in tiles, tables and
  notes; "pts" for points; % with no space.
- **Case:** sentence case everywhere; capitals only in the small kicker over a
  section, and in tickers.
- **Headlines:** each a full sentence ending in a full stop.
- **Colours:** text uses only the theme's ink, secondary, muted, up, down and
  caution; count them. Caution and down must be told apart in both themes:
  #B54708 and #A4441A are too alike, so caution becomes #9E6300 with the new
  Backtest page (user, 28 Dec 2026), seen in a preview first. Colour alone never
  says it: the two still look alike to a red-green colour-blind reader.
- **One name, one thing:** the same quadrant word in the same colour in table,
  badge, list and chart (Leading and Improving blue, Weakening amber,
  Lagging rust).
- **White space** (owner, 20 Nov: "Check for any extra white space"): measure it in
  the running app, not by eye. No empty band of 40 px or more between blocks;
  side-by-side columns end within about 100 px of each other (move a list or a
  note across, or put the overflow below, two across); a chart frame no taller
  than what it draws (a browser frame is at least 150 px, so give a short chart
  a key line rather than empty space); stacked columns on a phone use the
  medium gap, not the large one. The Dashboard's measurements: 678 px under the
  rotation chart and 300 px under the typical-stock table, both fixed.
- **Layout:** no sideways scroll at 390 px; nothing clipped; labels that do not
  fit are hidden and named on tap; light and dark both looked at.
- **Measured, not looked at** (owner, 20 Nov, on the built Portfolio: "Why doesn't
  your audit capture such issues?"). The requirements check and the smoke test read
  text, so headings off their columns, a 692 px bar track and a chart drawn on 202 of
  360 px all passed. `scripts/layout_audit.mjs <url> 412,1400 [--open]` measures
  where text and marks are drawn, in the page and in every chart frame, and fails on:
  a heading not over its column (right edge over right-aligned numbers, left edge
  over text, centre over centred cells); figures set left; a row label wrapping to
  three lines; a chart whose marks use under 80% of its width, or whose readout
  takes over a quarter of the frame; a bar track wider than 520 px; a frame 24 px
  taller than its drawing; an empty band of 48 px; anything wider than the screen.
  CI runs it on every page marked "Yes" in section 7 (`v1-full-validation.yml`), and each
  page's requirements list: Dashboard and Portfolio through `scripts/headless_smoke.py`,
  the others through `scripts/check_dashboard_requirements.mjs`.
