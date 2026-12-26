# The live price file against NSE's own list, 2008 to 24 December 2026 (S331)

User, 26 Dec 2026: "Still we need to fix 1998 till yesterday data correctly". Nothing live is changed: the fix waits for the freeze to end and the user's approval.

| Test | Result |
|---|---|
| Every bonus, split and rights issue with a ratio in NSE's list, against the adjustment our file applies | 929; 925 right, two are bonus debentures (rightly not applied), two are faults: Era Infra 2008 (F78), Kwality 5:7 of 15 Jun 2010 |
| Schemes and rights our file left alone, read one by one | 33 more faults (`nse_index_rebuild/live_price_corrections.csv`, 35 rows with the ratio, the new company and the source) |
| Adjustments in our file with no action in NSE's list | 87; each stands on a fall of its own size that day |
| NSE closes against BSE's | 4.19 million; 0.12% differ by over 5%, 101 days by over 20%, nearly all thin BSE trading |
| The old file (1997-2009) against this one where they overlap | 251,303 daily returns; 4 differ, each a fault here (Era Infra, and the 2008 rights of Indian Hotels, Tata Motors, Thomas Cook) |

**Causes**
1. `SCHEME_CAP`: a "scheme of arrangement" is read as a demerger only on a fall over 15%. Wipro 2013, Reliance Capital 2017 and Sundaram Finance 2018 fell 8 to 12%.
2. NSE's spelling: "Sheme", "Rhgt", "Rhts", "Rights Issue 5:6" with no price.
3. Tata Motors' rights of 2008 are not in NSE's list at all.

F31 (3 Oct) cleared these because Yahoo, eod2, MarketLens and source B agree with us. They leave out the same actions, so that was no evidence. Screener, which has the older ones right, was the odd one out; it too
leaves out Siyaram Silk's of 21 Aug 2026 (stored closes 647.55 and 606.35, unadjusted).

**A test that does not look at the fall:** when a demerged company first trades, NSE's daily file gives the parent's last close before the ex-date as its previous close. It proves 21 of the 24 demergers and found two no list had shown us
(Balkrishna Industries 2015, Gayatri Projects 2018). It does not work before 2008.

**What it changes** (Nifty 500, 2010 to 1 Dec 2026, after costs and tax, five review days averaged): today's rules 16.34 to 16.40% a year, sell later 20.22 to 20.16, best mix 23.27 to 23.31. The order is the same.

## Fixed on the branch, 26 Dec 2026 (approved by the user: "yes, correct the 35 errors ... with all other observations required proper fix")

Not live: it waits for the freeze to end. All 35 now land, and **14 more** found the same day (the last 14 rows of `live_price_corrections.csv`), 49 in all. **Four more the same evening (F82), 53 in all:** SML Mahindra's rights of 20 Nov 2026 (x0.915; NSE's daily file writes "RGHTS", and its yearly list held here ends on 9 Oct 2026, so every rights issue since then was missed), Indian Hotels 2014 (x0.917), Sintex 2016 (x0.983) and Tata Investment 2008 (x0.902). CAMLINFINE 18 Dec 2026 (x0.998) is read by the same rule. The three books on 2010-2026 do not move by 0.1.
**Five more (F83), 58 in all:** Adlabs 2009 (x0.714), Delta Corp 2008 (x0.943), Pantaloon Retail 2010 (x0.990), S. E. Investments 2012 (x0.875), all demergers priced by the new share's first close, and Network18's rights of 2008 (x0.857). `demergers_not_taken_out` could not see a company that later changed its ticker; it can now, and is empty. `rights_without_a_price` names two: Fortis 2009, Jyoti Structures 2011.

| Change | Where |
|---|---|
| "Sheme", "Rhgt", "RGHTS", "RGTS", "De-Merger" are read; a bonus in debentures is no longer read as a share bonus (Britannia 2010) | `nse_bundle.py` |
| 23 demergers NSE lists only as a "scheme" | `data/reference/known_demergers.csv` |
| Bonus preference shares count as a payout at their face value (Siyaram Silk) | `nse_adjusted._preference_bonus` |
| After a demerger, days locked at the exchange's limit are taken out when the run is down | `nse_adjusted.locked_moves` |
| 30 corrections with their sources (rights with no price in the list, DVR bonuses, demergers whose price did not fall) | `data/nse_prices/notes.json` |
| **A guard**: each build names any demerger NSE's file proves and the file has not taken out. It names 24 in the published file and none in the corrected one | `build_nse_long_prices.missed_demergers` |
| **A second guard**: each build names any rights issue with no price in NSE's text that is still in. It names three, each judged: Fortis 2009 (above the market), Jyoti Structures 2011 (debentures only), Network18 2008 (x0.88 that day; its terms were not found) | `build_nse_long_prices.rights_without_a_price` |

