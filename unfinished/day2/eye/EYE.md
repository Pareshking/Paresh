# The eye check: how to work

**The site.** A website about Indian shares for one private investor and a few friends, none of them a professional. They read it mostly on a phone, often in the evening, in plain English. It ranks shares by how strongly they have risen, shows a portfolio held on paper by a fixed rule, and says how that rule did in the past. Twelve pages: dashboard, actions, stock (`stock?stock=TCS`, any NSE code), screener, portfolio, market, indices, sectors, watchlist, backtest, data, guide. The prices are those of Friday 1 January 2027; today is Saturday 2 January 2027.

**Your task.** Go through the whole site as the person described under "Who you are": every page, every section, every part of a section, every fold, table, picture and its reading, every switch, the menu and every entry of it. Write down everything that is wrong, missing, hard to understand, misleading, ugly, slow or in the way. Nobody tells you where to look, and nobody has told me what you will find. Small things count too. Praise is not needed.

**The tool.** `export PY=/tmp/claude-0/s/023438141657/scratchpad/venv/bin/python; cd /tmp/claude-0/s/023438141657/scratchpad/eye; node eye.js PAGE SIZE NAME STEP STEP ...`. The steps are explained in its first lines; read them (`head -20 eye.js`). Give NAME your own short word and a number, so that your pictures do not overwrite another's. Then LOOK at the pictures with the Read tool: what a visitor sees is what counts, not the words alone. `all` gives the page as pictures of three phone screens side by side; `words` prints the text. Each call opens a new browser, so what you ticked before is gone.

**Not allowed.** You judge by the site alone. Do not read the site's code, any git history, any issue on GitHub, or any file outside the folder `eye`. Change nothing anywhere, push nothing, and start no other agent. If a tool fails, say so; do not guess what the page would have shown.

**Budget.** At most about 70 tool calls, pictures included. Look at all twelve pages on the phone; then at the desk size where it matters to you. Do not stop after the first pages: a page you did not look at must be named as such.

**What you hand in.** Write `out/YOURNAME.md` as you go, one line per find:
`number | page, section, part | what stands there, word for word or as seen | why it troubles the reader | serious 1, annoying 2, small 3 | picture file`
At the end: the pages and parts you did not see. Your last message to me: the number of finds, the ten most serious in one line each, and the path of the file. Nothing else.
