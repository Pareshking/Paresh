# Payouts of 9% or more of the price, 1 January 2008 to 26 December 2026 (27 Dec 2026)

**File checked:** `go/long_new/nse_long_close.parquet` (1,536 columns). **Tables:** `payouts.csv` (51 rows), `falls.csv` (328 rows). Step 1 in full, with the exact 9 to 11% table for 2010 on: `REPORT_2010.md`.

## Problems
1. **The published file misses three payouts of 10% or more. `long_new` has all three right.**

| Share then (now) | Ex-date | Payout | Close before | % |
|---|---|---|---|---|
| IBSEC (DHANI) | 27 Aug 2008 | Rs 7.50 cash, filed as "375%" of Rs 2 | 74.90 (NSE and BSE) | 10.013 |
| SUNCLAYLTD (TVSHLTD) | 24 Mar 2023 | Rs 1,160 in preference shares | 4,816.70 | 24.083 |
| SIYSIL | 21 Aug 2026 | Rs 70 in preference shares | 647.55 | 10.810 |

2. **Payouts taken out wrongly: none** in `long_new`. Four rows NSE lists on a wrong date were left alone because the price had not fallen (FMGOETZE 9 Apr 2026, JAGRAN 6 May 2026, PTC 8 Oct 2026, GRAPHITE 27 Jun 2019). You have since fixed that rule; I did not rerun on the fixed code.
3. **51 of the 328 falls have no cause found, and 18 more have a filing I did not read.** In none of the 69 does either exchange list an action. Named below.

## Result in `long_new`
| | Count |
|---|---|
| Payouts of 10% or more | **32** (1 in 2008-2009, 31 from 2010) |
| right / missing / wrong date or amount | 32 / 0 / 0 |
| taken out with no action behind it | 0 |
| 9 to 10%, rightly left in | 15 (3 in 2008-2009, 12 from 2010) |
| listed by NSE on a wrong date, rightly not applied | 4 |

## The eight points
| | Point | Rows looked at | Payouts of 10% missed | What was found |
|---|---|---|---|---|
| 1 | Several payouts on one day | 116 days in NSE's list, 358 in BSE's | 0 | No sum crosses 10%. INDUSTOWER 13 May 2022 is one Rs 11 listed twice. PGHL 23 May 2019 is Rs 440 = 416 + 24 (9.991%). POLYPLEX 25 Aug 2020: Rs 32 read, Rs 38 paid, 4.6% |
| 2 | Amount filed in % of face value | 707 (2008-2009) | 0 | 611 have a rupee row at BSE, 595 agree; the other 16 are 5.3% or less at BSE's figure. DHANI is the only one over 10%; next is EIDPARRY, 7.2% |
| 3 | Bonus preference shares and debentures, reductions, buybacks | 13 paper payouts, 5 reductions with prices around them | 0 | See below. Buybacks excluded |
| 4 | In BSE's list, not in NSE's | 54 | 0 | Largest 6.9%. 17,000 stand in both and 16,930 agree. Ex-dates of every row of 9% or more are the same in both |
| 5 | "No move" verdicts of 10% or more | all | 0 | The four wrong dates, two payouts listed twice, and misread rows |
| 6 | No BSE code, or gone | 17 columns | 0 | 5 matched by ISIN, 12 left (below) |
| 7 | 9 to 11%, exact | 22 | 0 | On BSE's close every row stays on the same side of 10%, MONSANTO and RML included |
| 8 | Taken out without a source | 1,415 steps | 0 | 1,252 have a listed action, 26 a payout, 137 are limit-down days after a demerger (your S331 rule) |

My sort put the short form "SPLDIV", the two preference-share payouts and DHANI (which has a note) under "action", so 26 is not the count of payouts. The 32 were matched one by one.

## 2008 and 2009
- **One payout of 10% or more:** DHANI, above. Second source, 28 Apr 2008: "recommended a dividend of Rs 7.5 per share", https://www.oneindia.com/2008/04/28/indiabulls-securities-posts-4077-hike-in-net-at-rs-5344-cr-1209387944.html. BSE's list has no row for it.
- **Three between 9 and 10%, rightly left in:** RML 18 Mar 2008 (Rs 6 on 66.25, 9.057%); MONSANTO 2 Jun 2008 (Rs 180 on 1,929.05, 9.331%; no row at BSE, and the second site may copy NSE); CLNINDIA 9 Apr 2009 (Rs 19 on 209.75, 9.058%).
- ASTRAZEN 4 Jan 2008: a bonus debenture of Rs 25 on 788.20, 3.2%.

## Falls (`falls.csv`)
**The 17 random rows, done first: none is a split, bonus, rights issue, demerger or payout of 10%.** So they give no reason to drop the filter.

