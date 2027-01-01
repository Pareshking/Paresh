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
