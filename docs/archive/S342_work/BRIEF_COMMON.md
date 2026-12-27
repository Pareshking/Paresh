Rules (all): research only, write only under your OUT folder; never touch the git tree, never push, no GitHub writes, no live-site Backtest.
Public repo: no owner email or name to outside sites; browser headers from src/core/http_headers.py; stop at a CAPTCHA, a refusal or 429 (report it). web.archive.org is off limits. No Screener requests today.
Evidence: dated, quoted, with its link; two sites that copy each other are one source. Never guess an ex-date or amount: "not found" is an answer. Dividends given as % are % of the face value of that day.
Test: payout / unadjusted close of the session before the ex-date >= 10%; list everything from 9%.
Setup: S=/tmp/claude-0/s/193589310734/scratchpad; export PATH=$S/v14/bin:$PATH. Downloads go in your own new empty folder and are read with python -I.
Read first: docs/archive/S342_PLAN_2026-12-27.md, docs/archive/S331_DIVIDEND_YEARS_2026-12-27.md, docs/DATA_CORRECTNESS.md sections on sources, scripts/bse_api.py. grep docs/DATA_FINDINGS.md for a ticker before investigating it.
Speed: parallel but polite (2-3 s a request a site), commands under a minute or in the background. Save progress every 10 minutes: the session can end.
Report: problems first, counts, then a table file. Say what you did not check.
