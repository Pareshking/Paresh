# Mending the rows of the four lists: your guide

You mend rows that are already found and agreed. They stand in your copy, in `docs/archive/S422_SKILLS/`: `critique.md` (D), `words.md` (W and N), `accessibility.md` (X), `charts.md` (C). Your message names your copy, your pages, your rows and your port. Read the top of each list (its rules and, in `words.md`, the agreed names) and then only your rows.

**First read** `CLAUDE.md` in your copy, `.claude/skills/page-redesign/SKILL.md` and `.claude/skills/data-check/SKILL.md` (the parts that fit), and load the skill `dataviz` before you change a chart. Plain short words in every sentence a reader sees.

| What | How |
|---|---|
| Tools | `S=/tmp/claude-0/s/023438141657/scratchpad; B=$S/audit2; export PATH=$S/venv/bin:$PATH PYTHONDONTWRITEBYTECODE=1` |
| The pages of your copy, running | `APP_DISK_MEMO_DIR=$B/memo_$(basename <copy>) setsid nohup bash $B/serve_copy.sh <copy> <port> >/dev/null 2>&1 &` ; it takes the code as it is at that moment, so start it again after a change (stop yours by its process id first: never anyone else's). A stock page: `/stock?stock=CODE`. Addresses: `/market /indices /sectors /screener /watchlist /data /guide` |
| Look | `cd $B && node look.js http://127.0.0.1:<port> <address> [w=390] [js=FILE] [out=<your folder>/name] [text=1]`. Look at every page you changed at 1280 and at 390, and once by night (a context with `colorScheme:'dark'` in a script of your own). A picture costs much more than text: measure with a `js=` script where you can |
| Tests | `nice python -m pytest -q -p no:cacheprovider tests/test_s415*.py tests/test_s388*.py tests/test_s39*.py tests/test_s4*.py tests/test_drawdown_is_one_helper.py tests/test_v1_hardening_regressions.py -n 2` and `ruff check -q src tests scripts` |

**Rules**
- The newest code may have mended a row already: look first, and say so if it has.
- Do **not** touch `static/newlook/theme.js`, `static/newlook/theme.css`, `static/newlook/frame.js`, `src/newlook/lib/kept.py`, `pieces.py`, `version.py`, `index_counts.py`, `sector_counts.py`, `src/core/once.py`, `CHANGELOG.md`, or the page folders of other pages. If a row can only be mended there, write the exact change you need in your report and go on. Other files in `src/newlook/lib/` only if the row needs it, with the smallest change, and check every page that uses it.
- Nothing under `data/`. Nothing that changes ranks, the record, a book, or `src/engine`.
- A row about a **figure** or a claim: count it once yourself from the raw files before you change the words (data-check). If a row is wrong, or its remedy would make a sentence untrue, leave it and say why.
- Smallest change that is right. Keep every feature and every fact; words get shorter and clearer, not poorer. A wording test that pins the old words: change the test with it, and never weaken what it guards.
- A test for each mend that can go wrong again (figures, conditions, controls), in the new file named in your message; it must fail on the old code. `cut` and `said` from `tests/test_s388_second_reader.py` test a page's words and small scripts. Plain renamings need no test of their own.
- Commit in your copy after each group (about every 30 minutes), ending the message with the two lines that end `git log -1`. Do not push, do not post, do not use `git stash`, start no helpers.
- No names of price sources other than NSE and BSE, no e-mail addresses.
- The machine is shared by three of you: one test run at a time, and no more than one browser.

**When you are done** (aim: 75 minutes), stop your server and report under 300 words: one line per row: mended / already right / left (why); what you need in the files you may not touch; the last commit; the skills you used and what each one found; what you could not check.
