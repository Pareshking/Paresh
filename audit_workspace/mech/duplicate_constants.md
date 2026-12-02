# UPPERCASE module constants defined in more than one non-test file (133 names)

## `ROOT` x89 [CONFLICT]
- scripts/alert_green_scan.py:33 = `Path(__file__).resolve().parents[1]`
- scripts/app_pack.py:20 = `Path(__file__).resolve().parents[1]`
- scripts/audit_baseline.py:43 = `Path(__file__).resolve().parents[1]`
- scripts/audit_page_bench.py:33 = `Path(__file__).resolve().parents[1]`
- scripts/build_backtest_reference.py:33 = `Path(__file__).resolve().parents[1]`
- scripts/build_breadth_history.py:31 = `Path(__file__).resolve().parents[1]`
- scripts/build_classification_history.py:14 = `Path(__file__).resolve().parents[1]`
- scripts/build_extra_universe.py:30 = `Path(__file__).resolve().parents[1]`
- scripts/build_fonts.py:19 = `Path(__file__).resolve().parents[1]`
- scripts/build_market_cap_history.py:18 = `Path(__file__).resolve().parents[1]`
- scripts/build_membership_history.py:34 = `Path(__file__).resolve().parents[1]`
- scripts/build_momentum_health.py:26 = `Path(__file__).resolve().parents[1]`
- scripts/build_tejhq_actions.py:27 = `Path(__file__).resolve().parents[1]`
- scripts/build_weekly_fill_extra.py:47 = `Path(__file__).resolve().parents[1]`
- scripts/check_index_anchor.py:26 = `Path(__file__).resolve().parents[1]`
- scripts/check_long_against_screener.py:28 = `Path(__file__).resolve().parents[1]`
- scripts/check_nifty500_against_wayback.py:50 = `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))`
- scripts/check_symbol_changes.py:63 = `Path(__file__).resolve().parents[1]`
- scripts/classify_missing.py:43 = `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))`
- scripts/collect_fii_dii.py:29 = `Path(__file__).resolve().parents[1]`
- scripts/collect_nse_dii.py:34 = `Path(__file__).resolve().parents[1]`
- scripts/collect_nse_indices.py:38 = `Path(__file__).resolve().parents[1]`
- scripts/collect_nse_total_market.py:33 = `Path(__file__).resolve().parents[1]`
- scripts/collect_results_calendar.py:45 = `Path(__file__).resolve().parents[1]`
- scripts/data_catchup.py:58 = `Path(__file__).resolve().parents[1]`
- scripts/data_dictionary.py:18 = `Path(__file__).resolve().parents[1]`
- scripts/export_nse_indices_compact.py:22 = `Path(__file__).resolve().parents[1]`
- scripts/extend_membership_from_notices.py:39 = `Path(__file__).resolve().parents[1]`
- scripts/fetch_nse_closes.py:19 = `Path(__file__).resolve().parents[1]`
- scripts/investigate_raw.py:19 = `Path(__file__).resolve().parents[1]`
- scripts/nifty1000_notices.py:33 = `Path(__file__).resolve().parents[1]`
- scripts/nsdl_fpi.py:36 = `Path(__file__).resolve().parents[1]`
- scripts/nse_classification.py:53 = `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))`
- scripts/nse_compare.py:33 = `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))`
- scripts/nse_sample_check.py:47 = `Path(__file__).resolve().parents[1]`
- scripts/owner_cleanup.py:50 = `Path(__file__).resolve().parents[1]`
- scripts/precompute_systems.py:30 = `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))`
- scripts/r2_historical_evidence_bootstrap.py:21 = `Path(__file__).resolve().parents[1]`
- scripts/reconcile_report.py:37 = `Path(__file__).resolve().parents[1]`
- scripts/replay_frozen_month.py:34 = `Path(__file__).resolve().parents[1]`
- scripts/research/backtest_mockup_numbers.py:39 = `Path(__file__).resolve().parents[2]`
- scripts/research/combos_factorial.py:26 = `Path(__file__).resolve().parents[2]`
- scripts/research/cost_and_index_tax.py:21 = `Path(__file__).resolve().parents[2]`
- scripts/research/crash_state_vs_portfolio.py:18 = `Path(__file__).resolve().parents[2]`
- scripts/research/decile_split.py:36 = `Path(__file__).resolve().parents[2]`
- scripts/research/dividend_gap.py:37 = `Path(__file__).resolve().parents[2]`
- scripts/research/ema_cross.py:23 = `Path(__file__).resolve().parents[2]`
- scripts/research/exit_diagnostics.py:21 = `Path(__file__).resolve().parents[2]`
- scripts/research/exit_grid.py:17 = `Path(__file__).resolve().parents[2]`
- scripts/research/exit_rules.py:25 = `Path(__file__).resolve().parents[2]`
- scripts/research/exit_universes.py:27 = `Path(__file__).resolve().parents[2]`
- scripts/research/fixed_buys.py:22 = `Path(__file__).resolve().parents[2]`
- scripts/research/indicator_screen.py:31 = `Path(__file__).resolve().parents[2]`
- scripts/research/let_winners_run.py:25 = `Path(__file__).resolve().parents[2]`
- scripts/research/long_only_momentum_health.py:28 = `Path(__file__).resolve().parents[2]`
- scripts/research/loose_exit_checks.py:31 = `Path(__file__).resolve().parents[2]`
- scripts/research/midbreadth_lowvol.py:18 = `Path(__file__).resolve().parents[2]`
- scripts/research/overextension_gate.py:23 = `Path(__file__).resolve().parents[2]`
- scripts/research/rebalance_rules_after_tax.py:29 = `Path(__file__).resolve().parents[2]`
- scripts/research/regime_audit.py:29 = `Path(__file__).resolve().parents[2]`
- scripts/research/residual_momentum.py:23 = `Path(__file__).resolve().parents[2]`
- scripts/research/rs_daily_exit.py:27 = `Path(__file__).resolve().parents[2]`
- scripts/research/rs_daily_exit_cash.py:16 = `Path(__file__).resolve().parents[2]`
- scripts/research/rs_supertrend.py:28 = `Path(__file__).resolve().parents[2]`
- scripts/research/score_skip_engine.py:24 = `Path(__file__).resolve().parents[2]`
- scripts/research/score_skip_universes.py:30 = `Path(__file__).resolve().parents[2]`
- scripts/research/special_dividend_line.py:11 = `Path(__file__).resolve().parents[2]`
- scripts/research/verify_exit.py:22 = `Path(__file__).resolve().parents[2]`
- scripts/research_lookback_sweep.py:50 = `Path(__file__).resolve().parents[1]`
- scripts/research_regime_sweep.py:61 = `Path(__file__).resolve().parents[1]`
- scripts/s198_measure.py:51 = `Path(__file__).resolve().parents[1]`
- scripts/s224_r2_copies.py:23 = `Path(__file__).resolve().parents[1]`
- scripts/s226_measure.py:43 = `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))`
- scripts/screener_catchup.py:40 = `Path(__file__).resolve().parents[1]`
- scripts/screener_earnings.py:55 = `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))`
- scripts/screener_earnings_measure.py:57 = `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))`
- scripts/sectors_mockup_figures.py:35 = `Path(__file__).resolve().parents[1]`
- scripts/sync_nse_holidays.py:41 = `Path(__file__).resolve().parents[1]`
- scripts/sync_nse_reference.py:29 = `Path(__file__).resolve().parents[1]`
- scripts/sync_ss.py:42 = `Path(__file__).resolve().parents[1]`
- scripts/track_record_r2_copy.py:21 = `Path(__file__).resolve().parents[1]`
- src/core/disk_memo.py:29 = `Path(__file__).resolve().parents[2]`
- src/engine/results_calendar.py:16 = `Path(__file__).resolve().parents[2]`
- src/engine/system_momentum.py:30 = `Path(__file__).resolve().parents[2]`
- src/loaders/app_pack.py:35 = `Path(__file__).resolve().parents[2]`
- src/ui/backtest_snapshot.py:33 = `Path(__file__).resolve().parents[2]`
- src/ui/views/backtest_view.py:50 = `Path(__file__).resolve().parents[3]`
- src/ui/views/dashboard_home_view.py:40 = `Path(__file__).resolve().parents[3]`
- src/ui/views/portfolio_page.py:49 = `Path(__file__).resolve().parents[3]`

