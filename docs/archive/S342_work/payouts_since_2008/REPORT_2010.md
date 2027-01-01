# Payouts of 10% or more, 1 January 2010 to 26 December 2026 (step 1, 27 Dec 2026)

**File checked:** `go/long_new/nse_long_close.parquet`. **Table:** `payouts.csv` (9% and up, 2008 on).

## Problems
1. **The published file misses two; `long_new` has both right:** SUNCLAYLTD/TVSHLTD 24 Mar 2023 (Rs 1,160 in preference shares, 24.1%) and SIYSIL 21 Aug 2026 (Rs 70 in preference shares, 10.8%).
2. **NSE's daily file prints a second, wrong ex-date for four payouts:** FMGOETZE 9 Apr 2026 (really 4 Sep), JAGRAN 6 May 2026 (5 Jun), PTC 8 Oct 2026 (10 Aug): day and month exchanged; GRAPHITE 27 Jun 2019 (20 Jun). The file leaves them alone only because the price did not fall that day. On a day of a large fall the payout would be taken out twice. A row whose exchanged date carries the same payout should be dropped by rule.
3. **The rule reads one row a day, not the sum of different rows.** No case crosses 10%. Largest effect: POLYPLEX 25 Aug 2020, Rs 32 read, Rs 38 paid (4.6%).

## Result in `long_new`
| | Count |
|---|---|
| Payouts of 10% or more | **31** |
| right (date, amount and factor C/(C+D)) | 31 |
| missing | 0 |
| wrong amount | 0 |
| wrong date | 0 |
| taken out with no action behind it | 0 |
| 9 to 10%, rightly left in | 12 |
| rows NSE dates wrongly, rightly not applied | 4 |

## 9 to 11%, exact
| Share then (now) | Ex-date | Rs | NSE close before | BSE close before | % | Taken out |
|---|---|---|---|---|---|---|
| BRITANNIA (bonus debenture) | 2010-03-08 | 170 | 1767.40 | 1765.85 | 9.62 | no |
| MERCK (PGHL) | 2010-10-22 | 95 | 940.25 | 939.20 | 10.10 | yes |
| KALECONSUL (ACCELYA) | 2012-01-17 | 13.50 | 140.55 | 141.25 | 9.61 | no |
| IBSEC (DHANI) | 2012-10-31 | 1 | 11.10 | 11.07 | 9.01 | no |
| COALINDIA | 2014-01-17 | 29 | 302.65 | 302.70 | 9.58 | no |
| SASKEN | 2014-01-23 | 22.50 | 207.95 | 207.35 | 10.82 | yes |
| NMDC | 2016-02-24 | 9.50 | 93.20 | 93.20 | 10.19 | yes |
| **MERCK (PGHL)** | 2019-05-23 | 440 | 4403.75 | 4401.45 | **9.991** (BSE 9.997) | no |
| SASKEN | 2020-03-17 | 50 | 517.05 | 518.40 | 9.67 | no |
| ANDHRSUGAR | 2020-03-19 | 20 | 202.55 | 203.10 | 9.87 | no |
| PTC | 2020-09-14 | 5.50 | 58.60 | 58.60 | 9.39 | no |
| HINDZINC | 2020-10-27 | 21.30 | 236.60 | 236.50 | 9.00 | no |
| VEDL | 2020-10-28 | 9.50 | 102.50 | 102.45 | 9.27 | no |
| POLYPLEX | 2021-02-17 | 100 | 911.20 | 910.65 | 10.97 | yes |
| INEOSSTYRO (STYRENIX) | 2021-10-22 | 192 | 1775.75 | 1775.95 | 10.81 | yes |
| STYRENIX | 2023-03-24 | 80 | 877.10 | 878.00 | 9.12 | no |
| BEPL | 2023-06-09 | 15 | 158.75 | 158.70 | 9.45 | no |
| SIYSIL (preference shares) | 2026-08-21 | 70 | 647.55 | 647.80 | 10.81 | yes |

BSE's close puts every one on the same side of 10%.

## How far the two lists agree
- 16,614 payouts on priced days: 15,029 in both lists, 1,545 in NSE's only, 40 in BSE's only (none of those near 9%).
- The amounts differ in 49 of the 15,029; none is over 5% of the price.
- Payouts of 10%+ that BSE's list lacks: PATNI 2010, JBCHEPHARM 2011, WYETH 2013, IDFC 2023. Each is confirmed by dated news or an NSE circular (links in `payouts.csv`). The two in preference shares stand in BSE's list as a scheme on the same day, without an amount.
- IBSEC 2012 (9.01%) rests on NSE's list and the fall alone.
- Amounts in % of face value: none near 9% from 2010; that form is a 2008-2009 matter.

## Names not matched to BSE
Five more were matched here by ISIN (CONSOFINVT, MVL, NEUEON, RASOYPR, VIVIDHA). Twelve columns of 1,536 are left: BSE, CDSL, ENNATURE, HEGRAPHITE, KRISHANA, MARINE, MBAPL, SERVOTECH, SUNDARMHLD, SWANDEF, TSFINV, ZOTA. The largest payout NSE lists for any of them is 4.0% (BSE). The "141" of the plan is a wider list, not this file's columns.

## Not checked
- A payout that neither exchange lists. Only a price fall can show it; that is step 2.
- Nine NSE rows of 2020-2022 with no amount in either list within 30 days: IGL 23 Mar 2020 (-11% that day), PEL, NTPC, GODREJCP twice, TCI, GRINFRA, TORNTPHARM, HINDZINC 25 Aug 2021. No other fell more than 3.3%.
- INDIACEM 8 Oct 2015: shares of Chennai Super Kings Cricket given to holders; value not known, price -2.0%.
- Factors of splits, bonuses, rights and demergers: only that each step has an action behind it, not its size.

## Left for step 2
2008-2009 write-up; the falls (`falls_left.csv` 268 rows, `falls_dropped.csv` 60); companies that are gone.
