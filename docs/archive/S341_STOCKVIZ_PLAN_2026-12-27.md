# S341: StockViz's strategies on our data. Plan, fixed before any run (27 Dec 2026)

User, 27 Dec 2026: "https://stockviz.biz/category/investing-insight/ Have amazing strategies, we should test most profitable ones".
All 519 posts of that category were listed; the text of the momentum and stock-picking ones was read. Their code was not read: rules come from the posts, and what a post leaves out is named below.

## Not run, because the question is closed here or by StockViz itself
Weekly and two-weekly reviews, portfolio size, formation months, skipped month, stops, averages or correlation used to go to cash, sector and industry rotation, residual momentum, volatility targets: `BACKTEST_RECORD.md` §6.
StockViz found no use in: trend factor, day/night, intramonth, high volume, Kalman, breakout, SVM, Prophet, linear models, SEBI surveillance, Factor MAX, trend filtering. India VIX: no data here.

## Run
| Book | Rule | Left out by the post, our reading |
|---|---|---|
| **HTP** (27 Sep 2021; claims 38.0% a year, Feb 2010 to Aug 2021, chart) | Top 300; score ln(52-week high / price a year ago); at most 25 at 4% each, the rest cash; monthly | Why it holds few stocks in 2012 and 2019. Read as a minimum score, set so our **number of holdings** follows its chart. Returns are not looked at to set it |
| HTP with stop | The same, sold 10% below its high on any day (their live theme) | |
| **All Star** (3 Sep 2020) | Top 300; at an all-time high; at most 25 at 4%; sold 15% below its high; monthly | "At a high" = within the last 21 sessions; ranked by our score; highs from January 2008 |
| **Omega** (8 Aug 2026) | Top 20 by Omega over 12 months less the last, against the Nifty 50; monthly | Threshold from their single-stock post |
| **Omega + skew** (8 Aug 2026) | The same plus half of the expected skewness | Expected skewness: a monthly regression of the next 126 days' skewness on the last 126 days' skewness, volatility and return |
| **MAD** (20 Dec 2023) | Top 20 by 21-day over 200-day average; monthly | |
| **Liquidity filter** (8 Aug 2026; claims half a point) | Our book, but not buying the fifth whose trading cost (Amihud) worsened most, last 126 days against the 126 before | |
| Factor rotation (12 Dec 2019, 30 Sep 2026) | Best of momentum, quality, low volatility, value index each month, by 1 month and by the mean of 6 to 12 months | From Sep 2020 only: NSE's momentum index starts then in our file. Too short to pass; shown only |

Omega, Omega + skew and MAD run twice: as published (top 20, no other rule) and as the score inside "sell later". "Top 300": the 300 most traded members (60-day median), a stand-in for market cap.

## Account and pass mark
`full_test.simulate`: next close, 0.3% a round trip, tax, cash at 5%, five review days, members of the date; all five lists; HTP also on StockViz's own dates without tax or costs, to compare with its 38%.
Against **"sell later"**, after tax. A book passes only if it is (1) ahead on the Nifty 500 and the 750; (2) ahead in 2010-17 and in 2018-26 on the Nifty 500; (3) ahead in 90% of resampled histories on both;
(4) ahead on two of the three smaller lists; (5) with a deepest fall no more than 2 points worse. Nine books are tried on years already read about 9,400 times, so one near miss is luck. A pass earns a practice book, never the live rule.
A book with a lower return but a much smaller fall is compared with "sell later" plus cash of the same fall.