## `OUT` x25 [CONFLICT]
- nse_index_rebuild/export_pit.py:13 = `os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pit_export.csv')`
- research/compare_existing_vs_profile2.py:75 = `REPO / 'research' / 'outputs'`
- research/evaluate_recent_horizons.py:82 = `REPO / 'research' / 'outputs'`
- scripts/build_backtest_reference.py:45 = `ROOT / 'data' / 'backtest_reference.json'`
- scripts/build_breadth_history.py:40 = `ROOT / 'data' / 'breadth_history.csv'`
- scripts/build_momentum_health.py:28 = `ROOT / 'data' / 'momentum_health.csv'`
- scripts/build_tejhq_actions.py:28 = `ROOT / 'data' / 'reference' / 'tejhq_actions.csv'`
- scripts/build_weekly_fill_extra.py:50 = `ROOT / 'data' / 'reference' / 'weekly_fill_extra.parquet'`
- scripts/check_index_anchor.py:28 = `ROOT / 'data' / 'reference' / 'nse' / 'anchor_checks.jsonl'`
- scripts/cold_start_probe.py:39 = `Path(os.getenv('UMIYA_PROBE_OUT', 'artifacts/cold_start_probe'))`
- scripts/collect_fii_dii.py:30 = `ROOT / 'data' / 'fii_dii_flows.csv'`
- scripts/collect_nse_dii.py:35 = `ROOT / 'data' / 'nse_dii.csv'`
- scripts/collect_nse_total_market.py:34 = `ROOT / 'data' / 'nse_total_market.csv'`
- scripts/collect_results_calendar.py:46 = `ROOT / 'data' / 'results_calendar.csv'`
- scripts/data_dictionary.py:19 = `ROOT / 'docs' / 'DATA_DICTIONARY.md'`
- scripts/nsdl_fpi.py:37 = `ROOT / 'data' / 'nsdl_fpi_daily.csv'`
- scripts/nse_classification.py:57 = `os.path.join(ROOT, 'data', 'reference', 'nse_classification.csv')`
- scripts/portfolio_production_qa.py:29 = `Path(os.getenv('UMIYA_QA_OUT', 'artifacts/production_qa'))`
- scripts/production_qa.py:62 = `Path(os.getenv('UMIYA_QA_OUT', 'artifacts/production_qa'))`
- scripts/research/fetch_sector_index_closes.py:12 = `sys.argv[1]`
- scripts/research/residual_momentum.py:29 = `Path(os.environ.get('RESMOM_OUT', '.'))`
- scripts/sync_fo_symbols.py:28 = `Path(__file__).resolve().parents[1] / 'data' / 'nse_fo_symbols.json'`
- scripts/sync_nse_holidays.py:42 = `ROOT / 'data' / 'reference' / 'nse' / 'holidays.csv'`
- scripts/sync_nse_reference.py:30 = `ROOT / 'data' / 'reference' / 'nse'`
- src/ui/missing_words.py:21 = `'Out'`

## `START` x9 [CONFLICT]
- nse_index_rebuild/export_pit.py:15 = `{'NIFTY_50': '2010-01-01', 'NIFTY_NEXT_50': '2010-01-01', 'NIFTY_500': '2010-01-01', 'NIFTY_MIDCAP_150': '2016-04-01', '`
- scripts/research/indicator_screen.py:41 = `'2010-01-01'`
- scripts/research/loose_exit_checks.py:41 = `pd.Timestamp('2010-01-01')`
- scripts/research/rs_supertrend.py:36 = `'2010-01-01'`
- scripts/research/score_skip_engine.py:33 = `pd.Period('2010-01', 'M')`
- scripts/sync_former_member_prices.py:39 = `'2024-09-30'`
- src/engine/nifty1000_backfill.py:27 = `'2026-10-30'`
- src/engine/portfolio_history.py:23 = `pd.Period('2010-01', 'M')`
- src/engine/signal_tests.py:27 = `pd.Period('2010-01', 'M')`

## `COLUMNS` x9 [CONFLICT]
- scripts/audit_gaps_against_bse.py:56 = `['symbol', 'last_before', 'first_after', 'missing_sessions', 'bse_code', 'bse_name', 'mapped_by', 'bse_trading_share', '`
- scripts/collect_results_calendar.py:62 = `['symbol', 'date', 'purpose', 'results', 'detail', 'source']`
- scripts/nse_classification.py:58 = `['Symbol', 'Macro', 'Sector', 'Industry', 'Basic_Industry', 'Source', 'Checked']`
- scripts/nse_earnings_review.py:60 = `['quarter', 'index', 'measure', 'value_pct', 'source', 'issue', 'published', 'pdf_url', 'page', 'quote', 'cross_check']`
- scripts/sync_nse_holidays.py:48 = `['date', 'description', 'special_session', 'source']`
- src/engine/rank_history.py:28 = `['date', 'symbol', 'rank', 'score', 'above_ema', 'pct_of_high', 'in_index', 'qualifies']`
- src/loaders/benchmark_store.py:34 = `{BENCHMARK_SYMBOL: 'nifty500', BENCHMARK_SYMBOL_N50: 'nifty50'}`
- src/loaders/nse_indices.py:52 = `{'Index Name': 'name', 'Index Date': 'date', 'Open Index Value': 'open', 'High Index Value': 'high', 'Low Index Value': `
- src/loaders/ss_prices.py:50 = `['date', 'symbol', *PRICE_COLUMNS, 'volume']`

## `URL` x9 [CONFLICT]
- scripts/cold_start_probe.py:38 = `os.getenv('UMIYA_PRODUCTION_URL', 'https://paresh.streamlit.app/').rstrip('/') + '/'`
- scripts/collect_fii_dii.py:34 = `'https://www.nseindia.in' + API_PATH`
- scripts/collect_nse_dii.py:36 = `'https://nsearchives.nseindia.com/archives/equities/cat/cat_turnover_{d:%d%m%y}.xls'`
- scripts/collect_nse_total_market.py:35 = `'https://nsearchives.nseindia.com/content/indices/ind_close_all_{d:%d%m%Y}.csv'`
- scripts/extend_membership_from_notices.py:44 = `'https://www.niftyindices.com/Press_Release/{}'`
- scripts/keep_awake.py:20 = `os.getenv('UMIYA_PRODUCTION_URL', 'https://paresh.streamlit.app/').rstrip('/') + '/'`
- scripts/production_qa.py:51 = `os.getenv('UMIYA_PRODUCTION_URL', 'https://paresh.streamlit.app/').rstrip('/') + '/'`
- scripts/sync_fo_symbols.py:27 = `'https://nsearchives.nseindia.com/content/fo/fo_mktlots.csv'`
- src/loaders/nse_indices.py:34 = `'https://nsearchives.nseindia.com/content/indices/ind_close_all_{d:%d%m%Y}.csv'`

