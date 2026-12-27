# Large payouts in the ranking's prices: approved, live after the freeze (S331, 26 Dec 2026)

User, 26 Dec 2026: "prepare the ranking adjustment too". Built on the branch. **Approved the same day** ("With your recommendation"), so on there (`config.RANKING_TAKES_OUT_PAYOUTS`).

**The fault.** The ranking reads Screener's closes. Those carry every split, bonus, rights issue and demerger since October 2025 (each compared with NSE's list), but leave every dividend in. A payout of 10% of the price or more then reads as a fall
the holder did not have. The Backtest's file takes these out (owner, 3 Oct); the ranking does not. Four in the last 12 months:

| Stock | Date | Payout | Reads now | True |
|---|---|---|---|---|
| FMGOETZE | 4 Sep 2026 | Rs 94 | -18.3% | -3.0% |
| JAGRAN | 5 Jun 2026 | 13% of the price | about 12.8 points too low | |
| PTC | 10 Aug 2026 | Rs 23 | 11.3 points too low | |
| SIYSIL | 21 Aug 2026 | preference shares of Rs 70 | about 10 points too low | |

**The rule** (`price_source.take_out_payouts`): for each such payout on NSE's list, Screener's closes before it are scaled by close / (close + payout), only if Screener's own step differs from NSE's adjusted one by exactly that. If Screener starts doing it, nothing is done twice.

**What it would have changed**, ranked with and without at each month-end from May to 24 December 2026:

| List | Top 20 | Stocks that qualify | Others |
|---|---|---|---|
| Nifty 750 | no change in any month | none | at most 2 places |
| Nifty 1000 (from October) | no change | none | at most 1 place |
| Nano Cap | no change | FMGOETZE in September (145th), SIYSIL in November (108th) | at most 1 place |

So no book would have differed, and no frozen month's top 20 moves. It matters for the next case: a held stock paying a special dividend could be sold for a fall that did not happen.

**It goes live after the freeze.** Cost: the ranking then differs from Screener's own chart for those stocks. Dividends under 10% stay in, as the owner decided.

**The record reads the same prices.** The live record and its books blend Screener in by themselves (`nse_prices.blend_screener`), so at first the switch changed the ranking page only: the two would have been 12 to 19% apart on these four stocks. Found on 26 December after the coordinating
session's question, and fixed: both take the payouts out, and they agree exactly. So from then on **a held stock's payout of 10% or more counts as return in the live record**, as in the Backtest. Approved by the user, 26 Dec 2026: "yes, count the payout as return in live record".

**Past months.** The 750, the Nifty 1000 and Nano Cap replayed on 26 December's store with the switch on and off: same books, trades, sales and monthly returns, because none of the four was held or in a top 20. So no start date is needed if this holds on 5 January.

**To do before the merge, on 5 January's store:** the parity audit and the evidence-bundle replay for all three systems and the practice books, each frozen month equal; if one moves, the rule is dated from the first signal after the merge. In the PR, `CHANGELOG.md` and the page that explains the record: payouts of 10% or more count as return.

**Known differences left:** the stock page's chart and Screener's volumes stay as Screener gives them, so the chart still shows the fall. SIYSIL is read only after the nightly sync has rewritten the action file with the new code.

# Demergers valued as the Backtest values them, and the Ultra Nano band's NSE closes (27 Dec 2026)

Owner, 27 Dec 2026: "Should the live ranking value demergers the way the Backtest does? ... Yes", and on the band's NSE closes: "do it now onwards ... if not available we should get from BSE".

**Demergers** (`price_source.value_demergers`, `config.RANKING_DEMERGERS_AS_NSE`): over a demerger's ex-date and the days then locked at the limit, Screener's closes take NSE's adjusted moves and the earlier ones are scaled to join. The record (`nse_prices.blend_screener`) reads the same.
On 24 December's store it values 19 demergers since December 2024, none refused; TRIVENI over 22-24 July 2026 goes from -12.5% to 0.0 (the holder had about +0.7%). The parity audit with the rule on and off gives the same result: every frozen month as recorded.
Neither method is exact: over eight demergers both are about 6 points from what the new shares later traded at (S331_LIVE_STORE_CHECK). What this buys is one method in the ranking, the record and the Backtest, and no fall booked for locked days.

**The band.** All 556 stocks have rows in NSE's raw pack; 533 have one inside the closes file's span (to 4 Dec) and were added in a rehearsal, whole band and not only the buyable. The other 23 first traded on NSE after it and join at the next monthly run, which now adds newcomers itself.
**BSE:** 50 of the band traded on BSE before NSE. Their daily history from there is already in `weekly_fill_nano.parquet`. The payout rule needs only payouts of a tenth of the price: BSE's own action list for the 30 that joined NSE since 25 Nov 2025 shows none (17 paid; largest 4.3%, JSWDULUX Rs 156 on 3,646.75), so no BSE close is needed in NSE's file.

**Not checked:** the evidence-bundle replay for all systems (5 January, with the payouts); payouts of the 20 that joined NSE before 25 Nov 2025, outside the year the ranking reads.
