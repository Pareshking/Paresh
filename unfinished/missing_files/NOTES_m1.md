# Missing, old or empty files: Market, Indices, Sectors, Guide, Data, Backtest (S409)

Branch b5/m1, from a16244f4 to c61e08e9 (22 commits). Tests: tests/test_s409_missing_files_b.py (71), all newlook + s40* tests 1061 passed, 1 skipped; ruff clean.
With all files the five pages' figures are byte for byte those of a16244f4 (run w2), and the drawn words are the same with the old and the new scripts.

## What is next (not done)
- Indices without nse_indices_history.parquet (missing or empty) raises: the site shows its last good figures or the page's sorry sentence.
- Guide without nse_tv_classification.csv raises: the list cannot be made (src/loaders/former_members.py:127, called by src/engine/model_record.py). Engine, not mine.
- Market, Sectors, Guide, Data without any price file of SS raise by design ("could not be read"); Indices is made.
- reference/nse/holidays.csv missing: the engine holds the list of 1 December on 31 December; Guide tells it. Engine.
- Week-old membership_history.json is not noticed: Market 532 / 214 for 531 / 215, Indices "97 left" for 99.
- Guide without track_record.json: 80% of the money in small companies for 81%.
- nse_dii.csv missing hides the foreign flows of the same card too.
- reference/nse/index_weights.csv a month old: 55 for 54 rupees; the month is named.
- Backtest (41336728, tried only, not mended): a drawing fault in 3 of 8 drawings, `Cannot set properties of null (setting 'innerHTML')` at static/newlook/pages/backtest/page.js:1066; not about files.
- Not tried: Data old (all but at_limit.csv) and empty; Guide empty; Sectors empty but for three (same figures as missing); market's own lists under indices/, symbolchange, isin_history, weekly_fill_*, nanocap_membership, nse_fo_symbols, screener_company_ids, indices_sync_meta in the code of now (before: Market was made without each).
- Not in this branch, so not tried: strong_by_size.csv, index_funds.json, results_days.csv, backtest_page.json, closes_beside.csv, rule_on_past_prices.json, highest_close.json.
- "before" = a16244f4, "now" = the branch during the round; 30 pairs were made again with the last figures code (fin/). "-4 +3 lines" = lines of the drawn page that went and came against all files. "RAISES/stopped (14)" = my own time limit, not a fault.

