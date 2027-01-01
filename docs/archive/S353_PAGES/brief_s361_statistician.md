# Market, one new part and four ideas: compute, then judge (29 December 2026)

The Market page is finished and approved. The user now wants one more part on it: **how the middle share of each company size did, year by year.** Your figures decide what is drawn. You also test four further ideas; the user sees only those that survive, with their figures.
Folder: `/tmp/claude-0/s/737984279691/scratchpad/studio` (paths below are relative to it). Write only in `work/s361_stat/`. Files and traps: `data/README.md`, `portfolio_step2/traps.md`. What the page already says: `ix_sec_step3/market_text.txt`; its approved figures: `/home/user/Paresh/docs/archive/S353_PAGES/market_3_statistician_approved.json`. A figure that is there already must come out the same, or you say why not.

## Part 1, the table by size and year
- Rows: Nifty 50, Next 50, Midcap 150, Smallcap 250, Microcap 250, all of them together; each from the first year for which a dated list of its members exists (say which year). **Members of the last trading day before the year**, never of today. A share that leaves the lists during the year is followed to the year's end if it trades, to its last price if it stops; count how many were lost and what that could move.
- Years: every calendar year since 2010 or the first possible one; 2026 to 24 December, marked as not finished. Price only; bonus, split, rights and demerger taken out as the price files do. Say plainly that dividends are not in.
- For each: number of companies, middle share, worst and best tenth, how many of 100 rose, the index of that size in the same year, the gap between index and middle share.
- 2026 was counted once before: Nifty 50 +0.7, Next 50 0.0, Midcap 150 -11.3, Smallcap 250 -11.2, Microcap 250 -9.2, all -8.8 (up of 100: 52, 50, 35, 38, 41, 40). Count it anew with your own code before you look at how that was done; a difference is explained.
- Check ten extreme movers of the ten years with the largest gaps by hand in the price file: is each move real or a fault of the file?
- Then the finding: in how many years did the smaller sizes do better, in how many worse; does size order the years at all? With so few years, say what cannot be said. At most three sentences a reader understands at once, each with its numbers.

## Part 2, four ideas; for each: true and useful, true but useless, or not proven
1. **How few shares made the year's gain:** what the ten largest contributors to the Nifty 500's year added against the other 490; every year since 2010, by weights of the first day (companies' values, free float where it is held; say which).
2. **The results season so far:** how many have reported, how many earned more, the middle one, by size. Only what can be known on a given evening; can this be shown honestly from the files at all?
3. **This year's new listings:** the middle one since its first close, how many stand below it; the same for each earlier year after one year. The exchange's own line shares and mergers are not new listings.
4. **Shares that fell by half from their high:** how many came back to the old high, after how long, how many are still below, how many left the exchange. By dated lists, starting with each fall's own day. The page has "how long to a new high" and "companies of 2010" already: say if this repeats them.

## Deliver
`verdicts.md` (at most 9 KB; claim, my figure, true / reworded / not proven / false, what must be said beside it; then "what no one may write" and "not checked") and `approved.json` (`read_me` first; one entry per usable claim: sentence, figures, dates, files, caution; the full table of part 1 ready to plot). Your scripts in `src/`.
Work in small steps, save each result at once; each command under a minute (split, run parts side by side). `/home/user/Paresh` is read-only; no git, no web, no other agents; no price website or data vendor by name in anything you write. Reply in at most ten lines: the three sentences of part 1, the four verdicts, the weakest point.
