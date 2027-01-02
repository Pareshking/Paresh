# Thursday's group: notes (19:58 UTC start)
- 19:58 merge of b-nifty500-record 8441fa0d: no clash in git, b2ef700e. 347 nearest tests, ruff clean.
- 20:02 play folder thu_play (own clones 'box' and 'reh' of b7/thu, no remote, keys unset, network shut). job.py plays monthly_track_record.yml step by step (not played: install, publish of NSE closes, push).
- Scheduled run without the word, real closes to 1 Jan, clock 7 Jan: Nifty 500 refused ('2025-12 is not in the record...'), run RED at its last step, 54 s, no track_record file changed (only former_member_prices.*: daily refresh to 1 Jan).
- First write (word 2026), same closes: green, 71 s (the step 9 s); data/track_record_500.json new 6,905 B, record_books.json 151,931 -> 317,360 B (only lines added), 12 evidence files of 9.67 MB = 116 MB (REHEARSAL.md says 11.3/135: measured on made-up closes, which pack worse); replay: 12 of 12 pass.
- 20:03 rehearsal fourth-list on the joined branch (new price files): ok, 2 min 56 s (reh.out).
- Page Portfolio before and after the first write: the same bytes (figs_before, figs_after). Months: record = page's calculated months = months_2026.csv for all twelve; with costs +25.25% the year, without +27.07%, index -1.12% (costs.py).
- 20:05 FOUND: after the first write the test 'every committed data file has a row' fails on main for every CI run (DATA_DICTIONARY has no row for track_record_500.json). Proved in the play folder, mended: due_files + row (5404b7cc).
