# S341: StockViz's strategies on our data. Results (27 Dec 2026)

[Plan](S341_STOCKVIZ_PLAN_2026-12-27.md), fixed first. Script: `scripts/research/stockviz_books.py`. **None passes. Keep "sell later".**

% a year after costs and tax, five review days averaged; deepest fall in brackets. N = Nifty 500, 2010 to Nov 2026; T = the 750, Nov 2021 to Nov 2026; the last three from 2016, 2016 and Nov 2021.

| Book | N | T | Midcap 150 | Smallcap 250 | Microcap 250 | Histories ahead of "sell later", N / T |
|---|---|---|---|---|---|---|
| **Sell later** | **20.2** (-35) | **22.5** (-34) | 21.6 (-39) | 23.6 (-43) | 34.5 (-30) | |
| Liquidity filter on it | 20.4 (-35) | 22.5 (-34) | 20.7 (-43) | 24.4 (-43) | 37.3 (-28) | 61% / 53% |
| Omega | 19.2 (-42) | 20.6 (-34) | 24.4 (-49) | 21.7 (-45) | 32.5 (-35) | 34% / 37% |
| Omega, our selling rules | 17.9 (-42) | 20.4 (-32) | 21.2 (-44) | 24.4 (-44) | 34.6 (-34) | 14% / 33% |
| Omega + skew | 18.3 (-41) | 21.6 (-34) | 24.6 (-42) | 23.6 (-39) | 32.3 (-28) | 28% / 47% |
| Omega + skew, our selling rules | 18.3 (-40) | 20.6 (-38) | 23.5 (-41) | 23.5 (-47) | 34.9 (-33) | 21% / 39% |
| MAD | 17.3 (-47) | 16.3 (-46) | 20.1 (-51) | 12.7 (-58) | 29.5 (-40) | 14% / 13% |
| MAD, our selling rules | 19.6 (-42) | 20.0 (-42) | 19.4 (-46) | 23.0 (-47) | 31.0 (-34) | 36% / 27% |
| All Star | 16.5 (-27) | 14.8 (-20) | 25.0 (-33) | 17.5 (-35) | 14.7 (-32) | 8% / 14% |
| HTP | 13.4 (-39) | 21.6 (-38) | 18.8 (-60) | 19.9 (-47) | 31.7 (-35) | 3% / 47% |
| HTP without a minimum score | 13.8 (-58) | 20.0 (-39) | 22.3 (-68) | 21.8 (-50) | 28.1 (-39) | 5% / 40% |
| HTP, 10% stop | 10.0 (-21) | 10.0 (-21) | 15.0 (-27) | 15.0 (-25) | 14.7 (-23) | 2% / 6% |

- **Liquidity filter:** nearest, and it matches their claim of half a point (mean of the five lists +0.6). It fails on certainty (61% and 53% against 90%) and adds nothing on the 750. The Microcap 250's +2.8 is 91% on five years, one of about 50 comparisons.
- **All Star falls less only because it holds cash.** "Sell later" with enough cash for the same fall makes 16.4 on N and 15.8 on T, against 16.5 and 14.8. HTP with its stop does worse than that mix on N and T (13.5 and 16.4 against 10.0 and 10.0).
- **By halves on N** (2010-17 / 2018-26): sell later 23.7 / 17.1; liquidity filter 24.2 / 17.0; HTP 10.9 / 15.7; All Star 18.1 / 15.0. No book leads in both.

## The 38% a year of HTP
Their chart: 38.0% a year, Feb 2010 to Aug 2021, fall about 22%. On the same months with no tax, cost or interest our account gives **13.4%**.
The post does not say why it often holds few stocks. A minimum score of 0.80 (a high at least 2.2 times the price a year ago) gives their number of holdings within 3.9 stocks on average (correlation 0.77); nearness to the high does not (9 or more). It was set on the counts, not on return.

A second calculation, apart from the account (month end to month end, 4% each; `hindsight`), by minimum score 0.7 / 0.8 / 0.9 / none:

| Stocks it may choose from | % a year |
|---|---|
| Each month's own 300 most traded | 9.6 / 10.8 / 10.6 / 13.5 |
| Each month's own 300 largest by market cap (S335's counts; run once by hand) | 12.1 / 12.7 / 10.4 / 15.6 |
| **The 300 most traded of August 2021, all along** | **31.5 / 29.8 / 26.4 / 41.6** |
| **The 300 largest of August 2021, all along** (by hand) | **28.9 / 23.9 / 19.6 / 38.4** |

A list chosen with hindsight more than doubles or triples the figure and lands near theirs. That is the likeliest explanation, **not a proven one**: their code was not read and the post does not say which list it used.

## Factor rotation (shown only, as planned)
Oct 2021 to Nov 2026, price indices, 0.3% a switch, no tax: best of four by 1 month 13.7% a year (48 purchases in 63 months), by 6 to 12 months 17.7% (9), the four equally 11.7%, value alone 21.9%, Nifty 500 10.3%. Five years and nine purchases settle nothing.

## Limits
Their rules are our reading of the posts; Omega's threshold, the skewness forecast and "at a high" are guesses named in the plan. "Top 300" is by traded value. Dividends are left out for every book.
