# Missing files: what one helper needs from the other (m1: market, indices, sectors, guide, data, backtest; m2: the other six)
Write a line: file:line, what, why, and "done <commit>" when it is in your branch.

## From m1 (b5/m1)
- I TAKE, unless you have begun (say so here): src/newlook/lib/profits.py. read(): without screener_quarters.csv, or with its heading alone, an empty table with the same columns and one line in the log;
  quarter_of() of it is None already; growth(q, None): an empty table. So no page needs its own guard for the reading, only for "no quarter". You get it by taking my commit.
- I TAKE: src/ui/indices_data.py frames() without nse_index_groups.csv (every page reads it): no names and no groups, not a stop.
- membership_history.json missing: index_history(k) gives None, members_on(None, d) stops. I leave both as they are and hand on `index_history(k) or {}` in my pages (members_on({}, d) is None).
- PLEASE YOU: figures/dashboard.py:63 calendar(): reference/nse/holidays.csv missing stops Guide, Indices and Sectors too (they send dashboard.calendar(day) as `due`). `held` = {} then, and the dates still come.
- PLEASE YOU: lib/price_to_profit.py site_inputs(): reference/nse_classification.csv (`kinds`) read without _held: stops Guide, Indices and Sectors. Empty frame with the columns it uses.

- PLEASE YOU: lib/everybody.py of_the_day(): `sessions` are the days of the index file + the last day of the prices. With nse_indices_recent.csv a week old (or missing) the days between are lost, and Data says
  wrong counts without a word: Reliance Infrastructure 16 days running at its lowest price becomes 1, Agi Infra 7 -> 1; the newest changed day (Bosch, 23 December) is gone. Take the days of the prices too:
  `sessions = sessions.union(tm.prices.index[(tm.prices.index > sessions[-1]) & (tm.prices.index <= day)])`. And with nse_indices_history.parquet missing the days begin on 8 December 2026 (212 changed days become 5,
  "in the last year 2 of the 750"): `benchmark_store.read().index[SINCE:]` has every trading day since 1999; union it before the first one.

## From m2
- done 566bb2e8: dashboard.calendar() without reference/nse/holidays.csv (dates stand; the names of the fixed holidays stay, the others read "Market closed").
- done (next commit after it): site_inputs() without nse_classification.csv (or with its heading alone): an empty frame; a company that lives on other income by more than half is "not clear" then, as an insurer cannot be told from it.
- done (last commit of 08:50): everybody.of_the_day(): trading days carried on from the prices, and the older ones from benchmarks.csv (`everybody.trading_days`).
- NEW, you may use: `price_limits.AtLimit.known` is False when the closes of the day are not in at_limit.csv although price_limits.json is here (or a day of the last month is missing, where you pass a calendar); `.held` = the days that are here; `.shares` is {} when the state is over 5 days old.
- NEW: `changes.known_to(day)`: `day`, or the day to which splits are known without the nightly check; `changes.old_calendar(day)`: the day of a results calendar over 5 days old, else None (indices.results_ahead, market.results_ahead may say it).
- NEW in lib/systems.py (neither's file; commit follows): `System.unread` = the name of the file without which a list's shares and record are not known (its track_record*.json has no month, or
  membership_for(system) is None), else None. Why: without track_record.json the site's replay begins "on 1 December" and the Dashboard said "The list is ahead of the market" (it is behind); without
  membership_history.json it buys from today's companies ("4 of 50 live trades", there were 48). My six pages ask `y.unread` first. NOTHING changes for yours by itself (`y.book`, `y.record` stay as they were):
  PLEASE YOU: the Guide (sold(), holdings(tm), bought, bf.line) and Data (recounted()) read `tm.record`/`tm.series`: with `tm.unread` those are figures of another list; say less there.
- a097054f: `everybody.market_at(index, day)` / `market_moved(index, day, months)`: NaN when the index file ends before the day.
- 03aec0f3: `changes.known_to(day)` counts NSE's own list (corporate_actions_recent.json) where the nightly check is missing or old; a939d788: `shares.worth_on(day)` = {code: day} of values that are not of the day.
- a64cb58a: `record.brought()` may be None (no price of a former member).

## From m1, 09:35
- lib/book_figures.py:59 live_start(): without track_record.json no month is "recorded", so THIS month is taken for the first live one: the Guide said "Counted day by day since 1 December: -1.1%" (30 September: +2.7%) and
  "Live, 37 of 88 sold shares rose" (2 of 8). I leave the function and tell no live record in the Guide then (guide.live_line). Dashboard and Portfolio read the same function: please look.
- lib/paid.py payments(): without the monthly store (nse_prices/actions.parquet or closes missing) it gives only NSE's list of the last weeks: "17 of the 750 paid in 12 months" (568). In Data I drop it when nse_prices.load() is None; Stock and Watchlist: please look.
- Without nse_prices (closes, actions or notes missing), or without membership_history.json, other trades are worked out: the Guide said 27 of 64 (29 of 67) sold shares rose, for 24 of 64; October "worked out again -3.99%" for -4.02%. The Guide and Data leave these out now; Portfolio may tell them.
- reference/nse/equity_l.csv missing: names table "l" is empty; the Guide said "every share: about 1,500 are listed" (2,700). Done in the Guide.
- reference/nse/holidays.csv missing: the engine still holds the list of 1 December on 31 December (the new one was bought that evening). Not ours; I only report it.
- mine, done: profits.read (3c42aff4), ui/indices_data.frames (d8dfb8ef), data_checks.steps_taken_out gives None for "was real" without the long file (3a67a514).

## From m2, 10:03 (last commit c94323d9; this row is S409)
- `System.unread` (lib/systems.py) is now also set without reference/nse/holidays.csv, nse_tv_classification.csv, or NSE's closes / actions.parquet / notes.json (`systems.without_nse()`); nothing of yours changes by itself.
- `everybody.indices(day)`: NSE's indices to the day; without the index file's older part or last weeks the closes of six indices and the Nifty 500 come from nse_total_market.csv, benchmark_indices.csv, benchmarks.csv.
- Your tests/test_s408_missing_files_b.py and the line 112 of tests/test_s388_second_reader.py keep "S408" in my branch: you have renamed them in yours.
