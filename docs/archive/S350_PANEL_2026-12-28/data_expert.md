# Data book: what is here, what is true, what to avoid

Prices to 24 Dec 2026. Scripts: `scripts/` (run t5 and t7 first; they rebuild two large working files). "Session" = trading day.

## 1. Traps, worst first

| Trap | Evidence | Do this |
|---|---|---|
| **"All-time high" is not all-time.** `all_time_highs.csv` and the ranking column know nothing before Feb 2017 | DLF 948.25 listed; it closed at 1,207.50 (adjusted) in Jan 2008. MMTC 120.91 against 1,248.58. 38 of 750 are too low by over 1%, 25 by over 10% | Take the higher of the list and the long price files. (it holds BSE-era highs ours lack) |
| **"At ATH" means within 5%** of the high; "Near 52W High" within 20% | 74 flagged; 12 are at it | Compute it |
| **Raw price file has 73 invented sessions** (May 2021 on): on holidays the day before is copied | 26 Jan 2026 equals the session before, price and volume | Keep only dates found in the adjusted file |
| **Raw `value` is 1,00,000 times too big**, 10 Jun 2010 to 13 May 2019 (about 14 days excepted) | Reliance 30 Jun 2015: Rs 527 crore true, 5.27 crore crore raw | Use `traded_value_*`: correct throughout |
| **54 columns of the long price file are old names of other columns** | ZOMATO = ETERNAL, HEG = HEGAM, TATAMOTORS = TMPV | 1,536 columns are 1,482 companies. Count through membership lists |
| **Foreign flow dates are a session late** in the depository file | The 24 Dec row (+428) is 23 Dec trading. Against the provisional file: correlation 0.98 shifted, 0.50 same-day | Move back one session |
| **One company flips an index's profit growth** | Nifty 50, Sept quarter: +22.4% without Tata Motors PV (one-off Rs 76,248 crore a year ago), -11.7% with it. The file says "complete" with 49 of 50 used | Lead with the middle company (+21.2%); print how many were used |
| **Net profit includes other owners' share** | Reliance P/E 17.4 on net profit, 20.3 on earnings per share. 87 of 739 differ by over 5% | Use EPS |
| **EPS is as of 25 Nov**: later splits are not in it | Tech Mahindra price / EPS gives 15.8; true 31.6. Five more: Bosch, Interarch, SPAL, SBCL, Choice | Multiply EPS by the split factor |
| **P/E rules changed on 31 Mar 2021** | Nifty 50 P/E 40.4 to 33.2 overnight, price -1% | Compare only from Apr 2021. Midcap P/E also jumps on 5 Aug 2019 |
| **Market value is in rupees**, not crore as the README says | Reliance 1.66e13 | Divide by 1e7 |
| **Bonus and split list stops at 11 Dec** | Bosch (1 share became 20) on 23 Dec: printed close 54,735 to 3,270 | Take later ones from `corporate_actions_log.json`. Most actions appear twice (EQ, BE) |
| **Ranking table mixes units** | Returns are fractions (0.09); distances and falls are percent (-22.9) | Convert first |

Also: `ALL` in the 1997 value file is a market total. The two long files sit on different bases (286 of 522 shared stocks differ by a fixed multiple): rescale on 2008-09. Sector names differ by a comma between rankings and classification (27 of 750 stocks drop out of a text join). `net_new_highs` is the share of members that made a 52-week closing high in the last **five** sessions less those that made a low; `hl52` is 52 **sessions**. `NIFTYFPI` in the futures list is an index: 218 stocks.

**README corrections:** raw prices start in 2008 and have no opening price; results cover 1,287 companies, not 1,600; promoter rows appear only when the figure changes; the 1996 files start Aug 1997; membership holds eight indices, but the Nifty 1000 only from 30 Oct 2026; only 31 indices go back to 2012; holdings exist for one rebalance, 2 Nov.

## 2. Figures computed two ways

