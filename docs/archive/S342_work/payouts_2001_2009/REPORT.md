# S342: payouts of 10% or more, 2001-2009, that our price history has not taken out

Written 27 Dec 2026. Table: `found.csv` (880 rows). Nothing in the repository was changed.

## 1. Problems

**Missing: 10 dividends**

| Share | Ex-date | Rs | Close before | % | How firm |
|---|---|---|---|---|---|
| SHRIRAMINV | 2001-08-02 | 1.80 | 7.40 | 24.3 | price did not fall that week |
| KRONECOMM | 2004-05-17 | 26 | 115.85 | 22.4 | firm |
| GUJNRECOKE | 2002-02-25 | 1 | 5.25 | 19.0 | firm |
| JINDALPOLY | 2001-09-06 | 2.50 | 19.50 | 12.8 | close before is 7 weeks old |
| ANSALAPI | 2001-09-07 | 1 | 7.95 | 12.6 | firm |
| ATLASCOPCO | 2003-05-23 | 34 | 318.75 | 10.7 | firm |
| PNBGILTS | 2001-07-06 | 1.80 | 17.30 | 10.4 | 9.6% if ex on 9 Jul |
| HTMT | 2001-09-10 | 5 | 48.55 | 10.3 | near the line |
| JYOTISTRUC | 2001-08-30 | 2.50 | 24.50 | 10.2 | 9.7% on the BSE date |
| LAKSHVILAS | 2001-07-05 | 4.50 | 43.95 | 10.2 | 9.4% if ex on 2 Jul, when it fell 7.9%; one source |

Most ex-dates are worked out from the book closure by NSE's settlement rule, not read from an NSE notice; the `ex_known` column says which.

**Missing: 5 demergers and 1 rights issue** (found on the way; larger than most of the dividends)

- DABUR 2004-06-15: 1 Dabur Pharma for 2; fall 15.8%.
- EIDPARRY 2003-12-26: 1 Coromandel for 3; fall 10.4%, value 22.7%.
- MORAREALTY 2004-06-18: 6 Nicholas Piramal preference shares of Rs 10 for 5; Rs 12 on 42.35 at face. Market value not found.
- RPGLS 2008-02-15: 1 for 1; fall 16.5%. Value of the new share not looked up.
- ELGITYRE 2008-04-23: Treadsdirect; fall 14.9%. Ratio not found.
- IDBIBANK 2003-09-15: rights 1 for 2 at Rs 22; factor about 0.865.

**Wrong in our file: 5**

- GODREJINDS 2001-07-09: file takes out Rs 1.80 (0.8997); it was Rs 3.00 on 17.95 = 16.7% (annual report and NSE list).
- FOSECOIND 2003-04-25 and BALAJITELE 2005-01-05: the factor does not match its own amount and close (15/139 and 16/126.55). One source each; the right figure is not settled.
- TNPETRO 2000-04-12 (9.8%) and KIRLOSOIL 2001-08-28 (9.97%): taken out though under 10%.

**The list of falls: the filter lost real actions.** Of the 62 dropped falls near the top 90, two are real demergers (MORAREALTY 2004, EIDPARRY 2003). The 13 random ones hold no action of 10% or more; one is a real 7.3% dividend (SOUTHBANK 2001-06-20).

**My automatic reading was wrong once, and the first hand sample did not show it.**

- First rule: 20 of 236 "no dividend" readings checked by hand, 0 wrong. But 7 of the 20 rested on the next year's report, whose sentence is about the next year. 118 company-years had been closed that way.
- All 118 were reopened and read again, mostly from the right year's report. They held several small dividends and none of 10%; the nearest is KCP 2002-08-12, Rs 2 on 20.35 = 9.8% (10.1% if ex a day later).
- Corrected rule: 25 of 252 checked, 1 wrong (STAR 2002, Rs 0.36, 0.6%). I then looked at all 63 of the 252 where money stood beside "no dividend": the rest were earlier years' payouts, preference shares or subsidiaries.

**Our BSE code map is wrong** for GULFOIL (506480 is the later company), FACT (590024), TVSELEC (532513) and JINDALFOTO (532624 is another company); IDBIBANK also points to IDBI. FEL's old reports sit under 570002.

## 2. Counts

| | Company-years | Closed | Open |
|---|---|---|---|
| 2002-2004, under Rs 60, no source | 543 | 490 | 53 |
| 2001, same test | 136 | 104 | 32 |
| 2005-2009 | not read | | |

