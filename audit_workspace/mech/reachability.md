# Reachability of non-test code

Roots: `app.py` + every script/module named in `.github/**`, `Dockerfile`, `*.sh`, `.devcontainer`. Edges: static imports (top level and inside functions), `importlib.import_module`, and string paths/module names in code (subprocess calls).

- prod-reachable: 262
- TEST-ONLY (reached only from tests): 8
- UNREACHABLE (neither): 65

## UNREACHABLE

| file | named in a doc? | lines |
|---|---|---|
| audit_workspace/tools/ast_inventory.py | yes | 114 |
| audit_workspace/tools/batches.py | yes | 59 |
| audit_workspace/tools/data_check.py | yes | 54 |
| audit_workspace/tools/docrefs.py | yes | 52 |
| audit_workspace/tools/ledger.py | yes | 34 |
| audit_workspace/tools/manifest.py | yes | 52 |
| audit_workspace/tools/reach.py | yes | 138 |
| audit_workspace/tools/refs.py | yes | 30 |
| audit_workspace/tools/run_tests.sh | yes | 6 |
| audit_workspace/tools/verify_coverage.py | yes | 52 |
| nse_index_rebuild/aliases_from_csv.py | yes | 26 |
| nse_index_rebuild/blind_review_compare.py | yes | 34 |
| nse_index_rebuild/cross_check.py | yes | 36 |
| nse_index_rebuild/gaps.py | yes | 13 |
| nse_index_rebuild/gate_check.py | yes | 24 |
| nse_index_rebuild/merge_into_history.py | yes | 104 |
| nse_index_rebuild/ocr_pdf.py | yes | 25 |
| nse_index_rebuild/refresh_status.py | yes | 15 |
| nse_index_rebuild/trace.py | yes | 20 |
| nse_index_rebuild/wayback_check.py | yes | 69 |
| research/compare_existing_vs_profile2.py | yes | 563 |
| research/evaluate_recent_horizons.py | yes | 613 |
| scripts/audit_baseline.py | yes | 258 |
| scripts/audit_page_bench.py | yes | 168 |
| scripts/build_fonts.py | yes | 54 |
| scripts/build_isin_history.py | yes | 80 |
| scripts/build_tejhq_actions.py | yes | 70 |
| scripts/check_nifty500_against_wayback.py | yes | 146 |
| scripts/fetch_nse_history.py | yes | 37 |
| scripts/nse_earnings_review.py | yes | 612 |
| scripts/page_dates_audit.mjs | yes | 37 |
| scripts/research/backtest_mockup_numbers.py | yes | 275 |
| scripts/research/combos_factorial.py | yes | 127 |
| scripts/research/crash_state_vs_portfolio.py | yes | 95 |
| scripts/research/dividend_gap.py | yes | 120 |
| scripts/research/ema_cross.py | yes | 73 |
| scripts/research/exit_diagnostics.py | yes | 161 |
| scripts/research/exit_grid.py | yes | 86 |
| scripts/research/exit_rules.py | yes | 123 |
| scripts/research/exit_universes.py | yes | 118 |
| scripts/research/fetch_sector_index_closes.py | yes | 41 |
| scripts/research/fixed_buys.py | yes | 106 |
| scripts/research/indicator_screen.py | yes | 230 |
| scripts/research/let_winners_run.py | yes | 99 |
| scripts/research/long_only_momentum_health.py | yes | 95 |
| scripts/research/loose_exit_checks.py | yes | 181 |
| scripts/research/midbreadth_lowvol.py | yes | 63 |
| scripts/research/momentum_abc_overlays.py | yes | 182 |
| scripts/research/overextension_gate.py | yes | 86 |
| scripts/research/qualified_dispersion.py | yes | 85 |
| scripts/research/regime_audit.py | yes | 193 |
| scripts/research/residual_momentum.py | yes | 265 |
| scripts/research/rs_daily_exit.py | yes | 140 |
| scripts/research/rs_daily_exit_cash.py | yes | 78 |
| scripts/research/rs_supertrend.py | yes | 209 |
| scripts/research/score_skip_engine.py | yes | 91 |
| scripts/research/score_skip_sim.py | yes | 34 |
| scripts/research/score_skip_universes.py | yes | 138 |
| scripts/research/special_dividend_line.py | yes | 70 |
| scripts/research/verify_exit.py | yes | 146 |
| scripts/research_regime_sweep.py | yes | 419 |
| scripts/schedule_delays.py | yes | 135 |
| scripts/screener_bootstrap_10y.py | yes | 111 |
| scripts/section_diff.mjs | yes | 70 |
| scripts/sectors_mockup_figures.py | yes | 315 |