## `FIELDS` x8 [CONFLICT]
- scripts/build_breadth_history.py:43 = `['date', 'universe', 'above_200', 'above_50', 'net_new_highs', 'beat_share', 'beat_gap']`
- scripts/collect_fii_dii.py:35 = `['date', 'category', 'buy', 'sell', 'net', 'fetched_at']`
- scripts/collect_nse_dii.py:38 = `['kind', 'period', 'buy', 'sell', 'net', 'scope']`
- scripts/nsdl_fpi.py:38 = `['date', 'exchange_buy', 'exchange_sell', 'exchange_net', 'primary_net', 'equity_net', 'equity_net_usd_mn', 'source']`
- scripts/screener_earnings.py:66 = `('sales', 'pat', 'pat_xoi')`
- src/engine/book_exposure.py:27 = `['date', 'kind', 'name', 'weight']`
- src/loaders/benchmark_indices.py:43 = `['date', 'index', 'close', 'source']`
- src/loaders/benchmark_store.py:42 = `['date', 'nifty500', 'nifty50', 'source']`

## `UA` x8 [CONFLICT]
- scripts/build_fonts.py:23 = `'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36'`
- scripts/check_index_anchor.py:38 = `{'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/124 Safari/537.36'}`
- scripts/classify_missing.py:51 = `{'User-Agent': 'Mozilla/5.0 (compatible; umiya-classify/1.0)'}`
- scripts/nifty1000_notices.py:44 = `{'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/124 Safari/537.36', 'Referer': 'https://www.ni`
- scripts/nsdl_fpi.py:35 = `{'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64)'}`
- scripts/nse_classification.py:67 = `{'User-Agent': 'Mozilla/5.0 (compatible; umiya-classify/1.0)'}`
- scripts/sync_nse_reference.py:42 = `{'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/124 Safari/537.36'}`
- src/core/nse_web.py:19 = `'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/140.0 Safari/537.36'`

## `KEEP` x7 [CONFLICT]
- scripts/build_fonts.py:24 = `('latin', 'latin-ext')`
- scripts/nse_compare.py:42 = `['date', 'mkt', 'series', 'symbol', 'close', 'prev_close', 'high', 'low', 'volume', 'value']`
- scripts/owner_cleanup.py:56 = `('main', 'agent/*', '*stage4b*', 'audit-backup-*', 'archive/*', 'fix/r2-membership-test-live-change')`
- scripts/research_regime_sweep.py:84 = `(1.0, 2.0, 3.0)`
- src/core/disk_memo.py:28 = `2`
- src/loaders/nse_history.py:27 = `['date', 'mkt', 'series', 'symbol', 'close', 'prev_close', 'high', 'low', 'volume', 'value']`
- src/ui/watchlist_lines.py:84 = `'keep'`

## `INDICES` x6 [CONFLICT]
- nse_index_rebuild/blind_review_compare.py:12 = `{'NIFTY_MIDCAP_150', 'NIFTY_SMALLCAP_250', 'NIFTY_MICROCAP_250', 'NIFTY_TOTAL_MARKET'}`
- scripts/nse_earnings_review.py:58 = `['Nifty 50', 'Nifty Next 50', 'Nifty Midcap 150', 'Nifty Smallcap 250', 'Nifty 500']`
- scripts/research/score_skip_universes.py:40 = `['nifty_50', 'nifty_next_50', 'nifty_100', 'nifty_midcap_150', 'nifty_smallcap_250', 'nifty_microcap_250', 'nifty_500', `
- scripts/screener_earnings_measure.py:73 = `{'nifty_50': 'Nifty 50', 'nifty_next_50': 'Nifty Next 50', 'nifty_midcap_150': 'Nifty Midcap 150', 'nifty_smallcap_250':`
- src/engine/earnings_review.py:18 = `('Nifty 50', 'Nifty Next 50', 'Nifty Midcap 150', 'Nifty Smallcap 250', 'Nifty 500')`
- src/engine/index_universe.py:27 = `{'nifty_50': 'Nifty 50', 'nifty_100': 'Nifty 100', 'nifty_500': 'Nifty 500', 'nifty_midcap_150': 'Nifty Midcap 150', 'ni`

## `HISTORY` x6 [CONFLICT]
- nse_index_rebuild/freeze_history.py:17 = `os.path.join(HERE, '..', 'data', 'membership_history.json')`
- scripts/check_index_anchor.py:27 = `ROOT / 'data' / 'membership_history.json'`
- scripts/collect_nse_total_market.py:40 = `ROOT / 'data' / 'nse_indices_history.parquet'`
- scripts/extend_membership_from_notices.py:40 = `ROOT / 'data' / 'membership_history.json'`
- scripts/index_symbol_map.py:31 = `Path(__file__).resolve().parents[1] / 'data' / 'membership_history.json'`
- scripts/nifty1000_notices.py:40 = `ROOT / 'data' / 'membership_history.json'`

## `WINDOWS` x6 [CONFLICT]
- scripts/research/cost_and_index_tax.py:27 = `(('Nifty 500 2010-26', 'nifty_500', '2010-01-01'), ('750 2026', 'nifty_total_market', '2026-01-01'))`
- scripts/research_lookback_sweep.py:55 = `(1, 3, 6, 9, 12)`
- scripts/sectors_mockup_figures.py:85 = `(1, 3, 6, 9, 12)`
- src/engine/dashboard_insights.py:423 = `(1, 3, 6)`
- src/engine/indices_page.py:39 = `(1, 3, 6, 9, 12)`
- src/engine/sectors_page.py:30 = `ip.WINDOWS`

## `MIN_STOCKS` x6 [CONFLICT]
- scripts/research/decile_split.py:45 = `100`
- scripts/sectors_mockup_figures.py:84 = `5`
- src/engine/momentum_health.py:35 = `100`
- src/engine/sector_breadth.py:31 = `2`
- src/engine/sectors_page.py:29 = `5`
- src/ui/views/sector_view.py:39 = `2`

## `TOLERANCE` x5 [CONFLICT]
- scripts/audit_gaps_against_bse.py:55 = `bse_fill.TOLERANCE`
- scripts/collect_nse_total_market.py:37 = `0.0005`
- scripts/verify_bse_fill.py:40 = `0.02`
- src/loaders/bse_fill.py:47 = `0.02`
- src/loaders/screener_restatement.py:45 = `0.01`

## `BASE` x5 [CONFLICT]
- scripts/bse_bhavcopy.py:39 = `'https://www.bseindia.com/download/BhavCopy/Equity/'`
- scripts/build_tejhq_actions.py:29 = `'https://huggingface.co/datasets/tejhq/indian-markets/resolve/main/actions/nse_{year}.parquet'`
- scripts/nsdl_fpi.py:34 = `'https://www.fpi.nsdl.co.in/web/Reports/'`
- scripts/nse_classification.py:68 = `'https://www.screener.in'`
- src/loaders/screener_loader.py:56 = `'https://www.screener.in'`

## `DELAY_S` x5 [CONFLICT]
- scripts/build_benchmark_indices.py:35 = `1.0`
- scripts/build_benchmarks.py:39 = `1.5`
- scripts/collect_nse_indices.py:47 = `0.1`
- scripts/nse_collect.py:56 = `2.5`
- src/loaders/ss_prices.py:45 = `3.0`

