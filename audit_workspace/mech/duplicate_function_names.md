# Top-level function names defined in more than one non-test file (196 names)

`same-body` = identical AST body (docstring stripped). `DRIFT` = same name, different bodies.

## `main` x140 [DRIFT]
- nse_index_rebuild/blind_review_compare.py:19-30 hash=db43847a79 (12 lines)
- nse_index_rebuild/crosscheck_inclexcl.py:109-151 hash=3403ae3e25 (43 lines)
- nse_index_rebuild/export_pit.py:40-67 hash=6e6c733b65 (28 lines)
- nse_index_rebuild/freeze_history.py:88-110 hash=bf97756b5b (23 lines)
- nse_index_rebuild/merge_into_history.py:22-90 hash=318060e98c (69 lines)
- nse_index_rebuild/validate_history.py:14-43 hash=e722ae7acb (30 lines)
- research/compare_existing_vs_profile2.py:222-559 hash=6c244f5d9d (338 lines)
- research/evaluate_recent_horizons.py:223-609 hash=19e88a0348 (387 lines)
- scripts/actions_minutes.py:89-108 hash=5454279162 (20 lines)
- scripts/alert_green_scan.py:205-242 hash=63a9d4812f (38 lines)
- scripts/app_pack.py:76-90 hash=1a3aaf6483 (15 lines)
- scripts/audit_against_screener.py:115-150 hash=92574b6c39 (36 lines)
- scripts/audit_baseline.py:213-254 hash=bdd83d7a94 (42 lines)
- scripts/audit_gaps_against_bse.py:117-149 hash=0cbc326f32 (33 lines)
- scripts/audit_limits.py:229-241 hash=9f4ff69bdf (13 lines)
- scripts/audit_long_prices.py:177-220 hash=c37238dfaa (44 lines)
- scripts/audit_page_bench.py:96-164 hash=4eb5c3c39a (69 lines)
- scripts/audit_raw_bars.py:188-224 hash=f94a371fc2 (37 lines)
- scripts/bse_bhavcopy.py:159-175 hash=7dcff7bfa9 (17 lines)
- scripts/build_backtest_reference.py:159-178 hash=60a6515e5e (20 lines)
- scripts/build_benchmark_indices.py:90-152 hash=1e0f59a233 (63 lines)
- scripts/build_benchmarks.py:223-299 hash=88d602bec1 (77 lines)
- scripts/build_breadth_history.py:118-158 hash=01393cd4e8 (41 lines)
- scripts/build_extra_universe.py:54-111 hash=4c3fdc785e (58 lines)
- scripts/build_fonts.py:27-50 hash=c43b1bc668 (24 lines)
- scripts/build_isin_history.py:61-76 hash=9654a29237 (16 lines)
- scripts/build_market_cap_history.py:115-121 hash=8593f0f7a3 (7 lines)
- scripts/build_membership_history.py:155-192 hash=9427a3e8e1 (38 lines)
- scripts/build_momentum_health.py:162-198 hash=4490a7c0a2 (37 lines)
- scripts/build_nse_long_prices.py:200-300 hash=f7eacb9f83 (101 lines)
- scripts/build_tejhq_actions.py:49-66 hash=83996358da (18 lines)
- scripts/build_trading_sessions.py:52-59 hash=992b58ca7e (8 lines)
- scripts/build_weekly_fill_extra.py:286-350 hash=9c68b70af7 (65 lines)
- scripts/canonical_parity_check.py:103-392 hash=c47ce3a2f7 (290 lines)
- scripts/check_corporate_actions.py:142-238 hash=66247f41f2 (97 lines)
- scripts/check_index_anchor.py:84-117 hash=667870f999 (34 lines)
- scripts/check_long_against_screener.py:52-75 hash=41ceb026be (24 lines)
- scripts/check_long_publish.py:62-72 hash=89130c9605 (11 lines)
- scripts/check_nifty500_against_wayback.py:103-142 hash=80c64d2460 (40 lines)
- scripts/check_observed_sessions.py:78-91 hash=b2bd867fc0 (14 lines)
- scripts/check_ranking_frames.py:59-81 hash=ec997e9781 (23 lines)
- scripts/check_screener_outvotes.py:41-80 hash=f0ce63f33e (40 lines)
- scripts/check_symbol_changes.py:195-304 hash=38dd0a5d31 (110 lines)
- scripts/ci_already_validated.py:50-68 hash=d0e3553767 (19 lines)
- scripts/classify_missing.py:174-220 hash=1395b6901c (47 lines)
- scripts/cold_start_probe.py:108-320 hash=17f4c6fab9 (213 lines)
- scripts/collect_fii_dii.py:77-104 hash=6742d425a4 (28 lines)
- scripts/collect_nse_dii.py:109-143 hash=e2bed2de98 (35 lines)
- scripts/collect_nse_indices.py:98-150 hash=0991f1c39b (53 lines)
- scripts/collect_nse_total_market.py:82-117 hash=e6afec22d2 (36 lines)
- scripts/collect_results_calendar.py:181-206 hash=e1e373e17b (26 lines)
- scripts/data_catchup.py:303-391 hash=5f1310f472 (89 lines)
- scripts/data_dictionary.py:130-153 hash=6e0522c65f (24 lines)
- scripts/export_nse_indices_compact.py:28-36 hash=c15a90fa43 (9 lines)
- scripts/extend_membership_from_notices.py:277-321 hash=1d09d76249 (45 lines)
- scripts/fetch_nse_bhavcopy.py:54-95 hash=904eb91fe3 (42 lines)
- scripts/fetch_nse_closes.py:28-37 hash=fc297d84ba (10 lines)
- scripts/fetch_nse_history.py:21-33 hash=8f6cc6a8f2 (13 lines)
- scripts/headless_smoke.py:179-235 hash=eb02f05d56 (57 lines)
- scripts/import_nse_history.py:140-174 hash=2696305e11 (35 lines)
- scripts/index_symbol_map.py:157-182 hash=95d373263b (26 lines)
- scripts/investigate_raw.py:41-90 hash=99f4d89be3 (50 lines)
- scripts/keep_awake.py:35-55 hash=d2b340d6e4 (21 lines)
- scripts/merge_actions_log.py:57-64 hash=c3a130a155 (8 lines)
- scripts/nifty1000_notices.py:146-167 hash=4fae337f31 (22 lines)
- scripts/nsdl_fpi.py:152-186 hash=426444503d (35 lines)
- scripts/nse_classification.py:311-336 hash=ee15ece4e2 (26 lines)
- scripts/nse_collect.py:279-389 hash=1904419921 (111 lines)
- scripts/nse_compare.py:174-288 hash=ef780eb4fd (115 lines)
- scripts/nse_earnings_review.py:599-608 hash=6e0084cb7f (10 lines)
- scripts/nse_history_audit.py:267-293 hash=5ee92a7d91 (27 lines)
- scripts/nse_sample_check.py:165-366 hash=5d3f2f6485 (202 lines)
- scripts/owner_cleanup.py:260-323 hash=08a2e3fe16 (64 lines)
- scripts/portfolio_production_qa.py:96-267 hash=6c3ffd5a6d (172 lines)
- scripts/precompute_systems.py:62-74 hash=bd2327ded9 (13 lines)
- scripts/production_qa.py:1258-1688 hash=7bfa8a7a0c (431 lines)
- scripts/r2_audit.py:98-104 hash=eeca77c36c (7 lines)
- scripts/r2_cost_audit.py:10-36 hash=adcc6f30d5 (27 lines)
- scripts/r2_historical_evidence_bootstrap.py:255-263 hash=fe4b92eaec (9 lines)
- scripts/r2_inventory.py:229-270 hash=7b46be6afd (42 lines)
- scripts/r2_membership_live_validation.py:16-52 hash=c4517dcf2f (37 lines)
- scripts/r2_publish.py:339-366 hash=8e4590aec4 (28 lines)
- scripts/r2_recovery_audit.py:149-175 hash=b9352da037 (27 lines)
- scripts/r2_research_live_validation.py:14-32 hash=1d885e9124 (19 lines)
- scripts/r2_retention.py:471-530 hash=99456ce7c1 (60 lines)
- scripts/r2_screener_history.py:82-96 hash=ddd2538c59 (15 lines)
- scripts/r2_session_continuity_audit.py:42-51 hash=fb505c7b5e (10 lines)
- scripts/reconcile_report.py:204-241 hash=3c19934486 (38 lines)
- scripts/replay_frozen_month.py:115-144 hash=c2c18613e8 (30 lines)
- scripts/research/backtest_mockup_numbers.py:143-255 hash=6950cb3d88 (113 lines)
- scripts/research/combos_factorial.py:61-123 hash=095af5c3fa (63 lines)
- scripts/research/cost_and_index_tax.py:41-73 hash=9e4763a8be (33 lines)
- scripts/research/crash_state_vs_portfolio.py:34-65 hash=6f0aee02e4 (32 lines)
- scripts/research/decile_split.py:95-140 hash=b77652ca22 (46 lines)
- scripts/research/dividend_gap.py:64-116 hash=eb76e5ff93 (53 lines)
- scripts/research/ema_cross.py:46-69 hash=51935815cd (24 lines)
- scripts/research/exit_diagnostics.py:53-157 hash=82b0ba048f (105 lines)
- scripts/research/exit_grid.py:27-82 hash=7053ae188e (56 lines)
- scripts/research/exit_rules.py:76-119 hash=e2a80f751b (44 lines)
- scripts/research/exit_universes.py:53-114 hash=3a12218bc5 (62 lines)
- scripts/research/fixed_buys.py:72-102 hash=927ce468a8 (31 lines)
- scripts/research/indicator_screen.py:204-226 hash=f13d1e5835 (23 lines)
- scripts/research/let_winners_run.py:67-95 hash=34cdf1fc95 (29 lines)
- scripts/research/long_only_momentum_health.py:55-91 hash=71f95f4a57 (37 lines)
- scripts/research/loose_exit_checks.py:120-177 hash=1de9aca68f (58 lines)
- scripts/research/midbreadth_lowvol.py:26-59 hash=c1c617053e (34 lines)
- scripts/research/momentum_abc_overlays.py:121-178 hash=bb8df7bb3d (58 lines)
- scripts/research/overextension_gate.py:38-82 hash=82301987cb (45 lines)
- scripts/research/qualified_dispersion.py:61-81 hash=b1cc6bf41d (21 lines)
- scripts/research/rebalance_rules_after_tax.py:199-224 hash=6fe00d18c3 (26 lines)
- scripts/research/regime_audit.py:130-189 hash=1f3ac5faab (60 lines)
- scripts/research/residual_momentum.py:140-261 hash=f0c5a6d794 (122 lines)
- scripts/research/rs_daily_exit.py:74-136 hash=33fdb486d7 (63 lines)
- scripts/research/rs_daily_exit_cash.py:56-74 hash=3956f92332 (19 lines)
- scripts/research/rs_supertrend.py:122-151 hash=230ed0db25 (30 lines)
- scripts/research/score_skip_engine.py:81-87 hash=35d487d4ca (7 lines)
- scripts/research/score_skip_universes.py:124-134 hash=af98134824 (11 lines)
- scripts/research/verify_exit.py:109-142 hash=e3b466c442 (34 lines)
- scripts/research_lookback_sweep.py:424-443 hash=83d2faf4c1 (20 lines)
- scripts/research_regime_sweep.py:393-415 hash=df8346fec0 (23 lines)
- scripts/rights_face_values.py:37-51 hash=e3813e1d73 (15 lines)
- scripts/s198_measure.py:529-638 hash=0417ff9fb2 (110 lines)
- scripts/s224_r2_copies.py:73-86 hash=9de5064659 (14 lines)
- scripts/s226_measure.py:196-258 hash=571b0e0117 (63 lines)
- scripts/schedule_delays.py:90-131 hash=cadb6266d8 (42 lines)
- scripts/screener_backfill.py:208-255 hash=2f97fce8a6 (48 lines)
- scripts/screener_catchup.py:116-131 hash=6d350359cb (16 lines)
- scripts/screener_earnings.py:492-526 hash=2641ecfb86 (35 lines)
- scripts/screener_earnings_measure.py:317-331 hash=2b254480c4 (15 lines)
- scripts/sectors_mockup_figures.py:113-311 hash=3b3cd27631 (199 lines)
- scripts/sync_fo_symbols.py:46-66 hash=b883a13c53 (21 lines)
- scripts/sync_former_member_prices.py:186-255 hash=b9c057cab1 (70 lines)
- scripts/sync_nse_holidays.py:132-148 hash=8cb1e13c55 (17 lines)
- scripts/sync_nse_prices.py:455-494 hash=ac9daeb62a (40 lines)
- scripts/sync_nse_reference.py:157-218 hash=ec2d938ee7 (62 lines)
- scripts/sync_ss.py:123-255 hash=9b214a3abd (133 lines)
- scripts/track_record_r2_copy.py:74-91 hash=d7469e4193 (18 lines)
- scripts/update_membership_history.py:45-89 hash=7b73245e72 (45 lines)
- scripts/update_track_record.py:214-548 hash=f94d10b2f7 (335 lines)
- scripts/verify_bse_fill.py:112-137 hash=a7292215f1 (26 lines)