## TEST-ONLY

| file | named in a doc? | lines |
|---|---|---|
| scripts/audit_gaps_against_bse.py | yes | 153 |
| scripts/data_dictionary.py | yes | 157 |
| scripts/extend_membership_from_notices.py | yes | 325 |
| scripts/index_symbol_map.py | yes | 186 |
| scripts/research/rrg_vs_stockcharts.py | yes | 121 |
| scripts/research_lookback_sweep.py | yes | 447 |
| scripts/s226_measure.py | yes | 289 |
| src/engine/momentum_crash.py | yes | 126 |

## prod roots and where they are named

- app.py <- (app entrypoint)
- nse_index_rebuild/crosscheck_inclexcl.py <- .github/workflows/nse-index-membership-rebuild.yml
- nse_index_rebuild/freeze_history.py <- .github/workflows/nse-index-membership-rebuild.yml
- nse_index_rebuild/parse_events.py <- .github/workflows/nse-index-membership-rebuild.yml
- nse_index_rebuild/reverse2.py <- .github/workflows/nse-index-membership-rebuild.yml
- nse_index_rebuild/validate_history.py <- .github/workflows/nse-index-membership-rebuild.yml
- r2/consumers/r2_research.py <- .github/workflows/r2-streamlit-production-gate.yml
- r2/consumers/r2_streamlit.py <- .github/workflows/r2-streamlit-production-gate.yml
- scripts/actions_minutes.py <- .github/workflows/actions_minutes.yml
- scripts/alert_green_scan.py <- .github/workflows/schedule_watchdog.yml, .github/workflows/scheduled_failure_alert.yml
- scripts/app_pack.py <- .github/workflows/app_pack.yml
- scripts/audit_against_screener.py <- .github/workflows/nse_long_prices.yml
- scripts/audit_limits.py <- .github/workflows/nse_history_audit.yml, .github/workflows/nse_long_prices.yml
- scripts/audit_long_prices.py <- .github/workflows/nse_long_prices.yml
- scripts/audit_raw_bars.py <- .github/workflows/nse_long_prices.yml
- scripts/bse_bhavcopy.py <- .github/workflows/bse_daily.yml
- scripts/build_backtest_reference.py <- .github/workflows/backtest_reference.yml
- scripts/build_benchmark_indices.py <- .github/workflows/daily_sync.yml
- scripts/build_benchmarks.py <- .github/workflows/daily_sync.yml
- scripts/build_breadth_history.py <- .github/workflows/nse_long_prices.yml
- scripts/build_classification_history.py <- .github/workflows/r2-focused-validation.yml, .github/workflows/r2-historical-evidence-bootstrap.yml
- scripts/build_extra_universe.py <- .github/workflows/daily_sync.yml
- scripts/build_market_cap_history.py <- .github/workflows/r2-focused-validation.yml, .github/workflows/v1-full-validation.yml, .github/workflows/v1-production-qa.yml
- scripts/build_membership_history.py <- .github/workflows/daily_sync.yml, .github/workflows/r2-focused-validation.yml, .github/workflows/r2-historical-evidence-bootstrap.yml
- scripts/build_momentum_health.py <- .github/workflows/momentum_health.yml
- scripts/build_nse_long_prices.py <- .github/workflows/nse_long_prices.yml
- scripts/build_trading_sessions.py <- .github/workflows/r2-focused-validation.yml, .github/workflows/r2_observed_trading_sessions.yml, .github/workflows/r2_session_continuity_audit.yml, .github/workflows/v1-full-validation.yml, .github/workflows/v1-production-qa.yml
- scripts/build_weekly_fill_extra.py <- .github/workflows/daily_sync.yml
- scripts/canonical_parity_check.py <- .github/workflows/canonical_parity.yml, .github/workflows/nse_prices_backfill.yml
- scripts/chart_hover_audit.mjs <- .github/workflows/v1-full-validation.yml
- scripts/check_corporate_actions.py <- .github/workflows/daily_sync.yml, .github/workflows/screener_sync.yml, .github/workflows/weekly_full_sync.yml
- scripts/check_dashboard_requirements.mjs <- .github/workflows/v1-full-validation.yml
- scripts/check_index_anchor.py <- .github/workflows/nse_reference_sync.yml
- scripts/check_long_against_screener.py <- .github/workflows/nse_long_prices.yml
- scripts/check_long_publish.py <- .github/workflows/nse_long_prices.yml
- scripts/check_observed_sessions.py <- .github/workflows/r2_observed_trading_sessions.yml
- scripts/check_ranking_frames.py <- .github/workflows/monthly_track_record.yml, .github/workflows/nse_prices_backfill.yml, .github/workflows/screener_sync.yml
- scripts/check_screener_outvotes.py <- .github/workflows/screener_sync.yml
- scripts/check_symbol_changes.py <- .github/workflows/daily_sync.yml
- scripts/ci_already_validated.py <- .github/workflows/v1-full-validation.yml
- scripts/classify_missing.py <- .github/workflows/daily_sync.yml
- scripts/cold_start_probe.py <- .github/workflows/v1-cold-start-probe.yml
- scripts/collect_fii_dii.py <- .github/workflows/fii_dii.yml
- scripts/collect_nse_dii.py <- .github/workflows/fii_dii.yml
- scripts/collect_nse_indices.py <- .github/workflows/nse_indices.yml
- scripts/collect_nse_total_market.py <- .github/workflows/daily_sync.yml
- scripts/collect_results_calendar.py <- .github/workflows/results_calendar.yml
- scripts/data_catchup.py <- .github/workflows/screener_catchup.yml
- scripts/export_nse_indices_compact.py <- .github/workflows/nse_indices.yml
- scripts/fetch_nse_bhavcopy.py <- .github/workflows/nse_history_import.yml
- scripts/fetch_nse_closes.py <- .github/workflows/v1-full-validation.yml
- scripts/glossary_audit.mjs <- .github/workflows/v1-full-validation.yml
- scripts/headless_smoke.py <- .github/workflows/v1-full-validation.yml
- scripts/import_nse_history.py <- .github/workflows/nse_history_import.yml
- scripts/investigate_raw.py <- .github/workflows/investigate_raw.yml
- scripts/keep_awake.py <- .github/workflows/keep_awake.yml
- scripts/layout_audit.mjs <- .github/workflows/v1-full-validation.yml
- scripts/link_crawl.mjs <- .github/workflows/v1-full-validation.yml
- scripts/merge_actions_log.py <- .github/workflows/daily_sync.yml, .github/workflows/screener_sync.yml
- scripts/nifty1000_notices.py <- .github/workflows/nse_reference_sync.yml
- scripts/nsdl_fpi.py <- .github/workflows/nsdl_fpi.yml
- scripts/nse_classification.py <- .github/workflows/nse_classification.yml
- scripts/nse_collect.py <- .github/workflows/daily_sync.yml, .github/workflows/nse_collect.yml
- scripts/nse_compare.py <- .github/workflows/nse_compare.yml
- scripts/nse_history_audit.py <- .github/workflows/nse_history_audit.yml
- scripts/nse_sample_check.py <- .github/workflows/nse_sample_check.yml
- scripts/number_format_audit.mjs <- .github/workflows/v1-full-validation.yml
- scripts/owner_cleanup.py <- .github/cleanup/archive_tags.tsv, .github/cleanup/branches.tsv, .github/workflows/owner_cleanup.yml
- scripts/portfolio_production_qa.py <- .github/workflows/v1-production-qa.yml
- scripts/precompute_systems.py <- .github/workflows/daily_sync.yml
- scripts/production_qa.py <- .github/workflows/v1-production-qa.yml
- scripts/publish_nse_closes.sh <- .github/workflows/monthly_track_record.yml, .github/workflows/nse_prices_backfill.yml
- scripts/r2_audit.py <- .github/workflows/nse_indices.yml, .github/workflows/r2_observed_trading_sessions.yml, scripts/publish_nse_closes.sh
- scripts/r2_cost_audit.py <- .github/workflows/r2_final_acceptance.yml
- scripts/r2_historical_evidence_bootstrap.py <- .github/workflows/r2-focused-validation.yml, .github/workflows/r2-historical-evidence-bootstrap.yml
- scripts/r2_inventory.py <- .github/workflows/r2_archive_inventory.yml
- scripts/r2_membership_live_validation.py <- .github/workflows/r2_final_acceptance.yml, .github/workflows/r2_membership_consumer_acceptance.yml
- scripts/r2_publish.py <- .github/workflows/bse_daily.yml, .github/workflows/daily_sync.yml, .github/workflows/nse_indices.yml, .github/workflows/nse_long_prices.yml, .github/workflows/r2-historical-evidence-bootstrap.yml, .github/workflows/r2_observed_trading_sessions.yml, .github/workflows/r2_publish_release_asset.yml, .github/workflows/screener_earnings.yml, .github/workflows/screener_sync.yml, scripts/publish_nse_closes.sh
- scripts/r2_recovery_audit.py <- .github/workflows/r2_final_acceptance.yml, .github/workflows/r2_recovery_audit.yml, .github/workflows/r2_retention.yml
- scripts/r2_research_live_validation.py <- .github/workflows/r2_final_acceptance.yml
- scripts/r2_retention.py <- .github/workflows/bse_daily.yml, .github/workflows/r2_retention.yml
- scripts/r2_screener_history.py <- .github/workflows/r2_observed_trading_sessions.yml
- scripts/r2_session_continuity_audit.py <- .github/workflows/r2_session_continuity_audit.yml
- scripts/reconcile_report.py <- .github/workflows/ss_sync.yml
- scripts/replay_frozen_month.py <- .github/workflows/monthly_track_record.yml
- scripts/research/decile_split.py <- .github/workflows/decile_research.yml
- scripts/rights_face_values.py <- .github/workflows/investigate_raw.yml
- scripts/s198_measure.py <- .github/workflows/s198_measure.yml
- scripts/s224_r2_copies.py <- .github/workflows/s198_measure.yml
- scripts/screener_backfill.py <- .github/workflows/screener_sync.yml
- scripts/screener_catchup.py <- .github/workflows/screener_catchup.yml
- scripts/screener_earnings.py <- .github/workflows/screener_earnings.yml
- scripts/sync_data.py <- .github/workflows/daily_sync.yml, .github/workflows/weekly_full_sync.yml
- scripts/sync_fo_symbols.py <- .github/workflows/daily_sync.yml
- scripts/sync_former_member_prices.py <- .github/workflows/daily_sync.yml, .github/workflows/monthly_track_record.yml
- scripts/sync_nse_holidays.py <- .github/workflows/nse_reference_sync.yml
- scripts/sync_nse_prices.py <- .github/workflows/monthly_track_record.yml, .github/workflows/nse_prices_backfill.yml
- scripts/sync_nse_reference.py <- .github/workflows/nse_reference_sync.yml
- scripts/sync_screener.py <- .github/workflows/screener_sync.yml
- scripts/sync_ss.py <- .github/workflows/ss_sync.yml
- scripts/track_record_r2_copy.py <- .github/workflows/daily_sync.yml
- scripts/update_membership_history.py <- .github/workflows/daily_sync.yml
- scripts/update_track_record.py <- .github/workflows/monthly_track_record.yml
- scripts/verify_bse_fill.py <- .github/workflows/nse_long_prices.yml
- src/core/datasets.py <- .github/workflows/screener_catchup.yml
- src/core/tickers.py <- .github/workflows/v1-full-validation.yml
- src/engine/extra_universe.py <- .github/workflows/daily_sync.yml
- src/engine/reconcile.py <- .github/workflows/screener_sync.yml
- src/engine/source_check.py <- .github/workflows/nse_collect.yml
- src/loaders/__init__.py <- .github/workflows/v1-full-validation.yml
- src/loaders/app_pack.py <- .github/workflows/app_pack.yml
- src/loaders/bse_fill.py <- .github/workflows/bse_daily.yml, .github/workflows/nse_long_prices.yml
- src/loaders/nse_adjusted.py <- .github/workflows/investigate_raw.yml, .github/workflows/nse_compare.yml
- src/loaders/nse_bundle.py <- .github/workflows/nse_collect.yml
- src/loaders/nse_classification.py <- .github/workflows/nse_classification.yml
- src/loaders/nse_long.py <- .github/workflows/nse_long_prices.yml
- src/loaders/price_source.py <- .github/workflows/r2-streamlit-production-gate.yml
- src/storage/r2.py <- .github/workflows/bse_daily.yml, .github/workflows/v1-full-validation.yml
- src/storage/reader.py <- .github/workflows/bse_daily.yml
- tests/test_banned_synonyms.py <- .github/workflows/v1-full-validation.yml
- tests/test_build_trading_sessions.py <- .github/workflows/r2-focused-validation.yml, .github/workflows/r2_final_acceptance.yml, .github/workflows/r2_observed_trading_sessions.yml, .github/workflows/v1-full-validation.yml, .github/workflows/v1-production-qa.yml
- tests/test_classification_history.py <- .github/workflows/r2-focused-validation.yml
- tests/test_daily_sync_workflow.py <- .github/workflows/v1-full-validation.yml
- tests/test_launch_slot_10_leftovers.py <- .github/workflows/v1-full-validation.yml
- tests/test_market_cap_history.py <- .github/workflows/r2-focused-validation.yml, .github/workflows/r2_final_acceptance.yml, .github/workflows/v1-full-validation.yml, .github/workflows/v1-production-qa.yml
- tests/test_nse_adjusted.py <- .github/workflows/nse_compare.yml
- tests/test_nse_bundle.py <- .github/workflows/nse_collect.yml, .github/workflows/nse_compare.yml, .github/workflows/nse_sample_check.yml
- tests/test_nse_indices.py <- .github/workflows/nse_indices.yml
- tests/test_nse_sample_check.py <- .github/workflows/nse_sample_check.yml
- tests/test_r2_cost_audit.py <- .github/workflows/r2-focused-validation.yml
- tests/test_r2_historical_consumer.py <- .github/workflows/r2_membership_consumer_acceptance.yml
- tests/test_r2_historical_evidence.py <- .github/workflows/r2-focused-validation.yml, .github/workflows/r2-historical-evidence-bootstrap.yml
- tests/test_r2_inventory.py <- .github/workflows/r2_archive_inventory.yml
- tests/test_r2_membership_live_validation.py <- .github/workflows/r2_membership_consumer_acceptance.yml
- tests/test_r2_publish_manifest.py <- .github/workflows/r2-focused-validation.yml
- tests/test_r2_reader.py <- .github/workflows/r2_research_consumer.yml
- tests/test_r2_recovery_audit.py <- .github/workflows/r2_recovery_audit.yml
- tests/test_r2_research_consumer.py <- .github/workflows/r2_research_consumer.yml
- tests/test_r2_retention.py <- .github/workflows/r2_retention.yml
- tests/test_r2_session_continuity_audit.py <- .github/workflows/r2_session_continuity_audit.yml
- tests/test_r2_streamlit_reader.py <- .github/workflows/r2-streamlit-production-gate.yml
- tests/test_ss_prices.py <- .github/workflows/v1-full-validation.yml
- tests/test_workflow_sequence.py <- .github/workflows/r2-historical-evidence-bootstrap.yml