## `PATH` x4 [CONFLICT]
- nse_index_rebuild/merge_into_history.py:16 = `os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'membership_history.json')`
- nse_index_rebuild/validate_history.py:12 = `os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'membership_history.json')`
- src/engine/book_exposure.py:26 = `Path(__file__).resolve().parents[2] / 'data' / 'book_exposure.csv'`
- src/engine/earnings_review.py:17 = `Path(__file__).resolve().parents[2] / 'data' / 'reference' / 'nse_earnings_review.csv'`

## `FILES` x4 [CONFLICT]
- nse_index_rebuild/wayback_check.py:3 = `{'NIFTY_50': 'ind_nifty50list.csv', 'NIFTY_NEXT_50': 'ind_niftynext50list.csv', 'NIFTY_MIDCAP_150': 'ind_niftymidcap150l`
- scripts/check_index_anchor.py:31 = `{'nifty_50': 'ind_nifty50list.csv', 'nifty_next_50': 'ind_niftynext50list.csv', 'nifty_midcap_150': 'ind_niftymidcap150l`
- src/loaders/app_pack.py:39 = `('data/backtest_reference.json', 'data/benchmark_indices.csv', 'data/benchmarks.csv', 'data/book_exposure.csv', 'data/br`
- src/ui/views/dashboard_home_view.py:41 = `{'spreads': ROOT / 'data' / 'momentum_health.csv', 'latest_q': ROOT / 'data' / 'momentum_health_latest.json', 'nsdl': RO`

## `WINDOW` x4 [CONFLICT]
- scripts/audit_against_screener.py:43 = `5`
- scripts/audit_long_prices.py:51 = `10`
- src/engine/book_risk.py:37 = `126`
- src/engine/liquidity.py:18 = `20`

## `CRORE` x4 [CONFLICT]
- scripts/build_nse_long_prices.py:65 = `10000000.0`
- src/engine/book_risk.py:41 = `10000000.0`
- src/engine/liquidity.py:21 = `10000000.0`
- src/engine/ultra_nano.py:30 = `10000000`

## `SIZES` x4 [CONFLICT]
- scripts/update_membership_history.py:23 = `{'nifty_1000': 1000}`
- src/engine/book_exposure.py:28 = `('Large', 'Mid', 'Small', 'Micro', 'Nano Cap', 'Ultra Nano Cap', 'Other')`
- src/engine/dashboard_insights.py:417 = `(('Large', 'nifty100', 'nifty200_mom30', 'nifty200'), ('Mid', 'midcap150', 'midcap150_mom50', 'midcap150'), ('Small', 's`
- src/engine/indices_page.py:35 = `(('Large', 'nifty_100'), ('Mid', 'nifty_midcap_150'), ('Small', 'nifty_smallcap_250'), ('Micro', 'nifty_microcap_250'))`

## `SCHEMA_VERSION` x4 [CONFLICT]
- src/core/membership_history.py:22 = `2`
- src/engine/membership.py:41 = `1`
- src/engine/track_record.py:47 = `1`
- src/loaders/trading_days.py:47 = `1`

## `SERIES` x4 [CONFLICT]
- src/engine/extra_universe.py:57 = `('EQ', 'BE')`
- src/loaders/benchmark_indices.py:48 = `{TOTAL_MARKET: ('Nifty Total Market', 'NFTYTOTMKT', 'AONETOTAL'), 'nifty200': ('Nifty 200', 'CNX200INDE', None), 'nifty5`
- src/loaders/nse_adjusted.py:40 = `('EQ', 'BE', 'RR')`
- src/ui/tokens.py:73 = `{'The book': 's_book', 'Model book': 's_book', 'This rule': 's_book', 'Nifty Total Market': 's_market', 'Nifty 500': 's_`

## `_JS` x4 [CONFLICT]
- src/ui/holdings_store.py:23 = `"\nexport default function(component) {\n  const { data, setStateValue } = component;\n  const KEY = %s;\n  let stored =`
- src/ui/lw_chart.py:274 = `'\nconst root=document.getElementById(\'root\');\n/* Ranges (S193 H2): every series keeps its full data in FULL; SPEC ho`
- src/ui/screener_table.py:599 = `'\n// More columns to the right: a fade on the right edge while there are\n// (audit F34: "VOL..." and "TECHNIC..." were`
- src/ui/watchlist_store.py:33 = `"\nexport default function(component) {\n  const { data, setStateValue } = component;\n  const KEY = %s;\n  let stored =`

## `HERE` x3 [same-value]
- nse_index_rebuild/blind_review_compare.py:10 = `os.path.dirname(os.path.abspath(__file__))`
- nse_index_rebuild/crosscheck_inclexcl.py:19 = `os.path.dirname(os.path.abspath(__file__))`
- nse_index_rebuild/freeze_history.py:16 = `os.path.dirname(os.path.abspath(__file__))`

## `KEY` x3 [CONFLICT]
- nse_index_rebuild/merge_into_history.py:17 = `{'NIFTY_50': 'nifty_50', 'NIFTY_NEXT_50': 'nifty_next_50', 'NIFTY_MIDCAP_150': 'nifty_midcap_150', 'NIFTY_SMALLCAP_250':`
- nse_index_rebuild/validate_history.py:9 = `{'NIFTY_50': 'nifty_50', 'NIFTY_NEXT_50': 'nifty_next_50', 'NIFTY_MIDCAP_150': 'nifty_midcap_150', 'NIFTY_SMALLCAP_250':`
- src/ui/system_param.py:19 = `'cfg_system'`

## `MON` x3 [CONFLICT]
- nse_index_rebuild/parse_events.py:13 = `['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December`
- src/ui/views/backtest_view.py:55 = `['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']`
- src/ui/views/portfolio_page.py:63 = `['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']`

## `REPO` x3 [CONFLICT]
- research/compare_existing_vs_profile2.py:30 = `Path(__file__).resolve().parents[1]`
- research/evaluate_recent_horizons.py:31 = `Path(__file__).resolve().parents[1]`
- scripts/owner_cleanup.py:53 = `'Pareshking/Paresh'`

## `API` x3 [CONFLICT]
- scripts/actions_minutes.py:20 = `'https://api.github.com'`
- scripts/ci_already_validated.py:27 = `'https://api.github.com'`
- scripts/sync_nse_holidays.py:47 = `'https://www.nseindia.in' + API_PATH`

## `TOL` x3 [CONFLICT]
- scripts/audit_baseline.py:48 = `1e-09`
- scripts/audit_raw_bars.py:53 = `1e-06`
- scripts/replay_frozen_month.py:39 = `1e-12`

## `HEADERS` x3 [CONFLICT]
- scripts/bse_bhavcopy.py:38 = `['-A', 'Mozilla/5.0', '-e', 'https://www.bseindia.com/markets/MarketInfo/BhavCopy.aspx']`
- scripts/fetch_nse_bhavcopy.py:30 = `{'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/140.0 Safari/537.36', 'Referer': 'https://www.`
- src/loaders/ss_prices.py:43 = `{'User-Agent': 'Mozilla/5.0 (compatible; umiya-ohlcv/1.0)', 'Accept': 'application/json'}`

## `HISTORY_PATH` x3 [CONFLICT]
- scripts/build_extra_universe.py:32 = `ROOT / 'data' / 'nanocap_membership.json'`
- src/engine/membership.py:40 = `Path(__file__).resolve().parents[2] / 'data' / 'membership_history.json'`
- src/loaders/extra_universe_loader.py:253 = `os.path.join(REPO_DATA_DIR, 'nanocap_membership.json')`

