# UI architecture: the tab problem, and whether to rewrite

**Date:** 2026-09-11
**Status:** Stage 1 executed 2026-09-11 — see §6. What ships today: §11 (21 Nov 2026)
**Question put by the owner:** *"Shouldn't we re-write the complete code from
blank? Current one doesn't even have real tabs, everything in one container is
a bad thing."*

---

## 1. The observation is correct, and it is now measured

The app does use real `st.tabs` (`app.py:454`, eleven tabs). The problem is not
that the tabs are fake — it is that **`st.tabs` executes every tab body on every
run.** Streamlit builds all eleven, sends them all to the browser, and the
browser shows one. That is Streamlit's documented behaviour, not a defect in
this app, but the consequences here are real and were measured rather than
assumed:

| Measurement | Value | How |
|---|---|---|
| Python per interaction | **~1.0 s** (lower bound) | `AppTest` warm rerun of `app.py`, best of 3, charts stubbed locally — production does the real rendering and will be slower |
| Cold start | ~15.6 s local / **22.0 s** production | local `AppTest`; production QA run 297 |
| Widgets coexisting in one DOM | 8 sliders, 18 buttons, 13 selectboxes (local); **14 sliders** (production) | `AppTest`; production QA run 295 read RRG, Portfolio, Backtest and Configuration sliders in a single frame |

That last row is not a curiosity. It is how the Configuration defect was finally
diagnosed: the Backtest tab's `1M (21D)` slider and the Configuration tab's `1M`
slider were readable in the *same frame*, one correct and one at its minimum,
which is what isolated the cause to the missing explicit `value=`.

**The documented remedy is `st.navigation` + `st.Page`**, where only the active
page's script executes. Available since Streamlit 1.36; this app is pinned to
1.63.0, so it is available today.

---

## 2. What a blank rewrite would actually cost

The instinct is right that the *shell* is wrong. The risk is in the word
*complete*.

```
src/engine    4,338 lines   ← verified; this is where the money is
src/loaders   1,983 lines   ← verified
src/core        732 lines   ← verified
                -----
              7,053 lines of engine, under 794 tests

src/ui       10,351 lines   ← where the architectural problem lives
app.py          530 lines   ← where the architectural problem lives
                ------
             10,881 lines of presentation
```

The engine is not merely "code that works". It carries properties that were
*established by adversarial verification* and that a blank rewrite would have to
re-earn from zero, with real money riding on the interval:

- **Screener/backtester parity.** 0 of 3,000 symbol-horizons differ on the real
  tape — down from 750 of 750 before the engines were unified.
- **Causality.** Scrambling future returns leaves holdings bit-identical, which
  is the test that the engine cannot see forward.
- **Corrected statistics.** Period-scale Sharpe, Lo (2002) standard error
  (checked against a 20,000-trial Monte Carlo after the first attempt understated
  it ~9×), Sortino from target semideviation, one turnover definition.
- **Cap projection.** Headroom redistribution with joint feasibility
  `Σ min(sector_cap, nᵢ·stock_cap)`, and the relaxation reported rather than
  silently applied.
- **Dozens of smaller invariants**: calendar-month anchoring, the 5-session
  anchor staleness limit, breadth denominators over *observed* stocks, DUMMY
  row filtering, point-in-time membership.

Every one of those is a line that looks arbitrary until you know which defect it
answers. A blank rewrite discards the answers and keeps only the questions. The
2026-09-10 audit found and fixed dozens of defects in this engine; a rewrite
starts that clock again.

There is a second, sharper reason. Of the defects repaired during that audit, a
significant number were **introduced by the repairs themselves** — a breadth fix
that crashed its caller, a cap fix that made the weighting selector inert, a
config repair that crashed the tab when all five weights hit zero. Those were
caught only because a large test suite and a production probe already existed.
A blank rewrite means writing that volume of new code *without* the suite that
catches this class of mistake, because the suite is written against the code
being discarded.

---

## 3. Recommendation: rewrite the shell, keep the engine

Do not rewrite from blank. Split the work along the line that already exists:

**Keep, untouched:** `src/engine/`, `src/loaders/`, `src/core/`. These have
nothing to do with the tab problem. Not one line of the eager-rendering issue
lives there.

**Rewrite, in stages:** `app.py` and `src/ui/`.

### Stage 1 — the shell (small, bounded, high value)

