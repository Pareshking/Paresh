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
Without waiting on locked shares the first figure is 28.6%. 35 purchases and 25 sales waited for a lock; another 22 purchases waited for money.

**What a designer should not hide**
- Since July 2024 the rules made 3.2% a year against the index's 3.3%; 2025 was -14.5% against +6.7%.
- Fewer than half of the trades (49%) made money. A few very large ones carry the result; the largest is Unitech, 2004 to 2006, +4,966%.
- None of the 165 changes passes the test in both periods; 33 are worse and 132 cannot be told apart from the live rules.
- The shares bought instead did better than the shares sold after three months (6.9% against 5.7%), but not for every sale rule: after a sale for "both" reasons the sold share did better.
- The rules beat all 1,000 random picks through the same filters, and all 1,000 random picks of the list. Choosing only the sales at random came out ahead 3 times in 500.

**Words in the files.** `verdict`: "passes" needs at least 90 of 100 reshuffled histories ahead in both periods, still ahead at double costs, and
ahead on four of five review days. `ahead_in_100_histories`: that count, for one period. `purchase_waited_for`: `locked` or `money`.
`size`: by market value among the index's members on the review day; `not known` where no share count is held for that date (10 trades).

**Missing or different, not run tonight**
- Holdings and money not invested, day by day; the January book. Not asked for, and the book waits for the freeze.
- Odds of luck corrected for the number of rules tried, beyond the count and the verdict above.
- Any list other than Nifty 500 (figures for the 750, Nifty 1000 and Ultra Nano with waiting are in `../../S349_PRICE_LIMIT_RESULTS_2026-12-28.md`).
- Two settings changed at once, and starting amounts of ₹50,000 or ₹3 lakh with whole shares.
- Made by the study's simulator, not the site's engine. Without waiting the two agree before tax (28.6%); after tax they differ by 0.1 points (24.3% against 24.2%).
- For rules holding few shares the fee is owed for a few days when every other share is locked too. The default is not affected.
- Two sectors have two spellings in our files ("Oil Gas" and "Oil, Gas"; "Media Entertainment" and "Media, Entertainment"). They are joined here. The 40% sector
  limit still counts them as separate; joining them changes nothing in the default run. To be joined in the January build.

Scripts: `lx.py.txt`, `run.py.txt`, `make.py.txt`, `sizes.py.txt`. They need the session's working files, which are not in the repository.