## `TOTAL_MARKET` x3 [CONFLICT]
- scripts/build_extra_universe.py:33 = `ROOT / 'data' / 'indices' / 'ind_niftytotalmarket_list.csv'`
- src/engine/backtest_page.py:41 = `'nifty_total_market'`
- src/loaders/benchmark_indices.py:45 = `'nifty_total_market'`

## `TV_FILE` x3 [CONFLICT]
- scripts/build_extra_universe.py:34 = `ROOT / 'data' / 'nse_tv_classification.csv'`
- scripts/nse_classification.py:64 = `os.path.join(ROOT, 'data', 'nse_tv_classification.csv')`
- scripts/s226_measure.py:49 = `os.path.join(ROOT, 'data', 'nse_tv_classification.csv')`

## `INDEX_KEY` x3 [CONFLICT]
- scripts/build_momentum_health.py:33 = `'nifty_500'`
- scripts/extend_membership_from_notices.py:43 = `'nifty_total_market'`
- src/engine/system_momentum.py:32 = `{SYSTEM_750: 'nifty_total_market', SYSTEM_1000: 'nifty_1000'}`

## `SOURCES` x3 [CONFLICT]
- scripts/check_nifty500_against_wayback.py:45 = `['nseindia.com/content/indices/ind_cnx500list.csv', 'archives.nseindia.com/content/indices/ind_nifty500list.csv', 'nifty`
- src/loaders/app_source.py:53 = `_PERSISTENT.setdefault('app_source.SOURCES', {})`
- src/ui/views/actions_view.py:29 = `['Model book', 'My holdings']`

## `DATASET` x3 [CONFLICT]
- scripts/check_observed_sessions.py:30 = `'trading_sessions/observed'`
- src/loaders/app_pack.py:32 = `'app/pack'`
- src/loaders/nse_indices.py:36 = `'indices/nse_close_all'`

## `POLL_S` x3 [CONFLICT]
- scripts/cold_start_probe.py:46 = `5`
- scripts/portfolio_production_qa.py:37 = `5`
- scripts/production_qa.py:68 = `10`

## `API_PATH` x3 [CONFLICT]
- scripts/collect_fii_dii.py:32 = `'/api/fiidiiTradeReact'`
- scripts/sync_nse_holidays.py:45 = `'/api/holiday-master'`
- src/loaders/nse_backfill.py:42 = `'/api/corporates-corporateActions'`

## `MONTHS` x3 [CONFLICT]
- scripts/collect_nse_dii.py:39 = `{m: i for i, m in enumerate(['january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'oct`
- scripts/nse_earnings_review.py:298 = `{'Jun': 1, 'Sep': 2, 'Dec': 3, 'Mar': 4}`
- scripts/parse_index_notices.py:20 = `{m: i for i, m in enumerate(['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'Oct`

## `DATASETS` x3 [CONFLICT]
- scripts/nse_collect.py:48 = `{'prices': ('nse/prices_daily', 'archive/nse/prices_daily'), 'corporate_actions': ('nse/corporate_actions', 'archive/nse`
- scripts/r2_screener_history.py:28 = `('prices/screener', 'prices/screener/bootstrap')`
- src/core/datasets.py:85 = `(Dataset('data/benchmarks.csv', 'Nifty 500 and Nifty 50', 'date', DAILY, 'daily_sync.yml', 'scripts/build_benchmarks.py'`

## `CASH` x3 [CONFLICT]
- scripts/research/exit_rules.py:31 = `0.065`
- scripts/research/fixed_buys.py:30 = `[]`
- scripts/research/rs_daily_exit_cash.py:23 = `0.065`

## `HALF` x3 [same-value]
- scripts/research/indicator_screen.py:42 = `pd.Timestamp('2018-01-01')`
- scripts/research/loose_exit_checks.py:42 = `pd.Timestamp('2018-01-01')`
- scripts/research/rs_supertrend.py:37 = `pd.Timestamp('2018-01-01')`

## `RULES` x3 [CONFLICT]
- scripts/research/loose_exit_checks.py:45 = `{'monthly reset': {}, 'six-monthly reset': {'hold_cap': cfg['hold_cap'], 'hold_cap_from': None, 'buy_size': cfg['buy_siz`
- scripts/research/rebalance_rules_after_tax.py:187 = `{'1 monthly_reset': {}, '2 owner': {'hold_cap': 0.15, 'buy_size': 0.05}, '3 annual_reset': {'hold_cap': 0.15, 'buy_size'`
- src/ui/rule_settings.py:26 = `{'cfg_r_top_n': (int(_CFG['top_n']), 1, 100), 'cfg_r_keep': (int(_CFG['buffer_n']), 1, 750), 'cfg_r_ema': (int(_CFG['ema`

## `COST` x3 [CONFLICT]
- scripts/research/rebalance_rules_after_tax.py:39 = `0.003 / 2`
- scripts/research/rs_daily_exit.py:36 = `0.003`
- scripts/research/rs_daily_exit_cash.py:22 = `0.003`

## `SYSTEMS` x3 [CONFLICT]
- scripts/s198_measure.py:73 = `{'750': {'name': 'Nifty 750', 'sector_key': '750', 'costs': (30.0,)}, '1000': {'name': 'Nifty 1000', 'sector_key': '1000`
- src/engine/extra_universe.py:36 = `(SYSTEM_750, SYSTEM_1000, SYSTEM_NANO, SYSTEM_COMBINED)`
- src/engine/system_momentum.py:33 = `(SYSTEM_750, SYSTEM_1000, SYSTEM_NANO)`

## `_SEEN` x3 [CONFLICT]
- src/core/code_reload.py:40 = `{}`
- src/ui/holdings_store.py:19 = `'_hl_seen'`
- src/ui/watchlist_store.py:28 = `'_wl_seen'`

## `_LOCK` x3 [CONFLICT]
- src/core/code_reload.py:48 = `getattr(sys, _LOCK_NAME, None)`
- src/core/startup_metrics.py:25 = `threading.Lock()`
- src/loaders/app_pack.py:87 = `threading.Lock()`

## `DEFAULT_INDEX` x3 [CONFLICT]
- src/engine/backtest_page.py:27 = `'nifty_500'`
- src/engine/index_universe.py:36 = `'nifty_500'`
- src/engine/membership.py:42 = `'NIFTY TOTAL MARKET'`

## `MIN_SESSIONS` x3 [CONFLICT]
- src/engine/book_risk.py:38 = `60`
- src/engine/liquidity.py:19 = `15`
- src/loaders/former_members.py:36 = `60`

## `FILE` x3 [CONFLICT]
- src/engine/pit_breadth.py:51 = `__import__('pathlib').Path(__file__).resolve().parents[2] / 'data' / 'breadth_history.csv'`
- src/loaders/benchmark_indices.py:42 = `Path(__file__).resolve().parents[2] / 'data' / 'benchmark_indices.csv'`
- src/loaders/benchmark_store.py:30 = `Path(__file__).resolve().parents[2] / 'data' / 'benchmarks.csv'`

## `DASH` x3 [CONFLICT]
- src/ui/formats.py:30 = `'–'`
- src/ui/missing_words.py:20 = `'–'`
- src/ui/stock_lines.py:30 = `formats.DASH`

