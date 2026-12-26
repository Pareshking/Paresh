# How good is the history the backtests used? (S329, 25 Dec 2026)

Short version: [BACKTEST_RECORD](../BACKTEST_RECORD.md) §7.

Measured 25 Dec 2026 on the exact files the S329 tests read: closes and traded value to 24 Dec 2026, and `data/membership_history.json`.

## Verdict

**The data is good enough for these tests. No hole found changes the order of the four rule sets.**

- **Sessions:** none missing from 2010 to 2026, checked against the Nifty 500's own dates. All 21 weekend sessions (Budget, Muhurat, special Saturdays) are in.
- **Members:** every list holds its full number of stocks on every day. A stock that left, merged or went bankrupt is still in the past lists, with its prices. Not one member has no price.
- **Prices missing:** 143 stock-days of about 2.1 million on the Nifty 500 (0.007%), and 86 of about 960,000 on the 750 (0.009%). None on the Nifty 50, Nifty 100 and Midcap 150.
- **Big one-day moves:** 126 moves over 25% on member stocks. All 126 are the same in NSE's raw closes, so none was made by a wrong split or bonus.
- **Outside check:** our prices and lists, equally weighted, follow NSE's own Nifty500 Equal Weight index at a correlation of 0.9999 (since June 2024; the years differ by 0.4 points at most).
- **The real limits are not holes:** the 750 and Microcap lists start only in late 2021; returns leave out dividends; sectors are mostly today's labels.

## Year by year: Nifty 500, with the 750 and Microcap 250 beside it

"Actions" are splits, bonuses, rights, demergers and large dividends taken out of a member's prices.

