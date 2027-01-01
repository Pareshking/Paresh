# Round two: what else would an investor be glad to know?

Read `BRIEF.md` first; its rules bind you. The first round gave 42 tested facts (`work/statistician/approved_facts.json`). The reader liked them and wants more of the same quality. This round is wider in subject and longer in history.

**Two jobs**
1. **Test again the ideas the first round dropped**, listed in `work/data_scientist/insights.md` under "Tested and dropped". They failed on short or thin data. Do not hunt for a setting that works: that only finds luck. For each one, write down first, in `work/<you>/plan.md`, one definition (two at most), the history to be used and what would count as a pass. Only then compute. Say which are dead for good, which are true but useless, which are useful as a caution, and which now stand.
2. **Find new insights** about single shares, sectors, the whole market, foreign and domestic money, results seasons, and lists of 20 shares like ours. Look for things that correct a common belief, that stop a costly mistake, or that explain something the reader sees and wonders about. "No, that does not work, and here is the evidence" is as valuable as "yes".

**Longer and cleaner history than round one had**
- Prices adjusted from 1996 (`prices/adjusted_close_1996_2009.parquet`, `adjusted_close_2008_on.parquet`), companies that are gone included. The two files each have their own level for a share: join them by the ratio over the days they share, never by laying one after the other. Everything 1996-2009 is a test the first round's ideas have mostly not faced.
- `extra/results_filings.parquet`: the time each company announced each quarter's results at the exchange, from 2006 (round one had one season). `extra/india_vix_daily.csv`: the exchange's fear gauge, daily from about 2010. See `extra/README.md`.
- Index members by date: `reference/index_membership_history.json`. Use the members of the day, never today's list looking back.

**Fair tests**
- Both halves of the history separately, and 1999-2009 apart from 2010 on. Overlapping windows are not separate cases: give the honest number of separate ones.
- Count every idea and every setting you tried, and print the number. A result must still stand when that number is allowed for.
- A pattern in past prices is not advice. No sentence may tell the reader to buy or sell.
- Already settled by thousands of earlier tests, so do not spend time on them: which months and weights to rank on, moving-average and RSI style signals, stop losses, weekly against monthly changes, market timing with averages or breadth as a trading rule. (Explaining what such a reading does and does not mean to a reader is welcome.)

**Deliver in your own folder:** `plan.md` (written first), `insights.md` (at most 14 KB: every dropped idea with its verdict, then the new insights, best first, each with one printable sentence, the figures, how sure, and what it helps the reader avoid or understand), `figures.json` (series ready to plot), `code/`.