## `run` x17 [DRIFT]
- nse_index_rebuild/reverse2.py:39-68 hash=d06451c14e (30 lines)
- scripts/app_pack.py:52-73 hash=b2733085d6 (22 lines)
- scripts/nse_classification.py:283-308 hash=1117644e33 (26 lines)
- scripts/precompute_systems.py:44-59 hash=3634a30133 (16 lines)
- scripts/research/backtest_mockup_numbers.py:47-62 hash=5dbbaf3ad1 (16 lines)
- scripts/research/fixed_buys.py:43-57 hash=1fb27029c6 (15 lines)
- scripts/research/let_winners_run.py:36-49 hash=347490d790 (14 lines)
- scripts/research/loose_exit_checks.py:57-117 hash=31adfce010 (61 lines)
- scripts/research/momentum_abc_overlays.py:63-105 hash=5e9c3750bb (43 lines)
- scripts/research/rebalance_rules_after_tax.py:147-184 hash=b79ae5013b (38 lines)
- scripts/research/rs_supertrend.py:93-109 hash=db775db92e (17 lines)
- scripts/research/score_skip_engine.py:47-78 hash=c1d99c3c03 (32 lines)
- scripts/research/score_skip_universes.py:52-69 hash=51b43fd019 (18 lines)
- scripts/screener_bootstrap_10y.py:37-107 hash=6500920ce1 (71 lines)
- scripts/sync_screener.py:232-400 hash=1b0a6fe38a (169 lines)
- scripts/track_record_r2_copy.py:50-71 hash=83a67a25ec (22 lines)
- src/engine/signal_tests.py:58-77 hash=8c10d24284 (20 lines)

## `build` x16 [DRIFT]
- scripts/bse_bhavcopy.py:138-156 hash=31c0e9f6f5 (19 lines)
- scripts/build_backtest_reference.py:83-156 hash=769207e482 (74 lines)
- scripts/build_classification_history.py:46-104 hash=da69a1e05d (59 lines)
- scripts/build_market_cap_history.py:65-112 hash=56fdcb8458 (48 lines)
- scripts/build_momentum_health.py:52-74 hash=efc8f86c07 (23 lines)
- scripts/build_nse_long_prices.py:125-185 hash=78794f5443 (61 lines)
- scripts/build_trading_sessions.py:18-49 hash=3a76a2cb53 (32 lines)
- scripts/build_weekly_fill_extra.py:75-96 hash=2936324818 (22 lines)
- scripts/collect_nse_dii.py:96-106 hash=cb26bfc38b (11 lines)
- scripts/nse_earnings_review.py:580-596 hash=6f989ebfe3 (17 lines)
- scripts/research/indicator_screen.py:86-136 hash=88142a536f (51 lines)
- scripts/screener_earnings.py:341-375 hash=c31a0b2ac4 (35 lines)
- scripts/sync_nse_prices.py:185-197 hash=96a37c787c (13 lines)
- src/engine/freeze_bundle.py:129-172 hash=b3b1fb8d55 (44 lines)
- src/engine/system_momentum.py:79-88 hash=dbd3fa1ddc (10 lines)
- src/loaders/app_pack.py:94-111 hash=1756013340 (18 lines)

## `load` x12 [DRIFT]
- scripts/audit_limits.py:209-215 hash=3903f3f10f (7 lines)
- scripts/index_symbol_map.py:69-83 hash=87d3334e31 (15 lines)
- scripts/nse_classification.py:115-118 hash=17cd108631 (4 lines)
- scripts/research/residual_momentum.py:43-51 hash=a302d12b26 (9 lines)
- src/engine/book_exposure.py:78-82 hash=ac2039cbbd (5 lines)
- src/engine/earnings_review.py:45-53 hash=a9fcfdbd93 (9 lines)
- src/engine/pit_breadth.py:54-61 hash=fa8f71e130 (8 lines)
- src/engine/results_calendar.py:31-38 hash=c8c6a88f7f (8 lines)
- src/loaders/former_members.py:51-55 hash=eb2895d7bb (5 lines)
- src/loaders/nse_long.py:196-227 hash=be5e83b75c (32 lines)
- src/loaders/nse_prices.py:263-277 hash=aa01e798d5 (15 lines)
- src/ui/backtest_snapshot.py:115-121 hash=1a446659b9 (7 lines)

## `check` x11 [DRIFT]
- nse_index_rebuild/cross_check.py:23-34 hash=6f037261d7 (12 lines)
- nse_index_rebuild/freeze_history.py:61-73 hash=9f18537268 (13 lines)
- scripts/audit_limits.py:183-206 hash=507fb6d529 (24 lines)
- scripts/check_observed_sessions.py:33-60 hash=4c76cf60e5 (28 lines)
- scripts/check_ranking_frames.py:37-56 hash=38b5bbd16e (20 lines)
- scripts/collect_nse_total_market.py:71-79 hash=b8c4709f4c (9 lines)
- scripts/collect_results_calendar.py:140-153 hash=3cd0c8847c (14 lines)
- scripts/data_catchup.py:105-133 hash=f989058ad6 (29 lines)
- scripts/extend_membership_from_notices.py:254-274 hash=53cb2c552e (21 lines)
- scripts/nifty1000_notices.py:117-143 hash=d5db4f5c8b (27 lines)
- scripts/replay_frozen_month.py:46-74 hash=dd61801a6f (29 lines)