## `_CSS` x3 [CONFLICT]
- src/ui/screener_table.py:497 = `'\n*{box-sizing:border-box}\nbody{margin:0;font-family:\'IBM Plex Sans\',-apple-system,\'Segoe UI\',Roboto,sans-serif;co`
- src/ui/views/guide_view.py:22 = `"<style>\n.gd{max-width:760px;font-family:'IBM Plex Sans',system-ui,sans-serif;color:var(--c-text_2);\n    font-size: va`
- src/ui/views/market_questions_view.py:27 = `'<style>\n.mq-scale{position:relative;margin:4px 0 4px;height:22px}\n.mq-scale .bar{position:absolute;left:0;right:0;top`

## `DIR` x2 [CONFLICT]
- nse_index_rebuild/blind_review_compare.py:11 = `os.path.join(HERE, 'reference', 'blind_review')`
- src/loaders/nse_prices.py:59 = `Path(__file__).resolve().parents[2] / 'data' / 'nse_prices'`

## `SEARCH` x2 [CONFLICT]
- nse_index_rebuild/parse_events.py:81 = `{'NIFTY_50': '(?:cnx\\s*)?nifty\\s*50\\b(?!\\s*(?:value|equal|shariah|alpha|low|high|arbitrage|\\d))|s&p\\s*cnx\\s*nifty`
- scripts/nse_classification.py:70 = `BASE + '/api/company/search/?q={}&v=3'`

## `UNIVERSE_CSV` x2 [CONFLICT]
- research/compare_existing_vs_profile2.py:76 = `Path(app_config.INDICES_DIR) / 'ind_niftytotalmarket_list.csv'`
- research/evaluate_recent_horizons.py:83 = `Path(INDICES_DIR) / 'ind_niftytotalmarket_list.csv'`

## `MONTHS_WINDOW` x2 [CONFLICT]
- research/compare_existing_vs_profile2.py:78 = `8`
- research/evaluate_recent_horizons.py:90 = `12`

## `TOP_N` x2 [same-value]
- research/compare_existing_vs_profile2.py:79 = `20`
- research/evaluate_recent_horizons.py:91 = `20`

## `COST_BPS` x2 [same-value]
- research/compare_existing_vs_profile2.py:80 = `30.0`
- research/evaluate_recent_horizons.py:92 = `30.0`

## `BUFFER_N` x2 [same-value]
- research/compare_existing_vs_profile2.py:81 = `None`
- research/evaluate_recent_horizons.py:93 = `None`

## `SIZING` x2 [same-value]
- research/compare_existing_vs_profile2.py:84 = `{'EW': {'weight_method': 'Equal Weight', 'stock_cap': 1.0, 'sector_cap': 1.0, 'use_sectors': False}, 'IV': {'weight_meth`
- research/evaluate_recent_horizons.py:112 = `{'EW': {'weight_method': 'Equal Weight', 'stock_cap': 1.0, 'sector_cap': 1.0, 'use_sectors': False}, 'IV': {'weight_meth`

## `CACHE_CANDIDATES` x2 [CONFLICT]
- research/compare_existing_vs_profile2.py:96 = `[Path(app_config.PRICES_FILE), Path('/tmp/data_cache/prices.parquet')]`
- research/evaluate_recent_horizons.py:131 = `[Path(PRICES_FILE), Path('/tmp/data_cache/prices.parquet')]`

## `STEP` x2 [same-value]
- scripts/audit_against_screener.py:42 = `np.log(1.05)`
- scripts/audit_long_prices.py:48 = `np.log(1.05)`

## `MIN_GAP` x2 [same-value]
- scripts/audit_gaps_against_bse.py:53 = `5`
- src/loaders/bse_fill.py:45 = `5`

## `PAGE_TIMEOUT_S` x2 [CONFLICT]
- scripts/audit_page_bench.py:37 = `300`
- scripts/production_qa.py:1169 = `90.0`

## `REF` x2 [CONFLICT]
- scripts/audit_raw_bars.py:51 = `Path(__file__).resolve().parents[1] / 'data' / 'reference' / 'nse'`
- src/loaders/nse_calendar.py:21 = `Path(__file__).resolve().parents[2] / 'data' / 'reference' / 'nse'`

## `SEED_DAYS` x2 [CONFLICT]
- scripts/build_benchmark_indices.py:37 = `10000`
- scripts/build_benchmarks.py:40 = `1825`

## `UNIVERSES` x2 [CONFLICT]
- scripts/build_breadth_history.py:51 = `{'total_market': 'nifty_total_market', 'nifty500': 'nifty_500'}`
- scripts/research/exit_universes.py:34 = `{'nifty_50': '2010-01-01', 'nifty_100': '2010-01-01', 'nifty_500': '2010-01-01', 'nifty_midcap_150': '2016-05-01', 'nift`

## `DEFAULT_PATH` x2 [CONFLICT]
- scripts/build_classification_history.py:15 = `ROOT / 'data/nse_tv_classification.csv'`
- scripts/build_market_cap_history.py:19 = `ROOT / 'data/nse_market_caps.csv'`

## `REQUIRED` x2 [CONFLICT]
- scripts/build_classification_history.py:16 = `{'Symbol', 'TV_Sector', 'TV_Industry'}`
- scripts/build_market_cap_history.py:20 = `{'Symbol', 'MarketCap', 'AsOf', 'Source'}`

## `LIST_PATH` x2 [CONFLICT]
- scripts/build_extra_universe.py:31 = `ROOT / 'data' / 'indices' / 'ind_nanocap_list.csv'`
- src/loaders/extra_universe_loader.py:25 = `os.path.join(REPO_DATA_DIR, 'indices', 'ind_nanocap_list.csv')`

## `CLOSE_FILE` x2 [same-value]
- scripts/build_nse_long_prices.py:58 = `'nse_long_close.parquet'`
- src/loaders/nse_long.py:46 = `'nse_long_close.parquet'`

## `VALUE_FILE` x2 [same-value]
- scripts/build_nse_long_prices.py:59 = `'nse_long_value.parquet'`
- src/loaders/nse_long.py:47 = `'nse_long_value.parquet'`

## `REPORT_FILE` x2 [same-value]
- scripts/build_nse_long_prices.py:60 = `'nse_long_report.json'`
- src/loaders/nse_long.py:48 = `'nse_long_report.json'`

## `KINDS` x2 [CONFLICT]
- scripts/build_tejhq_actions.py:30 = `('split', 'bonus', 'consolidation', 'demerger')`
- src/ui/dash_charts.py:29 = `('month', 'bars', 'shared', 'segbar', 'breadth', 'growth', 'holdings', 'history', 'lines', 'trows', 'rel', 'pairs', 'lma`

## `LOG_PATH` x2 [CONFLICT]
- scripts/check_corporate_actions.py:42 = `Path('data/corporate_actions_log.json')`
- src/engine/corporate_actions.py:172 = `Path(__file__).resolve().parents[2] / 'data' / 'corporate_actions_log.json'`

## `ROOT_DIR` x2 [same-value]
- scripts/check_ranking_frames.py:32 = `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))`
- scripts/sync_data.py:13 = `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))`

## `SCREENER_IDS` x2 [CONFLICT]
- scripts/check_symbol_changes.py:66 = `ROOT / 'data' / 'screener_company_ids.json'`
- src/loaders/benchmark_store.py:40 = `{'nifty500': 'CNX500', 'nifty50': 'NIFTY'}`

## `WORKFLOW` x2 [CONFLICT]
- scripts/ci_already_validated.py:28 = `'v1-full-validation.yml'`
- src/core/sync_all.py:29 = `'screener_catchup.yml'`

