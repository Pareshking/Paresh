# Rules for the five helpers, 2 January 2027, from 09:55 IST (read first, then ORDERS.md)
S=/tmp/claude-0/s/023438141657/scratchpad. The orders, word for word: $S/press/ORDERS.md (S437, S438, S439, S441, S442, S443, S434). They hold the owner's own words; the lines they name were read on commit 622bc18c, your base.

**Who works where: one page, one helper.** Each has an own git worktree and may change only the files of its own pages (static/newlook/pages/<page>/*, src/newlook/figures/<page>.py and what only that page uses, tests of that page):
| Worktree | Pages |
|---|---|
| $S/w6_pf | Portfolio |
| $S/w6_sim | Sectors, Indices, Market |
| $S/w6_sst | Screener, Stock, Watchlist |
| $S/w6_dag | Dashboard, Actions, Guide |
| $S/w6_bt | Backtest, src/engine/owntest/, src/newlook/own_test.py, src/newlook/figures/backtest.py |
Nobody touches: static/newlook/frame.js (another is on it), theme.js, theme.css, the Data page, docs/TODO.md, docs/HANDOVER.md, docs/PENDING_ALL.md, docs/CHANGELOG, data/**, nse_adjusted.py, nse_prices.py, notes.json. If a mend needs a shared file (src/newlook/lib/*, theme.*), do without it or write it in your report. Watchlist, Data and Guide share one piece of script word for word (tests/test_s388_small_pages.py): do not change that piece.

## Each remark of the owner is a kind of fault
For each of S437, S438, S439, S441, S442: first go through the WHOLE of each of your pages (page.js, page.html, the words made in src/newlook) and list every place of that kind; write the count and the lines to your notes; then mend; then see it on a picture at 390 and 1440. A place you leave as it is gets its reason in the notes. Read in this order: Fixed dates and "this year / so far / last year" as of 2 January 2027, and once with the clock in January 2028.
Short phrases all pages share, so that they agree:
- the selling rule: "below its 200-day average, unless it is above its 50-day average" (short, where there is little room: "below its 200-day average and not above its 50-day one"). The rule itself does not change.
- spans as figures in heads and on cards: "1M", "3M", "6M", "1Y"; on a phone card "6M +10.5%"; in sentences stay words ("in six months").
- a share of a whole: "8 of healthcare's 73 companies", then ", 11 in every 100"; how it compares: under 20 in 100 "among its weakest", to 40 "weaker than most", to 60 "about the middle", to 80 "better than most", above "among its strongest".
- links within the site are plain `<a href>` as the page's other links are written; to a part of the same page `#part`. Press each new link and see that it lands on the right place, open fold included.

## Rules of the work
- Read the repo's CLAUDE.md, and .claude/skills/page-redesign/SKILL.md and data-check/SKILL.md, and follow them. Simple short words; every text on a page is written from the figures, never fixed. No CHANGELOG entry (the new pages are off).
- Python: `export PATH=$S/venv/bin:$PATH PYTHONDONTWRITEBYTECODE=1`. Every mend gets a test that fails without it (how page scripts are tested: tests/test_s388_second_reader.py `cut`, `said`; new files tests/test_s<number>_<page>.py). A figure is right only after you have worked it out a second way from the held file.
- Run the tests that touch your pages after each step (`python -m pytest -q -p no:cacheprovider tests/test_X.py …`, `ruff check -q <files>`); not the whole suite, I do that. Existing tests that pin an old sentence: change them only when the order asks for the new sentence, and say so.
- Commit each finished step at once, small, on the branch the worktree is on. Trailer lines of every commit:
  Claude-Session: https://claude.ai/code/session_01TVyH1hb2enP3dm6DDNXfQD
  Never `git stash`, never push, never post or read on GitHub, no pull request, no workflow.
- The repo is public: no keys, no e-mails, no name of any price site or price history source in code, comments, commits or notes.
- Ask no outside host (only the Backtest helper may open the research papers).
- Nothing live changes: no ranks, no record, no January book, no deletion.
- 4 cores, six at work: at most one heavy process at a time each, with `nice -n 5`. Stop only what you started, by its id. Leave nothing running at the end.

## Seeing your pages
- The shared site runs at http://127.0.0.1:8629/<page> with the base code (do not stop or restart it). `export no_proxy=127.0.0.1`. Tools in $S/press (node): **put `WT=<your worktree>` before them and the browser gets your page.js, page.css, page.html instead of the base's**; figures made in Python stay the base's.
- `WT=… node press.js PAGE WIDTH [regex]`, `WT=… node states.js PAGE WIDTH`; or your own small script with `lib.js` (`open`, `look`, `controls`, `faults`, `corner`; example: shot of one part = `(await x.f.$('#id')).screenshot({path})`). Put your scripts and pictures in $S/press/<your worktree's name>/, run them from there or from $S/press.
- When you changed Python figures: `bash $S/press/site.sh <worktree> <port>` in the background (ports: pf 8651, bt 8652, sim 8653, sst 8654, dag 8655), then `SITE=http://127.0.0.1:<port>/`. First page takes up to a minute. After a change restart it. Stop it when you do not need it.
- Look at pictures sparingly (they cost much): crop to the part, deviceScaleFactor 1, several on one sheet. Phone 390x844, desk 1440x900; 360 px where a table could run over; dark once per page.
- Nothing to press or read may lie in the lower right 140 x 46 px at the page's end or a sheet's end.

## Other finds on your pages
Lists of faults seen this morning, with weight (1 wrong or not usable, 2 gap, jump, text on text, words of the other state, 3 small): $S/press/finds/*.md (ours) and $S/counts_a/*.md (the other account's). Prove each once more, then mend the ones on your pages, worst first, after the owner's remarks. Not proven, leave: W2 and F3 of the other account's list.

## Notes and report
Write $S/press/notes/<worktree name>.md as you go (after each step: what, how many places, commit, test, picture), so that nothing is lost if the work is cut off. End with a report of at most 40 lines: last commit, count of places per remark and page, what the pictures showed, what is not done, what someone must decide. Say plainly what failed. If you get the message "SAVE": commit at once and report where you stand.

## Added 10:05 IST, decided by the owner (S447): how things are called
In NEW sentences you write from now on: the 20 shares held on paper are "the paper portfolio" at first mention and "the portfolio" after that; all shares in order of strength are "the ranking"; the reader's own shares are "your watchlist"; the Dashboard's tab "The list" becomes "Holdings". "List", "the book" and "model portfolio" are used for none of them. Do NOT go through the pages for it: the other account changes the words that stand there in one step after your pages are joined.