## `fetch` x10 [DRIFT]
- nse_index_rebuild/wayback_check.py:32-39 hash=e5dd19e48b (8 lines)
- scripts/actions_minutes.py:38-61 hash=2840a5528b (24 lines)
- scripts/check_index_anchor.py:59-70 hash=c033bfaac5 (12 lines)
- scripts/check_nifty500_against_wayback.py:75-90 hash=20ebd4f151 (16 lines)
- scripts/collect_fii_dii.py:39-44 hash=3ea6772372 (6 lines)
- scripts/fetch_nse_bhavcopy.py:42-51 hash=97b89ff3e4 (10 lines)
- scripts/screener_earnings_measure.py:173-206 hash=da9b218e62 (34 lines)
- scripts/sync_former_member_prices.py:124-165 hash=59b5c292af (42 lines)
- scripts/sync_nse_holidays.py:124-129 hash=cbafc497b6 (6 lines)
- src/engine/freeze_bundle.py:252-258 hash=7a52f71009 (7 lines)

## `summary` x8 [DRIFT]
- nse_index_rebuild/freeze_history.py:48-58 hash=e0c607ab93 (11 lines)
- scripts/research/exit_universes.py:45-50 hash=ae79f2f02c (6 lines)
- scripts/research/let_winners_run.py:52-64 hash=14e6bb66fe (13 lines)
- src/engine/backtest_page.py:143-158 hash=63eb4bd676 (16 lines)
- src/engine/momentum_crash.py:117-126 hash=e6cedac244 (10 lines)
- src/loaders/app_source.py:134-143 hash=9902a7b24a (10 lines)
- src/loaders/bse_fill.py:289-303 hash=4c7f0f6d00 (15 lines)
- src/ui/lw_chart.py:160-180 hash=6d3b4a636d (21 lines)

## `write` x8 [DRIFT]
- nse_index_rebuild/freeze_history.py:76-85 hash=eff60c9445 (10 lines)
- scripts/nsdl_fpi.py:137-149 hash=5044b63afa (13 lines)
- scripts/nse_classification.py:148-152 hash=3428d51cf1 (5 lines)
- scripts/nse_history_audit.py:206-264 hash=38fffe5915 (59 lines)
- scripts/sync_nse_holidays.py:116-121 hash=916c85ec68 (6 lines)
- scripts/sync_nse_prices.py:174-177 hash=0055883488 (4 lines)
- src/loaders/benchmark_indices.py:155-159 hash=fbf86915c2 (5 lines)
- src/loaders/benchmark_store.py:130-136 hash=e1f563194d (7 lines)

## `merge` x8 [DRIFT]
- scripts/merge_actions_log.py:38-54 hash=9889e45a51 (17 lines)
- scripts/nse_classification.py:140-145 hash=07cb5b85c6 (6 lines)
- scripts/screener_earnings.py:165-189 hash=06a6c5edca (25 lines)
- scripts/sync_nse_holidays.py:70-95 hash=13a8bdb3ce (26 lines)
- src/engine/book_exposure.py:85-91 hash=3423da6860 (7 lines)
- src/loaders/benchmark_indices.py:104-116 hash=406174f78a (13 lines)
- src/loaders/benchmark_store.py:115-127 hash=89031aa826 (13 lines)
- src/loaders/nse_indices.py:190-208 hash=61702c0f6b (19 lines)

## `_num` x8 [DRIFT]
- scripts/nsdl_fpi.py:66-70 hash=06ab50664e (5 lines)
- src/loaders/nse_backfill.py:73-75 hash=8d866ba3ca (3 lines)
- src/loaders/nse_bundle.py:111-113 hash=157a539f2c (3 lines)
- src/ui/screener_table.py:252-257 hash=1dbebca9be (6 lines)
- src/ui/views/backtest_view.py:137-139 hash=b7127de0e7 (3 lines)
- src/ui/views/indices_view.py:74-75 hash=f2390d147c (2 lines)
- src/ui/views/market_questions_view.py:76-81 hash=ab9859cb01 (6 lines)
- src/ui/views/sector_view.py:805-806 hash=7153897626 (2 lines)

## `_get` x6 [DRIFT]
- scripts/bse_bhavcopy.py:43-58 hash=134adcfab2 (16 lines)
- scripts/ci_already_validated.py:43-47 hash=0008ada3ac (5 lines)
- scripts/collect_nse_dii.py:47-51 hash=803f9e1b7c (5 lines)
- scripts/nifty1000_notices.py:95-99 hash=319eb29107 (5 lines)
- scripts/nse_classification.py:158-174 hash=f69c2758e6 (17 lines)
- scripts/sync_nse_reference.py:51-62 hash=e7588861b2 (12 lines)

## `parse` x6 [DRIFT]
- scripts/collect_fii_dii.py:47-66 hash=bef8ee5b4e (20 lines)
- scripts/collect_nse_total_market.py:54-68 hash=5867b4d9e1 (15 lines)
- scripts/nse_classification.py:82-91 hash=3fc02798cd (10 lines)
- scripts/sync_fo_symbols.py:33-43 hash=c772a4d4a2 (11 lines)
- scripts/sync_nse_holidays.py:53-67 hash=3f3ae2f33a (15 lines)
- src/ui/watchlist_store.py:69-76 hash=ca10144062 (8 lines)

## `members` x6 [DRIFT]
- scripts/index_symbol_map.py:94-105 hash=2738a94da5 (12 lines)
- scripts/screener_earnings.py:116-121 hash=0364560c08 (6 lines)
- scripts/screener_earnings_measure.py:107-109 hash=5e4a89233f (3 lines)
- src/engine/extra_universe.py:70-100 hash=9c0ebcd2a9 (31 lines)
- src/engine/ultra_nano.py:104-106 hash=a4ad3aa0c7 (3 lines)
- src/loaders/extra_universe_loader.py:30-48 hash=0e1c66ba1d (19 lines)

## `coverage` x6 [DRIFT]
- scripts/index_symbol_map.py:147-154 hash=27ee7e6de9 (8 lines)
- scripts/nse_sample_check.py:56-68 hash=2a9e69f39a (13 lines)
- scripts/s198_measure.py:321-342 hash=cd57b6ba7d (22 lines)
- scripts/s226_measure.py:78-80 hash=7770a10484 (3 lines)
- src/engine/membership.py:99-107 hash=9b9b1aa814 (9 lines)
- src/loaders/nse_classification.py:155-159 hash=7f631ca52b (5 lines)

## `read` x6 [DRIFT]
- scripts/nifty1000_notices.py:64-84 hash=c7b558321e (21 lines)
- scripts/sync_nse_holidays.py:109-113 hash=1e4d818847 (5 lines)
- src/engine/freeze_bundle.py:175-190 hash=c0cdd021b0 (16 lines)
- src/engine/system_momentum.py:91-100 hash=b2f03ee413 (10 lines)
- src/loaders/benchmark_indices.py:70-79 hash=396c4f5670 (10 lines)
- src/loaders/benchmark_store.py:45-62 hash=a7bb0e395b (18 lines)

## `_day` x6 [DRIFT]
- src/loaders/nse_bundle.py:119-133 hash=a920886de0 (15 lines)
- src/ui/lw_chart.py:156-157 hash=bd34644b71 (2 lines)
- src/ui/missing_words.py:32-33 hash=92ef373ffe (2 lines)
- src/ui/views/actions_view.py:61-62 hash=777d6dedbe (2 lines)
- src/ui/views/config_view.py:704-709 hash=bb9b32fa30 (6 lines)
- src/ui/views/ranking_view.py:758-759 hash=91fc8ef301 (2 lines)

## `compare` x5 [DRIFT]
- nse_index_rebuild/crosscheck_inclexcl.py:60-75 hash=9af7237958 (16 lines)
- scripts/audit_baseline.py:205-210 hash=b9f6cb097f (6 lines)
- scripts/check_index_anchor.py:73-81 hash=3f50c40760 (9 lines)
- scripts/nse_classification.py:248-268 hash=ad9a2c51ef (21 lines)
- src/engine/source_check.py:65-100 hash=4bf47fc2ad (36 lines)

## `verdict` x5 [DRIFT]
- scripts/audit_gaps_against_bse.py:75-82 hash=fbab36f6b9 (8 lines)
- scripts/research/ema_cross.py:39-43 hash=14d767e0e6 (5 lines)
- scripts/research/exit_rules.py:40-45 hash=8975fd8be5 (6 lines)
- scripts/s198_measure.py:415-428 hash=141c3d3e0b (14 lines)
- src/ui/page_kit.py:164-169 hash=15cf147ccb (6 lines)

## `_clean` x5 [DRIFT]
- scripts/collect_results_calendar.py:97-98 hash=3b70bedf7e (2 lines)
- src/core/membership_history.py:30-35 hash=dff8970e4f (6 lines)
- src/engine/backtest_export.py:107-109 hash=3645f37f5c (3 lines)
- src/engine/membership.py:53-62 hash=0e557127fc (10 lines)
- src/engine/portfolio_report.py:30-35 hash=3df3d44c4b (6 lines)

