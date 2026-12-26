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

**Proposed fix:** price a scheme as a demerger when NSE's file names the new share that way, whatever the size of the fall; read the misspelt texts; the rest as `notes.json` corrections with their sources.

**For the user to decide:** Siyaram Silk (x0.8919, a bonus in preference shares) is the only one of the 35 inside the last 12 months. `notes.json` corrects the long file only; the ranking reads Screener's closes, so whether it should be adjusted
there as well is a rule question. On 26 Dec it is not held, and is under its 50-day and 200-day averages either way (read by the Code audit session).

**Not checked:** the 2008-2009 demergers' values beyond the fall of the day; Greenply 2019 and Suven 2020, whose prices ran to the daily limit for days after the split, so the fall of one day misprices them; Arvind Fashions 2020,
whose rights terms changed after the ex-date; Kesoram 2025, also at the limit for days (its two rows are applied once, rightly); most web quotes were read as search text, not on the page.