- All 679 read for 2001-2004 gave one missing payout of 10% (LAKSHVILAS 2001). The other missing ones came from the unclaimed-dividend, BSE and ET lists.
- Falls of 1997-2007: 163 classified. 143 show no action in any source, 16 are payouts under 10%, 4 are actions already listed (2 of them the demergers above).
- 129 dividend entries of 2000-2009 in actions.csv were checked against amount and close; the wrong ones are above.

## 3. Still open, nearest the top ranks first

2002-2004: SUMMIT (old KEC) 2002-04, NEPCMICON 2002, RPGLS 2004, SEARCHEMIN 2002-03, SMARTLINK 2002, PRSMJOHNSN 2002-04, GVT&D 2002, CENTURION 2002-03, IT&T 2002-03, MFSL 2002, SRIADIKARI 2004, HITECDRIL 2002, JINDALFOTO 2002, SILTAPCHEM 2003, GOODYEAR 2002-04, JSWSTEEL 2002-04, PADMINPOLY 2002, TIMEXWATCH 2002, ITCBHADRA 2002, GLOBLTRUST 2004, DGPWINDSOR 2002-03, ROOFITIND 2002, SUNEARTH 2002-03, ITIL 2002, ALPICFIN 2002, DCMDAEWOO 2003-04, ESSARSHIP 2002-04, INDYESTUF 2002, LLOYDSTEEL 2003-04, PEACOCKIND 2002-04, SHREEKRPOL 2002, SIVIND 2004, SOUNDCRAFT 2004, VISIONLTD 2004.

2001: FLATPROD, NEPCMICON, SUMMIT, GVT&D, USHAINDIA, BLOWPLAST, IT&T, IFCI, GVPIL, JCT, MRPL, CEATFIN, CENTURION, GOODYEAR, DGPWINDSOR, PADMINPOLY, RPGLS, LUPINLAB, PRSMJOHNSN, LLOYDSTEEL, UNITDSPR, SQUAREDBIO, INDYESTUF, BBTC, JSWSTEEL, NEPCAGRO, OILCOUNTUB, PEACOCKIND, PRAKASH, REVL, SEARCHEMIN, SHREEKRPOL.

Tried for these: BSE's report list for the year and the next, later unclaimed-dividend lists where a report exists, the ET table, BSE and NSE action lists; web search for SUMMIT, FEL, SMARTLINK, RPGLS, TVSELEC and GULFOIL only. For most, BSE holds no readable report of the year. GOODYEAR's files there are its US parent's.

## 4. Near the line, 9 to 10% (not missing under the rule)

LICHSGFIN 2001 9.9, SAMTEL 2001 9.9, TATACHEM 2002 9.9, ZENITHCOMP 2001 9.8, CHENNPETRO 2001 9.8, INDUSINDBK 2001 9.8, RALLIS 2002 9.8, KCP 2002 9.8, EIDPARRY 2001 9.7, NAHARSPG 2001 9.7, WSTCSTPAPR 2001 9.7, ORIENTBANK 2000 9.6, BANKPUNJAB 2001 9.6, CIBASPEC 2001 9.6, BIRLAYAMAH 2001 9.5 (10.3 if closure was 12 Sep), TATACHEM 2000 9.4, NLCINDIA 2001 9.3, PATSPINLTD 2001 9.3, CHENNPETRO 2000 9.1.
Seen in the lists but without a row in found.csv: VIPIND 2000 9.9 and 2002 9.3, FMGOETZE 2000 9.7 (ex-dates of 2000 not pinned), SURYAROSNI, NAVA, GMDC and GESHIP 9.6, BLUESTINFO 2001 9.6, KPIL, SYNDIBANK 2002, LGBROS 2002, BPLENGG 2000 and NAGARFERT 2000 9.5, ELECTCAST, SIRPAPER and NAHAREXP 9.4, MONSANTO 2008 9.3.

## 5. Not checked

- 2005-2009 company-years with no source.
- The 126 dividend entries of actions.csv that rest on one source: their reports were downloaded, not read.
- Gaps at Rs 60 or more; years where ET has a row, so a second payout that year could be missed. ET misses about 1 to 3% of dividends in these years.
- Some rights issues whose price showed no step (ALOKTEXT 2001, ARVIND 2001, CENTURION 2001, KOPRAN 2002, BHARATFORG 2004, ASHKLEYFIN 2000 and others).
- JAYSYNTDYE 1998-08-19 in our file: its report says the dividend was declared on 24 Oct 1998, so that ex-date looks wrong.
- Business Standard refused direct reading (403). One retry with browser headers was blocked by the permission check and dropped; only search extracts are quoted.
- BSE's announcement search has nothing for 2002-2004.
