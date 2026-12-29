# New traps in the portfolio files (data expert, 29 December 2026)

| Trap | Evidence | Do this |
|---|---|---|
| **HOLD lines of 1 December carry the 24 December price** in `detail/rebalance_lines.csv` (14 rows) | CUPID "2026-12-01" 405.35; it closed at 431.55 on 1 Dec and 405.35 on 24 Dec | Take 1 December prices from `holdings_december_2026.csv` |
| **"0.3% cost per trade" is 0.15% each way** | November replays to 0.002 point only with 0.15% of every rupee bought plus 0.15% of every rupee sold: Total Market, Nifty 1000, practice, smaller companies | Say "0.15% on each purchase and each sale" |
| **Cost is taken the day after the trade** in `detail/daily_value.csv` | Drag is 0.00 on each trading day and 0.07 to 0.21 on the next session; first purchase on 2 Jan | Do not measure from a trading-day close without knowing it |
| **October's record does not replay; the cause is known** (some closes of the other exchange in the frozen price file, a near-tie; facts.md) | Total Market -4.25% recorded, -4.02% rebuilt; smaller companies -5.72% against -6.72%. In the daily file the 0.23 is spread evenly over October's days | Show the recorded figure; do not derive October's daily moves to the second decimal |
| **November is not the same November** | Benchmark in the records: +11.39% (Total Market, smaller: 30 Oct to 30 Nov), +9.66% (Nifty 1000, practice: 2 to 30 Nov) | Compare on the same days: Total Market +8.7% from 2 Nov, Nifty 1000 +8.2% |
| **The record's index is the Nifty 500**, the daily file's is the Nifty Total Market | November +11.39% against +11.13% | Name the index each time |
| **Rank and returns in `detail/holdings_now.csv` are of 28 December**, its values and weights of 24 December (explained in its README on 29 December) | Shreeji Shipping 25 against 3; Cupid one month -4.1% against +11.9% | Use `rankings/total_market_750.parquet` for 24 December; never mix the two in one row |
| **"New holdings start at 5%" is not exact** | On 1 December the six new shares got 4.67% each (Nifty 1000 4.62%, smaller 4.26%): what the sales freed, shared equally | Print the file's weight |
| **Weights rule changed on 1 December, not on 30 December** | All 11 lists to 2 November have every share at 5.00%; 1 December 4.67% to 5.79% | Date the change |
| **"Return %" of SELL and HOLD lines** counts from the first purchase, not from the last month | CUPID 2 Nov 1.687 = since 4 May; and it is a fraction there, percent in `trades.csv` | Convert, and label "since bought" |
| **Two dividends in the action list for one** | IOC 12 March 2026 twice, with different wording; so de-duplicating on the text fails | De-duplicate on date and amount |
| **Vedanta's old prices sit 3% apart** in the trade file and the long price file | 1 Jan 2026: 218.03 against 211.54, the same ratio on all four dates (split-up of 30 April 2026 valued differently) | Returns are equal; never mix the two prices |
| **A share can trade a whole day at one price** | SIGMAADV 1 Oct, HFCL and STLTECH 2 Nov, MTARTECH 3 Aug (this one at the upper limit, easy to sell) | Test high = low before calling a fill possible |
| **`combined` and `practice` have no December list**; `combined` has no record file | `holdings_december_2026.csv` holds three portfolios | Do not show them as current |

`facts.md` says three portfolios, the brief four: "all combined" exists as lists of 1 October and 2 November only.

## Added for the Actions page

| Trap | Evidence | Do this |
|---|---|---|
| **"Out of the best 90" is not column `Rank` past 90** | It counts only shares that pass the filters, plus holdings above their 200-day average. On 24 December rank 92 is still the 90th in that count | Build the count, then the line |
| **`corporate_actions.parquet` stops at 11 December**; the `announced` rows of the log go on | Bosch 23 December, SBCL 24 December are only in the log. Its three-key block holds `rows`, not a list | Read both before writing "nothing announced" |
| **Board meetings: most results dates are missing until a week or two before** | Of the 20 held shares only Kotak has a date for January | Write "none announced yet", not "no result due" |
| **A member can lack a close on the check day**: a share filled from the day before looks current | 7 of 59 check days since 2022, one share each | Show the date of the close used |
| **Renamed companies fail a join of raw prices with ranks** | 31 of 606 rebuilt trades (UNOMINDA, TITAGARH, SWANCORP ...) are under an older name in the raw file | Join through the old names |
| **A holding can change its series while held** | Sigma Advanced: EQ until 10 December, BE (delivery only) since 11 December | Filter raw prices on EQ, BE and BZ, and show it |
| **1,471 of 2,676 listed companies have no rank anywhere** | listed 2,676; in one of our rankings 1,205 | In a reader's own list say "not ranked", never "leaves" |