| Group | Rows | Results | News or market | Payout under 10% | Filing not read | No cause found |
|---|---|---|---|---|---|---|
| Random | 17 | 4 | 8 | 0 | 0 | 5 |
| Near the top 90 | 43 | 6 | 34 | 0 | 1 | 2 |
| `falls_left`, in an index list | 158 | 50 | 93 | 4 | 3 | 8 |
| `falls_left`, not in one | 110 | 29 | 31 | 0 | 14 | 36 |

- **No action either exchange failed to list was found in the 328.** NSE's and BSE's action lists were read for each day.
- Four are payouts under 10%, rightly left in: HINDZINC 29 Mar 2017 (8.4%), GRAPHITE 20 Jun 2019 (8.7%), PEL 15 Jul 2014 (7.5%), PTC 20 Sep 2019 (6.3%).
- BSE's close fell about as much on all but five days with a BSE price: FILATEX 18 Nov 2014 (BSE rose 4.9%), VINDHYATEL 24 Mar 2008 (3.4% against 14.6%), NHPC 4 Mar 2013 (18.8 against 24.1), DEEPAKNTR 12 Aug 2013 (5.4 against 9.6), BHARATRAS 25 Jan 2008 (a missing day). The first four are thin or odd NSE closes: a price question, not an action.
- Seven rows have no BSE price to compare: SERVOTECH, VIVIDHA, RASOYPR (twice), CONSOFINVT 2008, SUDARSCHEM, JASH.

**How firm the causes are.** The column `cause_basis` says it for each row. A "results" cause means results were filed just before; the link to the fall is my inference. In 34 rows I saw only the filing's subject and named the cause partly from general knowledge. In 29 the cause is the market-wide fall, inferred from the date. None of this affects the finding that no action is listed.

