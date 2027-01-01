# Four pages, first round: Watchlist, Configuration, Data, Guide

Read `BRIEF.md` (the rules of the room) first: they all hold. Then `data/README.md`, `portfolio_step2/traps.md` and `data/portfolios/facts.md` (what the model is and how it trades). Paths are relative to `/tmp/claude-0/s/737984279691/scratchpad/studio`.
You have not seen any page of the site for these four, old or new. Do not look for one, nor for anything under `docs/`. Other pages exist or are being made: Dashboard, Actions (what the model would change), Screener (all shares, filters), a page per share, Portfolio (the record), Market, Indices, Sectors, Backtest. What they say in full needs no second telling here.

**The site.** A private person's public site about Indian shares. It ranks 750 shares by strength over 1, 3, 6, 9 and 12 months, holds a paper list of 20, checks it once a month (next: Wednesday 30 December 2026, trades on the 31st), and follows two more lists (the 1,000, and smaller companies). New prices come once an evening. It gives no advice, and its owner is not a registered adviser.

- **Watchlist.** The reader types in shares they own or watch; they are kept in this browser only. They come back every few days: how are *mine* doing, is anything due, did something change since I last looked?
- **Configuration.** The reader chooses what is ranked (which list) and how: the weights of the five windows; and, for the Backtest only, the rules (how many shares, when one is sold, filters, limits per share and sector, least trading). They fear to break something, or do not know what a choice does.
- **Data.** Are the prices right and fresh? What was done to them (splits, bonuses, split-offs)? Which file is how old? Where does the history begin, and what is not in it?
- **Guide.** How does it all work, in words a person without training can follow, and what do the words mean? They come from a question on another page and want one answer, not a book.

**Your task:** from your own field, what would this reader ask on each page, and what does our data answer? **At most 7 items per page**, best first; on the page that is yours (see your task) up to 12. For each:

1. **The question**, in the reader's words.
2. **The answer today**, computed yourself where it has figures, with dates. For the Watchlist use this list throughout: Sai Life Sciences, ITC, HDFC Bank, Ratnaveer Precision, Suzlon, Raymond, and "TATAMOTORS" (a code that no longer exists).
3. **What is normal**, where it applies: how often such a thing happens; for "since you last looked": what changes in a usual week for a list of ten.
4. **What it does not tell**, or how it could mislead (one line).
5. **How to show it** (one line; what touching it gives). On a phone first.
6. **How sure**, 0 to 100, and the files.

Also say, once per page: what a reader needs in the first five seconds; what does **not** belong there; what must be said when something is missing, late or wrong. For Configuration: which settings a reader really needs (count what each changes today: how many of the 20 would differ), and which only invite searching for a lucky past. For the Guide: the ten questions in their order, each with an answer of at most 40 words, and which other page they come from. For Data: what a doubting reader can check for himself in one minute, and what the site must admit.

**Watch especially:** words that sound like advice; figures that flatter (settings chosen after seeing the past); a renamed, split or stuck share; anything the reader typed that could be lost or seen by others.

End each page with: what a reader would ask and we cannot answer; ideas you tried that failed; what you did not check.

**How to work:** save each page as soon as it is done, in your folder `work/four_<role>/`: `watchlist.md`, `configuration.md`, `data.md`, `guide.md` (each at most 7 KB). About 45 commands in all, each under a minute, short output, no browser, no web. Do not read the other three. No price website or data vendor by name. No git; `/home/user/Paresh` is not to be opened. Python: `. /tmp/claude-0/s/737984279691/scratchpad/venv/bin/activate`. Finish within 50 minutes; a limit can stop you without warning. Reply in at most ten lines: the two strongest items per page, the weakest, what is unchecked.
