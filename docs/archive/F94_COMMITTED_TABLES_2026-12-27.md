# F94: every committed table the pages read, checked (27 Dec 2026)

All of `data/*.csv`, `*.json`, `data/indices`, `data/reference/**` and `data/nse_prices/` were read by script on the files of
26 December (prices to 24 December). Nothing here moves a rank, the record or a model book.

## 1. Faults, fixed in the code that writes or reads the table

**All-time highs.** `build_ath_snapshot` read Screener's store, which starts on 23 September 2016, and its first close of a new
listing could be a week late. 37 of the 750 had a higher close outside it. NSE's own closes (2008 on, and 1997 to 2009) are now
joined by the ratio of the first five closes both files hold. BSE's file for the same days agrees: UNIONBANK 417.20 on 26 Oct 2010,
DLF 1,205.55 on 14 Jan 2008, IDBI 198.45 on 10 Nov 2010, IOB 216.80 on 7 Jan 2008, SAIL 287.55 on 12 Dec 2007, IFCI 113.65 on
14 Dec 2007, JUSTDIAL 1,851.50 on 5 Aug 2014, INDUSTOWER 479.80 on 22 Jun 2015. The corrected file is written by the next daily sync.

| Stock | High shown | Date | High | Date |
|---|---|---|---|---|
| MMTC | 120.91 | 2024-07-25 | 1,248.58 | 2010-01-18 |
| JPPOWER | 27.23 | 2025-07-14 | 141.35 | 2008-01-07 |
| SUZLON | 84.70 | 2024-09-16 | 417.44 | 2008-01-08 |
| RPOWER | 71.27 | 2025-06-11 | 281.69 | 2008-02-25 |
| NETWORK18 | 130.95 | 2024-01-11 | 511.65 | 2008-01-07 |
| EMBDL | 266.15 | 2017-08-07 | 816.30 | 2008-01-07 |
| BANKINDIA | 207.85 | 2017-11-17 | 575.75 | 2010-10-07 |
| IOB | 79.65 | 2024-02-07 | 217.10 | 2008-01-07 |
| UCOBANK | 68.40 | 2024-02-07 | 150.95 | 2010-11-22 |
| RELIGARE | 309.45 | 2024-12-20 | 674.89 | 2008-01-03 |
| HCC | 46.94 | 2024-07-31 | 96.10 | 2008-01-02 |
| RTNPOWER | 20.10 | 2024-06-03 | 39.50 | 2009-10-30 |
| UNIONBANK | 218.85 | 2026-11-20 | 417.90 | 2010-10-26 |
| RENUKA | 65.35 | 2022-10-10 | 122.43 | 2010-01-06 |
| IDBI | 116.01 | 2026-02-27 | 198.55 | 2010-11-10 |
| CENTRALBK | 120.90 | 2017-05-17 | 206.91 | 2010-11-08 |
| IDEA | 72.25 | 2017-02-23 | 122.49 | 2015-04-16 |
| DBREALTY | 245.49 | 2024-03-07 | 406.91 | 2010-03-09 |
| SAIL | 206.06 | 2026-05-27 | 287.75 | 2007-12-12 |
| JUSTDIAL | 1,354.75 | 2024-08-21 | 1,850.80 | 2014-08-05 |
| NMDC | 96.04 | 2026-06-03 | 128.30 | 2010-01-19 |
| PNB | 213.60 | 2017-10-26 | 277.08 | 2010-11-09 |
| DLF | 948.25 | 2024-04-01 | 1,207.50 | 2008-01-14 |
| INDIGOPNTS | 2,704.85 | 2021-02-09 | 3,117.15 | 2021-02-02 |
| IFCI | 102.51 | 2026-09-07 | 113.75 | 2007-12-14 |
| BAJAJHFL | 163.73 | 2024-09-20 | 181.50 | 2024-09-17 |
| GPPL | 237.93 | 2024-08-13 | 255.60 | 2015-04-01 |
| RAYMONDLSL | 2,725.55 | 2024-09-06 | 2,869.00 | 2024-09-05 |
| TATATECH | 1,250.35 | 2023-12-13 | 1,313.00 | 2023-11-30 |
| SPARC | 519.35 | 2018-01-15 | 539.98 | 2015-03-09 |
| GMRAIRPORT | 114.98 | 2026-07-07 | 119.37 | 2007-12-05 |
| RBA | 189.45 | 2020-12-23 | 194.40 | 2020-12-16 |
| CANBK | 158.93 | 2026-02-25 | 162.69 | 2010-11-09 |
| HDBFS | 849.45 | 2025-07-08 | 864.00 | 2025-07-03 |
| ARVINDFASN | 778.63 | 2019-04-02 | 786.47 | 2019-03-25 |
| INDUSTOWER | 479.20 | 2017-10-17 | 482.30 | 2015-06-22 |
| LATENTVIEW | 697.60 | 2021-11-26 | 701.90 | 2021-11-25 |

