# Notes, second count of the Backtest page (started 1 Jan 2027)
- page_figs.json, page.txt, page.png: page rendered from data/backtest_page.json; no faults, no NaN/undefined (only "AnAND" hits)
- Written rules read: page "The rule, in words", README table, Guide formula (log return / (std * sqrt n), z-score, extremes pulled in, cap 3), TRACK_RECORD section 5, S331 audit notes.
- Downloaded (release data-latest, public): nse_early_raw/full -> bt_work/dl. Raw pack since 2008: S/pbuild_work/in/nse_raw_pack.parquet (read only).
- Early vs long file 2008-09 overlap: 522 shares in both, 11 differ by >0.5% on a day: ERAINFRA (x5 step!), PEL 12%, DHANI 10%, TATAINVEST 10%, INDHOTEL 8%, FEL, THOMASCOOK, ZYDUSLIFE ... look at which is right.
- Plan my backtest: bt_work/panel.py (prices, members, sectors, locks), bt_work/mine.py (the account). Written BEFORE opening src/engine/owntest or backtester.
## State (saved on the lead's word, before any own head figure exists)
- HEAD FIGURES (item 1): none of my own yet. Next: bt_work/mine.py = own account, first with every share dealt in at once (page 28.5743% / -63.8955), then with locks (27.1313 / -66.6144), then December's rules (23.9 / 65.5), then tax (23.0462).
- Page figures (data/backtest_page.json, sets[], own.sets[]): January y 27.1313, tax 23.0462, since 2010 23.2984 inside the run, fall -66.6144 low 2001-09-17; index y 13.0702, fall -68.0219, tax 12.5077, with dividends 14.7 (since 2003?) / 11.7; before 2010 33.6048.
- Done: P.pkl (closes joined at end 2009), M.npy (members of each day, 499-501), sector.json (own labels), early_bars.pkl. Running: locks.py -> late_bars.pkl (raw bars since 2008 by today's ticker).
- Bands seen in the raw bars: 10/7/5% to Jun 1998; 8% Jul 1998-2001, also 12% Jan-Jun 2000 and 16% Jul 2000-2001; 2/4/5/10/20% from 2002.
- Rules as I read them: signal = month's second-last close, deal = last close; score = ln rise/(sd*sqrt n) over 1,3,6,9,12 calendar months, z-score among members, pulled in, cap 3, 10/30/30/20/10, 63 sessions at least; buy: >=80% of year's highest close (126 sessions), above 50 EMA; place counted among passers + held ones kept; sell: place>90, <80% of high, below both 200 and 50 EMA, left the index; 8 of 20 a sector; Mar+Sep all to 5%; between: cap 15%, buy = 5% of account at last reset or equal part of cash; cost a round trip 3.0% to 2000, 1.2% to Sep 2004, 1.0% to 2009, 0.3% since.
- Item 5 by reading so far: page text agrees on 27.1/13.1/66.6/68.0 in all places read; DOCS/BACKTEST_RECORD.md:26 still says 67.1% for the new page (page: 66.6).
## Item 1, FIRST OWN FIGURES (before seeing any of the site's code) - bt_work/mine.py, no limits waited for
- January rules, all dealt at once: mine 29.50% a year, fall -60.2% (17 Sep 2001); page 28.57 / -63.9. Since 2010 inside the run 25.2. 1,453 closed trades (page 1,446 with waits).
- December's rules, dealt at once: mine 27.4 / -61.9 (page with waits 23.9 / 65.5).
- Next: find the difference by setting the purchases side by side with the page's own list (buys in backtest_page.json), one cause at a time.
- Cause found: JINDLSTRIP Aug 1999 (mine bought, page not): a hole of 85 days in its prices; the written plan of 1998-2009 bars a share with a hole >30 days in the year. With that rule mine = 29.63 / -60.5 (Dec rules 26.7 / -62.9). Other first differences are the waits at limits.
- Worth of readings (mine, all at once): list of signal day +0.26; list of next month's 1st -0.03; extremes pulled in at 1/99 (mine) vs 2/98 +0.5, 5/95 0.0, none -0.3; signal = last close, same-day deal -1.5; no sector limit -0.1; failed shares at full price +0.4.
- With my own locks (K.npy from raw bars):
locks                (np.float64(28.392), np.float64(-62.185), '2001-09-17') since 2010 24.263 closed 1450 waited 33 26
locks one price      (np.float64(29.038), np.float64(-60.619), '2001-09-17') since 2010 24.507 closed 1452 waited 11 8
free                 (np.float64(29.634), np.float64(-60.462), '2001-09-17') since 2010 25.211 closed 1452 waited 0 0
locks dec            (np.float64(25.079), np.float64(-65.535), '2001-09-17') since 2010 21.064 closed 2558 waited 45 27
- The page's own places (buys[][4]) against mine, every 4th month: daily changes as logs + extremes pulled to +-3 sd, then z again, then cap 3 = 89% the same place (simple changes, 1/99: 36-53%). The Guide says "extremes pulled in and 3 the most", not how. Adopted in mine.py v2 (w3c, logs).
- A held share without a close on the signal day: mine sold it, page keeps it (APPAPER, BANARISUG Oct 2000). Written rules are silent; "a share that does not trade can't be sold" supports the page.
v2 free          (np.float64(28.527), np.float64(-63.241), '2001-09-17') since 2010 24.036 closed 1444 waited 0 0
v2 locks         (np.float64(27.266), np.float64(-64.568), '2001-09-17') since 2010 22.97 closed 1442 waited 34 26
v2 one price     (np.float64(27.84), np.float64(-63.092), '2001-09-17') since 2010 23.19 closed 1445 waited 11 7
v2 dec           (np.float64(24.261), np.float64(-66.039), '2001-09-17') since 2010 19.945 closed 2543 waited 46 26
v2 dec free      (np.float64(25.818), np.float64(-63.64), '2001-09-17') since 2010 20.877 closed 2546 waited 0 0
## ITEM 1 RESULT (v2, own account, own limits, own sectors; not one line of the site's code read)
| | page | mine | 
| January rules, waits at limits | 27.13 / -66.6 | 27.27 / -64.6 (1,422 of 1,466 purchases same share+month, 1,379 same buy and sale day) |
| dealt at once | 28.57 / -63.9 | 28.53 / -63.2 |
| only one-price days wait | 27.9 | 27.84 |
| December's rules, waits | 23.9 / -65.5 | 24.26 / -66.0 |
Left to explain: fall 2.0 points (2000-2001: which purchases wait for the money of six locked sales; sector labels differ for 58 shares; a share silent on the signal day).
v3 free                (np.float64(28.464), np.float64(-62.937), '2001-09-17') since 2010 24.036 closed 1448 waited 0 0
v3 locks               (np.float64(27.208), np.float64(-64.228), '2001-09-17') since 2010 22.97 closed 1446 waited 34 26
v3 locks early labels  (np.float64(27.35), np.float64(-64.206), '2001-09-17') since 2010 23.311 closed 1443 waited 34 26
v3 free early labels   (np.float64(28.603), np.float64(-62.919), '2001-09-17') since 2010 24.38 closed 1445 waited 0 0
v3 buy silent          (np.float64(27.208), np.float64(-64.228), '2001-09-17') since 2010 22.97 closed 1446 waited 34 26
v3 one price           (np.float64(27.773), np.float64(-62.814), '2001-09-17') since 2010 23.19 closed 1449 waited 11 7
v3 dec                 (np.float64(24.406), np.float64(-65.046), '2001-09-17') since 2010 19.975 closed 2546 waited 46 26
v3 dec free            (np.float64(25.958), np.float64(-62.649), '2001-09-17') since 2010 20.906 closed 2549 waited 0 0
v4 free                (np.float64(28.264), np.float64(-63.892), '2001-09-17') since 2010 24.036 closed 1448 waited 0 0
v4 locks               (np.float64(27.023), np.float64(-65.058), '2001-09-17') since 2010 22.97 closed 1446 waited 34 26
v4 locks early labels  (np.float64(27.164), np.float64(-65.036), '2001-09-17') since 2010 23.311 closed 1443 waited 34 26
v4 locks page labels   (np.float64(26.994), np.float64(-65.036), '2001-09-17') since 2010 23.025 closed 1445 waited 34 26
v4 free page labels    (np.float64(28.235), np.float64(-63.874), '2001-09-17') since 2010 24.092 closed 1447 waited 0 0
v4 free early labels   (np.float64(28.404), np.float64(-63.874), '2001-09-17') since 2010 24.38 closed 1445 waited 0 0
v4 buy silent          (np.float64(27.023), np.float64(-65.058), '2001-09-17') since 2010 22.97 closed 1446 waited 34 26
v4 one price           (np.float64(27.587), np.float64(-63.676), '2001-09-17') since 2010 23.19 closed 1449 waited 11 7
v4 dec                 (np.float64(24.397), np.float64(-64.908), '2001-09-17') since 2010 19.975 closed 2543 waited 46 26
v4 dec free            (np.float64(25.944), np.float64(-62.502), '2001-09-17') since 2010 20.906 closed 2546 waited 0 0
- v4 after NATIONALUM fix (my own slip) and money kept for a waiting purchase:
v4 free                (np.float64(28.264), np.float64(-63.892), '2001-09-17') since 2010 24.036 closed 1448 waited 0 0
v4 locks               (np.float64(26.888), np.float64(-65.815), '2001-09-17') since 2010 22.96 closed 1447 waited 36 26
v4 locks early labels  (np.float64(27.029), np.float64(-65.793), '2001-09-17') since 2010 23.301 closed 1444 waited 36 26
v4 locks page labels   (np.float64(26.859), np.float64(-65.793), '2001-09-17') since 2010 23.015 closed 1446 waited 36 26
v4 free page labels    (np.float64(28.235), np.float64(-63.874), '2001-09-17') since 2010 24.092 closed 1447 waited 0 0
v4 free early labels   (np.float64(28.404), np.float64(-63.874), '2001-09-17') since 2010 24.38 closed 1445 waited 0 0
v4 buy silent          (np.float64(26.888), np.float64(-65.815), '2001-09-17') since 2010 22.96 closed 1447 waited 36 26
v4 one price           (np.float64(27.542), np.float64(-63.974), '2001-09-17') since 2010 23.187 closed 1449 waited 12 7
v4 dec                 (np.float64(24.316), np.float64(-65.386), '2001-09-17') since 2010 19.963 closed 2544 waited 49 26
v4 dec free            (np.float64(25.944), np.float64(-62.502), '2001-09-17') since 2010 20.906 closed 2546 waited 0 0
- v5 (cash at hand spent in order of place, the last purchase in part; B in var8.py) and what each reading is worth:
locks                      26.904 -65.822 2001-09-17 since 2010 23.059 before 33.381 closed 1447 waited 36 26
locks, my labels           26.931 -65.85 2001-09-17 since 2010 23.004 before 33.554 closed 1448 waited 36 26
one price                  27.534 -63.955 2001-09-17 since 2010 23.261 before 34.764 closed 1448 waited 12 7
free                       28.235 -63.874 2001-09-17 since 2010 24.092 before 35.235 closed 1447 waited 0 0
dec locks                  24.503 -65.507 2001-09-17 since 2010 20.087 before 31.995 closed 2545 waited 49 25
dec free                   26.073 -62.591 2001-09-17 since 2010 20.975 before 34.782 closed 2545 waited 0 0
no cap 15%                 26.928 -66.241 2001-09-17 since 2010 23.059 before 33.448 closed 1447 waited 36 26
buy 5% of today            26.386 -65.538 2001-12-27 since 2010 23.065 before 31.951 closed 1423 waited 36 26
signal list                27.656 -65.822 2001-09-17 since 2010 24.464 before 32.996 closed 1439 waited 34 25
next list                  26.781 -65.822 2001-09-17 since 2010 23.09 before 32.989 closed 1449 waited 36 26
same-day deal              24.34 -60.673 2002-10-25 since 2010 22.441 before 27.474 closed 1476 waited 52 28
0.3% always                28.412 -61.979 2001-09-17 since 2010 23.059 before 37.572 closed 1447 waited 36 26
1/99 pulled                28.165 -63.761 2001-09-17 since 2010 24.651 before 34.063 closed 1445 waited 34 25
holes allowed              26.755 -65.817 2001-09-17 since 2010 23.059 before 32.973 closed 1448 waited 36 26
no sector limit            27.518 -65.85 2001-09-17 since 2010 24.0 before 33.423 closed 1438 waited 36 26
## ITEM 1, best own count now: Jan 26.90/-65.8 (page 27.13/-66.6), since 2010 23.06 (23.30), before 33.4 (33.6); free 28.2/-63.9 (28.57/-63.90); one price 27.5 (27.9); Dec 24.5/-65.5 (23.9/-65.5). Waits worth 1.33 (page 1.44).
Next: where the last 0.2 (Jan) and 0.6 (Dec) come from: monthly ratio mine/page (bt_work/mon.py).
- v6 FINAL own count: list of the next month start, holes counted from the year window start, one line for Tata Motors and its DVR:
locks                      26.463 -65.822 2001-09-17 since 2010 22.827 before 32.578 closed 1450 waited 36 26
locks, my labels           26.612 -65.85 2001-09-17 since 2010 22.961 before 32.75 closed 1448 waited 36 26
one price                  27.091 -63.955 2001-09-17 since 2010 23.03 before 33.949 closed 1451 waited 12 7
free                       27.819 -63.874 2001-09-17 since 2010 23.895 before 34.433 closed 1451 waited 0 0
dec locks                  24.307 -65.912 2001-09-17 since 2010 20.096 before 31.435 closed 2548 waited 49 25
dec free                   25.885 -63.05 2001-09-17 since 2010 21.027 before 34.163 closed 2548 waited 0 0
no cap 15%                 26.488 -66.241 2001-09-17 since 2010 22.827 before 32.644 closed 1450 waited 36 26
buy 5% of today            25.924 -65.538 2001-12-27 since 2010 22.668 before 31.376 closed 1428 waited 36 26
signal list                27.612 -65.822 2001-09-17 since 2010 24.632 before 32.585 closed 1437 waited 34 25
fill list                  26.586 -65.822 2001-09-17 since 2010 22.795 before 32.968 closed 1448 waited 36 26
same-day deal              23.867 -61.108 2002-10-25 since 2010 22.071 before 26.83 closed 1477 waited 52 28
0.3% always                27.972 -61.979 2001-09-17 since 2010 22.827 before 36.759 closed 1450 waited 36 26
1/99 pulled                28.043 -63.761 2001-09-17 since 2010 24.627 before 33.772 closed 1447 waited 34 25
holes allowed              26.466 -65.817 2001-09-17 since 2010 22.829 before 32.582 closed 1450 waited 36 26
no sector limit            26.915 -65.85 2001-09-17 since 2010 23.478 before 32.68 closed 1444 waited 36 26
- v7: my slip mended (EICHER, INDIAPHOTO, OENCONNECT were bought out for cash: full price, not half), FINAL:
locks                      26.787 -65.822 2001-09-17 since 2010 22.827 before 33.469 closed 1450 waited 36 26
locks, my labels           26.936 -65.85 2001-09-17 since 2010 22.961 before 33.643 closed 1448 waited 36 26
one price                  27.414 -63.955 2001-09-17 since 2010 23.03 before 34.843 closed 1451 waited 12 7
free                       28.153 -63.874 2001-09-17 since 2010 23.895 before 35.357 closed 1451 waited 0 0
dec locks                  24.544 -65.912 2001-09-17 since 2010 20.096 before 32.092 closed 2548 waited 49 25
dec free                   26.133 -63.05 2001-09-17 since 2010 21.027 before 34.855 closed 2548 waited 0 0
no cap 15%                 26.812 -66.241 2001-09-17 since 2010 22.827 before 33.536 closed 1450 waited 36 26
buy 5% of today            26.245 -65.538 2001-12-27 since 2010 22.668 before 32.256 closed 1426 waited 36 26
signal list                28.079 -65.822 2001-09-17 since 2010 24.632 before 33.859 closed 1437 waited 34 25
fill list                  26.909 -65.822 2001-09-17 since 2010 22.795 before 33.859 closed 1448 waited 36 26
same-day deal              24.301 -61.108 2002-10-25 since 2010 22.071 before 27.996 closed 1477 waited 52 28
0.3% always                28.3 -61.979 2001-09-17 since 2010 22.827 before 37.679 closed 1450 waited 36 26
1/99 pulled                28.375 -63.761 2001-09-17 since 2010 24.627 before 34.68 closed 1447 waited 34 25
holes allowed              26.79 -65.817 2001-09-17 since 2010 22.829 before 33.473 closed 1450 waited 36 26
no sector limit            27.261 -65.85 2001-09-17 since 2010 23.478 before 33.63 closed 1444 waited 36 26
- v8: list of the 1st of the next month by the calendar (page does so: GRAPHITE, HEG of 2 Apr 2018 not bought on 28 Mar 2018; WOCKPHARMA of 1 Apr 2013 bought on 28 Mar 2013), FINAL:
locks                      26.752 -65.822 2001-09-17 since 2010 22.771 before 33.469 closed 1449 waited 36 26
locks, my labels           26.779 -65.85 2001-09-17 since 2010 22.715 before 33.643 closed 1450 waited 36 26
one price                  27.379 -63.955 2001-09-17 since 2010 22.974 before 34.843 closed 1450 waited 12 7
free                       28.111 -63.874 2001-09-17 since 2010 23.828 before 35.357 closed 1450 waited 0 0
dec locks                  24.638 -65.507 2001-09-17 since 2010 20.173 before 32.216 closed 2546 waited 49 25
dec free                   26.232 -62.591 2001-09-17 since 2010 21.107 before 34.989 closed 2546 waited 0 0
no cap 15%                 26.776 -66.241 2001-09-17 since 2010 22.771 before 33.536 closed 1449 waited 36 26
buy 5% of today            26.291 -65.538 2001-12-27 since 2010 22.741 before 32.256 closed 1425 waited 36 26
signal list                28.079 -65.822 2001-09-17 since 2010 24.632 before 33.859 closed 1437 waited 34 25
fill list                  26.909 -65.822 2001-09-17 since 2010 22.795 before 33.859 closed 1448 waited 36 26
same-day deal              24.248 -61.108 2002-10-25 since 2010 21.986 before 27.996 closed 1479 waited 52 28
0.3% always                28.264 -61.979 2001-09-17 since 2010 22.771 before 37.679 closed 1449 waited 36 26
1/99 pulled                28.382 -63.761 2001-09-17 since 2010 24.638 before 34.68 closed 1447 waited 34 25
holes allowed              26.755 -65.817 2001-09-17 since 2010 22.773 before 33.473 closed 1449 waited 36 26
no sector limit            27.227 -65.85 2001-09-17 since 2010 23.425 before 33.63 closed 1444 waited 36 26
- v9: a held line of a company with two lines stays (Tata Motors Mar 2021), FINAL:
locks                      26.662 -65.822 2001-09-17 since 2010 22.63 before 33.469 closed 1451 waited 36 26
locks, my labels           26.69 -65.85 2001-09-17 since 2010 22.575 before 33.643 closed 1452 waited 36 26
one price                  27.288 -63.955 2001-09-17 since 2010 22.832 before 34.843 closed 1452 waited 12 7
free                       28.019 -63.874 2001-09-17 since 2010 23.685 before 35.357 closed 1452 waited 0 0
dec locks                  24.607 -65.507 2001-09-17 since 2010 20.125 before 32.216 closed 2547 waited 49 25
dec free                   26.201 -62.591 2001-09-17 since 2010 21.058 before 34.989 closed 2547 waited 0 0
no cap 15%                 26.686 -66.241 2001-09-17 since 2010 22.63 before 33.536 closed 1451 waited 36 26
buy 5% of today            26.202 -65.538 2001-12-27 since 2010 22.6 before 32.256 closed 1427 waited 36 26
signal list                27.994 -65.822 2001-09-17 since 2010 24.498 before 33.859 closed 1439 waited 34 25
fill list                  26.819 -65.822 2001-09-17 since 2010 22.655 before 33.859 closed 1450 waited 36 26
same-day deal              24.263 -61.108 2002-10-25 since 2010 22.011 before 27.996 closed 1478 waited 52 28
0.3% always                28.173 -61.979 2001-09-17 since 2010 22.63 before 37.679 closed 1451 waited 36 26
1/99 pulled                28.464 -63.761 2001-09-17 since 2010 24.766 before 34.68 closed 1446 waited 34 25
holes allowed              26.665 -65.817 2001-09-17 since 2010 22.632 before 33.473 closed 1451 waited 36 26
no sector limit            27.254 -65.85 2001-09-17 since 2010 23.467 before 33.63 closed 1442 waited 36 26
## ITEM 1 final: v9 in var12.txt: Jan 26.66/-65.8 (page's 27.13/-66.6) with the page's readings taken over; 1,450 of 1,466 purchases same share+month, 1,420 same both days. Free 28.0/-63.9 (28.57/-63.90). Dec 24.6/-65.5 (23.94/-65.5). Since 2010 per year gap <0.3 points to 2021; 2023-24 -7 points in all from RECLTD bought Jun not Aug 2023 (a chain after INGERRAND sold a month later) - one trade.
## ITEM 5/6 own counts (item56.txt): months' product 736.90 -> 27.1313; years' product same; years = months within .0004; 204 of 330, 20 of 36, 6 whole years index better: all agree. Index own from benchmarks.csv 13.070 / -68.022 (21 Feb 2000 - 21 Sep 2001) / since 2010 10.502: agree. Index after tax: (29.33*.997-1)*.87+1 = 25.5706 exact.
FINDING: page says "no figure with dividends starts in 1999" but same card prints index "with dividends 14.7% [since 1999]".
## ITEM 6 own: TRI file ends 24 Dec 2026: 14.69 to there, 14.68 stretched by price to 31 Dec; page 14.6793; since 2010 11.71 (page 11.7164): agree.
## ITEM 3 by reading: every number of "What to expect" stands in S386_ODDS/page_text.md and README table ("What will be printed"): agree. Checking the "why less than half" figures on data next (bt_work/odds.py).
