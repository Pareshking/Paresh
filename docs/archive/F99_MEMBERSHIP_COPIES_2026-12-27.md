# F99: index entries and exits against outside copies (27 Dec 2026)

Owner: "Plus Index and their constituents entry and exit we should check, there are various repo also available" and "GitHub copy may catch any
issue with our data and we can match it with official sites". Each difference was a lead, settled at NSE's own notice, workbook or month-end file.
No Screener request was made. No downloaded code was run and no outside list is committed.

## Result

Two date errors, both before 2010, both fixed. No wrong company was found in any index. No backtest figure moves.

| Index | Was | Now | Evidence | Effect |
|---|---|---|---|---|
| Nifty Next 50: Punjab National Bank out, Vijaya Bank in | 28 May 2004 | 24 May 2004 | NSE's revised notice of 19 May 2004 ("w.e.f. May 24, 2004") replaces that of 18 May. The old date left our Nifty 100 with 99 names | Lists of 24-27 May 2004 only |
| Nifty 500: 16 changes | 3 Sep 2000, a Sunday (the workbook's date) | 1 Sep 2000 | Notice of 20 Jul 2000: "The above changes will come into effect on September 1, 2000"; the same workbook's Nifty 50 and Next 50 sheets say 1 Sep | The September 2000 book is ranked on the list of 1 Sep, so it was tested: the Nifty 500 backtest from Jul 1999 gives the same figures and 1,470 trades before and after |

## Doubtful, kept

- **NELCO in, United Breweries (Old) out, Nifty 500, 13 Aug 2002**: in NSE's workbook only. No notice was found, and NSE's page as archived on 2 Oct
  2002 still shows UNITEDBREW and not NELCO; the next, 6 Apr 2003, shows NELCO. United Breweries last traded on 9 Aug 2002.
- **Three founding members rest on the workbook alone**: Chicago Pneumatic, McDowell & Co (Old), Jain Irrigation (Old).
- **Three swaps a research copy dates otherwise, in indices with no notice text found**: GSKCONS / GVT&D (Nifty 200, 22 Nov-14 Dec 2011),
  TTKPRESTIG / TV-18 (Smallcap 100, 3 May-21 Jun 2011), BLUESTARCO / JETAIRWAYS (Smallcap 100, 24-27 Sep 2019). That copy has date errors elsewhere.

## Live lists: for a decision, nothing changed

- HEGRAPHITE is in our Smallcap 250 and Total Market from 27 Nov to 5 Dec 2026 and not in our Nifty 500; NSE's Nifty 500 file of 30 Nov had it.
- A demerged company that NSE carries for some days after listing is held by us since Oct 2026 (TRIVENIPT, ENNATURE, IGLSPIRITS, HEGRAPHITE) and
  left out before (list below). One rule should apply. None had 63 sessions while a member, except possibly ODIGMA (about three months), so ranks are not expected to move.
- The nightly sync dated three changes on Saturdays (10 Oct, 14 Nov, 5 Dec 2026). They act from the next session.
- `symbolchange.csv` lacks MAHSCOOTER to BAJAJNIV and NOVARTIND to EVONILE.

## Sources and whether they are independent

| Source | Covers | Independent of our notices and workbook? | Agreement |
|---|---|---|---|
| NSE month-end files, `nsearchives.nseindia.com/content/indices/mcwb_<mon><yy>.zip` | Jan 2008-Dec 2013 (Jul 2010 missing) | Yes: NSE's own, not used before | Nifty 50 72/72, Next 50 72/72 |
| NSE month-end packs, `niftyindices.com/Indices_-_Market_Capitalisation_and_Weightage/indices_data<Mon><Year>.zip` | May 2013-Nov 2026; after Mar 2022 only Nifty 50, Next 50 and a few | Yes: as above | 500, 200, 100, Midcap 100, Smallcap 100: 107/107 each; Midcap 150, Smallcap 250: 57/57; Next 50 139/139; Nifty 50 161/163 (JIOFIN Aug 2023, ITCHOTELS Jan 2025) |
| NSE's Nifty 500 page, archived, held by dhruvan246/stocks-dashboard | 22 dates 2002-2006, and 2010 on | Yes, read second-hand | 13 of 22 exact; the rest are listed below |
| NSE's lists, archived, held by aditya-jha/nse-historical-membership | 2014 on | Yes, read second-hand | All exact but stale captures and the Tata Motors DVR line |
| `ind_nifty*list.csv` files in 371 GitHub repositories, dated by commit | 2012-2026, 1,382 versions | Yes: NSE's file of the day | Exact lists: 500 118, Microcap 250 99, 50 60, 100 45, 200 41, Smallcap 250 39, Total Market 30, Next 50 24, Smallcap 100 20, Midcap 150 19, Midcap 100 11; Nifty 1000 one (16 Nov 2026, 1000/1000) |
| Change logs of aditya-jha, marketcalls, krunaldodiya, krishna916 | 2014 on | Partly: same notices, read by other code | A check of our reading, not of NSE |
| dhruvan246 change log, rishabhjain0295-web calendar | 1998 on | No: the same NSE workbook | Leads only |
| KHD125/MOMENT | | No: a copy of this repository | Not used |
| BKKB20 (two), balasankar041-lang | | Unusable: 55-72 names in a list of 50; names as tickers | Not used |

Midcap 150, Smallcap 250, Microcap 250 and Total Market now have outside lists before October 2026 (`nse_index_rebuild/OPEN_ITEMS.md` said none).

## Changes confirmed by an independent list

An entry or exit counts when an independent dated list before it and another after it show the change. It proves the company and the period (about 30
days, median), not the day; the day rests on the notice.

| Index | Confirmed | Not confirmed, mainly |
|---|---|---|
| Nifty 50 | 118 of 222 | before 2008 |
| Nifty Next 50 | 408 of 540 | 2000-2007 |
| Nifty 100 | 278 of 530 | before 2008 |
| Nifty 200 | 636 of 720 | 2011-2013 |
| Nifty 500 | 2,178 of 2,714 | 422 from 1999 to Oct 2002, about 95 in 2008-2013, about 16 since |
| Midcap 150 | 580 of 636 | after Mar 2022 |
| Smallcap 250 | 1,280 of 1,372 | after Mar 2022 |
| Microcap 250 | 964 of 1,154 | its first years |
| Total Market | 632 of 1,028 | 2022-2023 |
| Midcap 100 / Smallcap 100 | 662 of 930 / 1,048 of 1,182 | before May 2013 |
| Nifty 1000 | 0 of 2 | one list confirms its state on 16 Nov 2026 |

Momentum indices: no membership is held, so there was nothing to compare.

## The founding list of 1 August 1998

No outside copy of the full list, or of any full list before October 2002, was found (GitHub, web search, papers; the web archive is blocked here).
It can now be proven without the workbook, by walking back from NSE's page of 2 Oct 2002:

- 310 of the 500 are on that page and no notice ever changes them;
- 185 left with an NSE notice;
- 2 have no notice but are on the page (Nalco's two lines, United Breweries);
- 3 rest on the workbook (above). So **497 of 500**.

Of the 424 entries and exits to Oct 2002, 414 have a notice, and no notice of the period contradicts the list. This walk would not show a company that
both entered and left with no notice and is also missing from the workbook.

## Every difference and its verdict

**Demerged companies NSE carried after listing, which ours leaves out.** NSE's file is right as a file; ours follows our placeholder rule: JIOFIN (21 Aug-7 Sep 2023), RAYMONDLSL (to 17 Sep 2024), SANOFICONR (to 23 Sep 2024),
ODIGMA (Dec 2024-10 Mar 2025), ONESOURCE (24 Jan-7 Feb 2025), ITCHOTELS (29 Jan-10 Feb 2025), ENRIN, ABLBL (to 27 Jun 2025), RAYMONDREL (to 10 Jul
2025), STLNETWORK (Aug-Sep 2025), ADVENTHTL (to 28 Nov 2025), KWIL (to 24 Feb 2026), VAML, VEDPOWER, VISL, VOGL (to 19-24 Jun 2026), AGL (Jul 2026),
HEGRAPHITE (to 5 Dec 2026; in our Smallcap 250 and Total Market, see above).

**Tata Motors DVR.** An extra line NSE carried, so its lists show 501, and 751 for Total Market. NSE's Nifty 100 list carried it too, from Sep 2017; ours
is 50 + Next 50 without it. Harmless: one line per company.

**Archived Nifty 500 pages 2002-2006 and 2010**

| Page | Difference | Verdict |
|---|---|---|
| 2 Oct 2002 | NELCO / United Breweries | Unresolved (above) |
| 6 Apr, 7 Jun, 28 Jun, 14 Aug, 5 Oct 2003 | P&G still shown | Ours: out 1 Apr 2003 by notice; the page has 501 lines, or lacks GSKCONS |
| 23 Dec 2003, 9 Feb and 3 Aug 2004 | GSKCONS, DIVISLAB missing (the first two also INDOGULF for IGFLFERT) | Ours: rows lost by that copy; a rename shown late |
| 3 Mar 2005 | Jindal Iron, not Indiabulls | Ours: 18 Feb 2005 by notice; the page is stale |
| 2 Jan 2010 | Zandu, not 3i Infotech | Ours: 22 Dec 2009 by notice; the page is stale |
| 4 May 2022 | AARTIIND, GMR | Ours: captured on the day of the change |

**Change logs**

| Copy | Difference | Verdict |
|---|---|---|
| aditya-jha | Names only (BAJAJNIV, EVONILE; the four demerged companies) | Agree |
| marketcalls | VEDL to HDFCLIFE and SBICARD, 9 Jul 2020 | Ours, 31 Jul (`ind_prs02072020_1`) |
| marketcalls | ASAHIINDIA to JTEKTINDIA, 25 Sep 2020 | Ours, 14 Sep (`ind_prs07092020`) |
| marketcalls | ISEC to RAYMONDLSL, 28 Mar 2025 | Ours, 21 Mar (`ind_prs17032025`) |
| krunaldodiya | 46 rows in Nifty 200 and 500 | Ours: mid-term notices it lacks, or a change NSE revoked (IDEA / CENTRALBK, revoked 25 Sep 2024) |
| krishna916 | 32 rows | Ours: placeholders, JIOFIN and revoked changes |
| dhruvan246 | Sep 2018 review on the 27th; Sep 2020 review on the 14th | Ours, 28 Sep 2018 and 25 Sep 2020 |
| dhruvan246 | EVEREADY, MUKANDLTD, SHYAMTEL, SUNCLAY, RANE, SURYALAXMI, AARTIIND | Ours: from stale portal copies |
| dhruvan246 | CHOLAHLDNG / TUBEINVEST | Same company, renamed |
| dhruvan246 | Three swaps of 2011 and 2019 | Unresolved (above) |
| vishalvx, Nifty 50 by month | 9 of 216 months | Ours: it stamps the first of a month or lags one; NSE's month-end file agrees with us |

**Copies of NSE's files.** ACC missing from NSE's own Next 50 file of Sep 2020 (49 rows): ours. ZYDUSWELL in one Nifty 500 copy of Feb 2026: ours, NSE's
Microcap file of the same month has it. M&M missing, an index's own row, BANKNIFTY, DENABANK, VIJAYABANK, RAYMOND, JAIBALAJI, HFCL: the
copies' own edits. Uploads on a weekend that show the next session's list: agree.

## Dates against the notices

A second reading compared each date before 2010 with the text of the latest notice that names the company, not only the names. It
found the two errors above. Dates that looked wrong and are right by a footnote or a holiday: 31 Aug 2001, 29 Mar and 23 Apr 2002, 17 Mar 2003,
12 Jan 2000 (Wockhardt), 18 Feb 2005, 22 Dec 2009. For 159 rows the strict name match found no notice; the earlier audit, which matched by company, found one for all but 25 of 898 changes.

## Sizes and lives

- Every list has its right number, except the DVR line, and Oct-Dec 2026 where demerged companies are carried (Smallcap 250 251, Microcap 250 251-252).
- 100 + Midcap 150 + Smallcap 250 is the Nifty 500, and 500 + Microcap 250 is Total Market, on every date, but for the DVR and HEGRAPHITE.
- 2010-2026: no member lacks prices, none is held after its last price, none before its first but TRIVENIPT (listed 10 Oct 2026, a Saturday; first price 12 Oct).

## Not proven

- The day of a change before 2008, where only a notice or the workbook gives it.
- Any full list between Aug 1998 and Oct 2002.
- Archived pages and commit dates were read from other people's copies, not from the archive itself.