## `METRICS_ID` x2 [same-value]
- scripts/cold_start_probe.py:40 = `'umiya-startup-metrics'`
- scripts/production_qa.py:74 = `'umiya-startup-metrics'`

## `READY_BUDGET_S` x2 [CONFLICT]
- scripts/cold_start_probe.py:45 = `int(os.getenv('UMIYA_READY_BUDGET_S', '1500'))`
- scripts/production_qa.py:67 = `int(os.getenv('UMIYA_READY_BUDGET_S', '420'))`

## `METRICS_WAIT_S` x2 [CONFLICT]
- scripts/cold_start_probe.py:48 = `int(os.getenv('UMIYA_METRICS_WAIT_S', '600'))`
- scripts/production_qa.py:224 = `int(os.getenv('UMIYA_METRICS_WAIT_S', '180'))`

## `TABS` x2 [same-value]
- scripts/cold_start_probe.py:49 = `['Dashboard', 'Actions', 'Screener', 'Portfolio', 'Market', 'Indices', 'Sectors', 'Watchlist', 'Backtest', 'Configuratio`
- scripts/production_qa.py:226 = `['Dashboard', 'Actions', 'Screener', 'Portfolio', 'Market', 'Indices', 'Sectors', 'Watchlist', 'Backtest', 'Configuratio`

## `PAGE` x2 [CONFLICT]
- scripts/collect_fii_dii.py:33 = `'/reports/fii-dii'`
- scripts/nse_classification.py:69 = `BASE + '/company/{}/'`

## `HOME_PATH` x2 [CONFLICT]
- scripts/collect_results_calendar.py:50 = `'/companies-listing/corporate-filings-event-calendar'`
- scripts/sync_nse_holidays.py:44 = `'/resources/exchange-communication-holidays'`

## `HOME` x2 [same-value]
- scripts/collect_results_calendar.py:53 = `'https://www.nseindia.in' + HOME_PATH`
- scripts/sync_nse_holidays.py:46 = `'https://www.nseindia.in' + HOME_PATH`

## `LABEL` x2 [CONFLICT]
- scripts/data_catchup.py:67 = `'scheduled-failure'`
- src/loaders/app_pack.py:33 = `'app_pack'`

## `LEDGER` x2 [CONFLICT]
- scripts/extend_membership_from_notices.py:41 = `ROOT / 'data' / 'membership_notices.json'`
- scripts/nifty1000_notices.py:39 = `ROOT / 'data' / 'reference' / 'nse' / 'nifty1000_notices.json'`

## `DEFAULT_START` x2 [CONFLICT]
- scripts/extend_membership_from_notices.py:45 = `'2025-12-31'`
- src/engine/backtest_page.py:28 = `pd.Period('2010-01', 'M')`

## `APP` x2 [CONFLICT]
- scripts/headless_smoke.py:24 = `str(Path(__file__).resolve().parents[1] / 'app.py')`
- scripts/keep_awake.py:22 = `'[data-testid="stAppViewContainer"]'`

## `PIPELINE` x2 [same-value]
- scripts/import_nse_history.py:36 = `'nse-ledger-v1'`
- scripts/nse_collect.py:55 = `'nse-ledger-v1'`

## `SYMBOLCHANGE` x2 [CONFLICT]
- scripts/index_symbol_map.py:32 = `Path(__file__).resolve().parents[1] / 'data' / 'reference' / 'nse' / 'symbolchange.csv'`
- src/loaders/nse_identity.py:36 = `REFERENCE / 'symbolchange.csv'`

## `NAME` x2 [CONFLICT]
- scripts/nifty1000_notices.py:46 = `'Nifty 1000'`
- src/engine/extra_universe.py:24 = `'NANO CAP'`

## `_HEADING` x2 [CONFLICT]
- scripts/nifty1000_notices.py:51 = `re.compile('(Exclusion|Inclusion)s? of (.+?) (?:from|in) Nifty', re.I)`
- scripts/parse_index_notices.py:38 = `re.compile('^\\s*(?:\\d{1,2}\\)\\s+)?(Nifty[^.:,]{1,70}?)\\s*$')`

## `MEASURES` x2 [CONFLICT]
- scripts/nse_earnings_review.py:59 = `['sales_agg_yoy', 'sales_median_yoy', 'pat_agg_yoy', 'pat_median_yoy']`
- src/engine/earnings_review.py:19 = `('pat_agg_yoy', 'pat_median_yoy', 'sales_agg_yoy', 'sales_median_yoy')`

## `TRADING_DAYS` x2 [CONFLICT]
- scripts/nse_sample_check.py:48 = `ROOT / 'data' / 'nse_trading_days.json'`
- scripts/research_lookback_sweep.py:189 = `252`

## `_ROW` x2 [CONFLICT]
- scripts/parse_index_notices.py:34 = `re.compile('^\\s*(\\d{1,3})\\s+(.*?)\\s{2,}([A-Z0-9][A-Z0-9&\\-]*)\\s*$')`
- src/loaders/screener_quarters.py:36 = `re.compile('<tr[^>]*>(.*?)</tr>', re.S | re.I)`

## `VIEWPORTS` x2 [CONFLICT]
- scripts/portfolio_production_qa.py:32 = `{'portfolio_desktop_1280x800': (1280, 800), 'portfolio_mobile_390x844': (390, 844)}`
- scripts/production_qa.py:230 = `{'desktop_1920x1080': (1920, 1080), 'desktop_1440x900': (1440, 900), 'desktop_1366x768': (1366, 768), 'desktop_1280x800'`

## `RULE` x2 [same-value]
- scripts/research/cost_and_index_tax.py:26 = `'4 semi_reset'`
- scripts/research/dividend_gap.py:45 = `'4 semi_reset'`

## `EMAS` x2 [CONFLICT]
- scripts/research/exit_grid.py:23 = `(50, 100, 150, 200, 250)`
- scripts/research_regime_sweep.py:85 = `(20, 50, 100, 200)`

## `PERIODS` x2 [CONFLICT]
- scripts/research/score_skip_engine.py:34 = `{'all': ('2010-01', '2026-12'), '2010-17': ('2010-01', '2017-12'), '2018-26': ('2018-01', '2026-12')}`
- src/ui/stock_lines.py:28 = `(1, 3, 6, 9, 12)`

## `_INPUTS` x2 [same-value]
- scripts/research_lookback_sweep.py:122 = `None`
- scripts/research_regime_sweep.py:123 = `None`

## `SCORES` x2 [same-value]
- scripts/research_regime_sweep.py:87 = `('sharpe', 'return')`
- src/ui/rule_settings.py:22 = `('sharpe', 'return')`

## `GROSS_PTS` x2 [same-value]
- scripts/screener_earnings.py:65 = `5.0`
- scripts/screener_earnings_measure.py:88 = `5.0`

## `SCOPES` x2 [CONFLICT]
- scripts/screener_earnings.py:71 = `('all', 'ex_financials')`
- src/engine/earnings_review.py:118 = `{'all': 'All companies', 'ex_financials': 'Without financials'}`

## `EX_TATA` x2 [CONFLICT]
- scripts/screener_earnings.py:92 = `{'Q2FY26', 'Q3FY26', 'Q2FY27'}`
- scripts/screener_earnings_measure.py:86 = `{'Q2FY26', 'Q3FY26'}`