| Figure | Way 1 | Way 2 | Verdict |
|---|---|---|---|
| Nifty 500, 24 Dec | 23,664.05 | same, second file | Equal on all 3,678 shared days; same origin, not proof |
| Tech Mahindra 1 year (1:1 bonus) | ranking +9.19% | printed closes x bonus +9.19% | Agree. Unadjusted says -45.4%. Market value says +9.44%: new shares |
| Kotak Bank 1 year (1-to-5 split) | +17.85% | +17.85% | Agree; unadjusted -76.4% |
| All splits and bonuses, Oct 2024 to 11 Dec 2026 | announced factor | factor inside adjusted prices | 126 of 126 agree within 2% |
| Reliance 52-week high | ranking 1,592.30, 2 Jan | day's high in raw file 1,611.80 | Closing and intraday highs differ (typically 1.9%). Say which |
| Reliance market value | file Rs 16.63 lakh crore | shares x close 16.63 | 1,218 of 1,226 stocks within 0.5%. Camlin Fine is 15% apart (rights issue) |
| Nifty 500 members above 200-day average | file 39.19% | recomputed 39.2% | Agree, also on 23 Mar 2020 (1.8%) |
| Equal-weight Nifty 500, Nov 2026 | file +8.11% | members x prices +8.11% | Agree |
| Nifty 50 P/E | NSE 20.59 | market value / earnings 21.7 | 5% apart: NSE weighs freely traded shares |
| Nifty 50 dividend yield | NSE 1.35% | dividends paid / value 1.46% | Probably the same reason |
| Nifty 50 profit growth, Jun quarter | our file +4.8% | NSE's own review +11.8% | **Disagree.** NSE removes one-off items. Never mix |
| DLF all-time high | 948.25 | 1,207.50 | **List is wrong** |
| Foreign net, 24 Dec trading | provisional -1,855 | depository (28 Dec row) -1,493 | Same direction, different totals |
| Portfolio, Nov 2026 | record +8.47% | its holdings, 2 to 30 Nov, +8.87% | 0.4 point apart, probably costs; not proven |

## 3. File by file

| File | Honest answer it gives | Back to | Newest | Not for |
|---|---|---|---|---|
| `adjusted_close_2008_on` | Returns, highs, averages, falls. Dividends **not** included | 2008; fair from 2010 | 24 Dec | "The whole market"; total return |
| `adjusted_close_1996_2009` | Older cycles; about 640 stocks a day | Aug 1997 | ended | Joining without rescaling |
| `traded_value_*` | How easily a stock trades | same | 24 Dec | Summing with `ALL` |
| `raw_daily` | Printed price, day's high and low, SME shares (Nov 2012 on) | 2008 | 24 Dec | Returns; counts (about 370 funds and the like among 3,013 names) |
| `recent_adjusted_close` | Same as long file, more small names | 2016 | 24 Dec | Counting rows as days: daily only from 26 Sep 2025. Differs from the long file before demergers and special dividends |
| `recent_nse_close_unadjusted` | Same as raw | Sep 2024 | **4 Dec** | Today |
| `rankings/*` | Today's snapshot of 1,155 stocks | today, plus four past ranks | 24 Dec | History |
| `all_nse_indices_*` (join both) | Level, P/E, P/B, yield of 147 indices | 2012 (31), 2016 (mid, small) | 24 Dec | P/E across Mar 2021; loss-heavy indices (P/E over 150) |
| `nifty500_nifty50_1999_on` | Long market history | Jun 1999 | 24 Dec | Total return. Before 2012 the source is unofficial; it follows our stock prices (yearly correlation 0.83 to 0.99) |
| `breadth_daily` | How many stocks take part | 2010 (500); Oct 2021 (750) | 24 Dec | Highs and lows by count before 2021 |
| `momentum_factor_*`, `signal_tests` | How the strongest fifth did next month. Tests measure strongest fifth less Nifty 500, points a month (reproduced: +1.12 / -0.17) | 2010 | Nov | Promises: no costs or taxes |
| `foreign_daily` | Foreign buying, share sales included | 2016 | 28 Dec (24 Dec trades) | Same-day reading |
| `foreign_and_domestic_recent` | First estimate, same evening | 6 Nov 2026 | 24 Dec | 1 and 3 Dec missing |
| `domestic_2021_on` | Monthly domestic buying | 2021 | Nov; days to 22 Dec | Adding days to months: different scope (Nov -52,993 against -57,114) |
| `index_membership_history` | Who was in, on any date | 2010 (50, Next 50, 500); 2016; 2021 | Dec | |
| `classification` | Sector today | today | mostly 24 Nov | Sectors in the past; 203 of 1,084 ever-Nifty-500 names have none |
| `quarterly_results` | Sales and profit, 13 quarters, all 750 | Sep 2023 | 25 Nov fetch | Long-run growth; EPS after splits |
| `index_earnings_growth`, `nse_earnings_review` | Growth by index | Sep 2024; Jun 2021 | Sep; Jun quarter | Mixing the two |
| `share_counts` | Past market value with **printed** closes | 1990s, uneven | 24 Dec | Exact dates: 23% of rows since 2015 are uncertain by over three months. Piramal Finance Mar 2025 is absurd |
| `promoter_holding` | Change in owners' stake | late 2015 | Sep quarter | Silence: unchanged and uncollected look the same |
| `board_meetings` | Results days | **29 Oct 2026** | to 12 Feb | Early reporters |
| `corporate_actions` | Dividends, splits | Oct 2024 | **11 Dec** | |
| `holidays` | Matches every session since 2025 | 2025 | 2027 | |
| `portfolios/*` | Rule results by month | Jan 2026 | Nov | A long record: 9 of 11 months are reconstructed. The two live ones trailed (-4.3% v -0.8%; +8.5% v +11.4%) |

