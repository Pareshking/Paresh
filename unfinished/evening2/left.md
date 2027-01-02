# Notes: S331 and S334 closed or named (branch b6/x_left), begun 2 Jan 2027 evening
## S331-1 MBECL (read 2 Jan)
- Store: last print 14 Feb 2025 (3.08), next 1 Sep 2026 (223.65): gap 564 days. `price_source.drop_before_relisting` (S264 X00-013, in main since 4 Dec, the user's yes of 7 Dec) drops all before. So the chart and every return begin 1 Sep 2026. To measure: rank with and without the division on a copy.
- Left: highest close. nse_index_rebuild/highs_to_2026.csv + data/highest_close.json row MBECL says 503.85 (5 Oct 2026), closes since 2006-10-06, whole=1, sure=1 = "certain". NSE printed 379.75 on 27 Apr 2010, before 0.01172 new for 1 old: 32,402 in today's shares. SWANDEF, PIRAMALFIN, HEXT count from the relisting. DOLPHIN the same as MBECL (since 2008-01).
## S331-2 Volume spike after a demerger (script left_vol.py)
- Who reads the label: old Screener filter/column "Volume spike", new Screener `busy`. No rank, list or book. Rupees traded stay right (price x volume).
- 15 Nov 2025 to 1 Jan 2027, ranked shares, demergers and rights with a price step over 1%: 20 events; 9 had at least one wrong label in the 20 sessions after; 38 share-days wrong: 19 spikes not named, 22 "Low" that were not low (VEDL 10 days, HEGAM 10, VERANDA 4, TRIVENI 4, EVONILE 2, STALLION 2, GUJENERGY 2, TIL 2, GENESYS 1, VHLTD 1). On 1 Jan 2027: none wrong.
## S331-4 renames: both rows ARE in data/reference/nse/symbolchange.csv: NOVARTIND,EVONILE since the sync of 5 Nov 2026 (3479ef27), MAHSCOOTER,BAJAJNIV since 8 Dec (68f6afd0). auto_renames joins both (nse_list+isin); long file has both codes with the same closes. F99's line of 27 Dec was wrong the day it was written. CLOSED.
## S331-3 carried companies (left_carried.py): 21 cases 2023-2026; closes while NSE carried them: ODIGMA 64, all others 5 to 21 (<63 = MIN_OBSERVATIONS, not ranked). ODIGMA reached 63 on 7 Mar 2025, NSE took it out 10 Mar; no month end between. Before 2026 = before the first frozen month.
- Ranked with/without ODIGMA (left_odigma.py), our long file + its NSE closes: 7 and 10 Mar 2025 nothing moves; 28 Feb 2025 (56 closes) two shares of the first 20 change places (750 and 500): past-rank code scores a share with one or two periods, though the page does not. So "ranks not expected to move" (F99) is not quite true for the Backtest: only ODIGMA, only 31 Jan and 28 Feb 2025. To test: trades of the Backtest.
## S334 (read 2 Jan)
- 5: own test on Backtest has `shares` p1..p50 = per cent of the list (auto = 4% of it), `mintrade` m.. = rupees of every 10 lakh dealt that year (median 60 days) or crore, `value` in crore of the day, `traded` = leave out the most traded part. CLOSED, run to prove.
- 6: 165 changes with verdicts (neighbours of every number), said "tried about ten thousand", K of 100 for the reader's nth try, 1000+1000+500 random. Missing: J.vote.t5 (best of the 2,003 sets of 24 Dec by luck alone), null in data/backtest_page.json: NAMED.
- 7: `daily`, `stop`, `trail`, `next` (sale between reviews, money buys at once), `idle` interest, fold with cash by month. CLOSED, run to prove.
- Runs (left_own.py, to 31 Dec 2026, Nifty 500, gap in points a year before tax against the January rules / ahead in K of 100 reshuffled pasts): shares_p4 = today's 20 (same); p8 (40 shares) -1.4/20; mintrade_m300 -2.5/13; traded_20 +2.2/84; daily_all -3.7/4 (15.5% in cash); + idle_6.5 -2.5/13; daily_all~next_on -3.4/11 (3.3% cash); stop_15~trail_25~next_on -1.7/16; list_mid150~shares_p4 +2.1/71. Each 1 to 26 s. So gaps 5 and 7 run.
## S331-5/6 counts (left_counts.py)
- Who reads counts before 2010: only the own test's setting "Company value" (off unless chosen) through own_test_tables.company_values. Of the rule's 642 purchases before 2010 none falls in an open item's span; of the doubtful ones only SAKHTISUG (2008-09-01 and 2009-10-30). Today's rule reads no count.
- BSE's old annual reports can be fetched from here (200): try the eight doubtful counts on paper.
- Annual reports opened 2 Jan (bseindia.com/HIS_ANN_RPT/HISTANNR/YEAR/NAME-CODE-MARCH-YEAR.PDF; the API list answers 403, the files 200):
  JKLAKSHMI 2006: 5,52,84,624 paid up, reduced to 4,97,56,162 by the scheme (demerger): table right. SKUMARSYNF 2009: +80,42,860 on 30 Sep 2008 = 22,33,91,438 (right); NSE's 21,53,48,578 of 5 Jan 2010 is the listed part only; +1,31,22,400 on 1/2 Apr 2009 = 23,65,13,838. UTTAMSTL 2008/2009: 11,39,73,443 on 31 Mar 2008 AND 2009: the notice's 10,93,37,360 of 28 Apr 2008 is the listed part.
- SETTLED 2 Jan, all eight doubtful counts (reports opened at bseindia.com/HIS_ANN_RPT/HISTANNR; commit "the eight doubtful counts"):
  SMARTLINK 2001-02: yes, 24% low: the public issue (1,429,750) was left out from its listing on 11 Apr 2001 to March 2002. 6,000,970 x 5 = 30,004,850. Put right (by arithmetic: its report of 2002 is not at BSE under the names tried).
  LGBBROSLTD: 56,58,000 shares held by its own trust cancelled, court order 12 Nov 2007 (report 2008). Day put right.
  MROTEK: bought back 17,55,554 by 17 Oct 2007 and 3,01,372 by 24 Feb 2010 (reports 2008, 2009, 2010). Days put right.
  DCHL: bought back 26,54,761 between 12 Aug 2009 and 25 Jan 2010 (report 2010); the count held is right.
  JKLAKSHMI, SKUMARSYNF, UTTAMSTL: see above. SAKHTISUG: report of Dec 2009: 34,60,569 issued in the year = 3,48,33,635: the count held is right.
  Who reads them: own_test_tables.company_values (setting "Company value"). Stock page reads the counts of companies still priced (MROTEK).
- MBECL measured (left_mbecl.py): store copy with the old closes / 0.01172: from_screener's prices and volumes equal cell for cell, so place 456 of 468 both ways.
- Carried companies in the Backtest (left_trades.py): all put in, today's rules on n500 and n750: whole result the same. DALMIASUG x0.9991 (left_trades_dal.py): the same.
- Open counts bounded (left_value.py): 4 own tests by company value, each open change on first / last day, and counts before today's commit: no figure changes; counts x3 do differ.
- Volume label by rupees (left_vol2.py): changes 3.8% of labels, 41 on 1 Jan: no way out.
- Finish line: UNIONBANK 417.90 (26 Oct 2010, "counted") on the ranking of 1 Jan through with_highs; HATSUN Sep 2026 in screener_quarters.csv; DALMIASUG the one demerger left; EXPLEOSOL waits with S375.
- Doc: docs/archive/S331_S334_CLOSED_2027-01-03.md.

## New text for the two rows of docs/TODO.md (account A holds the file)

| S331 | Backtest history before 2010; the live files' faults (user, 26 Dec 2026) | A Saturday build has `demergers_not_taken_out` empty but for DALMIASUG (0.09%, named on the Data page); EXPLEOSOL named in the ranking's payouts; UNIONBANK's high 417.90; HATSUN shows Sep 2026 | [~] All items [closed or named](archive/S331_S334_CLOSED_2027-01-03.md), 2 Jan. UNIONBANK and HATSUN right; counts of five companies put right; MBECL's and DOLPHIN's highest close counted from their return. Left: EXPLEOSOL, which waits with S375 for the user's yes |
| S334 | Backtest page from July 1999 (user, 26 Dec 2026) | A run from Jul 1999 opens on the live site | [~] #899 merged, files on R2. Gaps 5 to 7 are on the new page ([checked](archive/S331_S334_CLOSED_2027-01-03.md), 2 Jan), but for one sentence on luck (the 2,003 sets of 24 Dec run once, some hours). Left: seen on the live site after the new pages open |