## `INDEX_SYMBOLS` x2 [CONFLICT]
- scripts/sync_fo_symbols.py:30 = `{'NIFTY', 'BANKNIFTY', 'FINNIFTY', 'MIDCPNIFTY', 'NIFTYNXT50'}`
- src/loaders/ss_prices.py:48 = `{'CNX500': 'Nifty 500', 'NIFTY': 'Nifty 50'}`

## `DATASET_ROOT` x2 [CONFLICT]
- scripts/track_record_r2_copy.py:26 = `'record/ledger'`
- src/engine/freeze_bundle.py:45 = `'record/freezes'`

## `INDIA` x2 [same-value]
- scripts/update_membership_history.py:15 = `ZoneInfo('Asia/Kolkata')`
- src/core/membership_history.py:23 = `ZoneInfo('Asia/Kolkata')`

## `PRICES_FILE` x2 [CONFLICT]
- src/core/config.py:24 = `os.path.join(DATA_DIR, 'prices.parquet')`
- src/loaders/former_members.py:32 = `REPO_DATA / 'former_member_prices.parquet'`

## `HTTP_HEADERS` x2 [CONFLICT]
- src/core/config.py:183 = `{'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124.0.0.0 Safari/537.36', 'Accept': `
- src/loaders/screener_loader.py:57 = `{'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36', 'Acc`

## `HISTORICAL_INDUSTRIES` x2 [CONFLICT]
- src/engine/backtest_page.py:44 = `Path(__file__).resolve().parents[2] / 'data' / 'reference' / 'historical_industries.csv'`
- src/ui/views/backtest_view.py:52 = `bp.HISTORICAL_INDUSTRIES`

## `HIGH_SESSIONS` x2 [same-value]
- src/engine/exit_watch.py:62 = `126`
- src/ui/stock_lines.py:32 = `126`

## `UNCLASSIFIED` x2 [CONFLICT]
- src/engine/extra_universe.py:59 = `'Unclassified'`
- src/loaders/nse_classification.py:123 = `xu.UNCLASSIFIED`

## `MARKET` x2 [same-value]
- src/engine/market_questions.py:90 = `'Nifty Total Market'`
- src/ui/stock_lines.py:29 = `'Nifty Total Market'`

## `META_FILE` x2 [CONFLICT]
- src/engine/results_calendar.py:18 = `ROOT / 'data' / 'results_calendar_meta.json'`
- src/loaders/former_members.py:33 = `REPO_DATA / 'former_member_prices.json'`

## `EMA_SPANS` x2 [same-value]
- src/engine/sector_breadth.py:29 = `(20, 50, 100, 200)`
- src/engine/sectors_page.py:32 = `(20, 50, 100, 200)`

## `GROUPS` x2 [CONFLICT]
- src/engine/sectors_page.py:31 = `('ahead on both', 'gaining', 'fading', 'behind on both')`
- src/loaders/nse_indices.py:42 = `Path(__file__).resolve().parents[2] / 'data' / 'reference' / 'nse_index_groups.csv'`

## `SOURCE_RANK` x2 [CONFLICT]
- src/loaders/benchmark_indices.py:99 = `{NSE: 0, NSE_DERIVED: 1, 'screener_daily': 2, 'screener_weekly': 3}`
- src/loaders/benchmark_store.py:112 = `{'nse': 0, 'ss': 1, 'kaggle': 2, 'screener': 3}`

## `ISSUER_PREFIX` x2 [same-value]
- src/loaders/bse_fill.py:51 = `9`
- src/loaders/nse_identity.py:40 = `9`

## `PRICE_COLUMNS` x2 [CONFLICT]
- src/loaders/nse_bundle.py:189 = `['date', 'mkt', 'series', 'symbol', 'security', 'prev_close', 'open', 'high', 'low', 'close', 'value', 'volume', 'trades`
- src/loaders/ss_prices.py:49 = `['open', 'high', 'low', 'close']`

## `REFERENCE` x2 [CONFLICT]
- src/loaders/nse_identity.py:35 = `Path(__file__).resolve().parents[2] / 'data' / 'reference' / 'nse'`
- src/ui/views/backtest_view.py:51 = `ROOT / 'data' / 'backtest_reference.json'`

## `MISSING` x2 [CONFLICT]
- src/loaders/nse_indices.py:41 = `Path(__file__).resolve().parents[2] / 'data' / 'reference' / 'nse_index_missing_sessions.csv'`
- src/ui/watchlist_lines.py:35 = `formats.DASH`

## `DOWNLOAD_TIMEOUT_S` x2 [CONFLICT]
- src/loaders/price_source.py:59 = `30`
- src/loaders/ranking_store.py:55 = `int(os.getenv('UMIYA_RANKINGS_TIMEOUT_S', '30'))`

## `RANGE_WHY` x2 [CONFLICT]
- src/ui/dash_charts.py:210 = `{'lately': '12M', 'record': 'all', 'fixed': None}`
- src/ui/stock_chart.py:233 = `'lately'`

## `MINUS` x2 [CONFLICT]
- src/ui/formats.py:29 = `'−'`
- src/ui/watchlist_lines.py:36 = `formats.MINUS`

## `STORAGE_KEY` x2 [CONFLICT]
- src/ui/holdings_store.py:16 = `'mt_holdings_v1'`
- src/ui/watchlist_store.py:25 = `'mt_watchlist_v1'`

## `_TEXT` x2 [CONFLICT]
- src/ui/holdings_store.py:17 = `'hl_text'`
- src/ui/watchlist_store.py:26 = `'wl_text'`

## `_PENDING` x2 [CONFLICT]
- src/ui/holdings_store.py:18 = `'_hl_write'`
- src/ui/watchlist_store.py:27 = `'_wl_write'`

## `_EXPECT` x2 [CONFLICT]
- src/ui/holdings_store.py:20 = `'_hl_expect'`
- src/ui/watchlist_store.py:29 = `'_wl_expect'`

## `INDEX_NAMES` x2 [same-value]
- src/ui/screener_table.py:43 = `{'N50': 'Nifty 50', 'NN50': 'Nifty Next 50', 'MID150': 'Nifty Midcap 150', 'SMALL250': 'Nifty Smallcap 250', 'MICRO250':`
- src/ui/views/stock_view.py:38 = `{'N50': 'Nifty 50', 'NN50': 'Nifty Next 50', 'MID150': 'Nifty Midcap 150', 'SMALL250': 'Nifty Smallcap 250', 'MICRO250':`

## `_PAGE_CSS` x2 [CONFLICT]
- src/ui/theme.py:169 = `Path(__file__).with_name('page.css').read_text(encoding='utf-8')`
- src/ui/views/market_questions_view.py:201 = `'<style>\n.qp{border-top:1px solid var(--c-ink);padding:14px 0 6px;margin:0 0 22px}\n.qp h2{font-size:var(--fs-17)!impor`

## `KICK` x2 [same-value]
- src/ui/views/indices_view.py:25 = `'<p class="dh-kick">{}</p>'`
- src/ui/views/sector_view.py:37 = `'<p class="dh-kick">{}</p>'`

## `NAV` x2 [CONFLICT]
- src/ui/views/indices_view.py:101 = `(('s-valuation', 'P/E'), ('s-earnings', 'Earnings'), ('s-styles', 'Styles'), ('s-lag', 'Lags'), ('s-years', 'Calendar ye`
- src/ui/views/portfolio_page.py:429 = `(('pf-book', 'Current book'), ('pf-exp', 'Sector & size'), ('pf-ret', 'Returns'), ('pf-eq', 'Equity, drawdown & risk'), `