**Companies that left.** The Nifty 500 is safe: every member at every year-end since 2010 has a price, failures included. The wider file is not: 42% of names trading in June 2008 are gone, but only 18% of those we hold. It has 180 departed companies; one in three lost over half in its last year.

**Joining.** Symbol is the only key. ISIN sits only in `listed_equities.csv`. Use today's symbol; map old ones with `symbol_changes` (105), which misses some, such as TATAMOTORS and MAHSCOOTER. The 750 are complete for results, market value, sector and highs; three trusts (BAGMANE, BIRET, EMBASSY) lack shares, promoters and printed prices.

## 4. Ten joins (full results in `joins.json`)

| Join | Result, 24 Dec 2026 |
|---|---|
| True highs | 12 of 750 at their highest close ever; the middle stock is 32% below; 194 are down more than half |
| Stock P/E | Middle profitable stock 30.7; 34 lose money |
| Price = profit x mood | Nifty 500 in a year: price -0.8%, profit +9.3%, P/E -9.2% |
| Who bought | Foreigners sold in 35 of 71 months; domestic funds bought in all 35 |
| Sector scorecard | Healthcare middle stock +26.7%, IT -24.0% |
| Weight of giants | Top ten are 22% of Nifty 500 value, down from 34% in 2020 |
| After weak breadth | Under 25%: next 12 months averaged +27.8%. At today's 39%: about average |
| Results reaction | Profit up over 25%: still only 43% beat the index in three sessions |
| Promoters | Stake fell over 1 point in 111 of 707; in 35 no shares were sold |
| New listings | 59% of the year's 179 are below first close |

## 5. Missing, and whether it can be made

| Missing | From here? |
|---|---|
| Return with dividends | Yes, from Oct 2024 (2,941 of 2,942 amounts readable). Not before |
| Real return after inflation, deposit rates, gold, world markets, rupee | No, except the rupee: implied by foreign flows in Rs and USD (92.9 on 24 Dec) |
| Debt, cash flow, return on capital, stock P/B | No |
| Stock P/E history | From mid-2024 only |
| Fund, foreign and pledged stakes by company | No |
| Fear gauge (India VIX) | Named in the groups file, no data. Actual volatility: yes |
| Reasons for a move | No. Never imply one |

## 6. Not checked

Nothing was compared with an outside source: agreement means consistent, not proven. Also unchecked: NSE review PDFs, sector labels, results against company filings, the score's recipe, 2027 holidays, and how fast files update (I saw one snapshot).
