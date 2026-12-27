# The Nifty 500 and Nifty 50 closes against NSE's own history (S331, S167 (a), 27 Dec 2026)

Every close of `data/benchmarks.csv` from 7 Jun 1999 to 24 Dec 2026 was compared with NSE Indices' history (niftyindices.com, all 6,856 sessions; checked twice, by an auditor and here).

- **Nifty 50:** all equal. **Nifty 500:** all equal from March 2002. Before it 268 of ours are rounded to 0.05, and three differ by more: 4 Sep 2000 (1052.60, NSE 1051.66, 0.09%),
  8 Nov 2001 and 31 Dec 2001 (0.04 and 0.06 points). No session is missing or extra. Nothing was changed: no figure moves.
- Not checked: a print of the time (this is what NSE publishes today), and `benchmark_indices.csv`.

**With dividends.** The index's total return (NSE's TRI) against its price index, which the Backtest compares with, % a year:

| Nifty 500 | Price | With dividends |
|---|---|---|
| 30 Jun 1999 to 30 Nov 2026 | 13.2 | 14.9 |
| 31 Dec 2009 to 30 Nov 2026 | 10.8 | 12.0 |

The rule's own figure leaves out its dividends too, but those of 10% of the price or more. So the lead shown is close to like for like, and against the index with every dividend it is
1.6 points a year smaller from 1999 and 1.2 from 2010, less whatever the rule's own small dividends came to (about 0.5 a year in 2020-25, F44).