## `stats` x5 [DRIFT]
- scripts/research/fixed_buys.py:60-69 hash=8d3fb3bb3b (10 lines)
- scripts/research/momentum_abc_overlays.py:108-118 hash=7315eabf0c (11 lines)
- scripts/research/residual_momentum.py:100-110 hash=719909c889 (11 lines)
- scripts/research/rs_supertrend.py:112-119 hash=63152b836b (8 lines)
- scripts/research/score_skip_engine.py:38-44 hash=a5b788186f (7 lines)

## `save` x5 [DRIFT]
- scripts/sync_ss.py:113-120 hash=5a6fbd43d3 (8 lines)
- src/engine/book_exposure.py:94-97 hash=f531496e86 (4 lines)
- src/ui/backtest_snapshot.py:124-142 hash=8294c64807 (19 lines)
- src/ui/holdings_store.py:85-89 hash=6998cdf793 (5 lines)
- src/ui/watchlist_store.py:123-130 hash=ce86ca4909 (8 lines)

## `page_parts` x5 [DRIFT]
- src/ui/views/actions_page.py:417-418 hash=4d23de2a42 (2 lines)
- src/ui/views/backtest_view.py:1197-1200 hash=60f9a28a44 (4 lines)
- src/ui/views/indices_view.py:805-822 hash=5ed8562b3f (18 lines)
- src/ui/views/portfolio_page.py:1180-1195 hash=dad4cc3068 (16 lines)
- src/ui/views/sector_view.py:812-830 hash=1c81901358 (19 lines)

## `key` x4 [DRIFT]
- nse_index_rebuild/blind_review_compare.py:15-16 hash=388d756fb7 (2 lines)
- scripts/research_lookback_sweep.py:71-72 hash=3d3050c5d9 (2 lines)
- scripts/research_regime_sweep.py:109-111 hash=1943881ccc (3 lines)
- src/ui/backtest_snapshot.py:41-47 hash=88a18211c9 (7 lines)

## `_dates` x4 [DRIFT]
- nse_index_rebuild/parse_events.py:15-25 hash=a3c522fc25 (11 lines)
- scripts/nse_sample_check.py:140-145 hash=26709b95a4 (6 lines)
- src/engine/systems.py:84-85 hash=d10c7c1282 (2 lines)
- src/ui/views/market_questions_view.py:510-511 hash=de4204ea23 (2 lines)

## `ist_today` x4 [partial-copy]
- scripts/app_pack.py:29-30 hash=a428e6cae5 (2 lines)
- scripts/collect_results_calendar.py:175-178 hash=c9508b2225 (4 lines)
- scripts/track_record_r2_copy.py:46-47 hash=a428e6cae5 (2 lines)
- src/core/market_time.py:37-39 hash=2bf33849b9 (3 lines)

## `audit` x4 [DRIFT]
- scripts/audit_gaps_against_bse.py:85-114 hash=9b8fb71ffb (30 lines)
- scripts/nse_history_audit.py:173-203 hash=91acbcf53d (31 lines)
- scripts/r2_audit.py:31-95 hash=bee5d302e8 (65 lines)
- scripts/research/verify_exit.py:38-71 hash=b8a8859448 (34 lines)

## `_r` x4 [partial-copy]
- scripts/build_backtest_reference.py:76-77 hash=b049043966 (2 lines)
- scripts/s198_measure.py:411-412 hash=aad6c5af47 (2 lines)
- src/engine/sectors_page.py:360-363 hash=821e47e348 (4 lines)
- src/ui/views/sector_view.py:790-793 hash=821e47e348 (4 lines)

## `universe` x4 [DRIFT]
- scripts/nse_classification.py:97-112 hash=3226df9b06 (16 lines)
- scripts/screener_earnings_measure.py:112-117 hash=213ece4d9b (6 lines)
- scripts/sync_ss.py:49-88 hash=5dcf882ce9 (40 lines)
- src/ui/stock_lines.py:132-134 hash=06a093bf0e (3 lines)

## `curve` x4 [same-body]
- scripts/research/combos_factorial.py:36-39 hash=7bd22522d3 (4 lines)
- scripts/research/exit_rules.py:34-37 hash=7bd22522d3 (4 lines)
- scripts/research/overextension_gate.py:32-35 hash=7bd22522d3 (4 lines)
- scripts/research/rs_daily_exit.py:39-42 hash=7bd22522d3 (4 lines)

## `replay` x4 [DRIFT]
- scripts/research/exit_rules.py:48-73 hash=49e446d665 (26 lines)
- scripts/research/rs_daily_exit.py:45-71 hash=e1c7c3e819 (27 lines)
- scripts/research/rs_daily_exit_cash.py:27-53 hash=82dbbe299c (27 lines)
- src/engine/freeze_bundle.py:202-238 hash=5a2b84e8b3 (37 lines)

## `cagr` x4 [DRIFT]
- scripts/research/exit_universes.py:39-42 hash=7e6d627ed1 (4 lines)
- scripts/research/loose_exit_checks.py:50-54 hash=2f7052a4b7 (5 lines)
- scripts/research/rebalance_rules_after_tax.py:195-196 hash=a31d7e07c7 (2 lines)
- scripts/research/score_skip_universes.py:72-73 hash=21b42a5ad8 (2 lines)

## `_count` x4 [DRIFT]
- scripts/s198_measure.py:242-246 hash=ea87a16289 (5 lines)
- src/storage/r2.py:38-40 hash=f4b3c1b2ca (3 lines)
- src/ui/views/actions_page.py:154-156 hash=b18bebec53 (3 lines)
- src/ui/views/backtest_view.py:149-150 hash=57d5a4972c (2 lines)

## `_pct` x4 [partial-copy]
- scripts/s198_measure.py:433-434 hash=419a28ad86 (2 lines)
- src/engine/backtest_export.py:103-104 hash=885be97aac (2 lines)
- src/ui/views/qualified_view.py:24-29 hash=ef6c79005f (6 lines)
- src/ui/views/sector_view.py:118-119 hash=ef6c79005f (2 lines)

## `_read` x4 [DRIFT]
- scripts/s226_measure.py:177-178 hash=82e626f2fc (2 lines)
- scripts/screener_earnings_measure.py:212-217 hash=d971801944 (6 lines)
- src/core/build_info.py:24-29 hash=6ea8d5a322 (6 lines)
- src/engine/earnings_review.py:41-42 hash=fcbbb2596f (2 lines)

## `on_or_before` x4 [DRIFT]
- scripts/sectors_mockup_figures.py:94-95 hash=9ef154334a (2 lines)
- src/engine/dashboard_insights.py:31-33 hash=823d959ceb (3 lines)
- src/engine/indices_page.py:71-74 hash=fb6c22eeb3 (4 lines)
- src/engine/sectors_page.py:46-47 hash=0b23efb150 (2 lines)

## `from_high` x4 [DRIFT]
- scripts/sectors_mockup_figures.py:104-110 hash=f31f4ccce9 (7 lines)
- src/engine/market_questions.py:468-476 hash=beab6dbd08 (9 lines)
- src/engine/sectors_page.py:56-65 hash=6015cb6361 (10 lines)
- src/ui/stock_lines.py:693-698 hash=93b33777d8 (6 lines)

## `resolve` x4 [DRIFT]
- src/loaders/app_pack.py:208-222 hash=ad1802b03e (15 lines)
- src/loaders/nse_identity.py:94-146 hash=6f7145b7a5 (53 lines)
- src/ui/tokens.py:213-227 hash=47e221a8ae (15 lines)
- src/ui/widget_state.py:66-72 hash=cbb8c76f74 (7 lines)

## `render` x4 [DRIFT]
- src/ui/dash_charts.py:273-275 hash=dacc7693fa (3 lines)
- src/ui/lw_chart.py:529-536 hash=b8b0d774b7 (8 lines)
- src/ui/views/actions_page.py:598-651 hash=db0507185c (54 lines)
- src/ui/views/portfolio_page.py:1198-1274 hash=94d4e4dbe9 (77 lines)

## `_universe` x3 [partial-copy]
- research/compare_existing_vs_profile2.py:164-174 hash=08e42aa17f (11 lines)
- research/evaluate_recent_horizons.py:146-166 hash=08e42aa17f (21 lines)
- src/ui/views/watchlist_view.py:118-119 hash=e1b1e7220d (2 lines)

## `_fmt` x3 [partial-copy]
- research/compare_existing_vs_profile2.py:177-182 hash=895ffbf651 (6 lines)
- research/evaluate_recent_horizons.py:186-191 hash=895ffbf651 (6 lines)
- scripts/data_catchup.py:101-102 hash=65a7b5db03 (2 lines)

## `_gh` x3 [DRIFT]
- scripts/alert_green_scan.py:100-111 hash=faa64fe8d7 (12 lines)
- scripts/data_catchup.py:217-221 hash=2e1f5b1886 (5 lines)
- scripts/schedule_delays.py:86-87 hash=191bb0eb47 (2 lines)

## `current` x3 [DRIFT]
- scripts/app_pack.py:33-38 hash=5439ccf5cd (6 lines)
- src/engine/momentum_crash.py:88-100 hash=bc36f0292c (13 lines)
- src/ui/system_param.py:22-28 hash=1cab3aa400 (7 lines)

