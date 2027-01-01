# Mending what you found

You found it, now you mend it, in your own working copy of the code (named in your message; a git worktree on a branch of its own). Nobody else writes there.

**First read** `CLAUDE.md` in that copy (the rules of the repo; plain short words in every sentence a reader sees) and the code around each place.

| What | How |
|---|---|
| Tests | `export PATH=/tmp/claude-0/s/023438141657/scratchpad/venv/bin:$PATH PYTHONDONTWRITEBYTECODE=1`, then `nice python -m pytest -q -p no:cacheprovider tests/test_s388_<page>.py tests/test_s415*.py ...` for the pages you touched, and `ruff check src scripts tests` |
| Figures of a page as the site makes them | `bash figs.sh <copy> <out folder> <page>` in `audit2` (pages: dashboard actions portfolio market indices sectors screener watchlist data guide backtest stock:0); compare with the old ones with `python audit2/jdiff.py <old.json> <new.json> 60`; the old ones are in `audit2/o1` |
| Look at it in the browser | `bash audit2/serve_copy.sh <copy> <port>` in the background, then `look.js` as before. Ports: yours + 20 (8622 becomes 8642) |
| A test for each mend of weight 1 | in a new file `tests/test_s415_second_look_<h number>.py`; it must fail on the old code. Words and small scripts of a page are tested with `cut` and `said` from `tests/test_s388_second_reader.py` (see `tests/test_s415_pages.py` for examples) |

**Rules**
- Mend the cause, in one place, so that the same fault cannot stand on another page; look for the same sentence or count elsewhere.
- Smallest change that is right. No new feature, no new look, nothing taken off a page.
- Nothing under `data/`. No change to ranks, the record, the model book or anything in `src/engine` that they use: if a find needs that, write it in your `findings.md` under "For the user" and leave it.
- A find that turns out to be no fault: write why, in `findings.md`, and leave the page.
- Commit in your copy when a group is done and its tests pass (`git commit`; end the message with the two lines of the last commit in `git log -1`). Do not push. Do not use `git stash`.
- No names of price sources other than NSE and BSE in any file, no e-mail addresses.

**Your report:** one line per find: mended (file), or left (why); the last commit; what you could not test. Under 250 words.
