# Figures for the design of the Backtest page (S343, for S353)

Made 29 December 2026 from the S342 single price file (prices to 30 November 2026). For drawing only: the January build runs every
figure again in the site's own engine, and those figures replace these.

**The run in every file unless it says otherwise:** the January 2027 rules (sell below place 90, below the 200-day average or 20%
under the 52-week high), Nifty 500 as it stood on each date, 20 shares, at most 40% in a sector, review at the month's end, first purchase
30 June 1999, last day 30 November 2026. **Locked shares wait:** no sale at the lower price limit and no purchase at the upper one, judged at
the close. Payouts of 10% or more taken out of prices. Costs 0.3% for a sale and its purchase together since 2010, more before (the site's own table).
Starting amount treated as large; no whole-share rounding. All results are percent; growth starts at 100. "After tax" is the site's tax
rule, paid as it falls due.

| File | What it holds |
|---|---|
| `1_growth.json` | Two starts: June 1999 and the first review of 2010. Each Friday: value and depth of fall for the rules, the rules after tax, Nifty 500 and Nifty 500 with dividends. The fall is the week's lowest close, so the deepest fall is not lost. A year, worst fall with its three dates, what ₹100 became. |
| `2_periods.json` | Calendar years (1999 is six months, 2026 is eleven), halves, before and after 2010 and 2020, since July 2024, average by calendar month, rising / flat / falling months, nine named falls, and every month |
| `3_trades.json` | All 1,465 purchases, 20 still held. Columns are named in the file. `result_pct` is before costs and tax. "1m, 2m, 3m" are 21, 42 and 63 sessions after the sale: the share sold, the shares bought at the same review, and the index. Empty when the time has not passed or the share stopped trading. |
| `3b_trade_groups.json` | The same trades grouped by place, distance from high, size, sector and the rule that sold them; and what happened after a sale |
| `4_rolling_and_days.json` | Returns a year over every 1, 3 and 5 years; the same rules with the review 0 to 15 sessions earlier (the five review days used for judging are 0, 3, 6, 9 and 12) |
| `5_sets_tries_luck.json` | Eight rule sets with month-end values, both periods, after tax; all 165 single changes with their verdict; three kinds of random picks |
| `6_settings.json` | 5 to 40 shares, place 20 to 999, costs 0.1% to 1.0%, and the three choices for locked shares |

**Main figures.** Rules 27.1% a year (23.2% after tax), Nifty 500 13.2%, with dividends 14.9%. Worst fall 67.1%, March 2000 to September
2001, back in January 2005. From 2010: 23.5% (19.9% after tax), index 10.8%, with dividends 12.0%. Average of five review days: 26.7%.
Without waiting on locked shares the first figure is 28.6%. 35 purchases and 25 sales waited for a lock; another 22 purchases waited for
money: 7 wholly (1 to 5 sessions), 15 in part, so they show no wait because the first part was bought on the day. The reviews asked for 1,467 purchases and
1,465 were made: RCOM (June 2013) and SUZLON (January 2022) found no money left.

**What a designer should not hide**
- Since July 2024 the rules made 3.2% a year against the index's 3.3%; 2025 was -14.5% against +6.7%.
- Fewer than half of the trades (49%) made money. A few very large ones carry the result; the largest is Unitech, 2004 to 2006, +4,966%.
- None of the 165 changes passes the test in both periods; 33 are worse and 132 cannot be told apart from the live rules.
- Selling did not always help. Three months after a sale, the shares bought instead had gained 6.7% against 4.2% for the shares sold before March 2013, but 6.9% against 7.4% since. The gain from switching is not there in the second half.
- The rules beat all 1,000 random picks through the same filters, and all 1,000 random picks of the list. Choosing only the sales at random came out ahead 3 times in 500.

**Words in the files.** `verdict`: "passes" needs at least 90 of 100 reshuffled histories ahead in both periods, still ahead at double costs, and
ahead on four of five review days. `ahead_in_100_histories`: that count, for one period. `purchase_waited_for`: `locked` or `money`.
`size`: by market value among the index's members on the review day; `not known` where no share count is held for that date (10 trades).

**Second round, 30 December** (same run, same rules)

| File | What it holds |
|---|---|
| `7_dividends_and_index_tax.json` | The rules with ordinary dividends counted, weekly from 2003 and from 2010; the index after tax |
| `8_purchases_and_the_book.json` | Each purchase: weight when bought, points it gave the book, rupees for every ₹100 put in at the start; the result without the best 1, 5, 10, 20, 50 |
| `9_equal_list_and_fund.json` | Every share of the list held equally, reset each month; the first fund on the Nifty 500 |
| `10_month_end_lists.json` | Shares held and weights at each month's end, 330 months |
| `11_rules_until_december.json` | The rules followed until December 2026, in the shape of file 1 |

| A year, % | From July 1999 | From January 2003 | From January 2010 |
|---|---|---|---|
| Rules, no ordinary dividends | 27.1 | 30.4 | 23.5 |
| Rules with dividends, before tax | not a fair figure | 31.9 | 24.8 |
| Nifty 500 with dividends | 14.9 | 17.1 | 12.0 |
| Rules after tax, no dividends | 23.2 | 26.0 | 19.9 |
| Nifty 500 after tax, no dividends | 12.7 | 14.9 | 10.0 |
| Nifty 500 with dividends, after tax | 14.3 | 16.4 | 11.2 |
| Whole list held equally, after costs | 15.5 | 17.2 | 10.9 |
| The same with dividends | not a fair figure | 18.8 | 12.3 |
| Rules until December 2026 | 24.0 | not run | 19.8 |

- **Dividends.** Ordinary dividends (under 10% of the price) are in neither 27.1% nor 13.2%. So the fair pairs are 27.1 with 13.2, or 24.8 with 12.0 from 2010; never 27.1
  with 14.9. With dividends, each is put back into the same share on its ex-date; the shares chosen stay the same. No tax on dividends is taken off.
- **How complete the dividends are.** Weighted by market value, ours give 92% to 101% of the dividend return in NSE's own total-return index for each year from 2003 to 2009, but 77% in
  2008. Before 2003 they give about 9% to 15%, so no figure from 1999 is given. From 2010 ours are 10% to 72% higher than NSE's. The likely reason is that NSE weights by freely
  traded shares and we have only full market value; that was not proven. A few companies' yields were looked at and are of the expected size.
- **Index after tax:** bought once, sold on the last day, long-term rate with the cess (13%), no yearly exemption, 0.15% cost each way. Dividends in it are taxed as gain, not as income.
- **Points to the book:** each day's gain of the purchase divided by the book that morning, added up. Unitech gained 4,966%, was 4.6% of the book when bought and gave 35.7 points.
  Rupees favour late purchases, because the book was larger; points do not. Both are before costs and tax.

| Best purchases, by points | Those purchases made nothing | Those shares never bought (others take the place) |
|---|---|---|
| none left out | 27.1 | 27.1 |
| 1 | 25.5 | 25.5 |
| 5 | 23.3 | 24.2 |
| 10 | 21.5 | 22.0 |
| 20 | 18.0 | 20.4 |
| 50 of 1,465 | 10.3 | 17.0 |

  Leaving out winners always uses hindsight; the file has the same for the worst purchases. 24.2% replaces the earlier 24.5%.
- **Fund:** Motilal Oswal Nifty 500 Index Fund, first price 11 September 2019 (AMFI prices through mfapi.in, 30 December 2026). To 30 November 2026: direct plan 15.5% a year, regular
  plan 14.7%, index with dividends 15.9%, rules 31.2% before tax. Before 2019 we found no Nifty 500 index fund; closed funds were not searched.
- **Not possible here:** the rules with dividends after tax, as dividends are taxed at each person's own rate; dividends before 2003.

**Missing or different, not run in the first round**
- Holdings day by day (month ends are in file 10); the January book, which waits for the freeze.
- Odds of luck corrected for the number of rules tried, beyond the count and the verdict above.
- Any list other than Nifty 500 (figures for the 750, Nifty 1000 and Ultra Nano with waiting are in `../../S349_PRICE_LIMIT_RESULTS_2026-12-28.md`).
- Two settings changed at once, and starting amounts of ₹50,000 or ₹3 lakh with whole shares.
- Made by the study's simulator, not the site's engine. Without waiting the two agree before tax (28.6%); after tax they differ by 0.1 points (24.3% against 24.2%).
- For rules holding few shares the fee is owed for a few days when every other share is locked too. The default is not affected.
- Two sectors have two spellings in our files ("Oil Gas" and "Oil, Gas"; "Media Entertainment" and "Media, Entertainment"). They are joined here. The 40% sector
  limit still counts them as separate; joining them changes nothing in the default run. To be joined in the January build.

Scripts: `lx.py.txt`, `run.py.txt`, `make.py.txt`, `sizes.py.txt`, `make2.py.txt`, `divs.py.txt`. They need the session's working files, which are not in the repository.