## `_download` x3 [DRIFT]
- scripts/audit_baseline.py:76-81 hash=02b6e278d4 (6 lines)
- scripts/canonical_parity_check.py:76-96 hash=5f3ac14ef5 (21 lines)
- src/ui/views/backtest_view.py:1325-1334 hash=076d2567f4 (10 lines)

## `_share` x3 [DRIFT]
- scripts/audit_limits.py:41-42 hash=9575cabce7 (2 lines)
- src/engine/market_questions.py:367-370 hash=bba8a61a29 (4 lines)
- src/ui/views/indices_view.py:158-160 hash=517ef192b1 (3 lines)

## `_run` x3 [DRIFT]
- scripts/build_backtest_reference.py:50-62 hash=93426a66de (13 lines)
- scripts/owner_cleanup.py:201-202 hash=91d48f1bb3 (2 lines)
- src/ui/views/backtest_view.py:1270-1296 hash=6de86dd34b (27 lines)

## `_closes` x3 [DRIFT]
- scripts/build_benchmark_indices.py:48-55 hash=8f69c2e9f5 (8 lines)
- scripts/check_corporate_actions.py:67-99 hash=d5c5b92910 (33 lines)
- scripts/nse_collect.py:225-233 hash=1ec90de77a (9 lines)

## `_git` x3 [partial-copy]
- scripts/build_classification_history.py:19-22 hash=ac7108e210 (4 lines)
- scripts/build_market_cap_history.py:23-30 hash=ac7108e210 (8 lines)
- scripts/build_membership_history.py:51-54 hash=b7b24204be (4 lines)

## `problems` x3 [DRIFT]
- scripts/build_momentum_health.py:147-159 hash=58bd8d3f69 (13 lines)
- scripts/check_long_publish.py:42-59 hash=563cdd84e6 (18 lines)
- scripts/nsdl_fpi.py:96-108 hash=39bb60c815 (13 lines)

## `_load` x3 [DRIFT]
- scripts/check_corporate_actions.py:45-52 hash=0d5dfe15e7 (8 lines)
- scripts/extend_membership_from_notices.py:246-247 hash=8528f7b4c8 (2 lines)
- scripts/merge_actions_log.py:31-35 hash=4f827bc7b7 (5 lines)

## `refresh` x3 [DRIFT]
- scripts/classify_missing.py:113-127 hash=85a535299a (15 lines)
- scripts/sync_nse_prices.py:158-171 hash=1d71310b3a (14 lines)
- src/loaders/app_pack.py:159-196 hash=af6e7cf530 (38 lines)

## `_fetch` x3 [DRIFT]
- scripts/collect_nse_indices.py:50-65 hash=4b1babe791 (16 lines)
- src/loaders/app_pack.py:136-144 hash=a0e139f7de (9 lines)
- src/loaders/nse_long.py:159-193 hash=0ba27c02b6 (35 lines)

## `_save` x3 [DRIFT]
- scripts/extend_membership_from_notices.py:250-251 hash=52f9419469 (2 lines)
- scripts/screener_earnings_measure.py:144-146 hash=df217dcd0a (3 lines)
- src/loaders/nse_prices.py:113-124 hash=520493daf9 (12 lines)

## `month_ends` x3 [DRIFT]
- scripts/nsdl_fpi.py:127-134 hash=9d92538fce (8 lines)
- scripts/s198_measure.py:134-150 hash=17405239bc (17 lines)
- src/engine/momentum_health.py:38-42 hash=002fe5ea1b (5 lines)

## `_key` x3 [DRIFT]
- scripts/nse_classification.py:244-245 hash=de60d35819 (2 lines)
- scripts/sync_nse_reference.py:106-107 hash=22f2582a45 (2 lines)
- src/storage/r2.py:262-266 hash=a0d1a2f1f2 (5 lines)

## `weekdays` x3 [partial-copy]
- scripts/nse_collect.py:117-127 hash=1c5647f25c (11 lines)
- scripts/nse_history_audit.py:54-60 hash=1c5647f25c (7 lines)
- src/loaders/nse_history.py:31-38 hash=313ca10625 (8 lines)

## `history` x3 [DRIFT]
- scripts/r2_screener_history.py:57-79 hash=f55e4c0221 (23 lines)
- src/engine/earnings_review.py:81-89 hash=bcaf3af0ae (9 lines)
- src/loaders/benchmark_store.py:76-93 hash=2acce8c5fc (18 lines)

## `_sha` x3 [partial-copy]
- src/core/disk_memo.py:44-45 hash=40e2ab799c (2 lines)
- src/engine/freeze_bundle.py:66-67 hash=793060d152 (2 lines)
- src/ui/backtest_snapshot.py:37-38 hash=40e2ab799c (2 lines)

## `window_return` x3 [DRIFT]
- src/engine/dashboard_insights.py:58-63 hash=768e7b13c4 (6 lines)
- src/engine/peer_index.py:57-63 hash=f63fb9840c (7 lines)
- src/loaders/benchmark_indices.py:162-168 hash=fa255fcf86 (7 lines)

## `_span` x3 [DRIFT]
- src/engine/dashboard_insights.py:205-211 hash=6e33d5239d (7 lines)
- src/engine/system_momentum.py:162-166 hash=8354883ddd (5 lines)
- src/ui/views/backtest_view.py:718-722 hash=12da317ead (5 lines)

## `_ord` x3 [DRIFT]
- src/engine/exit_watch.py:65-67 hash=4d4bb157d5 (3 lines)
- src/ui/screener_table.py:63-64 hash=6acd2c0583 (2 lines)
- src/ui/views/indices_view.py:63-66 hash=5e9ba66ecf (4 lines)

## `_json` x3 [DRIFT]
- src/storage/reader.py:39-46 hash=084e355429 (8 lines)
- src/ui/dash_charts.py:197-199 hash=58c4215835 (3 lines)
- src/ui/lw_chart.py:102-104 hash=31373e9a18 (3 lines)

## `pct` x3 [DRIFT]
- src/ui/formats.py:141-146 hash=2f15c055ec (6 lines)
- src/ui/page_kit.py:242-249 hash=e6a77e22fb (8 lines)
- src/ui/views/portfolio_page.py:74-75 hash=b685cfdd23 (2 lines)

## `title` x3 [DRIFT]
- src/ui/stock_lines.py:170-174 hash=3e710f086c (5 lines)
- src/ui/views/actions_page.py:159-171 hash=cdaf875420 (13 lines)
- src/ui/watchlist_lines.py:230-266 hash=7bd8048666 (37 lines)

## `gather` x3 [DRIFT]
- src/ui/views/actions_page.py:440-514 hash=9a13c5c7c8 (75 lines)
- src/ui/views/backtest_view.py:1090-1194 hash=a9148e5ef8 (105 lines)
- src/ui/views/portfolio_page.py:137-185 hash=9f3dce8523 (49 lines)

## `_d` x3 [DRIFT]
- src/ui/views/backtest_view.py:112-114 hash=d37214a4ea (3 lines)
- src/ui/views/indices_view.py:51-52 hash=089d13371b (2 lines)
- src/ui/views/sector_view.py:222-223 hash=67565e2803 (2 lines)

## `_kt` x3 [partial-copy]
- src/ui/views/backtest_view.py:133-134 hash=6a2057241a (2 lines)
- src/ui/views/indices_view.py:69-71 hash=9e3ecbbc59 (3 lines)
- src/ui/views/sector_view.py:796-798 hash=9e3ecbbc59 (3 lines)

## `_kpis` x3 [DRIFT]
- src/ui/views/backtest_view.py:157-161 hash=1854fea520 (5 lines)
- src/ui/views/dashboard_home_view.py:276-282 hash=1da5cb269c (7 lines)
- src/ui/views/portfolio_page.py:88-93 hash=7a7b09a4ab (6 lines)

## `_kick` x3 [DRIFT]
- src/ui/views/backtest_view.py:164-165 hash=56c4020b80 (2 lines)
- src/ui/views/stock_view.py:148-150 hash=69a78773c4 (3 lines)
- src/ui/views/watchlist_view.py:114-115 hash=30a48d100d (2 lines)

## `head` x3 [DRIFT]
- src/ui/views/backtest_view.py:542-567 hash=c6f845976a (26 lines)
- src/ui/views/indices_view.py:105-115 hash=243b5db776 (11 lines)
- src/ui/views/sector_view.py:296-313 hash=3be8e4f677 (18 lines)

## `_and` x3 [DRIFT]
- src/ui/views/backtest_view.py:729-730 hash=f33c303071 (2 lines)
- src/ui/views/indices_view.py:427-428 hash=cab271be0b (2 lines)
- src/ui/views/portfolio_page.py:1092-1097 hash=9e35a17a73 (6 lines)

## `_ordinal` x3 [DRIFT]
- src/ui/views/dashboard_home_view.py:2080-2082 hash=bcbfc107ea (3 lines)
- src/ui/views/market_questions_view.py:309-312 hash=febded3689 (4 lines)
- src/ui/views/stock_view.py:144-145 hash=6acd2c0583 (2 lines)

## `head_lede` x3 [DRIFT]
- src/ui/views/indices_view.py:91-98 hash=50615803eb (8 lines)
- src/ui/views/market_questions_view.py:676-694 hash=1c5bea4bcc (19 lines)
- src/ui/views/sector_view.py:275-293 hash=346e174d7b (19 lines)

