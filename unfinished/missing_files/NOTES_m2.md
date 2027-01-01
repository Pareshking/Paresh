# Missing, old, empty files: Dashboard, Actions, Screener, stock page, Portfolio, Watchlist (m2, branch b5/m2)

Begin commit a16244f4; last commit c94323d9. "Whole" = every file of the branch and the price cache here (closes_beside.csv, highest_close.json, results_days.csv and
rule_on_past_prices.json are not in the branch). Tried with S/miss2/m2/run_m2.py (a file taken away, emptied, or as of 23 December; `a+b+c` = several at once), drawn with draw.js,
set against the whole pages with cmp.py (`both.sh <out> <mode__file>`) or by figure (jd.py). Outputs: out0 and out/a (begin commit), out/b (code of 08:58), out/c (quick tries on newer code),
out/d (commit aab7edfa), out/w (whole files at 85c8f15e). Stock page: CUPID, SBCL, BOSCHLTD, HEG, ABAN, SHREEJISPG.

ok = made, nothing wrong said. TOLD = the page says the part is not here, or of which day it is. STOP = no page. WRONG = a wrong statement.
D Dashboard, A Actions, S Screener, T stock page, P Portfolio, W Watchlist. (r) = tried again on the mended code; the others rest on the test and the code.

| file | how | before | now |
|---|---|---|---|
| corporate_actions_log.json | missing, old, empty | W WRONG "three times" (five); T WRONG SBCL, Bosch "Not clear", Bosch 284.95 a share (14.25); S WRONG 187 flags (185); D A P ok | TOLD W, T; ok S D A P (r) |
| at_limit.csv | missing | S WRONG "None of the 750 is stuck" (one is); A P WRONG 4 of 48 trades (5) | TOLD |
| price_limits.json | missing, old | ok | ok |
| nse_market_caps.csv | missing, old | S T WRONG: a value of another day as today's | TOLD with its day; left: S counts 26 shares with over 10% new shares (32) without a word |
| nse_indices_recent.csv | missing, empty | S WRONG "-0.6% +9.2%" (-3.1% +6.5%); T WRONG "the market rose 2%" (fell 0.6%); W WRONG; P WRONG +9.2% (+6.5%) | ok: the closes come from nse_total_market.csv and benchmark_indices.csv; P/E, Nifty 100, the mix TOLD (r missing: D P A) |
| nse_indices_history.parquet | missing, empty | D A P STOP | ok or TOLD, as above (r missing: all six) |
| benchmarks.csv | missing, empty / old | D STOP / ok | TOLD (r missing) / ok |
| benchmark_indices.csv, breadth_history.csv, share_changes.csv | missing | ok | ok |
| track_record.json | missing, empty | D WRONG "ahead of the market" (behind); P WRONG "level with the market"; A WRONG 99 lakh (1.48 Cr) | TOLD "could not be read" (r missing) |
| track_record_1000.json, _nano.json | missing, empty | by the same rule as track_record.json | TOLD by the same test; not run on the real files |
| | old | unchanged since 23 December: nothing to try | - |
| membership_history.json | missing, empty | D S P W STOP; A WRONG 4 of 50 trades (5 of 48); T places of past weeks among today's companies | TOLD (r missing) |
| | old | A S T P W same figures; D counts 748 of 750 shares in its depth picture, no word | as before |
| nanocap_membership.json | missing | S WRONG "worth 2,000 Cr" (1,000); P WRONG -6.3% (-9.2%) | TOLD |
| former_member_prices | missing | P STOP | TOLD (r) |
| results_calendar.csv | missing, empty | T WRONG Bosch "not announced" (3 February is); D W TOLD; A S P ok | TOLD |
| | old | told as of its own day when its meta file is as old | the same; with a NEW meta file beside an OLD calendar no page can tell it (left) |
| results_calendar_meta.json, corporate_actions_recent.json, record_books.json, fear_bonds_cash.csv | missing, empty | TOLD | TOLD |
| reference/nse/holidays.csv | missing, empty | D A P W WRONG: the lists of 1 December on 31 December (34 names of 40 others in the smallest) | TOLD "could not be read" (test; record tried missing) |
| nse_tv_classification.csv | missing | D A P W STOP; S T ok | TOLD (r) |
| | empty | P WRONG: other sectors, a sector "Unlabelled" | TOLD (test) |
| nse_prices/actions.parquet, notes.json, the published closes in the cache | missing, empty | P WRONG "the 22 it has sold" (21), "41 of 76 helped" (37 of 75), worst fall -12.7 for -10.6 of the index; T dividends of weeks as of a year | TOLD: lists not read, no dividends of a year (r actions.parquet missing) |
| | old | same figures on D A S P W | as before |
| reference/screener_quarters.csv | missing, empty | S STOP; D's script ended at the results: every part below was blank | TOLD (r missing; D's last table by test) |
| results_day_study.json, nse_all_time_highs.csv, momentum_health.csv, backtest_reference.json | missing, empty | TOLD | TOLD |
| nse_fo_symbols.json, nsdl_fpi_daily.csv, book_exposure.csv | missing, empty, old | ok; foreign money told to its own day | ok |
| symbolchange.csv, namechange.csv, equity_l.csv, reference/nse_classification.csv, screener_companies.csv, full_extra.parquet | missing, empty | made together with others: no stop of their own | words not read one by one |
| nse_long_close.parquet (price cache) | missing, dead address | D T W TOLD or shorter (W: Aban "its prices are not here yet"); A P same figures | as before |

## Left open
- Old results_calendar.csv with a fresh results_calendar_meta.json: not told.
- nse_market_caps.csv missing: the count of shares with over 10% new shares (26 for 32) has no word.
- membership_history.json a week old: Dashboard counts over 748 of the 750.
- Without NSE's closes the distance to the 200-day average on the Screener and the stock page is counted on the site's other closes (28.8% for 29.3%; average 274 for 268): the log says it, the page does not.
- nse_indices_recent.csv missing: the market's money by size is of 7 December (55% for 54%), no word on the Dashboard.
- After the last mends not tried again on real files: empty membership_history, track_record, benchmarks, nse_tv_classification, nse_indices_history, screener_quarters; at_limit, nse_market_caps.
## Not tried
- The price store itself away (R2 and release), the day's ranking file away, mcap_nse.parquet away, the nightly check and NSE's own list away together.
- closes_beside.csv, highest_close.json, results_days.csv, rule_on_past_prices.json old or empty (here they are missing).
- missing and empty: CHANGES.json, backtest_page.json, founders.csv, screener_earnings.csv and the other rare files of q3.txt from line 8 on (stopped for time).
