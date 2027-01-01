# What this data can tell an investor

Prices to 24 December 2026. Every number, with its method and picture series, is in `figures.json` under the same heading number; `code/build.py` rebuilds it.

**Shared method.** "Stocks" means the Nifty 500 as it stood on each date (`lists/index_membership_history.json`, companies since gone included) on `prices/adjusted_close_2008_on.parquet`. "Index" is the Nifty 500 (`indices/nifty500_nifty50_1999_on.csv`), without dividends. "Average" means the 200-day exponential average. A month is 21 sessions, a year 252. "Both halves" means 2010-18 and 2018-26 unless said.

## See these three first

1. **The index is near its peak; most stocks are not (1).** It explains why a portfolio can feel worse than the news.
2. **A stock far below its high is riskier, with no better chance of a big gain (2).** The best-tested finding here, and it changes what people do.
3. **Leadership has changed hands (3).** Last year's winning sector is not this year's.

Together: how the market is, how to treat what you own, where strength is now.

## The insights, in order of worth

### 1. Is the market as healthy as the index looks?
- **Today:** No. The index is 3.4% below its record. The typical stock is 20.8% below its own one-year high; 257 of 494 are down 20% or more. Only 39% are above their average.
- **History:** On the 1,764 days since 2010 with the index this near its record, 74% were normally above. It was as weak as now on 2.7% of them. Four earlier spells (2018, two in 2019, 2025-26): after each, the index averaged lower three months on, by 7.4% across the four. **Sure of the fact; unsure of the forecast:** four spells, all since 2018, one running into Covid.
- **Do:** Judge your holdings against the typical stock. Do not read "near record" as "everything is rising".
- **Build:** close / highest close of 252 sessions; `market/breadth_daily.csv` (`above_200`).
- **Picture:** Histogram of stocks by distance from their own high, with one marker for the index. The gap is the message.
- **Changes:** daily.

### 2. Is a beaten-down stock a bargain?
- **Today:** 49 stocks are 40% or more below their one-year high; 136 are within 10%.
- **History:** Of the far group, 25.6% fell another 30% or more in the next year; of the near group, 9.5%. The chance of *rising* 30% was the same: 32% and 31%. The far group beat the index 38% of the time, the near group 50%. The far group was the riskier in all 16 starting years, among calm and jumpy stocks alike, and in a separate 1999-2008 check. **Very sure.**
- **Do:** Stop buying because the price has fallen. Do not fear a stock because it is near its high.
- **Build:** each month-end 2010-2025; group by distance from high; next 252 sessions.
- **Picture:** Bars for seven distance bands: share that fell another 30%, with today's stock count beside each. One colour; the staircase tells it.
- **Changes:** odds yearly, counts daily.

### 3. Who leads, and is it changing?
- **Today:** Of the 50 strongest stocks, 15 are healthcare (1 a year ago) and 4 are financial (24 a year ago, the most any sector has held since 2010). 82% of healthcare stocks are above their average; metals and power, 5% each.
- **History:** Leaders turn over: of 50, 35 remain after a month, 13 after six, 7 after a year, similar in both halves. The three healthiest sectors still beat the average sector over the next six months in 70% of months, by 2.7 points (4.0, then 1.4). **Fairly sure; the edge has shrunk.**
- **Do:** Check whether your portfolio is built for last year's leaders. Re-check every month or two.
- **Build:** rank 6- and 12-month return, each divided by volatility; add the ranks; top 50; sector from `lists/classification.csv`.
- **Picture:** Dumbbell per sector, a year ago to now. It shows both the change and its size.
- **Changes:** weekly.