## `_tone` x3 [partial-copy]
- src/ui/views/market_questions_view.py:98-99 hash=3027617d2b (2 lines)
- src/ui/views/qualified_view.py:32-35 hash=fd55ceb69a (4 lines)
- src/ui/views/sector_view.py:122-125 hash=fd55ceb69a (4 lines)

## `app_import_guard` x2 [DRIFT]
- app.py:61-63 hash=96a0546e6c (3 lines)
- src/core/code_reload.py:55-65 hash=f96a891158 (11 lines)

## `canon` x2 [same-body]
- nse_index_rebuild/cross_check.py:5-12 hash=d1dfac35ab (8 lines)
- nse_index_rebuild/wayback_check.py:7-14 hash=d1dfac35ab (8 lines)

## `members_on` x2 [DRIFT]
- nse_index_rebuild/export_pit.py:69-70 hash=6c870be203 (2 lines)
- src/engine/membership.py:154-187 hash=449f480cf3 (34 lines)

## `verify` x2 [DRIFT]
- nse_index_rebuild/export_pit.py:72-81 hash=d45e482ce3 (10 lines)
- scripts/verify_bse_fill.py:52-109 hash=a1ade7e0c3 (58 lines)

## `digest` x2 [DRIFT]
- nse_index_rebuild/freeze_history.py:44-45 hash=127a1e8046 (2 lines)
- src/core/disk_memo.py:78-79 hash=8b2f02c8ea (2 lines)

## `_as_date` x2 [DRIFT]
- r2/consumers/r2_historical.py:28-32 hash=4359057610 (5 lines)
- src/engine/membership.py:45-50 hash=d761e0f03b (6 lines)

## `_deny_network` x2 [DRIFT]
- research/compare_existing_vs_profile2.py:50-58 hash=07fdbb9883 (9 lines)
- research/evaluate_recent_horizons.py:54-62 hash=23e396a426 (9 lines)

## `_load_prices` x2 [DRIFT]
- research/compare_existing_vs_profile2.py:153-161 hash=50a1ec80cc (9 lines)
- research/evaluate_recent_horizons.py:134-143 hash=0cc6ee0b6c (10 lines)

## `table` x2 [DRIFT]
- scripts/actions_minutes.py:64-71 hash=1ddf0a8866 (8 lines)
- src/ui/record_line.py:64-67 hash=42949a6849 (4 lines)

## `_sha256` x2 [DRIFT]
- scripts/audit_baseline.py:51-56 hash=00aa6cf2db (6 lines)
- src/loaders/nse_prices.py:93-98 hash=afcdc85fc6 (6 lines)

## `report` x2 [DRIFT]
- scripts/audit_limits.py:218-226 hash=7ced7c7961 (9 lines)
- scripts/r2_retention.py:449-468 hash=94fe4aa6a4 (20 lines)

## `closes` x2 [DRIFT]
- scripts/audit_long_prices.py:54-60 hash=cc765c1822 (7 lines)
- src/loaders/screener_loader.py:325-329 hash=eaf4867d88 (5 lines)

## `read_actions` x2 [DRIFT]
- scripts/audit_raw_bars.py:89-101 hash=0b75ee797b (13 lines)
- scripts/nse_history_audit.py:146-170 hash=707764a231 (25 lines)

## `download` x2 [DRIFT]
- scripts/bse_bhavcopy.py:82-90 hash=56a8e2b5ab (9 lines)
- scripts/nse_earnings_review.py:560-577 hash=7a17301dc3 (18 lines)

## `nse_rows` x2 [DRIFT]
- scripts/build_benchmarks.py:107-136 hash=6f14a9a3b2 (30 lines)
- src/loaders/benchmark_indices.py:125-142 hash=ce5fe0f1d2 (18 lines)

## `readings` x2 [DRIFT]
- scripts/build_breadth_history.py:56-70 hash=7c15b397ac (15 lines)
- src/ui/page_kit.py:143-154 hash=a3df2c6663 (12 lines)

## `_snapshot` x2 [DRIFT]
- scripts/build_classification_history.py:25-43 hash=075e358c82 (19 lines)
- scripts/build_market_cap_history.py:33-62 hash=8dd7f48776 (30 lines)

## `disagreements` x2 [DRIFT]
- scripts/check_long_against_screener.py:34-49 hash=348d8fddeb (16 lines)
- src/loaders/nse_indices.py:182-187 hash=2457cd8c59 (6 lines)

## `snapshots` x2 [DRIFT]
- scripts/check_nifty500_against_wayback.py:65-72 hash=19ffbbc134 (8 lines)
- src/engine/rank_history.py:31-99 hash=e82c97ae01 (69 lines)

## `decide` x2 [DRIFT]
- scripts/ci_already_validated.py:31-40 hash=9a533e9ef6 (10 lines)
- scripts/screener_catchup.py:98-113 hash=5a16ddcaa8 (16 lines)

## `from_screener` x2 [DRIFT]
- scripts/classify_missing.py:139-150 hash=e1ae25f544 (12 lines)
- src/loaders/price_source.py:171-217 hash=922ebccfc3 (47 lines)

## `app_frame` x2 [DRIFT]
- scripts/cold_start_probe.py:83-90 hash=9459f8d363 (8 lines)
- scripts/production_qa.py:386-414 hash=bd78900fea (29 lines)

## `parse_daily` x2 [DRIFT]
- scripts/collect_nse_dii.py:54-63 hash=bb70406641 (10 lines)
- scripts/nsdl_fpi.py:73-93 hash=9d10bfc43d (21 lines)

## `_month` x2 [DRIFT]
- scripts/collect_nse_dii.py:66-72 hash=e3e8c85221 (7 lines)
- src/ui/views/sector_view.py:578-580 hash=54d0df0740 (3 lines)

## `_when` x2 [same-body]
- scripts/data_catchup.py:224-230 hash=f1dd11c1cf (7 lines)
- scripts/screener_catchup.py:81-87 hash=f1dd11c1cf (7 lines)

## `describe` x2 [DRIFT]
- scripts/data_dictionary.py:104-127 hash=72b63bc152 (24 lines)
- src/engine/membership.py:190-203 hash=b331a0e6cf (14 lines)

## `reconstruct` x2 [DRIFT]
- scripts/extend_membership_from_notices.py:136-217 hash=d0035b6b19 (82 lines)
- src/engine/nifty1000_backfill.py:64-88 hash=0461f3e025 (25 lines)

## `_text` x2 [DRIFT]
- scripts/nifty1000_notices.py:87-92 hash=21220b23e7 (6 lines)
- src/loaders/screener_quarters.py:54-55 hash=06edfb3220 (2 lines)

## `update` x2 [DRIFT]
- scripts/nifty1000_notices.py:102-114 hash=2d1f5407a6 (13 lines)
- scripts/sync_nse_prices.py:228-273 hash=d5c8e23912 (46 lines)

## `_session` x2 [DRIFT]
- scripts/nsdl_fpi.py:111-114 hash=dcb8fa7013 (4 lines)
- src/ui/views/actions_view.py:48-50 hash=b77bc765b8 (3 lines)

## `load_ids` x2 [DRIFT]
- scripts/nse_classification.py:233-238 hash=de96bd0d57 (6 lines)
- src/loaders/screener_loader.py:78-89 hash=749c2f110b (12 lines)

## `classify` x2 [DRIFT]
- scripts/production_qa.py:280-282 hash=f3c13288c9 (3 lines)
- src/engine/ultra_nano.py:78-97 hash=f1047a659c (20 lines)

## `_mb` x2 [same-body]
- scripts/r2_inventory.py:159-160 hash=4582de5693 (2 lines)
- scripts/r2_retention.py:445-446 hash=4582de5693 (2 lines)

## `_sha256_file` x2 [DRIFT]
- scripts/r2_publish.py:25-30 hash=f2296972fd (6 lines)
- src/storage/r2.py:276-281 hash=22c5dfe54e (6 lines)

## `publish` x2 [DRIFT]
- scripts/r2_publish.py:236-336 hash=7613f4791c (101 lines)
- src/engine/freeze_bundle.py:241-249 hash=84284944ca (9 lines)

## `read_r2` x2 [DRIFT]
- scripts/reconcile_report.py:74-84 hash=09e9666986 (11 lines)
- src/loaders/nse_history.py:151-194 hash=4d052599d3 (44 lines)

## `calendar` x2 [DRIFT]
- scripts/research/backtest_mockup_numbers.py:92-104 hash=dfbeb852c7 (13 lines)
- src/engine/portfolio_report.py:235-246 hash=fb333a608c (12 lines)

## `monthly` x2 [DRIFT]
- scripts/research/backtest_mockup_numbers.py:107-116 hash=a35d69cc10 (10 lines)
- scripts/research/residual_momentum.py:54-57 hash=948a296cc4 (4 lines)

## `stale_exits` x2 [DRIFT]
- scripts/research/backtest_mockup_numbers.py:119-140 hash=ead3cc8f84 (22 lines)
- src/engine/backtest_page.py:258-276 hash=78cbbc3afb (19 lines)

## `episodes` x2 [DRIFT]
- scripts/research/backtest_mockup_numbers.py:258-271 hash=5c29de2f16 (14 lines)
- scripts/research/exit_diagnostics.py:28-50 hash=9d7c0c8bd3 (23 lines)

