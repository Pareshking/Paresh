# Price basis for the Track Record: Screener first, NSE where Screener has none

**Update 2026-10-01 (owner):** use Screener everywhere, as the live ranking does; NSE (then Yahoo) only where
Screener has no data. `nse_prices.blend_screener` takes Screener's close wherever it has one. A date or stock
it lacks is filled from NSE's adjusted close scaled to Screener's own level at the nearest date it holds (so no
step at the seam); a stock it never held stays on NSE; Yahoo only where neither has it. Screener's store is
daily for roughly the last year and sparser before it, so about a third of the cells in the Jan to Sep window
(the 12-month formation window before January) come from NSE on Screener's level; 7 names (the 4 merged away,
ALLCARGO, GREENPANEL, TEAMLEASE) are NSE only. The config fingerprint is now `7632b1dd09ca` (`prices:
screener_primary`); the ledger was rebuilt with `--force`. Screener and NSE agree once both are price-only, so
Jan to Aug are unchanged to the rounded percent and September is +0.99% (+0.95% on NSE). The freeze refuses
to run if Screener's store is unreachable, unless `--prices nse` is passed on purpose.

(The rest of this page describes the NSE series that fills the gaps.)

# NSE price series

**Status:** applied 2026-10-01. The 750's record, its month-to-date, the Actions model book and the
Backtest page run on NSE's closes as published.

## Why not Yahoo
Yahoo's adjusted closes are restated: a dividend paid in September lowers every earlier price, and a
vendor correction rewrites months that have closed. A month rebuilt on them ranks on data that did not
exist when the month closed. Yahoo also has nothing for stocks that merged away (CIGNITITEC, GSPL,
GUJGASLTD, JBCHEPHARM).

NSE's daily closes never change. Ranking at a signal date uses only ratios inside the trailing window,
so a series correct up to that date gives the ranking, the 50-EMA gate and the 52-week-high gate as
they stood then. Check: the book on 30 Sep matches the published top 20 on 16 of 20 names on this
basis, against 7 of 20 on Yahoo's.

## What is committed (`data/nse_prices/`)
- `closes.parquet`: raw closes as NSE filed them, 2024-09-30 onward, for the 750, every name the
  membership record lists, and the old symbols of renames (EQ before BE; the two weekend Budget sessions
  included).
- `actions.parquet`: NSE's split, bonus, consolidation and demerger rows, one per action. Each is applied
  only where the price actually moved by its factor (`src/loaders/nse_adjusted.py`).
- `notes.json`: one correction (SHRIRAMFIN's 1:5 split, never listed by NSE) and 21 ticker renames with
  their evidence. Since 2 Oct 2026 renames are found automatically (`src/loaders/nse_identity.py`: NSE's
  symbol-change list and ISINs, 575 of them, these 21 included); `notes.json` entries now only override.
  See `docs/PRICE_PIPELINE.md`.

Dividends are not added back, so the strategy is price-only like the Nifty 500 price index it is compared
with. The Yahoo corporate-actions log is not applied to NSE series (it corrects Yahoo, and would
double-adjust). Three REITs (BAGMANE, BIRET, EMBASSY) and JSLL's early history come from Yahoo and are
listed in the run report. A file too short for the requested window is refused and the caller keeps Yahoo.

## Operating it
- `python scripts/sync_nse_prices.py --update` appends the sessions since the last one, read from R2
  (`nse/prices_daily`, `nse/corporate_actions`, stored every few hours by `nse_collect.yml`; needs the R2
  secrets). `--source nse` downloads them from NSE instead. The monthly workflow runs it before the freeze;
  if R2 is unreadable the file is kept, and the freeze refuses to record a month the file does not cover.
  (Superseded 2 Oct 2026: R2's `nse/prices_daily` now holds NSE's history from 10 Jun 2010, with
  `nse/corporate_actions_history` for 2010 – 2026, for long backtests; `docs/PRICE_PIPELINE.md`.)
- `--build --cache DIR` rebuilds from a local cache of NSE's daily bundles, as `src/loaders/nse_history.fetch_days` writes it. A weekend session goes in
  `notes.json` `special_sessions`.
- The config fingerprint includes `prices: nse_as_published`; the ledger records `price_basis`.
  `data/track_record.json` was rebuilt with `--force` (logged in `rebuilds`): monthly returns moved by
  at most 0.9 points, Jan to Aug compounded +45.1%.
- A new ticker change needs nothing: NSE's symbol-change list (refreshed daily into
  `data/reference/nse/symbolchange.csv`) and the ISIN find it, and the series are joined where they meet
  (at most 15 days apart, within ±25%). Rights issues are adjusted by the three-source check
  (`src/engine/reconcile.py`), not by this layer.

## Ranks by month
`src/engine/rank_history.py` re-reads the backtester's own score (`_composite_z_score`) on each signal
date. The Track Record page's **Ranks by month** view shows, for each month Jan 2026 to date, the book,
each name's rank and gates (above the 50-day EMA, within 20% of its 52-week high, in the index) at the
month's start and end, and what the next rebalance did with it and why. The month in progress ends at the
latest session. The R2 read path is covered by a fake-reader test; it has not been run against live R2.

**Not on any page since 21 Nov 2026.** The Track Record became part of Portfolio (`/track-record` redirects there),
and the Portfolio rebuild (#574) stopped calling `track_record_view.render_record_sections`, the only caller of
`_render_rank_months`: the owner agreed on 21 Nov to drop the table, its ranks now being the rank trail in Portfolio's
Current book (`docs/PORTFOLIO_REQUIREMENTS.md`). The view's code was removed in S212 (23 Nov 2026).
