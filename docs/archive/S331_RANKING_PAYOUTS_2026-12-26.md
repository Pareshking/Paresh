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

Not checked: Screener's volume; the stock page's chart and the live blend in the Backtest (`nse_prices.blend_screener`), which keep Screener's closes; the parity check with it on; SIYSIL is read only after the nightly sync has rewritten the action file with the new code.