**Two choices of method** (user, 26 Dec 2026). 2, falls only: "Yes". 1, the older closes are scaled so the holder's gain shows (Zee Media 2017, +6.6%): "With your recommendation", after it was explained that only the closes before the ex-date change
1. *Demergers whose price did not fall* (12 of the 14) are priced by the new share's first close, not the ex-date close the owner chose on 13 October: with a rise that day the old rule has nothing to take out (KEC rose 9.7%). It adds 1 to 14 points to one day's return.
2. *Days locked at the exchange's limit after a demerger* (24 cases): count them as a return, as now, or take them out. **Decided: taken out when the run is down, left in when it is up** (`nse_adjusted.LOCK_SIDES`). Tested against what the holder really had, the old share plus the new one at its first close,
from the last close before the ex-date ([each case](../../nse_index_rebuild/locked_demergers.csv); 23 could be valued):

| Run after the ex-date | Taking it out is nearer the truth | Average error, taken out / left in |
|---|---|---|
| Down (13) | 11: only GFL 2019 and 2021 go the other way | -1% / -25% |
| Up (10) | **3**: Tata Communications 2019, Suven 2020, Raymond 2025 | -15% / +10% |

It changes 137 stock-days and no strategy figure by more than 0.1. An earlier version of this page took both out and gave Edelweiss as the reason ("about +14%"): wrong, its holder had +22%, and leaving the run in is the nearer of the two.
Every one of the 23 ratios has its source in the case file, read as search text, not on the page. Weaker than the rest: Mandhana and Anant Raj (the scheme's announcement, not the allotment) and Nuvama (from the number of shares issued, about 1 for 90). The one case left out, Alembic of August 2019, has no new listing to value.

**The Saturday build's limits.** Agreement with eod2 within 2% falls from 87.8% to 86.9% of days. The cause is the 49 corrections, not the locked days (the figure is the same with them in or out): those sources miss the same actions, so their level before each one now differs from ours. (Not measured again with the four of the evening.)
Breaks where ours moved: eod2 2 to 8, MarketLens 3 to 15, TejHQ 216 to 222, Yahoo 176 to 173. The new ones, each a correction with its source: Arvind Fashions 2020, FEL 2008, Gujarat NRE Coke 2010, Kwality 2010, SeQuent/Viyash 2018, Star Ferro 2015, Strides 2018, Thomas Cook 2008,
Welspun Corp 2014, Welspun India 2009, Zee Media 2017. The new limits go in the same PR. SS and source B are not on this machine: their two limits need a run with the R2 keys, which only the user can approve ("No manual sync please", 8 Dec).

**The ranking's fill.** The same code adjusts NSE's closes where Screener has gaps (`nse_prices.middle_close`), so a future demerger or preference bonus can move a rank through it. None does today.

**Checks on the corrected file**
| Check | Result |
|---|---|
| Daily returns within 0.5% of outside data | Yahoo 99.35%, eod2 99.40%, MarketLens 99.96%, TejHQ 99.74%, over 3.7 to 4.3 million days each |
| Two or more outside sources agree against us by over 3% | 338 days; all but one explained by an action on NSE's list, a locked day or a sourced correction (read with the locked days taken out). The one is Seshasayee Paper, 23 Dec 2013: a day filled from BSE |
| Against the 1997-2009 file, built apart from it | 225,944 daily returns of 2008-2009: one differed (KEC), now the same |
| Index members with no price, any index, since 2010 | 205 stock-days, 24 shares. 162 did not trade on BSE either; on the other 43 BSE traded a few shares and the match was refused. None filled by guess |
| Index lists | 384 states of 7 indices reconcile; Nifty 50, Next 50 and 500 equal NSE's own workbook to 2020 |
| Ordinary dividends, under 10% | left in, by the owner's rule of 3 October |

**What it changes** (Nifty 500, 2010 to 1 Dec 2026, after costs and tax): today's rules 16.34 to 16.4% a year, sell later 20.22 to 20.1.

**The live ranking: nothing.** Main's code and the branch's, on the same store (closes to 24 December), give the same price in every cell and the same rank for every stock of the 750, the Nifty 1000 and Nano Cap, at each month-end since August and on 24 December. So no holding and no January buy changes. Only the
[payout switch](S331_RANKING_PAYOUTS_2026-12-26.md), approved the same day, moves ranks. **To do on 5 January:** the same comparison on the prices of that day, after the freeze read (18:47 IST).

**Not checked:** SS and source B (not on this machine); Midcap 150, Smallcap 250, Microcap 250 and Total Market lists before today against an outside copy (the web archive refuses this network); Asian Hotels 2010, where Screener alone steps by 16%; most web quotes were read
as search text, not on the page. The ranking's side: [payouts](S331_RANKING_PAYOUTS_2026-12-26.md).
