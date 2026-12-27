# S343 engine options: brief
Worktree: S/s343eng (branch s343-engine-options, from origin/main). Read CLAUDE.md, docs/BACKTEST_REQUIREMENTS.md (search), the list S/for_user/BACKTEST_WHAT_YOU_ASKED.md (S = /tmp/claude-0/s/193589310734/scratchpad), docs/archive/S337_MONTE_CARLO_PLAN and RESULTS, docs/archive/S333_*, S327_*.
Goal: the ENGINE side of settings 1-5, 7-9, 11, 13, 16, 18 and "interest on idle cash". No page code (another worker redraws the page after you).
Method:
- run_backtest already takes extra_gate/_buy_gate (True/False frame per signal; buy, keep or both). Put as many options as possible in a NEW module src/engine/backtest_options.py: a frozen dataclass of options with "off" defaults, a function that builds gate frames from prices/traded value/market cap/sector/index level, each using data up to the SIGNAL close only (test look-ahead: changing later prices must not change an earlier gate). Reuse definitions in scripts/research (indicator_screen.py, monte_carlo_prep/rules.py, strategy_lab*.py, exit_rules.py); do not import research scripts into src.
- Engine changes only where a gate cannot do it: rule on/off (EMA and 52-week, buy and keep separately), sell on trigger (day after a rule breaks; refill at once, or wait for review day), stop below cost, trailing stop, sell after n months, no gain after n months, buy in two halves, max per sector, idle cash interest, starting amount with whole shares (needs unadjusted prices: find what exists; say if not possible for a period).
- Market caps: nse_index_rebuild/shares (README, F96). Say coverage by year; a member without a cap is NOT silently passed or failed: count it and return the count.
- Sector: only sector labels that exist on file; if labels are today's and not dated, return that as a warning (look-ahead), do not hide it.
Hard checks:
1. With every option off, the default run of each universe is BYTE-EQUAL (equity series, trades) to origin/main, both from 2010 and from Jul 1999. Save a before pickle first.
2. For options S337 ran (market filter, stops 15/25%, trailing 20/30%, wildest fifth, 5/10/25 stocks, no gain 6m, out 12m, halves), compare with that document's figures, same direction and near size; explain differences.
3. Each option has a unit test on tiny made-up prices with a hand-worked answer. tests/ and ruff clean for touched files.
4. Seconds per run for each option, live default and Jul 1999.
Rules: local commits only, no push, no PR, no model names, no names of unnamed price sites, no hand edits in data/. Prices: run `python scripts/fetch_nse_closes.py` first (export PATH=S/v14/bin:$PATH). Commands about a minute each. No BSE/NSE/Screener requests. Do not use the live site. Git trailers:
Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_016X4g5ZDcDWNRn6uEFPdyPa
Report S/s343/ENGINE_REPORT.md: problems first; table option -> field name, type, range, default, what it does in one plain sentence, what the tests in the record found for it, seconds; what cannot be done honestly and why; checks with numbers; what you did not check. Commit in steps so a page worker can start early.
