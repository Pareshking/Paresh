# notes_d: S339 plan, started 13:30 UTC
- Measured (this machine, 4 cores, files of 2 Jan, bench directly): today's rule from Jul 1999 cold 6.0 s (reads prices), changed 1.2 s, from Jan 2010 2.6, list 750 3.1, sectors 5.8, trades 0.5; 10-25 KB, packed 4-10 KB (trades 148/50 KB); 961 MB peak.
- New page itself: backtest_page.json in the repo (732 KB), nothing counted; made by hand 2 Jan, no workflow makes it (catalogue row 88 promises backtest_reference.yml).
- Bench.kept: 40 results in memory, key (text, last day, want): no price revision, no code in the key.
- Site (8674, files 8834): new page's figures up in 3.3 s, nothing counted. Earlier form (?look=today): run from Jul 1999, first of the day 40 s (Apply to page), again 4.7 s from process memory.
- costs 1.1 s, days 14.1 s; see n500/s339/slow.txt for review_d1 etc.
- Site own test via browser (Apply to result): first after restart 15.3 s (reads prices), next 2.2 s, same again 0.7 s. review_d1 82 s, review_d5 24, stop+next 16. 11 ready sets 0.8-5.0 s each, 10 KB packed each.
- Draft conclusion: default run from 1999 opens from page's own file (repo), no R2, no gate. Open: nobody's job makes backtest_page.json (by hand); Bench key lacks prices+code. Recommend: no R2 store; close S339 with owner's yes.
- DONE: committed on b6/n5d, docs/archive/S339_BACKTEST_ON_R2_2027-01-02.md; servers stopped