| page | file | missing: before / now | old: before / now | empty: before / now | what the page said, and says |
|---|---|---|---|---|---|
| market | at_limit_study.json | made / -21 +9 lines | n/a / n/a (no older one) | -10 +4 lines |  |
| market | benchmarks.csv | stopped (IndexError) / -467 +73 lines | made / same words | -467 +73 lines | stopped. OLD: the year ended on 24 December and was told as today's; now the index file's own closes of the 500 fill the last days |
| market | breadth_history.csv | made / -68 +11 lines | made / -21 +26 lines | -68 +11 lines |  |
| market | corporate_actions_log.json | made / same words | made / same words | same words |  |
| market | fear_bonds_cash.csv | made / -4 +4 lines | made / -4 +4 lines | -4 +4 lines |  |
| market | former_member_prices.parquet | made / same words | made / same words | same words |  |
| market | gold.csv | made / -32 +11 lines | made / -32 +11 lines | -32 +11 lines |  |
| market | indices/ind_nifty1000_list.csv | made / not tried | made / not tried | not tried |  |
| market | indices/ind_nifty50list.csv | made / not tried | n/a / not tried | not tried |  |
| market | indices/ind_niftymicrocap250_list.csv | made / not tried | made / not tried | not tried |  |
| market | indices/ind_niftymidcap150list.csv | made / not tried | n/a / not tried | not tried |  |
| market | indices/ind_niftynext50list.csv | made / not tried | n/a / not tried | not tried |  |
| market | indices/ind_niftysmallcap250list.csv | made / not tried | made / not tried | not tried |  |
| market | indices/ind_niftytotalmarket_list.csv | made / not tried | made / not tried | not tried |  |
| market | indices_sync_meta.json | made / not tried | made / not tried | not tried |  |
| market | membership_history.json | stopped (TypeError) / -407 +49 lines | made / -5 +5 lines | -407 +49 lines | stopped; now nothing is counted over the companies, and says so. OLD file: 532 rose / 214 fell for 531 / 215, not said (left) |
| market | momentum_health.csv | made / -49 +6 lines | n/a / same file as a week ago | -47 +5 lines |  |
| market | momentum_health_750.csv | made / -19 +2 lines | n/a / same file as a week ago | -19 +2 lines |  |
| market | nanocap_membership.json | made / not tried | made / not tried | not tried |  |
| market | nsdl_fpi_daily.csv | made / -59 +10 lines | made / -13 +13 lines | -59 +10 lines | names its own day before and now ('in December, to the 23rd') |
| market | nse_dii.csv | made / -53 +6 lines | made / -3 +3 lines | -53 +6 lines | missing hides the foreign flows of the same card too (says less; left) |
| market | nse_fo_symbols.json | made / not tried | made / not tried | not tried |  |
| market | nse_indices_history.parquet | made / -247 +65 lines | n/a / same file as a week ago | -247 +65 lines | said 2.8% below its record for 3.5%; now no record, no wait, no spell |
| market | nse_indices_recent.csv | made / -131 +109 lines | made / -129 +107 lines | -131 +109 lines | 'over the last 12 months', 'as the index weighs them (31 December)' for 7 / 24 December; now the index's own day |
| market | nse_market_caps.csv | made / -3 +1 lines | made / -1 +1 lines | -3 +1 lines |  |
| market | nse_prices/actions.parquet | made / same words | made / same words | same words |  |
| market | nse_prices/notes.json | made / same words | n/a / same file as a week ago | same words |  |
| market | nse_tv_classification.csv | made / same words | made / not tried | not tried |  |
| market | qualified_now.json | made / same words | made / same words | same words |  |
| market | reference/historical_industries.csv | made / not tried | n/a / not tried | not tried |  |
| market | reference/nse/equity_l.csv | made / same words | made / same words | same words |  |
| market | reference/nse/holidays.csv | made / same words | n/a / same file as a week ago | same words |  |
| market | reference/nse/index_weights.csv | made / -1 +1 lines | made / -1 +1 lines | -1 +1 lines |  |
| market | reference/nse/isin_history.csv | made / not tried | n/a / not tried | not tried |  |
| market | reference/nse/special_sessions.csv | made / same words | n/a / same file as a week ago | same words |  |
| market | reference/nse/symbolchange.csv | made / not tried | made / not tried | not tried |  |
| market | reference/nse_classification.csv | stopped (FileNotFoundError) / -16 +16 lines | made / same words | -16 +16 lines | stopped; now the sectors are not told while more than 1 in 50 is unknown |
| market | reference/nse_index_groups.csv | stopped (FileNotFoundError) / same words | n/a / same file as a week ago | same words |  |
| market | reference/nse_index_replaced.csv | made / same words | n/a / same file as a week ago | same words |  |
| market | reference/nse_index_withheld.csv | made / same words | n/a / same file as a week ago | same words |  |
| market | reference/nse_sector_index_map.csv | stopped (FileNotFoundError) / same words | n/a / same file as a week ago | same words |  |
| market | reference/screener_quarters.csv | stopped (FileNotFoundError) / -74 +13 lines | made / same words | -74 +13 lines | stopped; now the parts on profits say not here yet |
| market | reference/weekly_fill_extra.parquet | made / not tried | n/a / not tried | not tried |  |
| market | reference/weekly_fill_nano.parquet | made / not tried | made / not tried | not tried |  |
| market | results_calendar.csv | made / -1 +1 lines | made / -1 +1 lines | -1 +1 lines | first day of results told only from a calendar asked for in the last 5 days (tested on made-up data; the trial changed the calendar, not its meta file) |
| market | screener_company_ids.json | made / not tried | made / not tried | not tried |  |
| market | strong_by_size.csv | n/a / n/a | n/a / n/a | n/a |  |
| indices | ROOT/nse_index_rebuild/shares/counts.csv | made / same words | n/a / n/a (no dated rows) | not tried |  |
| indices | benchmarks.csv | stopped (IndexError) / -55 +6 lines | made / same words | -55 +7 lines | said about 0% since 2000; now that row is not here yet |
| indices | corporate_actions_log.json | made / same words | made / same words | same words |  |
| indices | former_member_prices.parquet | made / same words | made / same words | same words |  |
| indices | index_funds.json | n/a / n/a | n/a / n/a | n/a |  |
| indices | membership_history.json | stopped (AttributeError) / -94 +9 lines | made / -2 +2 lines | -94 +9 lines | stopped; now who came and left is not here yet. OLD: 97 left for 99, not said (left) |
| indices | nse_indices_history.parquet | stopped (ValueError) / RAISES: the index file holds less than a year | n/a / same file as a week ago | RAISES: the index file holds less than a year | STILL RAISES ('the index file holds less than a year'): the site then shows the last good figures or the page's sorry sentence |
| indices | nse_indices_recent.csv | made / -142 +143 lines | made / -127 +128 lines | -142 +143 lines |  |
| indices | nse_market_caps.csv | made / -4 +1 lines | made / same words | -4 +1 lines | middle cost left out below 95% counted |
| indices | nse_prices/actions.parquet | made / -4 +1 lines | made / same words | -4 +1 lines |  |
| indices | nse_prices/notes.json | same words | same file as a week ago | same words |  |
| indices | reference/nse/equity_l.csv | made / same words | made / same words | same words |  |
| indices | reference/nse/holidays.csv | stopped (FileNotFoundError) / same words | n/a / same file as a week ago | same words |  |
| indices | reference/nse/index_weights.csv | made / same words | made / same words | same words |  |
| indices | reference/nse/special_sessions.csv | made / same words | n/a / same file as a week ago | same words |  |
| indices | reference/nse_classification.csv | stopped (FileNotFoundError) / -2 +2 lines | made / same words | -4 +1 lines | stopped; my first mend then said 36 times for 38 (fixed): middle cost left out below 95% counted |
| indices | reference/nse_index_groups.csv | stopped (FileNotFoundError) / -464 +48 lines | n/a / same file as a week ago | -464 +48 lines | stopped; the script too (only seen by drawing); now names from the key, no styles |
| indices | reference/nse_index_replaced.csv | made / same words | n/a / same file as a week ago | same words |  |
| indices | reference/nse_index_withheld.csv | made / same words | n/a / same file as a week ago | not tried |  |
| indices | reference/screener_quarters.csv | stopped (FileNotFoundError) / -45 +5 lines | made / same words | not tried |  |
| indices | results_calendar.csv | made / -1 +1 lines | made / -1 +1 lines | not tried |  |
| indices | results_days.csv | n/a / n/a | n/a / n/a | not tried |  |
| indices | share_changes.csv | made / same words | made / same words | not tried |  |
| sectors | ROOT/nse_index_rebuild/shares/counts.csv | made / same words | n/a / n/a (no dated rows) | not tried |  |
| sectors | ROOT/nse_index_rebuild/shares/promoters.csv | made / -4 +1 lines | made / same words | not tried |  |
| sectors | benchmarks.csv | stopped (IndexError) / -69 +4 lines | made / same words | not tried | stopped; now price and profit since the record not here yet |
| sectors | corporate_actions_log.json | made / same words | made / same words | not tried |  |
| sectors | former_member_prices.parquet | made / same words | made / same words | not tried |  |
| sectors | indices/ind_niftytotalmarket_list.csv | made / not tried | made / not tried | not tried |  |
| sectors | membership_history.json | stopped (AttributeError) / -327 +61 lines | made / -4 +4 lines | -327 +61 lines | stopped, and its script after it; now today's companies alone |
| sectors | nse_indices_history.parquet | stopped (TypeError) / -27 +9 lines | n/a / same file as a week ago | not tried | stopped; now parts on falls, waits and rises not here yet |
| sectors | nse_indices_recent.csv | made / -22 +19 lines | made / -18 +19 lines | not tried |  |
| sectors | nse_market_caps.csv | stopped (FileNotFoundError) / -5 +5 lines | made / same words | -54 +3 lines | stopped; my first mend then said 15 of 18 sectors for 13 (fixed): the picture by value is not here yet |
| sectors | nse_prices/actions.parquet | made / same words | made / same words | not tried |  |
| sectors | nse_prices/notes.json | same words | same file as a week ago | not tried |  |
| sectors | nse_tv_classification.csv | stopped (FileNotFoundError) / same words | made / not tried | not tried | stopped for a mark beside 20 shares; now 'whether it is on the list is not here yet' |
| sectors | nse_tv_classification_changes.csv | made / same words | made / same words | not tried |  |
| sectors | record_books.json | made / same words | n/a / same file as a week ago | not tried |  |
| sectors | reference/historical_industries.csv | made / not tried | n/a / not tried | not tried |  |
| sectors | reference/nse/equity_l.csv | stopped (FileNotFoundError) / same words | made / same words | not tried |  |
| sectors | reference/nse/founders.csv | made / same words | made / same words | not tried |  |
| sectors | reference/nse/holidays.csv | stopped (FileNotFoundError) / same words | n/a / same file as a week ago | not tried |  |
| sectors | reference/nse/special_sessions.csv | made / same words | n/a / same file as a week ago | not tried |  |
| sectors | reference/nse_classification.csv | stopped (FileNotFoundError) / -69 +69 lines | made / same words | -327 +61 lines | stopped; my first mend then said healthcare +9.3% for +10.8% over 690 of 749 (fixed): no year is told |
| sectors | reference/nse_finer_index_stocks.csv | stopped (FileNotFoundError) / same words | n/a / same file as a week ago | not tried | stopped; words as with all files but for the opened row |
| sectors | reference/nse_index_groups.csv | stopped (FileNotFoundError) / -14 +14 lines | n/a / same file as a week ago | not tried | stopped; names without 'and' |
| sectors | reference/nse_index_replaced.csv | made / same words | n/a / same file as a week ago | not tried |  |
| sectors | reference/nse_index_withheld.csv | made / same words | n/a / same file as a week ago | not tried |  |
| sectors | reference/nse_sector_index_map.csv | stopped (FileNotFoundError) / -15 +1 lines | n/a / same file as a week ago | not tried | stopped; now 'the exchange's sector indices are not here yet' |
| sectors | reference/screener_quarters.csv | stopped (FileNotFoundError) / -70 +4 lines | made / same words | not tried |  |
| sectors | share_changes.csv | made / same words | made / same words | not tried |  |
| guide | ROOT/nse_index_rebuild/shares/counts.csv | made / same words | n/a (no dated rows) | not tried |  |
| guide | at_limit_study.json | made / -1 +1 lines | n/a (no older one) | not tried |  |
| guide | backtest_page.json | n/a / n/a | n/a | not tried |  |
| guide | backtest_reference.json | made / -1 +0 lines | -1 +0 lines | not tried |  |
| guide | benchmarks.csv | made / -1 +1 lines | same words | not tried |  |
| guide | closes_beside.csv | n/a / n/a | n/a | not tried |  |
| guide | corporate_actions_log.json | made / same words | same words | not tried |  |
| guide | former_member_prices.parquet | made / same words | same words | not tried |  |
| guide | indices/ind_niftytotalmarket_list.csv | made / not tried | not tried | not tried |  |
| guide | membership_history.json | stopped (KeyError) / -4 +3 lines | same words | not tried | stopped; now no count of sold shares and of months with fewer than 20 |
| guide | nse_indices_history.parquet | made / -1 +1 lines | same file as a week ago | not tried |  |
| guide | nse_indices_recent.csv | made / -1 +1 lines | -1 +1 lines | not tried |  |
| guide | nse_market_caps.csv | made / same words | same words | not tried |  |
| guide | nse_prices/actions.parquet | made / -3 +3 lines | same words | not tried | 83 times its profit and the sold shares are left out |
| guide | nse_prices/notes.json | stopped (14) / -1 +1 lines | same file as a week ago | not tried |  |
| guide | nse_tv_classification.csv | stopped (FileNotFoundError) / RAISES: [Errno 2] No such file or directory: '/tmp/claude-0/s/023438 | not tried | not tried | STILL RAISES: the list itself cannot be made (engine): last good figures or the sorry sentence |
| guide | nse_tv_classification_changes.csv | made / same words | same words | not tried |  |
| guide | record_books.json | made / same words | same file as a week ago | not tried |  |
| guide | reference/historical_industries.csv | made / not tried | not tried | not tried |  |
| guide | reference/nse/equity_l.csv | made / -1 +1 lines | same words | not tried | 'about 1,500 are listed' for 2,700; now no number |
| guide | reference/nse/holidays.csv | stopped (FileNotFoundError) / -10 +10 lines | same file as a week ago | not tried | engine holds the list of 1 December for the one of 31 December (left: engine) |
| guide | reference/nse/namechange.csv | made / same words | same words | not tried |  |
| guide | reference/nse/special_sessions.csv | made / same words | same file as a week ago | not tried |  |
| guide | reference/nse_classification.csv | stopped (FileNotFoundError) / same words | same words | not tried |  |
| guide | reference/nse_index_groups.csv | stopped (FileNotFoundError) / same words | same file as a week ago | not tried |  |
| guide | reference/nse_index_replaced.csv | made / same words | same file as a week ago | not tried |  |
| guide | reference/nse_index_withheld.csv | stopped (14) / same words | same file as a week ago | not tried |  |
| guide | reference/screener_quarters.csv | stopped (FileNotFoundError) / -2 +2 lines | same words | not tried |  |
| guide | rule_on_past_prices.json | n/a / n/a | n/a | not tried |  |
| guide | share_changes.csv | made / same words | same words | not tried |  |
| guide | track_record.json | made / -3 +3 lines | same file as a week ago | not tried | 'live, 2 of 8' became '37 of 88'; now not here yet; 80% for 81% in small companies, not said (left) |
| data | at_limit.csv | made / -19 +2 lines | -19 +2 lines | not tried | 'No share closed at its lowest price allowed'; now not here yet |
| data | at_limit_history.parquet | made / -19 +2 lines | not tried | not tried | listed 17 shares with days cut short; now not here yet |
| data | backtest_reference.json | made / -1 +1 lines | not tried | not tried |  |
| data | benchmark_indices.csv | -1 +1 lines | not tried | not tried |  |
| data | benchmarks.csv | -2 +2 lines | not tried | not tried |  |
| data | book_exposure.csv | -1 +1 lines | not tried | not tried |  |
| data | breadth_history.csv | -1 +1 lines | not tried | not tried |  |
| data | closes_beside.csv | n/a / n/a | not tried | not tried |  |
| data | corporate_actions_log.json | stopped (FileNotFoundError) / -48 +58 lines | not tried | not tried | stopped; now which days were changed is not here yet |
| data | fii_dii_flows.csv | -1 +1 lines | not tried | not tried |  |
| data | former_member_prices.parquet | made / -1 +1 lines | not tried | not tried |  |
| data | highest_close.json | n/a / n/a | not tried | not tried |  |
| data | membership_history.json | stopped (AttributeError) / -4 +3 lines | not tried | not tried | stopped; October is not recounted ('stays as it was recorded') |
| data | momentum_health.csv | -4 +1 lines | not tried | not tried |  |
| data | momentum_health_750.csv | -1 +1 lines | not tried | not tried |  |
| data | momentum_health_latest.json | -1 +1 lines | not tried | not tried |  |
| data | momentum_health_nano.csv | -1 +1 lines | not tried | not tried |  |
| data | nsdl_fpi_daily.csv | -1 +1 lines | not tried | not tried |  |
| data | nse_dii.csv | -1 +1 lines | not tried | not tried |  |
| data | nse_indices_history.parquet | made / -1 +1 lines | not tried | not tried | 'All 5 changed days' for 212; now all 212 |
| data | nse_indices_recent.csv | made / -2 +2 lines | not tried | not tried |  |
| data | nse_market_caps.csv | made / -1 +1 lines | not tried | not tried |  |
| data | nse_prices/actions.parquet | -26 +23 lines | not tried | not tried | faults counted from the closes then in use (241 shares for 195); payments and the recount of October left out |
| data | nse_prices/notes.json | -26 +23 lines | not tried | not tried |  |
| data | nse_total_market.csv | -1 +1 lines | not tried | not tried |  |
| data | nse_trading_days.json | -1 +1 lines | not tried | not tried |  |
| data | nse_tv_classification_changes.csv | made / same words | not tried | not tried |  |
| data | price_limits.json | made / -19 +2 lines | not tried | not tried |  |
| data | qualified_now.json | -1 +1 lines | not tried | not tried |  |
| data | record_books.json | made / same words | not tried | not tried |  |
| data | reference/nse/corporate_actions_recent.json | made / -2 +2 lines | not tried | not tried |  |
| data | reference/nse/equity_l.csv | -11 +11 lines | not tried | not tried |  |
| data | reference/nse/holidays.csv | made / same words | not tried | not tried |  |
| data | reference/nse/namechange.csv | made / same words | not tried | not tried |  |
| data | reference/nse/special_sessions.csv | made / same words | not tried | not tried |  |
| data | reference/nse_classification.csv | same words | not tried | not tried |  |
| data | reference/nse_index_groups.csv | stopped (FileNotFoundError) / same words | not tried | not tried |  |
| data | reference/nse_index_replaced.csv | made / same words | not tried | not tried |  |
| data | reference/nse_index_withheld.csv | made / same words | not tried | not tried |  |
| data | reference/screener_quarters.csv | stopped (FileNotFoundError) / -3 +3 lines | not tried | not tried |  |
| data | results_calendar_meta.json | made / -2 +2 lines | not tried | not tried |  |
| data | signal_tests.json | -1 +1 lines | not tried | not tried |  |
| data | track_record.json | made / -2 +2 lines | not tried | not tried |  |