### 4. Is the market dear?
- **Today:** Less than it was. Since the September 2024 peak the index is down 3.4%, while the profit behind it is up 22.6%. The price-to-profit ratio went from 28.0 to 22.1. Latest quarter: total profit up 27%, the typical company 18%.
- **History:** Cheaper on only 16% of days since April 2021 (earlier ratios used a different profit basis). It has been 819 days since a record close, the third-longest wait since 1999; the longer two, 1,758 and 2,321 days, included falls of 64-68%. This one's worst was 18.8%. **Plain fact; no forecast.**
- **Do:** See the flat two years as prices waiting for profits, not as nothing happening.
- **Build:** index close / published P/E (`indices/all_nse_indices_*`) is profit per index unit; `companies/index_earnings_growth.csv`.
- **Picture:** Two lines, price and profit, both 100 at the peak, on one axis. The space between them is the cheapening.
- **Changes:** daily; mostly in results season.

### 5. Who carried the recent rally?
- **Today:** The largest companies. Since 24 September: Nifty 50 +9.6%, Midcap 150 -0.8%, Smallcap 250 -1.5%, Microcap 250 -6.7%. Only 206 of 500 stocks rose.
- **History:** On 15 December the three-month gap between the Nifty 50 and Microcap 250 reached 17.0 points, the widest since that index began (2021). What came next was mixed: smaller stocks caught up after 2020 and early 2025, but not in 2018. **Sure of the fact; no forecast.**
- **Do:** Compare each fund or holding with its own size group.
- **Build:** closes of the five size indices; 63-session gap.
- **Picture:** Five bars from a zero line, largest to smallest.
- **Changes:** weekly.

### 6. My stock has halved. Will it come back?
- **Today:** 49 stocks are at half or less of their two-year high.
- **History:** Of 1,767 such falls, 13% regained the old price within a year. Of those old enough to judge, 42% did within three years (34% for 2010-15 falls, 49% since) and 55% within five. In 41%, the price halved *again* within three years. After a 20% fall, 75% were back in three years. **Sure of the pattern; the rate depends on the market.**
- **Do:** Do not hold only "to get my money back". Ask whether you would buy it today.
- **Build:** first close at half the 504-session high; back = any later close at that high. Companies taken over below it count as not back.
- **Picture:** Small table, size of fall by years waited, shaded in one colour. A reader finds their own case.
- **Changes:** yearly; list daily.

### 7. What are the big investors doing?
- **Today:** They swapped places. In November foreigners bought Rs 1.56 lakh crore, 2.4 times their previous record month (December 2023). Domestic institutions sold Rs 57,114 crore, their first net selling month since July 2023.
- **History:** From October 2024 to November 2026 foreigners sold Rs 4.05 lakh crore, domestics bought Rs 13.3 lakh crore, and the index moved 0.6%. Foreign buying and the index move together in the *same* month (0.63 in both halves, where 1 is perfect) but it says nothing useful about the next (-0.02 and -0.20). **Sure.**
- **Do:** Use flows to explain what happened. Do not trade on them.
- **Build:** `flows/foreign_daily_2016_on.csv` (`equity_net`), `flows/domestic_2021_on.csv` months; halves split at mid-2021.
- **Picture:** Paired monthly bars around zero.
- **Changes:** daily; monthly is enough.

### 8. Do share prices follow profits?
- **Today:** Yes, loosely. Of 465 companies, 73% earned more over the last four quarters than a year earlier, but only 44% have a higher share price. Where profit fell, the typical price fell 16%; where it rose over 60%, the price rose 26%. In 165 companies profit is up and price down.
- **History:** Not a bargain list: the 159 in that position a year ago went on to fall 10% (median), and 36% beat the index. **One year only.**
- **Do:** Treat the 165 as homework: ask what the market doubts.
- **Build:** `companies/quarterly_results.csv`, last four `net_profit` against the four before.
- **Picture:** Scatter in four corners, a count in each; on a phone, four counts.
- **Changes:** in results season.

### 9. Does buying the strongest stocks still work?
- **Today:** Barely, lately. The 50 strongest beat the index by 1.0 point over 24 months to November, before costs.
- **History:** They led in 98% of two-year windows since 2010, typically by 23.5 points; only 3% were worse than now. Yearly: 24.6% against 9.8% to mid-2018, 23.5% against 12.3% since. **Sure of the past, before costs and tax.** A recovery is not promised.
- **Do:** Expect long dull stretches. Do not judge the approach on one year.
- **Build:** `market/momentum_factor_monthly.csv`, `top50` against `nifty500`, 24 months compounded.
- **Picture:** Line of the rolling two-year lead, with zero marked.
- **Changes:** monthly.

