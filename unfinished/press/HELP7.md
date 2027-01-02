# The eye check, 2 January 2027 (read first; then your own order)
S=/tmp/claude-0/s/023438141657/scratchpad. The site: http://127.0.0.1:8664/<page> with the newest code (`export no_proxy=127.0.0.1 SITE=http://127.0.0.1:8664/`; do not stop or restart it).
Pages: dashboard (address ""), actions, screener, stock (try stock?stock=ITC, a share held, and one of the smallest), portfolio, market, indices, sectors, watchlist, backtest, data, guide.

**What this is for.** A man who invests his own money in Indian shares opens these pages on his phone. He is no expert and his English is simple. He has complained again and again, and earlier checkers found only 4 of his 14 complaints, because they looked for faults in the code and not at the page. So look at what is on the screen and say what HE would say. His complaints were of these kinds (do not stop at them):
- a figure stands for something other than its words say, or the words say more than the figure; a year that has hardly begun shown as a whole year
- a sentence that one must read twice; a word never explained; a long text where two figures in a table would do ("6M 10.5%, 1M 3.2%: simple, and less text")
- the same date or words in every row, where the head of the table could say it once
- two places that say different things about the same thing
- something bold, coloured, ringed or marked, and nobody says why
- a control that does nothing, or does something else than he expects; no way back; a menu entry that leads to the wrong place
- a picture one cannot read: too small, words on words, a line without a name, no scale
- a section that answers a question nobody asks, or stands where nobody looks for it; something he would expect there and that is missing

**How.**
1. Work blind: read no notes of earlier rounds, no docs/, no issue on GitHub, no code before you have written your finds of that page down. After that you may look at code or data to prove a find.
2. For EVERY section, every part of a section, every menu and every entry of it: first write in one short line what its title makes you expect; then look; then write what is different, unclear or missing. A section without a find gets the line too ("as expected"), so that nobody thinks it was forgotten.
3. Look at pictures yourself (Read shows a png). `node $S/press/slices.js OUTDIR 390 page [open]` cuts a page in pieces as the phone shows them, `$S/venv/bin/python $S/press/tile.py OUT.png 3 piece piece piece` puts three beside each other (one picture to look at: cheaper). `node $S/press/words.js OUTDIR 390 page` gives all words (OUTDIR must exist). $S/press/lib.js opens a page for a script of your own (see slices.js).
4. Only what you have seen or counted yourself. Each find: page, section, the exact words or what is seen, what he would think, the smallest mend, weight 3 (wrong or misleading), 2 (hard to understand, in the way), 1 (small). No taste, no "could be nicer". Say also what you were not sure of.
5. Change nothing: no file of the repo, no commit, no push, nothing on GitHub, no outside host. Write no key, no e-mail and no name of a price site anywhere.
6. 4 cores, four at work: one heavy process at a time, `nice -n 5`. Stop only what you started.
7. Write into your own file as you go, page by page (a table row per find), so that nothing is lost: $S/press/eye/<your name>.md. At the end a line that begins with READY, and a report of at most 25 lines with your ten weightiest finds. Aim: done by 17:15 IST (11:45 UTC); `date -u` tells you.