| Year | Sessions | Members a day | Member prices missing | At a month-end | Moves over 25% (same in NSE's raw file) | Actions | 750 missing | Microcap missing |
|---|---|---|---|---|---|---|---|---|
| 2010 | 252 | 500 | 2 (0.002%) | 1 | 3 (3) | 65 | - | - |
| 2011 | 247 | 500 | 7 (0.006%) | 0 | 7 (7) | 37 | - | - |
| 2012 | 251 | 500 | 21 (0.017%) | 0 | 4 (4) | 30 | - | - |
| 2013 | 250 | 500 | **80 (0.064%)** | 3 | 12 (12) | 42 | - | - |
| 2014 | 244 | 500 | 5 (0.004%) | 0 | 3 (3) | 28 | - | - |
| 2015 | 248 | 500 | 0 | 0 | 8 (8) | 35 | - | - |
| 2016 | 247 | 500-501 | 1 (0.001%) | 0 | 1 (1) | 34 | - | - |
| 2017 | 248 | 501 | 3 (0.002%) | 0 | 12 (12) | 48 | - | - |
| 2018 | 246 | 501 | 0 | 0 | 13 (13) | 28 | - | - |
| 2019 | 245 | 501 | 0 | 0 | 26 (26) | 22 | - | - |
| 2020 | 252 | 501 | 0 | 0 | 26 (26) | 23 | - | - |
| 2021 | 248 | 501 | 0 | 0 | 3 (3) | 25 | 0 | 0 |
| 2022 | 248 | 501 | 0 | 0 | 0 | 34 | 21 (0.011%) | 21 (0.034%) |
| 2023 | 246 | 501 | 0 | 0 | 2 (2) | 20 | 0 | 0 |
| 2024 | 249 | 500-501 | 0 | 0 | 3 (3) | 40 | 29 (0.016%) | 29 (0.047%) |
| 2025 | 249 | 500 | 8 (0.006%) | 1 | 2 (2) | 41 | 8 (0.004%) | 0 |
| 2026 | 243 | 500 | 16 (0.013%) | 1 | 1 (1) | 20 | 28 (0.015%) | 12 (0.020%) |

- **By month:** 174 of the Nifty 500's 205 months have no missing member price at all. The worst is August 2013, 26 stock-days of about 10,500. On the 750, 54 of 63 months are complete.
- **501 members** are Tata Motors' second share class, counted by NSE from 2016 to 2024.
- 2008 and 2009 are held only as look-back for the first scores. In 2009 the stocks of the 2010 list miss 112 stock-days.

## List by list

| List | Held from | Stocks a day | Different stocks | Member prices missing | NSE's March and September changes |
|---|---|---|---|---|---|
| Nifty 50 | Jan 2010 | 50-51 | 97 | 0 | found; five half-years without one |
| Nifty 100 (50 + Next 50) | Jan 2010 | 100-101 | 208 | 0 | all found (Next 50) |
| Nifty 500 | Jan 2010 | 500-501 | 1,108 | 143 | all found |
| Midcap 150 | Apr 2016, its launch | 150 | 368 | 0 | all found |
| Smallcap 250 | Apr 2016, its launch | 250-251 | 703 | 27 | all found |
| Microcap 250 | 30 Sep 2021 | 250-252 | 692 | 62 | all found |
| Total Market (the 750) | 29 Oct 2021 | 750-752 | 1,131 | 86 | all found |
| Nifty 200 | list not held, only NSE's index level | | | | |

- The lists are those of each day, rebuilt from NSE's press releases, not today's list used backwards.
- NSE's own Nifty 500 files saved by a web archive agree on 16 of 17 dates since 2010. The two differences: one stock on a change day (4 May 2022), and one stock in January-February 2010 that no test bought.

## Corporate actions and name changes

- **666 price actions on member stocks since 2010.** After our correction, no stock moved more than 20% on its action day, which is the exchange's daily limit. A missed or doubled split would show as 50% or more.
- **31 of the 666 are priced by the day's own fall** (demergers and schemes, mostly): that day counts as 0% for the holder. This is an assumption, not a measurement.
- **Names:** 195 of the 1,383 member stocks traded under more than one ticker. All are joined into one line.
- **Five companies stay as two lines**, because the shares were restructured with a break in trading: HIMACHLFUT to HFCL (2011), FUTUREVENT to FCONSUMER (2013), TUBEINVEST to CHOLAHLDNG (2017), MONNETISPA to JSWISPL (2018), ALOKTEXT to ALOKINDS (2020). The new line has no score for its first months. No tested book was holding one at the break.
- **Repeated prices:** the same close for 10 sessions or more on 10 stock-days in 17 years (GTLINFRA, a stock under Rs 1, and RASOYPR). No zero, negative or doubled price.
- **Traded value:** missing on 0.03% of member-days at worst (2013), none since 2016.

## Do NSE's own indices agree with our prices?

Our members equally weighted, against NSE's index:

| NSE index | From | Daily correlation | Largest difference in a year |
|---|---|---|---|
| Nifty500 Equal Weight | Jun 2024 | 0.9999 | 0.4 points |
| Nifty100 Equal Weight | Jun 2013 | 0.9986 | 1.9 points (2020) |
| Nifty50 Equal Weight | Apr 2017 | 0.9995 | 2.2 points (2020) |
| Midcap 150 (by size) | Apr 2016 | 0.990 | 3.4 points |
| Smallcap 250 (by size) | Apr 2016 | 0.992 | 6.0 points |
| Microcap 250 (by size) | Oct 2021 | 0.995 | 6.4 points |
| Nifty 500 outside the Nifty 100, against the Midcap 100 and Smallcap 100 | Feb 2012 | 0.97-0.99 each year | not measured |

The first three use the same weights as ours, so they test prices, actions and lists together. The others weight by size, so a gap is expected.

## Does any hole touch what the books bought?

All trades of the four books, five review days together: 18,905 on the Nifty 500 and 6,779 on the 750.

| Check | Nifty 500 | 750 |
|---|---|---|
| Return equals NSE's raw closes within 1 point (costs are 0.3), trades with no action while held | 99.5% of 17,725; worst gap 3.3 points | 99.8% of 6,471; worst 1.6 |
| Trades with a price gap while held | 165 of 18,905 | 18 of 6,779 |
| of which the company left the market while held (takeover or merger) | 156, ten companies | 7, one company |
| Trades that depend on our correction (an action while held) | 1,180 (6%) | 308 (5%) |

**The same tests again, refusing to buy the doubtful stocks (after tax, % a year):**

| Nifty 500, 2010-26 | Share barred | Today | Sell later | Best mix 24 Dec | Best mix, no Nifty 100 |
|---|---|---|---|---|---|
| As tested | 0 | 16.3 | 20.2 | 23.2 | 22.5 |
| A missing session in the past year | 0.7% | 16.5 | 20.0 | 23.1 | 22.1 |
| A move over 25% in the past year | 1.1% | 16.6 | 20.4 | 23.2 | 22.8 |
| A hand-made correction, rename or odd listing date | 6.1% | 16.3 | 19.8 | 22.7 | 22.0 |
| Under a year of prices | 1.6% | 16.3 | 20.3 | 22.6 | 22.2 |
| An action we priced in the past year | 6.9% | 16.8 | 20.6 | 23.1 | 22.3 |
| All of these | 15.4% | 16.4 | 19.7 | 21.9 | 21.3 |
| Random stocks, the same share (average of 4) | 15.4% | 16.5 | 19.4 | 22.6 | 21.7 |

| 750, Nov 2021-26 | Share barred | Today | Sell later | Best mix 24 Dec | Best mix, no Nifty 100 |
|---|---|---|---|---|---|
| As tested | 0 | 20.8 | 22.5 | 22.9 | 24.5 |
| All but "an action we priced" | 10.4% | 20.5 | 23.8 | 24.1 | 25.6 |
| An action we priced in the past year | 6.9% | **15.0** | **18.0** | **20.6** | **20.1** |
| All of these | 16.6% | 15.3 | 18.5 | 19.9 | 21.0 |
| Random stocks, the same share (average of 4) | 16.6% | 21.2 | 22.8 | 22.9 | 23.1 |

- On the Nifty 500, barring every doubtful stock costs no more than barring random ones.
- **On the 750, leaving out stocks that had a split or bonus in the past year costs 2 to 6 points a year.** This is not a data fault: those stocks rose more after purchase in NSE's raw closes too (13% to 18% a trade, against 3% to 7% for the rest). It does show how few stocks made the 750's return in five years.

## The real problems, by how much they can move a result

| # | Problem | Effect |
|---|---|---|
| 1 | **The 750 and Microcap 250 have only five years of lists** (from Oct-Nov 2021). NSE publishes none before | Largest. Which stocks happen to be left out moves the 750's result by 2 to 6 points. It is why nothing on the 750 is proven |
| 2 | **Returns leave out dividends under 10% of the price.** Larger ones are taken out of the price series, so they count for the holder | Both books and the index read low, by roughly the dividend yield. The comparison between rule sets is barely touched |
| 3 | **Sectors are today's labels**, or NSE's last label for a stock that left. They are not each day's | Touches only the limit of 8 per industry. Not measured here |
| 4 | **A held stock with no price for 20 sessions is counted at half its last price** (32 of the 156 trades above); in a takeover the holder is paid | The tests are too harsh. Paid in full: +0.1 to +0.2 a year on the Nifty 500, up to +0.1 on the 750. Paid nothing: 0.1 to 0.2 lower. The order does not change |
| 5 | 31 demergers and schemes priced by the day's fall | Under 5% of the actions; not measured alone |
| 6 | The five companies in two lines | None held at the break |
| 7 | 143 missing stock-days, most in mid-2013 (DYNAMATECH 55, ZODIACLOTH 29, RELINFRA 22 in 2025-26) | Barring any stock with a gap: +0.2 to -0.4 on the Nifty 500 |

## Not checked

- **The older years of NSE's raw file were imported in October 2026 from a public copy of NSE's daily files**, not downloaded from NSE day by day. The comparisons that support it (other price histories, about 3.8 million stock-days; BSE for the gaps) are the repository's own audits of Oct-Dec 2026, read here, not run again.
- No outside equal-weight index exists for the Nifty 500 before June 2024. For 2010 to 2012 the only outside check is the Nifty 50 and Nifty 500 levels (correlation 0.92 to 0.98).
- The Midcap, Smallcap, Microcap and 750 lists were not compared here with an outside list for each date. The repository's checks are NSE's notices and a second blind reading of 22 of them.
- Whether each of the 1,488 trades with an action while held has exactly the right factor. They pass the 20% limit test; they were not re-derived one by one.
- Whether an order could have been filled at the close. The tests of price limits and later fills cover part of that.