### 10. How hard do the winners fall on the way?
- **Today:** Of the 50 best stocks of the last five years, 43 fell 30% or more at some point; the typical worst fall was 41%. BSE turned Rs 1 into Rs 25 and fell 60% along the way.
- **History:** Eleven earlier five-year windows: 91% of winners fell 30% or more; never fewer than 76%. **Very sure.**
- **Do:** Expect this. A fall alone does not separate winners from losers (see 2 and 6), so decide on the business.
- **Build:** 1,260 sessions; worst fall from a running high.
- **Picture:** One bar per winner for its worst fall, money multiple written beside it.
- **Changes:** monthly.

### 11. What are my odds picking a single stock?
- **Today:** Of 501 stocks held five years, 43% beat the index (+61%), 32% lost money, 11% lost more than half, 16% at least tripled. The best 50 made 57% of the total gain.
- **History:** Eleven windows: 41% beat it on average (29-54%), 31% lost. **Very sure.**
- **Do:** Own enough stocks to include a few big winners, or own the index.
- **Build:** members at the start, equal money.
- **Picture:** One bar split into five outcomes; it is one whole.
- **Changes:** monthly.

### 12. How big a move should I expect next month?
- **Today:** The market is calm: swings of 10.5% a year, calmer than 82% of days since 1999. From days like this the next month usually landed between -4.5% and +6.6%; a 5% fall came 8% of the time. The index is 2.4% above its average.
- **History:** Below the average, swings were bigger in both halves (31% against 22%; 23% against 13%). Eight of the ten best days also came there. **Sure on size, not on direction.**
- **Do:** Decide now that a 4% dip is normal. Do not jump out after a crash.
- **Build:** 21-day volatility; past days within 20% of today's level.
- **Picture:** Range bar around today's index level.
- **Changes:** daily.

### 13. How long must I hold to be safe?
- **Today:** One year +0.7%, three years +26.5%, five years +60.9%.
- **History:** Share of start days since 1999 that ended in a loss: one month 38%, one year 25%, three years 10%, five years 1.3%, seven years none. The order holds in both halves of the record. **Fairly sure:** only about five separate five-year periods.
- **Do:** Keep money needed within three years out of shares.
- **Build:** every start day, price only.
- **Picture:** Falling bars by holding time.
- **Changes:** rarely.

### 14. Are smaller companies cheap after their lag?
- **Today:** Not the Smallcap 250: 32.3 times profit against 20.6 for the Nifty 50. That ratio, 1.57, was lower on 91% of days since April 2021. The Microcap 250, at 24.1, is not dear.
- **History:** A high price-to-book ratio went with weaker relative returns the next year in both halves since 2016 (-0.23, -0.60). **Weak evidence:** short, overlapping years.
- **Do:** Do not add small caps only because they lagged.
- **Build:** published P/E and P/B from `indices/all_nse_indices_*`.
- **Picture:** Ratio line with its middle level marked.
- **Changes:** weekly.

## Tested and dropped

- **"Days most like today":** no skill when tested forward (link -0.06).
- **Buying when under 20% of stocks are above average:** right 97% of the time since 2010, 42% in 1999-2009.
- **After a month of +10%:** three-month gains clustered; the next year was worse than usual before 2013.
- **Promoters raising stakes:** worked in 2016-21, reversed after.
- **Fast profit growers after results:** the sign changes quarter to quarter.
- **Drift after results day:** one season of dates, no link.
- **Month of the year:** February and October change sign.
- **First close above the average after six months below:** beat the index only 40% of the time, but not firmly enough.
- **Low volatility, short and long reversals:** the sign flips between halves.
- **One sector crowding the top 50 as a warning:** only three cases.