Replace `st.tabs` with `st.navigation`/`st.Page`. The change is concentrated:
`app.py:454` plus eleven `with tab_x:` blocks, roughly 80 lines of structure.
Shared data loading stays where it is — with `st.navigation` the main script
runs first, then the selected page — so the pipeline and caching are unaffected.

Expected effect: only the active page's Python executes, so a click costs one
page instead of eleven; and each page's widgets stop sharing a DOM with every
other page's.

Verification already available: the full suite, plus **V1 Production QA**, which
walks all eleven tabs on eight viewports and reads the Configuration panel's
actual values off the live site.

### Stage 2 — one page at a time

With the shell lazy, each view can be rewritten independently and shipped
independently, each one green against the existing tests and the production
probe before the next begins. `src/ui/theme.py` (~2,000 lines of hand-built HTML
table rendering) is the strongest candidate to go first or to be replaced by
`st.dataframe` + `column_config` wherever per-cell colouring is not actually
needed.

### What "from blank" should mean, if it means anything

If the intent is *"stop copying the old UI code"*, that is right and Stage 2 is
exactly that: write each page fresh against the engine's public functions, with
the old view open only as a specification of what the page must show. What
should **not** be rewritten from blank is the engine underneath it.

---

## 4. Why not simply revert the Configuration tab instead

Considered and rejected on evidence. Before `4622d93` (3 Sept) the Configuration
tab was one flat page of `st.divider()` sections, so every widget rendered on
every run and nothing was ever evicted — which is why the sliders worked then.
Reverting would fix the symptom.

It is unnecessary now: production QA run 297 reads the live panel as
`weights={1M: 0.1, 3M: 0.3, 6M: 0.3, 9M: 0.2, 12M: 0.1}` agreeing with its own
pill, with `no failures`. The explicit-value plus mirror-key fix in
`src/ui/widget_state.py` addresses the cause rather than the trigger, and it
protects every other conditionally-rendered widget in the app, not just these
five. The flat-layout revert remains the fallback if this recurs.

Note also that switching the sliders to `st.number_input` would **not** have
helped: `number_input` uses the same session-state mechanism and fails the same
way without an explicit value. The widget type was never the axis that mattered.

---

## 5. Order of work, if approved

1. Stage 1 shell migration to `st.navigation`/`st.Page`, engine untouched.
2. Re-measure per-interaction cost the same way §1 did, and record the result
   here. If it does not improve materially, stop and re-diagnose rather than
   continuing to Stage 2 on faith.
3. Stage 2, page by page, each shipped and verified before the next.

Nothing in Stage 1 or 2 changes a number the app reports. If any stage changes a
reported figure, that is a defect in the migration, and the parity tests should
catch it.


---

## 6. Stage 1 result (2026-09-11)

`app.py` migrated from `st.tabs` to `st.navigation(position="top")` with eleven
`st.Page` entries. No file under `src/engine/`, `src/loaders/` or `src/core/`
was touched.

### Measured, the same way as §1

| | before | after | |
|---|---|---|---|
| Warm rerun | 0.97 s | **0.43 s** | −56% |
| Cold start (local) | 15.57 s | **12.80 s** | −18% |
| Sliders in the DOM | 8 | **0** | Screener has none of its own |
| Buttons in the DOM | 18 | **2** | |
| Selectboxes in the DOM | 13 | **2** | |

The §5 gate — *"if it does not improve materially, stop and re-diagnose rather
than continuing to Stage 2 on faith"* — is met.

The measurement was checked for the failure mode that would fake it: a run that
renders nothing is also fast. The default page genuinely executes under
`AppTest` — the Screener's search box, its `Sort By` selectbox and its
"Show all 750" button are all present in the measured run.

### What had to change with it, and why

**Every keyed widget now needs an explicit value.** With `st.tabs` all eleven
bodies rendered every run, so no widget was ever evicted and the missing-value
defect could only bite the Configuration tab, whose left-nav already rendered
on demand. Under `st.navigation`, leaving a page evicts everything on it — the
migration turns a one-tab hazard into an app-wide one. An AST audit of all 60
keyed widgets in `src/ui` found exactly two without one:

- `cfg_nav_section` (Configuration's left-nav) — would have returned the reader
  to *Data & Sync* on every visit;
- `rank_sort_by` (Screener sort order) — would have silently reverted to
  *Rank*.

Both now resolve an explicit index through the mirror.
`tests/test_config_sliders_carry_explicit_values.py` guards the engine-bound
set.

**Both QA probes had to learn the new DOM.** `role="tab"` no longer exists;
`st.navigation(position="top")` renders `stTopNavLink`, and collapses whatever
does not fit into `stTopNavSection` → `stTopNavPopover` →
`stTopNavDropdownLink`. Eleven pages do not fit a 360px phone, so **the
dropdown is the normal path on every mobile viewport**, not an edge case — a
probe that only clicked visible links would have reported eight of eleven pages
missing on mobile. Readiness also stopped meaning "stTabs exists" and now means
"the app's nav rendered", whichever primitive draws it.

Both probes drive this through one module, `scripts/_streamlit_nav.py`, rather
than a copy each. That is not tidiness: production QA once spent from 20 Aug
onward reporting the app broken over a deleted "Multi-Strategy" tab because
only one of two places was updated.
`tests/test_qa_probes_share_one_navigator.py` keeps them on it.

### Known visual change

`position="top"` renders the navigation in the app chrome, above the header KPI
bar — previously the tab strip sat below it. The KPI bar and signal alerts now
appear under the nav on every page, which is also what makes them global
context rather than Screener decoration.

### Not yet done

Stage 2 — rewriting the views themselves, page by page, each shipped and
verified before the next. `src/ui/theme.py` (~2,000 lines of hand-built HTML
table rendering) remains the strongest first candidate.


## 7. Production rerun work after the navigation migration

**Verified 2026-09-23.** After the `st.navigation`/page migration, the remaining repeated-work path was traced to two non-cached operations: canonical precomputed-ranking contract validation and Screener price-frame shaping. Streamlit still reruns the script on interaction, so caching the expensive source loads did not by itself guarantee that all equivalent validation/shaping work disappeared.

The production fix uses:

- contract validation memoized from the complete published + expected ranking contract;
- Screener-frame shaping memoized from the immutable R2 revision SHA;
- process-level change detection for the source-selection and precomputed-acceptance logs.

The cache keys deliberately preserve correctness. A changed ranking contract invalidates contract validation; a new immutable R2 revision invalidates Screener shaping. The R2 one-hour legacy HTTPS freshness boundary remains intact where that fallback path is used.

CI verification passed for both the full V1 validation and the focused R2 Streamlit read-path gate. The first live deployment after merge loaded the 750-row canonical ranking and logged one precomputed acceptance with engine skipped, confirming that the optimization did not alter the ranking path.

**Important:** engine skipped means the runtime momentum/ranking calculation was intentionally bypassed because the already-published canonical ranking passed its contract checks. It does not mean ranking was skipped or that the application is operating without a ranking.


## 8. Navigation (2026-09-25; superseded, see §11)

§6 describes `st.navigation(position="top")` and the `stTopNav*` DOM. That is
no longer what ships. The app now uses:

- `st.navigation(_PAGES, position="hidden")`, so Streamlit draws no navigation of
  its own. The header it would draw in is hidden by the theme.
- a ☰ `st.popover` in the custom header (`components.render_header_kpi_bar`),
  holding one `st.page_link` per page in three groups: Research, Monitoring and
  System.

The popover's key includes the active page (`app_nav_menu_<url_path>`).
Streamlit keeps a keyed popover open across the reruns its own contents
trigger, and choosing a page is one of them. So with a fixed key, the menu
stayed open on desktop over the page just chosen. Production QA now fails if
that happens (`menu_open_after_nav`). The theme styles the menu by the key
prefix, `[class*="st-key-app_nav_menu_"]`.

The QA probes still accept every navigation shape (`scripts/_streamlit_nav.py`).
`missing_pages` now reports a page that is absent from an opened menu. It used
to return nothing whenever the ☰ button existed.

*21 Nov 2026:* the three groups and the "☰ on every screen" rule are gone; §11
has the menu and top bar as they are now.



## 9. UI kit v2 (2026-10-01)

An additive pass on the shared kit; no key, query parameter, formula or
navigation contract changed.

- **Tokens** (`:root` in `src/ui/theme.py`): type steps `--fs-*`, radii `--r-*`,
  depth `--sh-*`, spacing `--sp-*`, plus the caution/accent tints. New CSS lives
  in one `UI kit v2` block after the Command Bar marker, outside every block
  `tests/test_redesign_legibility.py` slices.
- **`src/ui/page_kit.py`**: `pct` (display-only formatting),
  `callout` (escaped, tone-tinted, replaces inline-hex blocks), `badge`,
  `toolbar`, `df_card` with `col_pct` / `col_rupee` / `col_num` / `col_rank`
  `column_config` helpers. No `LinkColumn` for stocks: it opens a new tab, and
  `tests/test_stock_links_open_in_place.py` requires in-place links.
- **Pickers**: short fixed option sets are now `st.segmented_control` with
  `required=True`, a `default` and an `or <default>` read (Breadth period and
  high/low window, RRG timeframe, Qualified top-N, Sectors rank-by). Long or
  data-dependent lists stay selectboxes; the Configuration system radio stays a
  radio (its captions and rerun protocol, and the production QA probe).
- **Dialogs** (`@st.dialog`, module level, read-only content only): Configuration's
  "Index files on disk" and "All sessions, by date". A dialog's widgets are
  discarded when it closes, so nothing keyed or engine-bound belongs in one. The
  Stock page "Data checks" expander and the Actions "Buy candidates" expander
  stay expanders: a test reads the former by label and the latter embeds keyed
  widgets.
- **Backtest sweep**: the result is not a dialog, because it exists only on the
  run where "Run sweep" returned True. Holdout detail is a tab beside the main
  table instead of a nested expander.
- **Fixed on the way**: `page_kit.growth_chart` was removed by the equity-chart
  commit while the Backtest and Track Record pages still called it, so both
  raised `AttributeError`; `tests/test_ui_kit_v2.py` fails if any `kit.<name>`
  the UI calls is missing. (`Metric`, `metric_tile`, `metric_row`,
  `equity_chart` and `growth_chart` were removed later, unused: S212, owner,
  26 Nov 2026.)

### 9.1 Second pass: grids and drill-downs

- **Grid view** (`rank_table_style`, `portfolio_book_style`, both default
  "Table"): the Screener and the Portfolio's current book can be drawn as an
  `st.dataframe` with `kit.stock_grid_config` (rupee and percent formats, a bar
  for Score and for Portfolio weight, checkboxes for the filters, an external
  TradingView `LinkColumn`). The HTML tables stay the default: they carry the
  12-month paths, the phone list, sign colouring and the tests that pin them.
- **Row pick**: ticking a row in the Screener grid opens that stock in place
  (`st.query_params["stock"]`, exactly as the search box does); a fresh grid
  key (`_rank_grid_n`) follows each pick so coming back does not reopen it.
  In the Portfolio grid it opens the `_holding_dialog` ticket once per pick
  (`_pf_book_seen`).
- **Stock page**: `Factsheet` (tabs: returns and risk, trend and levels, data
  quality), `All N stocks in <industry>` and an external `Chart` button. The
  Data-checks expander stays an expander (a test reads it by label).
- **Pickers**: Screener sort and the Configuration system choice are segmented
  controls with the same keys; `rank_sort_by` still resolves through the
  `rank_sort_by_idx` mirror, `cfg_system_radio` keeps the `chosen != current`
  rerun protocol, and its per-option captions became one caption under the
  control.

---

## 7. October 2026 overhaul: where things lived then (charts and pages superseded, see §11)

- **Tables.** `src/ui/screener_table.py` draws every stock table in the Screener from one column registry; Full Quant is the master and Executive/Core are its columns hidden. `render_saas_table` (theme.py) is the generic table for everything else and shares its type scale.
- **Charts.** Time series use TradingView Lightweight Charts (`src/ui/lw_chart.py`; the library is served from `static/lightweight-charts.standalone.production.js` with a pinned CDN copy as fallback): stacked synced panes, crosshair, legend with every value, candlesticks and volume; Breadth, Portfolio, Backtest and the stock page (`src/ui/stock_chart.py`) all used it then. The rest (the Relative Rotation Graph, the holdings correlation heatmap, Sectors' leadership map) used Highcharts; all three are gone, and Highcharts with them (S212, 23 Nov 2026).
- **Type.** One UI family (Geist) and Geist Mono for numbers; no per-view font stacks.
- **Pages.** Portfolio owns the model portfolio's live book and its record (the Track Record page is gone; `/track-record` redirects). `record_run` lives in `src/engine/model_record.py`.
- **Method.** Every UI change is checked on the running app, before and after, at desktop and phone width (Playwright against `streamlit run app.py`), not only by tests.

---

## 10. The four table implementations (plan, 10 Nov 2026; first step done 11 Nov)

S112 left this: the four tables are aligned on header and row style but are
still four files. This section is the survey that work starts from, and the
plan for adopting one renderer. **Step 1 of the order below is done** (11 Nov,
renderer #4's `db-fig` figure tables); everything else below is still the
survey as written on 10 Nov, with the corrections marked.

### Where each one lives

| # | Renderer | File | Drawn by | Used on |
|---|---|---|---|---|
| 1 | `table_html` / `render_screener_table` | `src/ui/screener_table.py` (641 lines) | `st.iframe`, through `tokens.resolve()` | The Screener grid, and the stock page's peers |
| 2 | `render_saas_table` | `src/ui/theme.py` (from line 2160) | **`st.iframe`, through `tokens.resolve()`** (the 10 Nov survey said `st.html`, on the page — wrong; it has always ended `st.iframe(resolve(...))`, and it returns `None`, not markup) | Backtest (monthly, closed trades, tradebook), Breadth, Portfolio (holdings, trades, rebalances), Track Record (2), Configuration (3) |
| 3 | `_render_yearly_summary`, `_render_calendar_returns` | `src/ui/components.py` (lines 132-282) | `st.html`, on the page | The calendar returns and yearly summary, on Portfolio and Track Record |
| 4 | Hand-built `<table>` blocks | ~~`src/ui/views/dashboard_view.py`, `src/ui/views/dashboard_panels.py`~~ (deleted 21 Nov 2026 with `theme.figure_table_html`, TODO S179: nothing live called them), `src/ui/views/market_questions_view.py` (plain `<table>`, `qp-heat`, and one `rowspan="2"` grouped header at line 394) | a string a card embeds, drawn with the page | The Dashboard's panels, Sectors and Breadth's question cards |

(`render_master_screener_table`, named in older notes and in
`tests/test_table_html_escaping.py`'s docstring, no longer exists: it is
`screener_table.table_html`.)

Two further corrections to the 10 Nov survey, found on 11 Nov by reading the
code rather than the notes:

- **`db-fig` was never in `market_questions_view`.** Its tables are plain
  `<table>` blocks styled by the question-card CSS; `db-fig` is only in the two
  Dashboard files. The "figure tables among them" the order below names are
  therefore two tables, not four.
- **#2 sorts.** Item 4 below says header-click sorting is "#1 only". It is not:
  `render_saas_table` ships a `DOMContentLoaded` sort script over
  `tr.screener-row`. So does #1. Only #3 and #4 do not sort.

### What a shared renderer would have to support

Taken from what the four actually do today, not from what a table "should"
have. Anything on this list that the shared renderer cannot do is a page that
cannot adopt it.

1. **Two drawing modes.** #1 is a whole HTML document in an iframe; #2-#4 are
   fragments on the page. That is the central constraint: an iframe sees none
   of the page's CSS variables, so its markup must have the theme written into
   it by `tokens.resolve()`, while a fragment must NOT (it would then stop
   following a theme change). A shared renderer needs both and must be told
   which.
2. **A column registry with hidden columns** (#1): Full Quant is the master
   set and Executive/Core are the same table with columns hidden, plus a
   separate phone set (`rank`, `stock`, `spark`, `price`) and the "more
   columns →" edge marker while any are off the edge.
3. **Grouped header rows** (#1 only): a `colspan` band above the column
   headers, one of which pins.
4. **Header-click sorting** (#1 only): the arrow state (`↑ ↓ ↕`), per-type
   first-click direction (a figure opens largest first, a rank ascending), and
   the keyboard path.
5. **Paging in the markup** (#1 only): the first N rows shown, the rest
   hidden by CSS and revealed by a Streamlit button that redraws the frame at
   full height. Every row stays in the table so a header sort ranks all of
   them.
6. **A row-header column** (#3): the series name is a `<th scope="row">`, not
   a cell, and the table scrolls sideways inside `cr-scroll`.
7. **Cell renderers**: sparkline images (#1), the price cell, the "% below a
   peak" cell that is never coloured and says "New high" at the peak, tone
   classes from the value's sign (#2, #4), a title attribute carrying the peak
   date, and `🟢`-style status glyphs.
8. **Column alignment by name** (#2 keys it off words in the header —
   `RANK`, `DELTA`, `SYMBOL` …; #1 keys it off the registry's declared type).
   These two disagree today; a shared renderer must pick one and the other's
   pages must not move. **Measured on 11 Nov** — see "The alignment
   disagreement, measured" below. The answer for `db-fig` was: declare it.
9. **Escaping of every third-party cell and header**, which
   `tests/test_table_html_escaping.py` already pins for #1 and #2.
10. **A height contract**: #2 takes `max_height` and otherwise computes
    `min(600, rows × 44 + 48)`; #1 is full height or paged. A shared default
    would change the height of a table on some page.

### Which could adopt it first

**#4, the hand-built blocks, and only the two-and-three-column figure tables
among them** (`db-fig` on the Dashboard and its panels). They are the
smallest, they have no sorting, paging, grouping or row headers, and their
only cell logic is a tone class from the sign. They are also the ones most
likely to drift, because each is a format string inside the view that draws it.
(The 10 Nov text also named the question cards in `market_questions_view`
here; they are not `db-fig`, see the corrections above.)

The order after that, easiest to hardest:

1. **[x] 11 Nov** — #4's figure tables → one renderer,
   `theme.figure_table_html`, the **fragment mode** the plan asked for: it
   takes a per-cell tone and a DECLARED per-column side, and it returns markup
   for a card to embed. The two format strings in `dashboard_view.book_risk_html`
   and `dashboard_panels.long_only_html` are gone; the output is byte-for-byte
   what shipped, pinned then by `tests/test_figure_tables_shared.py` (the renderer, `db-fig` and that test are no longer in the code, checked 2 Dec 2026).

   **21 Nov 2026**: both callers were in the old Dashboard, unreachable since 20 Nov,
   so `figure_table_html` and its test were deleted with it (TODO S179). The design
   notes below stand for whoever builds the next fragment renderer.

   They were **not** routed through `render_saas_table` itself, and this is
   where the 10 Nov plan was wrong about what that would cost. `render_saas_table`
   is not a fragment renderer: it builds a whole `<!DOCTYPE html>` document,
   writes the theme into it with `resolve()`, and ends in `st.iframe` returning
   `None`. These two tables are **strings a card embeds**, inside
   `<div class="db-mh">` and beside a lede, a sparkline and footnotes; there is
   nothing for an iframe to be put in. Beyond that, `render_saas_table` takes
   raw values and formats them, while these views hand over display strings
   they have already computed (`16.9%`, `0.03 days`, `+15.7`), so routing them
   through it changes the figures, not only the pixels (measured below). And
   its stylesheet is a different table: 40px rows against ~29, a scroll wrapper
   with a top rule and a 600px cap, a sticky header with a pointer cursor and a
   hover highlight, monospace in every right-aligned cell. Under S112's "no
   pixel and no figure may change" none of that is available. The honest shape
   of the consolidation is therefore **two modes, not one function**: an iframe
   mode (#1, #2) and a fragment mode (#3, #4), sharing the alignment contract
   and the escaping rather than the markup.
2. #3, the calendar table → the next adoption, and the first real test of the
   fragment mode. Checked on 11 Nov, it needs five things
   `theme.figure_table_html` does not have yet:
   - the **row-header column** (item 6): the series name is
     `<th scope="row" class="cr-series strategy">`, not a first `<td>`, and its
     class varies by series;
   - the **`cr-scroll` sideways wrapper** around each table, and the
     `min-width:980px` that makes it scroll;
   - a **cell class that is not just a tone**: `cr-value positive` where
     `db-fig` has bare `up`, plus a second class `cr-summary` on the six
     summary columns, which is a **background** (`var(--c-subtle)`) and a left
     rule, not a colour;
   - a different **empty cell** (`<td class="cr-empty">—</td>`), where
     `db-fig` leaves the cell empty;
   - **one table per year** inside a `<section class="cr-year">` with its own
     kicker and heading, so the renderer draws a group of tables, not one.

   `_render_yearly_summary` and `_render_calendar_returns` are ~150 lines and
   also **call `st.html` themselves** (they return `None`, like #1 and #2), so
   the adoption has to split building the markup from drawing it, exactly as
   step 1 did. They run on Portfolio and Track Record, so the before/after
   proof has to cover both pages.
3. #4's `qp-heat` and `db-size` grids → these are heat grids, not tables of
   figures; decide whether they are a table at all before moving them.
4. **#1 last, or never.** The Screener grid is the one table with paging,
   grouped headers and a phone column set, and it is the page the site is
   mostly about. Folding it in means teaching the shared renderer every feature
   above; the honest outcome may be that #1 stays its own file and the other
   three become one.

### The alignment disagreement, measured (11 Nov 2026)

Item 8's trap is real, and it is worse than "a column may move": the inference
reads the *words in the header*, and the `db-fig` headings are prose ("Now",
"Points"), not the SCREAMING column keys `render_saas_table` was written for.
Measured by calling `render_saas_table` on the two tables' own columns with
`st.iframe` captured, against what the `.db-fig` stylesheet gives today (first
column left, every other column right):

| Table | Column | Today | `render_saas_table` would give | |
|---|---|---|---|---|
| book risk | `The book` | left | left (not numeric → `th-left`) | same |
| book risk | `Now` | right | **left** — no header word matches, and the column is not all-percent because of `0.03 days` | **moves** |
| book risk | `Nifty 500` | right | right — by luck: the blanks are dropped and `12.4%`/`−9.1%` sniff as a percent column | same |
| momentum health | `Last 12 months` | left | left — by luck: `MONTH` is in the left-word list | same |
| momentum health | `Points` (strings) | right | **left** — no header word, no `%`, not numeric | **moves** |
| momentum health | `Points` (floats) | right | right | same |

Two of five columns change side, and three of the six "same" answers are
accidents of a substring match or a sniff. The cells are worse than the
headings:

- `Slowest exit, MBAPL` → `0.03 days` lands `td-left` while `16.9%` above it
  lands `td-right`: one column, two sides.
- The empty cells in `Nifty 500` become `<td class="td-center text-muted">—</td>`
  — a centred em dash where the site shows nothing.
- `Points` as floats reformats `+15.7` to `15.70`: the sign goes and a second
  decimal arrives.
- The tone classes change meaning: `up`/`down`/`mid` (colour only) become
  `ret-pos`/`ret-neg` (colour **and** weight 600) or are dropped.

So the shared renderer must not infer. `theme.figure_table_html` takes `align`
and defaults it to what the stylesheet already gives, so a column that keeps
its side carries no markup of its own (that is why the output is byte-identical)
and a column that departs gets an inline `text-align`, the idiom the question
cards already use. When #3 and #1 come in, the declared side is the contract to
extend; the header-word list in `render_saas_table` is the thing to retire.

### How we would know it had not broken anything

Each step: render the page before and after at desktop and phone width and
compare the markup of the table only; the cell text must be byte-identical and
the computed row height, alignment and colour of every cell unchanged.

Step 1 was proved that way, twice over (11 Nov):

- **All eleven pages through `AppTest`**, every element's markup dumped at HEAD
  and after the change: byte-identical on all eleven once the hidden
  `umiya-startup-metrics` div is elided (it carries a pid and an uptime). The
  Dashboard dump is 131,518 bytes, sha256 `a489eab22dd40296` both sides; the
  Screener's 2,151,118 bytes, `62626027ef24cd9f` both sides.
- **The Dashboard in Chromium at 1400px and at 390px**, before and after, on
  port 8649: the visible text is identical at both widths, and the capture does
  contain the figure tables ("The book", "Volatility, a year", "Last 12
  months", "Points", "Slowest exit"), so the comparison is not passing on an
  empty page.

The consolidation does **not** remove lines on net: the two views lose 4 lines
of markup-building (+6 of comment), and `theme.py` gains 76, of which 42 are
the comment and docstring that record this section's findings at the code.
What it removes is the second implementation — a `<table class="db-fig">`
format string could not be written in a view without that test failing;
the test (`tests/test_figure_tables_shared.py`) and the renderer are no longer in the code (checked 2 Dec 2026).

---

## 11. Where things stand (21 Nov 2026)

Read from `app.py`, `src/ui/components.py`, `src/ui/theme.py` and the CI workflow
on 21 Nov 2026, after the redesign of every main page (S151, #572 to #596).

### Pages and addresses

Eleven pages, in `app.py` `_PAGES`, in this order: Dashboard (`/`), Actions,
Screener, Portfolio, Market (`/market`), Indices, Sectors, Watchlist, Backtest,
Configuration, Guide. `tests/test_qa_tab_list_matches_the_app.py` pins the titles.

- **Market** is the old Breadth page. Its menu name and kicker read "Market"
  (#590, #592); its address moved from `/breadth` to `/market` (#596). The view
  is `src/ui/views/market_view.py` (renamed from `breadth_view.py` in #599) with
  `market_questions_view.py`.
- **Indices** is new (#587): `src/ui/views/indices_view.py` on
  `src/engine/indices_page.py`, reading `data/nse_indices_history.parquet` and
  `data/nse_indices_recent.csv` through `src/ui/indices_data.py`.
- **RRG is removed** (S169, #587): `rrg_view.py` and `compute_rrg_data` are gone.
  `/rrg` is not redirected (owner: "not required").
- **Moved addresses** are redirect pages left out of `_PAGES` (`_MOVED`,
  `_MOVED_TO`): `/qualified` and `/exit-watch` to Actions, `/track-record` to
  Portfolio, `/dashboard` and `/home` to the Dashboard, `/breadth` to Market.
  Each passes its query string on, so `?system=` survives
  (`tests/test_market_page_address.py`).

### Menu and top bar

Still `st.navigation(..., position="hidden")`, drawn by
`components.render_header_kpi_bar`. What changed (#590, #592):

- **One list, no headings.** `_MENU_ORDER` is the eleven pages in the order
  above; the "My book", "Market" and "Method" groups are gone. A page added to
  `_PAGES` but not to the list still shows, at the end.
- **From 1024 px**, the top bar links all eleven pages (`app_quicklinks`, the
  current page underlined) and the ☰ button is hidden. Below 1024 px the links
  are hidden and ☰ is the only navigation. Both rules are in `theme.py`
  (`@media (min-width: 1024px)` / `(max-width: 1023px)`); from 1024 to 1279 px
  the links take less padding.
- **The prices date** ("Prices · closes of 20 Nov", amber when a source is
  stale) sits in the bar below 1024 px only. On a desktop it is at the right
  end of the market line (`.mkt-status`), and on the Dashboard, which has no
  market line (`show_market=False`), in a row of its own (`.mkt-status-row`).
- The popover keeps its per-page key (`app_nav_menu_<url_path>`, §8). The QA
  navigator clicks ☰ only when it is visible (`scripts/_streamlit_nav.py`).

### Charts

- **The site's chart kit**, `static/dash_charts.js` driven by
  `src/ui/dash_charts.py`: each chart a small frame drawn from a JSON spec,
  values under pointer, finger and arrow keys, colours through
  `tokens.resolve`. Kinds: month, bars, shared, segbar, breadth, growth,
  holdings, history, lines, trows, rel. Used by Dashboard, Portfolio, Market
  and Indices. Rules: `docs/PAGE_DESIGN.md` §4.
- The readout above a chart keeps the height of its tallest reading, so the
  chart no longer moves as the pointer does (#589).
- **Lightweight Charts** remain on the stock page (`stock_chart.py`) and
  Backtest (`page_kit.growth_chart`). Portfolio and Market no longer use them.
- **Highcharts** is gone (S212, 23 Nov 2026): the RRG, the correlation heatmap
  and Sectors' leadership map it drew were all removed earlier, and
  `src/ui/charts.py`, `highcharts_lib.py` and the library files went with them.

### Checks on the built pages, in CI

`.github/workflows/v1-full-validation.yml` starts the app (reading R2, as the
live site does) and runs, at 412 and 1400 px:

- `scripts/layout_audit.mjs` on Dashboard, Portfolio, Actions, Market, Sectors,
  Screener and Indices: headings off their columns, labels wrapping to three
  lines, charts leaving width empty, readouts crowding a chart, bars too wide,
  empty bands, sideways scroll.
- `scripts/check_dashboard_requirements.mjs` with each page's
  `docs/*_REQUIREMENTS.md` on Actions, Market (`MARKET_REQUIREMENTS.md`),
  Sectors, Screener and Indices. The Dashboard's and Portfolio's lists are
  checked by `scripts/headless_smoke.py` instead.
- A marker can now read one element: `[css SELECTOR] text` reads only what the
  selector matches, so a word the menu also shows (a page's name) proves
  nothing when read from the whole page (#595; Market's kicker row uses it).