## `portfolio_months` x2 [DRIFT]
- scripts/research/crash_state_vs_portfolio.py:23-31 hash=fc6b5eebad (9 lines)
- src/engine/portfolio_history.py:26-59 hash=f51fd06a32 (34 lines)

## `months_back` x2 [DRIFT]
- scripts/research/rs_supertrend.py:71-74 hash=feb6b83fe0 (4 lines)
- src/engine/indices_page.py:77-78 hash=e4251dd020 (2 lines)

## `grid` x2 [DRIFT]
- scripts/research_lookback_sweep.py:65-68 hash=0b441270bf (4 lines)
- scripts/research_regime_sweep.py:95-106 hash=2e55b9d02d (12 lines)

## `_init_worker` x2 [same-body]
- scripts/research_lookback_sweep.py:125-128 hash=07b7ab73de (4 lines)
- scripts/research_regime_sweep.py:126-129 hash=07b7ab73de (4 lines)

## `_run_one` x2 [DRIFT]
- scripts/research_lookback_sweep.py:131-156 hash=15d08efaf5 (26 lines)
- scripts/research_regime_sweep.py:132-153 hash=4b9ca99037 (22 lines)

## `cmd_run` x2 [DRIFT]
- scripts/research_lookback_sweep.py:159-185 hash=75b8fa4f8a (27 lines)
- scripts/research_regime_sweep.py:156-193 hash=6d58d65608 (38 lines)

## `load_runs` x2 [DRIFT]
- scripts/research_lookback_sweep.py:192-202 hash=773961daf7 (11 lines)
- scripts/research_regime_sweep.py:233-243 hash=2f68be774a (11 lines)

## `cmd_report` x2 [DRIFT]
- scripts/research_lookback_sweep.py:317-397 hash=3694596f9b (81 lines)
- scripts/research_regime_sweep.py:250-365 hash=65f03f96ce (116 lines)

## `cmd_compare` x2 [DRIFT]
- scripts/research_lookback_sweep.py:400-421 hash=c290f2cbf1 (22 lines)
- scripts/research_regime_sweep.py:368-390 hash=bb944684f8 (23 lines)

## `changed` x2 [DRIFT]
- scripts/rights_face_values.py:24-34 hash=b791e9702b (11 lines)
- src/ui/rule_settings.py:106-132 hash=493902d7f2 (27 lines)

## `matches` x2 [DRIFT]
- scripts/s224_r2_copies.py:54-58 hash=318a17745e (5 lines)
- src/loaders/ranking_store.py:132-157 hash=c19a5bc121 (26 lines)

## `measure` x2 [DRIFT]
- scripts/s226_measure.py:181-193 hash=ef50d6686b (13 lines)
- scripts/screener_earnings_measure.py:256-270 hash=0a8168ba7e (15 lines)

## `backfill` x2 [DRIFT]
- scripts/screener_backfill.py:70-122 hash=fcd5367c4b (53 lines)
- scripts/sync_nse_prices.py:294-326 hash=7e4464c5cf (33 lines)

## `_drop_unsettled` x2 [DRIFT]
- scripts/screener_bootstrap_10y.py:28-34 hash=8ab8941279 (7 lines)
- scripts/sync_screener.py:48-60 hash=ddebd694ac (13 lines)

## `today_list` x2 [DRIFT]
- scripts/screener_earnings.py:108-113 hash=4097c7f581 (6 lines)
- src/engine/ultra_nano.py:178-180 hash=8c66cf608c (3 lines)

## `read_store` x2 [DRIFT]
- scripts/screener_earnings.py:270-285 hash=b8dadfc96b (16 lines)
- src/loaders/ss_prices.py:254-272 hash=e44ed2bbf2 (19 lines)

## `write_store` x2 [DRIFT]
- scripts/screener_earnings.py:288-297 hash=5c4c7d4b04 (10 lines)
- src/loaders/ss_prices.py:232-251 hash=a95cb1e09a (20 lines)

## `quarter_label` x2 [DRIFT]
- scripts/screener_earnings_measure.py:95-100 hash=5a8b494a42 (6 lines)
- src/engine/earnings_review.py:31-33 hash=d3d333fb9b (3 lines)

## `_value` x2 [DRIFT]
- scripts/screener_earnings_measure.py:252-253 hash=c2b6c85291 (2 lines)
- src/ui/lw_chart.py:137-153 hash=73ccdd65a6 (17 lines)

## `ew_return` x2 [same-body]
- scripts/sectors_mockup_figures.py:98-101 hash=a1c22dd62c (4 lines)
- src/engine/sectors_page.py:50-53 hash=a1c22dd62c (4 lines)

## `face_values` x2 [DRIFT]
- scripts/sync_nse_prices.py:68-78 hash=6a58af4fa2 (11 lines)
- src/loaders/nse_backfill.py:200-205 hash=a45ccec4a6 (6 lines)

## `_stamp` x2 [DRIFT]
- src/core/code_reload.py:75-80 hash=40d71e4937 (6 lines)
- src/ui/indices_data.py:14-18 hash=8189111d90 (5 lines)

## `_dir` x2 [DRIFT]
- src/core/disk_memo.py:73-75 hash=6ed2b01389 (3 lines)
- src/ui/backtest_snapshot.py:107-108 hash=71cb429246 (2 lines)

## `get` x2 [DRIFT]
- src/core/disk_memo.py:82-108 hash=2b2a2c954a (27 lines)
- src/core/nse_web.py:47-72 hash=876098bc60 (26 lines)

## `load_history` x2 [DRIFT]
- src/core/membership_history.py:38-60 hash=9cb0357887 (23 lines)
- src/engine/membership.py:74-88 hash=31850710c9 (15 lines)

## `save_history` x2 [DRIFT]
- src/core/membership_history.py:63-69 hash=27f662a821 (7 lines)
- src/engine/membership.py:91-96 hash=cf34416cf1 (6 lines)

## `record_snapshot` x2 [DRIFT]
- src/core/membership_history.py:72-111 hash=28832a3c24 (40 lines)
- src/engine/membership.py:110-151 hash=40014725d1 (42 lines)

## `note` x2 [DRIFT]
- src/core/startup_metrics.py:221-224 hash=cc8d928672 (4 lines)
- src/ui/page_kit.py:183-197 hash=5548ce0c05 (15 lines)

## `_date` x2 [DRIFT]
- src/engine/backtest_export.py:112-114 hash=aa63dedf37 (3 lines)
- src/engine/portfolio_report.py:296-298 hash=abd241fc0c (3 lines)

## `trades_table` x2 [DRIFT]
- src/engine/backtest_export.py:117-155 hash=86e009d48b (39 lines)
- src/engine/portfolio_report.py:301-346 hash=a26a1f089f (46 lines)

## `falls` x2 [DRIFT]
- src/engine/backtest_page.py:170-188 hash=26b815fadc (19 lines)
- src/engine/portfolio_report.py:115-126 hash=98c52549b0 (12 lines)

## `window` x2 [DRIFT]
- src/engine/backtest_page.py:220-231 hash=89db2ec153 (12 lines)
- src/ui/stock_chart.py:251-257 hash=03d0e5dd6d (7 lines)

## `periods` x2 [DRIFT]
- src/engine/backtest_page.py:294-305 hash=44cb9ffac9 (12 lines)
- src/engine/portfolio_report.py:50-97 hash=091d44f2c5 (48 lines)

## `trade_stats` x2 [DRIFT]
- src/engine/backtest_page.py:308-331 hash=47f0695593 (24 lines)
- src/ui/views/portfolio_page.py:971-999 hash=13474730bc (29 lines)

## `first_fill` x2 [DRIFT]
- src/engine/dashboard_insights.py:84-102 hash=ea52279dab (19 lines)
- src/ui/views/portfolio_page.py:307-313 hash=70c7ce4fce (7 lines)

## `calendar_month_returns` x2 [DRIFT]
- src/engine/dashboard_insights.py:105-109 hash=7f2493c1cc (5 lines)
- src/engine/track_record.py:427-447 hash=1ad3e18598 (21 lines)

## `book_month` x2 [DRIFT]
- src/engine/dashboard_insights.py:130-172 hash=5c95ca939a (43 lines)
- src/engine/rebalance_calendar.py:95-97 hash=d1f15a91c5 (3 lines)

## `_measure` x2 [DRIFT]
- src/engine/earnings_review.py:103-105 hash=8cfb1f3179 (3 lines)
- src/engine/market_questions.py:169-173 hash=7720ead5f3 (5 lines)

## `frames` x2 [DRIFT]
- src/engine/indices_page.py:63-68 hash=6033a54eef (6 lines)
- src/ui/indices_data.py:41-43 hash=36d29b4cf5 (3 lines)

## `ret` x2 [DRIFT]
- src/engine/indices_page.py:81-93 hash=04540ae5e8 (13 lines)
- src/engine/portfolio_report.py:38-44 hash=ef65ce5909 (7 lines)

## `_on_or_before` x2 [DRIFT]
- src/engine/market_questions.py:62-72 hash=59ae1cd354 (11 lines)
- src/engine/peer_index.py:51-54 hash=9788472213 (4 lines)

