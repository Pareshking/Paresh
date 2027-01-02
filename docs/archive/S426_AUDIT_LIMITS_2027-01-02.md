# S426: why the first build with the corrections passed nine audit limits

2 January 2027. The build by hand (run 53238451336, published 08:31 IST) is red at "Audit limits": nine limits of `scripts/audit_limits.py` passed. Each limit says
how far our long price file may stand from other price histories. Every new difference was named before a limit was changed.

**Answer: the corrections, and nothing else.** The references leave these split-offs, rights issues and bonuses in their closes; ours now takes them out.

## 1. Steps that only our file has: new against the audit of 26 December

"Step" is how far our level and theirs part on that day. "1 / factor" is what the correction alone must give. Where the two agree, nothing else moved.

| Share, day | References that show it | Step | 1 / factor | What it is |
|---|---|---|---|---|
| ASIANHOTNR, 7 Apr 2010 | Yahoo, source B (TejHQ 1.388) | 1.313 | 1.313 | split into three companies |
| ARVINDFASN, 17 Mar 2020 | MarketLens | 1.184 | 1.186 | rights, terms changed after the ex-date; **Yahoo and Screener take out the same** |
| DELTACORP, 29 Oct 2008 | source B, MarketLens (Yahoo 1.093) | 1.061 | 1.061 | demerger of Arrow Textiles |
| FEL, 5 Nov 2008 | eod2, MarketLens | 1.080 | 1.080 | bonus of 1 DVR share for 10 |
| GUJNRECOKE, 6 May 2010 | MarketLens, TejHQ | 1.076 | 1.076 | bonus of 1 DVR share for 10 |
| KWALITY, 15 Jun 2010 | MarketLens | 1.714 | 1.714 | bonus 5:7 to public holders; **TejHQ has our +45.9%** |
| RELMEDIA, 31 Jul 2009 | MarketLens | 1.401 | 1.401 | demerger of Reliance Media World |
| SFCL, 23 Apr 2015 | MarketLens, TejHQ | 1.057 | 1.057 | demerger of Shyam Century Ferrous |
| THOMASCOOK, 19 Dec 2008 | Yahoo, eod2, MarketLens | 1.078 | 1.078 | rights 35:100 at Rs 34.50 |
| VIYASH (SEQUENT), 6 Apr 2018 | eod2, source B, MarketLens, TejHQ | 1.096 | 1.096 | demerger of Solara |
| WELCORP, 18 Feb 2014 | all five | 1.066 | 1.066 | demerger of Welspun Enterprises |
| WELSPUNLIV, 16 Jun 2009 | Yahoo | 1.159 | 1.189 | demerger of 19 Jun and two locked days; Yahoo takes part of it out itself |
| ZEEMEDIA (ZEENEWS), 5 Oct 2017 | eod2, source B, MarketLens, TejHQ | 1.066 | 1.066 | demerger of Diligent Media |
| HFCL, 29 Jan 2010 | Yahoo | 1.063 | none | not a correction: its years before March 2011 came in with the old ticker. Ours +14.9%; **BSE's close 12.75 to 14.76, +15.8%; Yahoo stands still that day** |

The documents of each correction stand in `data/nse_prices/notes.json` and in `S331_CORRECTIONS_OLD_NEW_2026-12-27.md`.

**The two large moves** "up fake" and "up disputed" are RELMEDIA (+42.0%) and KWALITY (+45.9%), both listed as the softest values when the user said yes: RELMEDIA's split-off
share was first priced four months later, and KWALITY's bonus went to the public holders alone.

## 2. Days within 2% of each reference

| Reference | 26 Dec | 2 Jan | Fall, points | of it from the corrected shares | Largest |
|---|---|---|---|---|---|
| Yahoo | 89.15 | 88.82 | 0.33 | 0.33 | SIYSIL, GENUSPOWER, TVSHLTD |
| eod2 | 87.56 | 86.59 | 0.97 | 0.97 | SIYSIL, GENUSPOWER, SIGMAADV |
| source B | 91.37 | 90.38 | 0.99 | 0.99 | SIYSIL, GENUSPOWER, SIGMAADV |

No share outside the corrected ones lost more than five days against any of the three. One factor moves a share's whole history before it, so a correction of 2026 counts on
4,500 days.

## 3. What speaks for the corrections from outside

- **Screener's own history:** the steps where ours is the odd one fell from 260 to 240.
- On the live Screener store since January 2026: 299,891 intervals, 100.0% within 2%, no step on our side. Two on Screener's side were not named yet and are now: SIYSIL
  21 Aug 2026 (Rs 70 in preference shares, F80) and TRIVENI 23 Jul 2026 (locked days after its demerger, F93).
- Against Yahoo, SIGMAADV, TTML, ZEEMEDIA, GAYAPROJ, JISLJALEQS, FRETAIL, ARVINDFASN and EMBDL came nearer, by 11,236 share days.

## 4. New limits

up fake 1 to 2, up disputed 0 to 1; steps of ours eod2 2 to 7, MarketLens 3 to 16, source B 149 to 152, Yahoo 176 down to 175; TejHQ without a reason 21 to 27; the three
shares above to what was measured; Screener's steps of ours 265 down to 240.

## 5. A second fault of the same run

The daily history and breadth were built 11 seconds after the upload, and GitHub answered 404 for the new file: both kept the night before's, and the run said "breadth
unchanged". Now the job waits until the address gives a file of the size just published, and breadth that could not be counted ends the run red.

**Not checked:** a count limit lets one new break take the place of an old one unseen; the limits by name are only on the live Screener store. The values of RELMEDIA,
ASIANHOTNR, KIRLOSBROS and PAISALO rest on first prices months after the ex-date, by the user's rule of 26 December.
