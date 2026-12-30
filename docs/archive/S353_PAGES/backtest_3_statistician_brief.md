# Backtest, step 3: the statistician tests every claim (30 December 2026)

You are the statistician of a panel that designs a new Backtest page from the run's own data. Four experts wrote their lists apart; the coordinator merged them into `bt_step3/one_table.md` (17 rows, seven points "To settle"). Nobody has tested them. You do, **with your own scripts on the raw figures**, never by reading the experts' sums. Paths from `/tmp/claude-0/s/737984279691/scratchpad/studio`.

**The data:** `bt_step2/data/` (first set, 29 December) and `bt_step2/data2/` (second set, 30 December: dividends, the index after tax, the result without the best purchases, what each purchase gave the book, the whole list held equally and a fund, the list at each month's end, the old rules' line, two counts that did not meet). Read both README files first. The four experts: `bt_step2/{quant,fund_manager,investor,data_scientist}.md`.

**Write**
1. `work/bt_statistician/approved.json`: **the only place a designer may take a figure or a sentence from.** First `read_me`: at most fifteen rules of what no one may write. Then one entry for each of the 17 rows (`B1` to `B17`) and for the first screen (`B0`): `say` (the approved sentences, short, for a reader without a finance course), `figures` (every number with its span, base and count), `beside` (what must stand next to it), `never` (the tempting wrong reading), `series` (file and columns to draw from, or a small file of your own in `work/bt_statistician/`), `open_or_folded`.
2. `work/bt_statistician/verdicts.md`, at most 7 KB: per row true, true with a condition, or not, and why; the seven points settled, each with its answer; what of the approved content (`bt_step3/approved_content.md`, numbers 1 to 8) has no figure yet, by name.

**Look hardest at**
- One base for every comparison (27.1 the site's own day, 26.7 the mean of five days); the span beside every figure; "a year" only where a year means something.
- **The rules were chosen while looking at these years.** 1,001 mixes and 165 single changes were tried in all our work: what may a page say about luck, honestly and in one sentence? Is "none of 165 passes" itself a fair test?
- The index beside the result is the one of the list tested: here the Nifty 500, because the test holds Nifty 500 members of each date. Prices without dividends against prices without dividends; with, against with; after tax, against after tax. Never mixed.
- The first screen: "27% a year since 1999, the index 13%. In the last three years: 12% against 11%." Does each half stand? What does a hurried reader take away?
- Falls from Friday lows or from daily closes; the length of a wait: which of the three true things is said.
- Averages that hide a turn (before and after 2010 or March 2013); groups under ten; overlapping spans counted as if apart.
- Rows 4, 8, 13 and 14: is the picture proposed honest?
- Unitech and the few that carry it: with the new figures, what is left without the best 1, 5 and 10?

**No forecast, no advice, no price source by name.** Python: `. /tmp/claude-0/s/737984279691/scratchpad/venv/bin/activate`, PYTHONDONTWRITEBYTECODE=1. About 45 commands, each under a minute. No git, no web, no other agents; the repository is read only. Save as you go. Finish within 45 minutes. Reply in at most ten lines: rows true, with a condition, not; the worst three; the seven answers in a word each.

## Added 30 December, 10:45: what the makers of the data say of the second set (test it, do not take it over)
- Fair pairs: rules 27.1 with the index 13.2 (neither has dividends); with dividends from 2010: 24.8 and 12.0; from 2003: 31.9 and 17.1. Never 27.1 with 14.9. No figure with dividends from 1999: their dividend list is nearly empty before 2003.
- Index after tax: 12.7 since 1999 (10.0 since 2010), beside the rules' 23.2 (19.9).
- Without the best 1, 5, 10 purchases: 25.5, 23.3, 21.5 if those made nothing; 25.5, 24.2, 22.0 if they were never bought. An earlier "24.5" is withdrawn. Unitech was 4.6% of the book when bought and gave 35.7 points.
- The whole list held equally, after costs: 15.5 since 1999, 10.9 since 2010.
- The direction of one line in the first README was wrong: three months after a sale the shares **bought** had gained 6.7 and the shares **sold** 4.2 before March 2013; since then 6.9 and 7.4. Look whether any expert or a row of the table used it the other way round.
- 1,467 purchases were asked for and 1,465 made: two found no money. This is the count that did not meet.
- The rules followed until December 2026: 24.0 since 1999 (19.8 after tax), worst fall 65.5; since 2010 19.8 (16.3).
