# Rules for every helper, night to 3 January 2027 (read first)
- S=/tmp/claude-0/s/023438141657/scratchpad. The repo is the NSE Momentum Terminal; your own worktree is named in your task: work in it alone, on its own local branch. Newest code = `origin/claude/a-sunday` (50996a1b). Read `CLAUDE.md` of the repo first; it has the repo's rules.
- **Never:** push, open a pull request, start a job on GitHub, post anywhere, delete data, change anything under `data/`, change live ranks or the record, ask an outside host for prices, stop a program you did not start, use `git stash`. Only commit locally. The parent pushes after reading.
- The repo is public: no secrets, no e-mail addresses, no names of price sites or price histories in code, comments, commits or notes. Of the user: "the user" or "they".
- Words a reader sees are plain and short. Not: "live", "worked out", "old/new rules". Numbers in tables are not bold without a reason.
- Tools: Python = $S/venv/bin/python (`PATH=$S/venv/bin:$PATH`), tests `python -m pytest -q -p no:cacheprovider -n 2 FILES`, `ruff check -q .`. Playwright: require('/opt/node22/lib/node_modules/playwright'). The price files of 1 January are in $S/audit2/files_new; serve them yourself on a port of your own (`$S/venv/bin/python -I -m http.server PORT --bind 127.0.0.1 --directory $S/audit2/files_new`, background; stop it at the end). A site of your own: `FILES=PORT bash $S/press/site.sh WORKTREE SITEPORT` in the background. `export no_proxy=127.0.0.1`. The machine has 4 cores and others use it: no more than 2 processes at a time.
- A command may not run longer than 2 minutes in the foreground; longer ones go to the background with their output in a file.
- Commit each finished step with this trailer (two lines at the end of the message):
  Claude-Session: https://claude.ai/code/session_01TVyH1hb2enP3dm6DDNXfQD
  No other model name anywhere.
- Write your notes as you go into the file your task names, not at the end: the work can be cut off at any time.
- Prove a fault before you mend it (a test that fails before and passes after) and try to prove yourself wrong before you report. Report in at most 15 lines: what is done, what was measured, what is not done or not sure.
- Everything else you need to know about the site: `docs/ENGINE.md`, `docs/HANDOVER.md`. The closed switch NEW_LOOK stays off in the code; a test site of your own sets it by its environment.
- Nothing may publish, write on R2 or on the release. A job's script you try as a trial runs with the R2 and GitHub keys unset and with an output folder of its own inside $S.
