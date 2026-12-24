# How the pages are put together

As read from `app.py`, `src/ui/components.py`, `src/ui/theme.py` and the CI workflow on 21 Nov 2026, with later changes marked.
Why the site moved from tabs to pages, the measurements and the older table plans are in
[`archive/UI_ARCHITECTURE_2026-12-24.md`](archive/UI_ARCHITECTURE_2026-12-24.md). Rules for what a page shows: `docs/PAGE_DESIGN.md`.


## Pages and addresses

Twelve pages, in `app.py` `_PAGES`, in this order: Dashboard (`/`), Actions,
Screener, Portfolio, Market (`/market`), Indices, Sectors, Watchlist, Backtest,
Configuration, Data (`/data`, S325: what is up to date; reports only), Guide. `tests/test_qa_tab_list_matches_the_app.py` pins the titles.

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

## Menu and top bar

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
- The popover keeps its per-page key (`app_nav_menu_<url_path>`). The QA
  navigator clicks ☰ only when it is visible (`scripts/_streamlit_nav.py`).

## Charts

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

## Checks on the built pages, in CI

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
