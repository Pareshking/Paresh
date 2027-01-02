# Rules for the helpers, 2 January 2027, from 14:52 IST (read first)
S=/tmp/claude-0/s/023438141657/scratchpad. Base: commit 5a8b4e75 in every worktree. Site with the base: http://127.0.0.1:8664/<page> (`export no_proxy=127.0.0.1`; do not stop it).

**Menders.** Your rows are in $S/press/ORDERS6.md (the other account's two lists of finds on my five pages, its words). One page, one helper:
| Worktree | Port of your own site | Pages |
|---|---|---|
| $S/w6_bt | 8652 | Backtest (static/newlook/pages/backtest/*, src/newlook/figures/backtest.py, src/engine/owntest/, src/newlook/own_test.py) |
| $S/w6_pf | 8651 | Portfolio (static/newlook/pages/portfolio/*, src/newlook/figures/portfolio.py and what only it uses) |
| $S/w6_sim | 8653 | Market, Indices, Sectors: the main session itself |
Nobody touches: src/newlook/lib/book_figures.py, stock_words.py, systems.py, static/newlook/frame.js, theme.js, theme.css, the other seven pages, docs/, data/**.
- Work the rows worst first (weight 2, then 3). Look at each find on the page first: is it still there on this commit? Prove a figure a second way from the held file before you write it. Then mend it in the smallest way that truly answers the find; the column "Smallest mend" is a proposal, not an order word for word. Look whether the same kind of fault stands elsewhere on your page and mend it there too.
- Where a mend would take something away from the page, leave it and name it in your notes. "yours to choose": decide, and give the reason in one line.
- Simple short words in every text on the page; a text is written from the figures, never fixed. Words: "the paper portfolio" first, then "the portfolio"; "the ranking"; "your watchlist"; "random portfolios"; the selling rule is "below its 200-day average" without the 50-day part; "past its selling limit". No dash between two figures with a minus.
- Read the repo's CLAUDE.md and .claude/skills/page-redesign/SKILL.md and data-check/SKILL.md, and follow them.
- `export PATH=$S/venv/bin:$PATH PYTHONDONTWRITEBYTECODE=1`. A test for the mends that could come back: one new file tests/test_s436_<page>_rest.py (how page scripts are tested: tests/test_s388_second_reader.py `cut`, `said`; tests/test_s448_market.py). Run only the tests that touch your page (`grep -l <page> tests/test_s*.py`) and `ruff check -q .`; the whole set is run by me.
- See your result: `bash $S/press/site.sh <worktree> <port>` in the background, `SITE=http://127.0.0.1:<port>/ node …` with `$S/press/lib.js` (or `WT=<worktree> SITE=http://127.0.0.1:8664/` when only page.js, page.css, page.html changed). Few pictures, cropped, deviceScaleFactor 1: each changed part once at 390 and once at 1440. Nothing may slide sideways at 360.
- Commit each finished step, small. Trailer lines of every commit:
  Claude-Session: https://claude.ai/code/session_01TVyH1hb2enP3dm6DDNXfQD
  Never `git stash`, never push, never post or read on GitHub, no pull request, no workflow.
- The repo is public: no keys, no e-mails, no name of any price site or price history source in code, comments, commits or notes. Ask no outside host. Nothing live changes: no ranks, no record, no January book, no deletion.
- 4 cores, five at work: one heavy process at a time each, with `nice -n 5`. Stop only what you started, by its id; leave nothing running at the end.
- Notes: $S/press/notes/<worktree name>6.md, one line per row: mended (commit), left (reason), not true any more. When all is committed write a line that begins with READY and the commit. End with a report of at most 25 lines. Aim to be done by 16:10 IST (10:40 UTC); `date -u` tells you.

**Readers** (one page each, never touched it, change nothing): see your own order.