## `_rel` x2 [DRIFT]
- src/engine/market_questions.py:567-584 hash=1a6e88b88c (18 lines)
- src/loaders/app_pack.py:199-205 hash=b8dc43ddf1 (7 lines)

## `nearest_switches` x2 [DRIFT]
- src/engine/market_questions.py:759-769 hash=394cb975ae (11 lines)
- src/engine/sectors_page.py:167-169 hash=be8ff4911e (3 lines)

## `evidence` x2 [DRIFT]
- src/engine/momentum_crash.py:103-114 hash=bad9d5741a (12 lines)
- src/engine/swap_evidence.py:61-100 hash=fc31a2372a (40 lines)

## `_risk` x2 [DRIFT]
- src/engine/portfolio_report.py:157-165 hash=9afe3f4677 (9 lines)
- src/ui/views/config_view.py:527-530 hash=0782b5b692 (4 lines)

## `next_rebalance` x2 [DRIFT]
- src/engine/rebalance_calendar.py:109-124 hash=019819c39a (16 lines)
- src/ui/views/actions_view.py:53-58 hash=976877b79f (6 lines)

## `rights_factor` x2 [DRIFT]
- src/engine/reconcile.py:83-87 hash=40441f9f9b (5 lines)
- src/loaders/nse_adjusted.py:332-336 hash=685a8ade37 (5 lines)

## `_calendar` x2 [DRIFT]
- src/engine/reconcile.py:238-243 hash=df23f892d0 (6 lines)
- src/ui/views/stock_view.py:207-222 hash=94b8544aac (16 lines)

## `lede` x2 [DRIFT]
- src/engine/results_calendar.py:80-89 hash=73bd2a6bbf (10 lines)
- src/ui/stock_lines.py:177-197 hash=dfbf2852a1 (21 lines)

## `sector_map` x2 [DRIFT]
- src/engine/sectors_page.py:36-38 hash=7d47dec860 (3 lines)
- src/loaders/nse_classification.py:66-80 hash=48694f2853 (15 lines)

## `group_of` x2 [DRIFT]
- src/engine/sectors_page.py:104-106 hash=30cde05680 (3 lines)
- src/ui/watchlist_lines.py:101-106 hash=e16ad50104 (6 lines)

## `nano_history` x2 [DRIFT]
- src/engine/system_momentum.py:44-69 hash=95c365cb2b (26 lines)
- src/engine/systems.py:64-80 hash=d792dc98f1 (17 lines)

## `tiles` x2 [DRIFT]
- src/engine/system_momentum.py:138-159 hash=96f6093b15 (22 lines)
- src/ui/stock_lines.py:207-226 hash=30a77f80ec (20 lines)

## `series` x2 [DRIFT]
- src/loaders/benchmark_indices.py:82-90 hash=86bab9ff7c (9 lines)
- src/loaders/nse_indices.py:300-308 hash=8657cc75f8 (9 lines)

## `file_dates` x2 [DRIFT]
- src/loaders/nse_backfill.py:82-88 hash=881878edd0 (7 lines)
- src/ui/views/config_view.py:190-229 hash=9e56bf618f (40 lines)

## `_revision_file` x2 [DRIFT]
- src/loaders/nse_long.py:82-83 hash=c04ca6e2ec (2 lines)
- src/loaders/nse_prices.py:101-102 hash=9a74130346 (2 lines)

## `_held_revision` x2 [DRIFT]
- src/loaders/nse_long.py:86-91 hash=98ca0bdb8f (6 lines)
- src/loaders/nse_prices.py:105-110 hash=3a70fd2548 (6 lines)

## `_from_r2` x2 [DRIFT]
- src/loaders/nse_long.py:127-156 hash=65dafb8b79 (30 lines)
- src/loaders/nse_prices.py:135-163 hash=48cdf57909 (29 lines)

## `_file_stamp` x2 [DRIFT]
- src/loaders/nse_prices.py:658-669 hash=aaaab9ddd7 (12 lines)
- src/ui/views/backtest_view.py:212-215 hash=e53cb9bd79 (4 lines)

## `fetch_screener_store` x2 [DRIFT]
- src/loaders/price_source.py:102-146 hash=bb24ea50cc (45 lines)
- src/loaders/screener_cache.py:28-52 hash=602d75ad25 (25 lines)

## `_label` x2 [DRIFT]
- src/loaders/ranking_store.py:207-208 hash=a8e2d8a0c3 (2 lines)
- src/loaders/screener_quarters.py:64-65 hash=8565a80e5d (2 lines)

## `_finite` x2 [same-body]
- src/ui/formats.py:33-38 hash=e351d1d602 (6 lines)
- src/ui/page_kit.py:224-229 hash=e351d1d602 (6 lines)

## `inr` x2 [DRIFT]
- src/ui/formats.py:108-117 hash=a963128e3b (10 lines)
- src/ui/views/portfolio_page.py:78-80 hash=788d35188a (3 lines)

## `pts` x2 [DRIFT]
- src/ui/formats.py:129-138 hash=98b568450a (10 lines)
- src/ui/page_kit.py:232-239 hash=ab7e97fd67 (8 lines)

## `since` x2 [DRIFT]
- src/ui/formats.py:177-179 hash=8e19788a98 (3 lines)
- src/ui/missing_words.py:76-78 hash=584d845101 (3 lines)

## `_bridge` x2 [DRIFT]
- src/ui/holdings_store.py:41-45 hash=7091195d51 (5 lines)
- src/ui/watchlist_store.py:62-66 hash=0b089197ff (5 lines)

## `sync` x2 [DRIFT]
- src/ui/holdings_store.py:52-78 hash=632db7c4c1 (27 lines)
- src/ui/watchlist_store.py:79-116 hash=2bad185b6c (38 lines)

## `rules` x2 [DRIFT]
- src/ui/rule_settings.py:98-99 hash=e6d7bc8b59 (2 lines)
- src/ui/stock_lines.py:340-375 hash=7dfdc90e89 (36 lines)

## `_tick` x2 [DRIFT]
- src/ui/screener_table.py:294-297 hash=d4d3c912f9 (4 lines)
- src/ui/watchlist_lines.py:190-192 hash=3176e8e036 (3 lines)

## `foot` x2 [DRIFT]
- src/ui/stock_lines.py:802-803 hash=b122c84ad7 (2 lines)
- src/ui/views/backtest_view.py:1073-1076 hash=69e267241d (4 lines)

## `header` x2 [DRIFT]
- src/ui/views/actions_page.py:133-151 hash=c778357300 (19 lines)
- src/ui/views/portfolio_page.py:377-426 hash=945bca4ea3 (50 lines)

## `_sessions_between` x2 [DRIFT]
- src/ui/views/actions_view.py:65-68 hash=812dc12692 (4 lines)
- src/ui/views/config_view.py:185-187 hash=4782129e9b (3 lines)

## `_pc` x2 [DRIFT]
- src/ui/views/backtest_view.py:117-118 hash=2f7e5fb087 (2 lines)
- src/ui/views/indices_view.py:272-274 hash=1cb2c46dab (3 lines)

## `_t` x2 [DRIFT]
- src/ui/views/backtest_view.py:129-130 hash=269e1c7f96 (2 lines)
- src/ui/views/market_questions_view.py:104-105 hash=9e3ecbbc59 (2 lines)

## `_history_inputs` x2 [DRIFT]
- src/ui/views/backtest_view.py:262-313 hash=2a2c56196e (52 lines)
- src/ui/views/dashboard_home_view.py:216-248 hash=764a45a7f7 (33 lines)

## `section_lead` x2 [DRIFT]
- src/ui/views/backtest_view.py:570-651 hash=15c049dad8 (82 lines)
- src/ui/views/sector_view.py:369-437 hash=3ac71515fd (69 lines)

## `section_years` x2 [DRIFT]
- src/ui/views/backtest_view.py:752-815 hash=a0887a5655 (64 lines)
- src/ui/views/indices_view.py:543-563 hash=62049e7db6 (21 lines)

## `tone` x2 [DRIFT]
- src/ui/views/dashboard_home_view.py:208-209 hash=8c76b9bdf9 (2 lines)
- src/ui/views/portfolio_page.py:70-71 hash=269e1c7f96 (2 lines)

## `section_book` x2 [DRIFT]
- src/ui/views/dashboard_home_view.py:327-426 hash=03ae38473c (100 lines)
- src/ui/views/portfolio_page.py:481-499 hash=3aba9c806c (19 lines)

## `_names` x2 [DRIFT]
- src/ui/views/dashboard_home_view.py:473-475 hash=cd9ac0b471 (3 lines)
- src/ui/views/sector_view.py:583-585 hash=1c08c1db6f (3 lines)

## `section_size` x2 [DRIFT]
- src/ui/views/dashboard_home_view.py:1161-1194 hash=a3438c1cf5 (34 lines)
- src/ui/views/indices_view.py:584-621 hash=e928ff5e20 (38 lines)

## `_emit` x2 [same-body]
- src/ui/views/stock_view.py:127-129 hash=71b796f68f (3 lines)
- src/ui/views/watchlist_view.py:109-111 hash=71b796f68f (3 lines)

## `_system_names` x2 [same-body]
- src/ui/views/stock_view.py:538-540 hash=e9c574ac56 (3 lines)
- src/ui/views/watchlist_view.py:311-313 hash=e9c574ac56 (3 lines)