**The stock page's list of splits, bonuses, rights issues and demergers.** `data/nse_prices/actions.parquet` is refreshed once a
month (it ended on 11 December) and kept only the stocks whose closes the two-year file holds. The page said "No split, bonus, rights
issue or demerger in NSE's lists" for BOSCHLTD (split and 3:1 bonus, ex 23 Dec), CHOICEIN (1:1, 18 Dec), SBCL (2:1, 24 Dec), SMLMAH
(rights 2:7, 20 Nov) and GUJENERGY (demerger of 2 Jul, filed under GUJGASLTD), and missed CAMLINFINE's rights of 18 Dec. The page now
also reads NSE's announced list, refreshed each morning, and names an action under today's ticker. The monthly refresh keeps the
actions of every stock on the site's lists: 42 more stocks, 34 of them only on the January Ultra Nano band. Until it runs (1 to 5
January) CORDELIA, JAYKAY, PRABHA, RATNAVEER, SBC, STEELCAS and UEL still read "No split". The two-year adjusted closes are
identical with and without the added rows (541 sessions, 1,256 stocks), and so are the flagged moves.

**Quarterly results.** The reader preferred a consolidated table unless it had ended a year before. BFUTILITIE, FACT, GHCL, HATSUN,
ICICILIFE, INDIASHLTR, INDNIPPON, JAIBALAJI, MTARTECH, PITTIENG and VINCOFE had stopped consolidating, and their results to September
2026 were on the standalone page (read 27 Dec). A consolidated table now gives way once it lacks a quarter whose filing deadline has
passed, and a page short of such a quarter is read again every four weeks: the first run, 2 January, reads 12. Of the 768 published
growth figures 113 move by more than 0.05 points; the largest is the Midcap 150's median profit growth for Q2 FY27, 21.97 to 25.08%.
MAHACOAL and ORISSAMINE have no September quarter on either page.

**F&O list.** NSE's lot file has a new index contract, Nifty FPI 150 (NIFTYFPI), read as a stock: 219 names for 218. The stocks are now
taken from under their own heading. **TradingView labels:** COCKERILL, DECNGOLD, KPL, SEIL, SIKA and WELSPLSOL, Nifty 1000 members on
neither other list, had no row, so the nightly fill never asked; TradingView answers for all six. **Former members' level names:** 11
drug makers, ALFALAVAL and ABGSHIP carried labels that are not NSE's (NSE Indices, Industry Classification Structure, July 2023, codes
IN060101 and IN070204); sectors unchanged.

## 2. Clean

| Table | Checked against | Result |
|---|---|---|
| Market caps, 1,230 stocks | NSE's PR file of 24 Dec; shares against 27 Nov and 30 Oct | All equal. Of 18 share changes over 2%, 17 have their bonus, split, rights issue or allotment in NSE's lists and announcements (URBANCO: 16,02,56,410 shares placed on 19 Nov, AEGISLOG 2,89,25,619 on 16 Nov, GABRIEL 1,44,04,204 in Sep). AGIIL's 8.3% has none we found. NSE counts new shares only once they list, up to three months later |
| Splits, bonuses, 24 months | NSE's yearly list, BSE's list, NSE's close that day | 185 NSE rows (preference bonuses of SIYSIL, TVSHLTD, TVSMOTOR are not share bonuses). No ratio differs. No BSE action is missing for a stock then on NSE |
| Dividends | NSE and BSE | 2,370 dividend days, 2,317 on both; three amounts differ (AGIIL, KANSAINER, LINDEINDIA), none near 10% |
| Index closes | NSE's all-index file, total return against price | No missing or doubled session; benchmarks equal the index store. 22 indices launched in 2026 have no close on 8 Nov 2026: NSE's file for that evening leaves them out |
| NSDL's FPI flows | NSDL's archive, Feb 2016, Oct 2019, May 2024, Mar, Aug and Nov 2026 | 116 dates, equal to the paisa. The 67 sessions without a row are not in NSDL's table either for the months read |
| Holidays 2027 | NSE circular CMTR/78111 | All 19 dates |
| Results dates ahead | BSE's list of forthcoming results | 46 of 51 on both, same date |
| Lists | NSE's equity list, the index files, NSE's cap file of 30 Nov | 50, 50, 150, 250, 250 and 1,000 with one row each; the parts make the 500 and the 750. The > Rs 2,000 Cr list holds every "Listed" main-board stock of that size |
| Sectors | NSE's lists against the four-level file | One parent per level; 996 of 1,000 agree, NSE's list wins for CMPDI, INA, BUILDPRO, SUDEEPPHRM |
| Momentum health, breadth, former members | Benchmarks, NSE's closes | Months unbroken, index returns equal, no session missing |

## 3. Left as they are

- BOSCHLTD, INTERARCH and SPAL carry the ISIN from before their split in the Nifty 1000 file: NSE's own file does. Prices are read by ticker.
- MAHSCOOTER, BAJAJNIV since 8 Dec, keeps its 7 Dec market cap (Rs 14,366 Cr; 14,602 on 24 Dec) until the list of 30 December.
- PGIL's logged split of 3 Aug 2026 was a half-restated Screener history; the bonus went ex on 11 Sep. The history is whole now.
- 57 stocks of the Ultra Nano band have no TradingView label yet; the fill asks for them the night the list is written.

## 4. Not checked

Quarterly figures against the companies' own filings (13 pages read, plus NSE's review for the indices); FII/DII's daily figures at a second
source for the same measure (their direction agrees with NSDL's and with NSE's category file); the hand corrections in `notes.json`;
prices themselves, share counts before 2010 and index changes, which are other work.
