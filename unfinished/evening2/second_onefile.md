# Second read of the one price file (started Sat Jan  2 17:54:14 UTC 2027)
Read: S402 page, S342 plan, PRICE_PIPELINE, price_history.py, price_actions.py (table only, decides nothing), diffs of price_source/nse_prices/nse_adjusted/nse_long/nse_early/config/pipeline.
Suspicions to test (S#):
 s1 nse_adjusted dedupe of same payout under two dates is not behind a setting (off != main in theory); only if both dates fell
 s2 payout/demerger treatment in the ranking depends on nse_closes (two-year file, published ~monthly): plan vs record differ for a payout after its last day?
 s3 the one file stale by a night while the long file is newer: which is read? (workflow order)
 s4 value_demergers/take_out_payouts edge cases (two in one weekly gap, last day, first day)
Read: build_price_history.py, check_long_publish.py diff, workflows diff. Notes:
 - doc says guard "no fewer ... prices or companies, no price of nought"; code allows 1% fewer (SYMBOL_SLACK) and has no nought check in the guard (weight 1)
 - stale one file (its guard fails) -> site reads yesterday's one file, not the newer long file; night red, said (ok by design)
 - to check: asked_lately() with the one file; own_test_tables step when nse_before_2010_* is missing; nse_closes freshness (s2)
 s2 CONFIRMED PREMISE: nse_closes.parquet (the only file as_the_backtest reads) is extended once a month by monthly_track_record.yml (cron 1st-5th 19:00 UTC, step --update); now ends 1 Jan 2027. So a payout/split-off on e.g. 15 Jan stays a fall in the live ranking till the lock of Feb, while the record made right after --update takes it out. To measure: rank with nse_closes cut at last lock vs full, at past month ends (TRIVENI 22 Jul, FMGOETZE 4 Sep, PTC 10 Aug, VEDL 30 Apr, HEG 7 Sep).
## FINDING A (weight 2-3): the ranking's new treatment only starts at the month's lock
 measured with n500/s2w/planrec.py (log beside it): rank on the check evening (NSE two-year file as it then stood / record's view later):
 TRIVENI 30 Jul 2026: 475 vs 245 of 750; PTC 28 Aug: 554 vs 401; HEGAM 29 Sep: 230 vs 243. No change in the first 20/90 in Mar-Dec 2026. On main both views are the same. S402 page does not say it.
 cause: nse_prices.middle_close reads nse_closes (extended by monthly_track_record.yml only); price_source.as_the_backtest gets payouts/demergers from its attrs.
 mend: take payouts/demergers + closes after the last day of nse_closes from the nightly one file (its build knows them), or extend nse_closes nightly.
 - rehearse_january.py serves only nse_long_*: with ONE_PRICE_FILE on the rehearsal runs on the fallback, never the new way (weight 1)
 - MERGE: git merge-tree of b-own-test-opens (c5c8016e) gives 4 CONFLICTS with c00dfd19 (nse_history_audit.py, owntest/files.py, nse_history.py, test_s456): the brief said none. Others (b-prices-closed 10e12aba, b-backtest-monthly 44f86171, b-nifty500-record 8441fa0d, b-s390-february baa594ed) merge cleanly as text.
 - files at hand: p7bt_work/one_new/nse_history_close.parquet, pbuild_work/out/nse_long_ohlcv.parquet
 - join with b-own-test-opens: its workflow step reads nse_early_full.parquet (frozen from S402 on) not ${EARLY}_full -> opens of 1997-2007 from the old rows (F115's second line) beside closes of the new ones; weight 2, mend at the join. Also KEEP_BAR is defined by both.
 - TO CHECK: b-s390-february's lock detection (price_limits.py, buy_after_sale.py) on closes where demerger's locked days are 0% after as_the_backtest; b-backtest-monthly's workflow: which price files it downloads; b-prices-closed's highs_to_2026 pins
 - FINDING B (2): b-backtest-monthly's backtest_page.yml step "The prices, once" downloads nse_early_close/value + nse_long_close/value, never nse_history_*; files.fetched() then reads the two old ones from the folder -> first run 31 Jan 2027 puts the page's figures back on the old files (27.24 not 27.18; 2002 +12.1 not +7.9) beside own tests on the one file. backtest_page_month.py ends()/inputs() name nse_long.CLOSE_FILE/EARLY in the folder too.
 - S390's locks come from price_limits events (printed prices), not from closes: no clash with the 0% days after a split-off.
 RIGHT: join at 1 Jan 2008 / 1 Jan 2010 checked on p7bt_work/one_new (n500/s2w/join.py): 640 and 790 shares near the join, no step beyond a 20% day; 3 gap shares scaled; late block = published long file but KESORAMIND (known, S426 correction).
 note (1): data/backtest_page.json in the branch is made on the one file; ONE_PRICE_FILE=False alone leaves it (27.18 beside own test 27.24); way back page does not say so
 TO DO: off == main (import main's nse_adjusted/nse_prices from git show), callers of middle_close that lose attrs, old codes (repeats) untreated, volume floor, tests
 RIGHT: with RANKING_AS_BACKTEST off the two-year file's closes are bit-equal to main's code and notes (n500/s2w/off.py, off2.py), 560 x 1,620; no two actions on one session in the two years.
 doing: planrec2.py (a made-up payout of 15% on 15 Dec for a top-20 share: plan vs record); then tests; then joined tree with b-backtest-monthly (git archive of merge-tree)
 FINDING A, real cases over the first 90: list of 468, 29 Oct 2026: VERANDA (split off 6 Oct) 69th on the plan evening, 98th in the record (MUFIN enters the 90). FMGOETZE 29 Sep: 247 vs 143. Made up (15% payout 15 Dec): GLENMARK plan 73, record 3; RUBICON 75/13; NYKAA 202/40; ANGELONE 217/74. -> weight 3: plan and record differ.
 TESTS: 136 pass (s402, s342, s338, s456, s388 long build, s310 golden, s334).
 FINDING B proven on the joined tree (n500/s2w/joined, 111 tests green, so no test warns): files.fetched() with the job's five files = the two old ones.
 EDGE (n500/s2w/edge.py): split 10->5 AND Rs 15 on one day: long file AND now ranking show +15% where holder had 0 (nse_adjusted factor move/(move+y) uses y over the pre-split price, move incl. the split). split-off + payout one day: +37.5% in the long file, "unclear" in the ranking (the fall stays). Two payouts in one weekly gap: unclear, left, named. First/last day fine. Scanning for real cases since 2008 (edge2.py).
 edge2: of 15 same-day pairs since 2008 none has a payout of 10%+: no real case -> weight 1.
 asks.py: while the one file is not there, load_columns(lately=True) asks the release once more for every share (0 with the setting off).
 S446's stop (_late_list) compares the lists only, so finding A passes it.
 DONE, reported. Cleaned: joined/ and folder/ removed, no worktree made. Not looked at: R2/GitHub, build of the long file run whole, all-time highs job, memory, the eleven records counted again, S390's branch beyond how it reads limits, pre2010 actions one by one.