### Open: no cause found
- **Random:** SUZLON 22 Sep 2014 (in an index list), GOKEX 10 Aug 2016, STEELXIND 5 Dec 2017, SERVOTECH 1 Nov 2018 (not on BSE, so NSE's list alone), AQYLON 1 Apr 2026.
- **Near the top 90:** VIVIDHA 17 Jun 2015, TTML 25 Feb 2022.
- **In an index list:** VINDHYATEL 24 Mar 2008, KOUTONS 1 Oct 2010, STERLINBIO 21 Dec 2011, NHPC 4 Mar 2013, RASOYPR 18 Nov 2014, ELECTCAST 22 Dec 2014, BLISSGVS 2 Aug 2019, FRETAIL 13 Mar 2020.
- **Not in one (36):** SUDARSCHEM 6 Oct 2008; CGCL 25 Nov 2010; SHREEASHTA 29 Nov 2010; KWALITY 16, 17 Nov 2011; HINDCOPPER 26 Nov 2012; GTLINFRA 14 Dec 2012; 20MICRONS 8, 11, 12 Feb 2013; GRAVITA 27, 28 Feb, 1 Mar 2013; ONELIFECAP and PGEL 27 Feb 2013; STCINDIA 13 Jun 2013; DEEPAKNTR 12 Aug 2013; FIRSTLEASE 17, 18 Sep 2013; CIEINDIA 22 Oct 2013; FILATEX 18 Nov 2014; RAJTV 17, 18, 19 Jun 2015 and 15 Apr 2025; MBLINFRA 2 Sep 2016; STEELXIND 30 Nov, 1, 4 Dec 2017; SECURKLOUD 23 Jul 2018; JASH 6 Feb 2019; TFCILTD 1 Mar 2019; MTEDUCARE 3 Jul 2019; GTL 27, 30 Jan 2023; TURTLEMINT 24 Sep 2026.

### Open: filing seen, content not read (18)
IDBI 16 Mar 2026 (near the top 90); ORISSAMINE 14 Sep 2012, ARSHIYA 10 Jan 2013, V2RETAIL 5 Oct 2026 (in an index list); DRDATSONS 26 Feb 2013, MANDHANA 21 to 24 Jun 2016, TREEHOUSE 19 Dec 2016, CIGNITITEC 11 Aug 2017, POKARNA 18, 19 Nov 2019, EROSMEDIA 23 Jun 2023, TARIL 20 Jul 2023, INDOTHAI 4 to 6 Aug 2026 (not in one).

## Capital reductions
| Share | Ex-date | Cash paid | % | Source |
|---|---|---|---|---|
| CASTROLIND | 28 Feb 2014 | Rs 5 a share | 1.7 of 287.70 | BSE filing, 18 Feb 2014: "payment of Rs 5/- per Equity Share as per the scheme of Capital Reduction" |
| SPLPETRO | 7 Apr 2022 | Rs 6 a share | 0.65 of 921.30 | Filing, 4 Apr 2022: "refund of Rs. 6/- per share", https://www.bseindia.com/xml-data/corpfiling/AttachHis/0deaa4d9-720f-4727-b2d6-0466cf56f0e4.pdf |
| SUBEXLTD | 22 Oct 2020 | not read; price rose | | |
| HFCL | 8 Feb 2011 | not read; price rose | | |
| DALBHARAT | 7 Jan 2019 | **open** | | below |

- **DALBHARAT (open):** face value cut from Rs 10 to Rs 2, no trades from 7 to 21 Jan 2019, then 1,090.00 to 860.00; back at 1,045.30 by 28 Jan. That recovery speaks against a merged-share count. A refund of the whole Rs 8 of face value would be 0.7%. The filing with the terms would not open (404), so whether cash was paid is not known.
- **For your price work, not a payout:** old Dalmia Bharat holders were "allotted two shares of Odisha Cement Limited for every one share held" (filing of 22 Jan 2019). The old share is column DALMIABHA, which ends in Nov 2018; DALBHARAT starts 21 Dec 2018. A holding carried from one to the other needs that 2 for 1.
- Reductions with no price before and after, so nothing to correct: ORCHIDPHAR, POCL, MOSCHIP, HINDMOTOR, FCONSUMER, BALUFORGE, HINDCOPPER 2008, WELSPLSOL, CHOLAHLDNG, FISCHER, GUJTHEM, BCG, 3IINFOLTD; and in NSE's daily list ALOKTEXT, RNAVAL, DSKULKARNI, MONNETISPA.

## Paper payouts under 10%, rightly left in
BRITANNIA 2010 (9.62%), NTPC 2015 (8.1%), ZEEL 2014 (7.8%), COROMANDEL 2012 (6.8%), TVSHLTD 8 Sep 2026 (3.3%), ASTRAZEN 2008 (3.2%), BLUEDART 2014 (about 2%), DRREDDY 2011, TVSMOTOR 2025 (1.2%), BRITANNIA 2019 and 2021 (about 1%). The face values for NTPC, ZEEL, COROMANDEL, DRREDDY, BLUEDART and BRITANNIA 2019 and 2021 are from memory. NTPC and ZEEL are the two near enough to 10% to deserve a read of the scheme.

## The nine NSE rows with no amount: all closed
| Share | Date listed | What happened |
|---|---|---|
| IGL | 23 Mar 2020 | No dividend. Board of 16 Mar 2020 "has decided not to declare interim dividend". The 11% fall is the market crash |
| PEL | 24 Mar 2020 | No dividend. Board meeting of 18 Mar 2020 "could not be organized" |
| GODREJCP | 20 May 2020 | No dividend. Record date cancelled, 13 May 2020 |
| GODREJCP | 15 Feb 2021 | No dividend. Filing "Cancellation of Dividend", 8 Feb 2021 |
| GRINFRA | 17 Nov 2022 | No dividend. "deferred the proposal", 10 Nov 2022 |
| HINDZINC | 25 Aug 2021 | No dividend. Record date "stands called off", 17 Aug 2021 |
| NTPC | 14 Feb 2020 | Moved: Rs 0.50 on 26 Mar 2020 |
| TCI | 5 Feb 2020 | Moved: Re 1 on 19 Mar 2020 |
| TORNTPHARM | 3 Feb 2020 | Moved: Rs 17 + 15 on 18 Mar 2020 |

The first six are from BSE's company filings, the last three from both exchanges' lists.

## Companies that are gone, or have no BSE code
- Gone companies that have prices in the file (PATNI, WYETH, MONSANTO, KALECONSUL, IDFC and others) are in every count above.
- 74 NSE rows under 11 old symbols (such as DIAPOWER, ESSARPORTS, HINDMOTORS, SUNCLAYTON) belong to our companies by ISIN. None is a payout on a day with a price.
- Five columns matched to BSE by ISIN: CONSOFINVT, MVL, NEUEON, RASOYPR, VIVIDHA. Their payouts are small.
- **Twelve rest on NSE's list alone:** BSE, CDSL, ENNATURE, HEGRAPHITE, KRISHANA, MARINE, MBAPL, SERVOTECH, SUNDARMHLD, SWANDEF, TSFINV, ZOTA. Their largest payout is 4.0%.

## Not checked
- A payout neither exchange lists, on a day whose fall was too small for the falls lists.
- Companies that were never in this file.
- INDIACEM 8 Oct 2015: value of the Chennai Super Kings shares given out is not known; the price fell 2.0%.
- The size of split, bonus, rights and demerger factors: only that each has an action behind it.
- `nse_adjusted.py` after your fix.
