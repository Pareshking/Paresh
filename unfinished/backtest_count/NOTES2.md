# Second look at the Backtest page, version 41336728 (1 Jan 2027). My files: bt_work/v2/
## 1 (first part)
- TRIED own program rerun (v2/fin2.py = fin.py; it already let a limit purchase wait for its money since v4, so the site's mend brings the page to mine, nothing to change):
  | | page 41336728 | page 991e25ac | mine |
  | Jan a year / fall | 27.17 / -66.0 | 27.13 / -66.6 | 27.08 / -65.8 |
  | Jan since 2010 | 23.23 | 23.30 | 23.21 |
  | Jan after tax | 23.08 | 23.05 | 23.17 |
  | Dec | 23.92 / -65.3 | 23.94/-65.5 | 24.16 / -65.3 |
  | Dec since 2010 | 19.70 | 19.77 | 19.73 |
  | Dec after tax | 19.55 | 19.56 | 19.90 |
  | free | 28.57/-63.9 | same | 28.45/-63.8 |
  | one price only | 27.84/-64.0 | 27.89 | 27.71/-63.9 |
- json old v new: v2/jd.py. Trades etc. moved with it.
- TRIED: engine at 41336728 on the helper's files gives 27.1718/23.0823/-66.0178 (waits 25 sales, 36 purchases, 21 money, 6 "no money", 4 not made) = page json. Dec 23.9244/19.5465/-65.2903.
## 3 first: v2/lost.py (mend on/off in memory): SUZLON asked 28 Jan 2022 now BOUGHT 2 Feb 2022 (4.32%), sold 28 Feb 2022; before: "no money" 1 Feb. But still 6 "no money": new one ASHIMASYN (asked 30 Mar 2000, 7 Apr 2000) — RELIANCE got the money (5.67% on 6 Apr instead of 1.84% on 3 Apr). The other five old ones are unchanged: JAYSREETEA 2008-08-01, RCOM 2013-07-31, VTL 2015-08-31, TORNTPHARM 2015-09-30, RAYMOND 2023-02-28 (money of a sale that never came before the next review).
## 2 reading: live page (src/ui/views/backtest_view.py:73-87 rebalance_rule_kwargs) gives buy_size=.05 whatever top_n, stock_cap=.05 (config.py:221): 30 shares -> new buys between resets 5% each, not 3.3%; 10 shares -> at a reset 5% each = HALF IN CASH. Own test: buy_size = part (settings.py:266), share_cap=max(part,.05).
## 2 TRIED (v2/livepage.py: run_backtest with the live page's own keywords on the same panel, no waits, to 30 Nov 2026)
- 20 shares: live page = own test, 28.642/-63.8955 both.
- 30 shares (place 135): LIVE PAGE 28.163/-61.58, since 2010 24.88; OWN TEST 28.289/-58.81, 24.71. Reason: between two returns to equal parts the live page buys 5% (buy_size .05, backtest_view.py:86), own test 3.3% (settings.py buy_size=part). Own test with buys=.05 = live page to the digit.
- 10 shares (place 45): LIVE 15.46/-46.19 (5% a share at most, half the money stays cash), OWN 26.64/-68.69 (10% each). Live with "most in one stock 10%" set in Configuration: 20.78/-59.9 (buys still 5%).
- Own test with waits at 41336728 beside mine (v2/m30.py, mine5.py = helper's program + page's 40%-of-money, no site code):
  | 30 shares | 27.17/-60.9, 2010 23.96 | mine 27.13/-61.1, 23.96 |
  | 10 shares | 24.59/-69.5, 18.87 | 24.80/-69.9, 18.72 |
  | place 60, no average for selling | 26.40/-67.7, 23.44 | 26.47/-67.3, 23.48 |
  | place 60, no average at all | 25.73/-67.9, 22.51 | 25.87/-68.3, 22.52 |
  | live page's way at 30, no waits | 28.16/-61.6 | 28.00/-61.1 |
  | live page's way at 10, no waits | 15.46/-46.2 | 15.44/-46.2 |
## 3 TRIED: fuzz (v2/fuzz.py, 180 made-up runs, spells at limits, 15 settings): cash never below nought, never more than asked, no share bought twice by the mend, no order lives past the next review (so "for ever" = until next review; 53 sessions with reviews 6/12 months).
- OLD FLAW, not from the mend: a purchase made in part (rest waits for a stuck sale's money), sold by a STOP, then the rest of its own order buys it again before the next review: real data 1~stop_10: NIITLTD bought 31 Jul 2015, stop 13 Aug, bought again 25 Aug 2015 (4.01%). account.py orders(): no look at self.barred.
- mend on real data (v2/harm.txt): before/after for 12 settings.
## 4 TRIED: app of p6b on 8597 (v2/up.sh, NEW_LOOK=on by environment), page whole in 4.8 s. scripts/newlook_check.mjs backtest: 102 folds opened at 390 and 1280; 320/390/768/1280 light+dark, away and Back: "no fault" (out/check.txt).
- who answers 400: read in Streamlit's code: app/static/... gives 400 (not 404) when the file's real path lies outside static/ (a symlink), component_file_utils.build_safe_abspath; also PUT _stcore/upload_file with a dead session. Own test travels by the websocket, never HTTP (own_test.py mount/answer).
- own test by hand in the browser (v2/own.cjs) 1280: 30 shares, Apply, result in ~1-2 s: 27.2/23.2/-60.9, address ?test=1~shares_30, page behind unchanged; "Back to live rules" ok; address opened anew: sheet opens "A test from a link, not run yet"; menu away to Market and Back ok. No 4xx but the two /_stcore 404s.
- 390 px by hand: same, ok. STRESS (v2/stress.cjs: 22 loads broken off, 6 changes of page, 9 odd addresses; 2,714 answers): 200 x2654, 404 x58 (all /_stcore asked under the page's address, Streamlit's own), 301 for /backtest/, one 400: the address //backtest. So 400 comes only from (a) an address with two slashes: whole page reads "Bad Request"; (b) a file in static/ that is a link to outside (tried: 400; a missing file is 404). NOT the own test (websocket), not fonts/files of the page.
## 1 second part (v2/figs2.py): page's years = months = head; 204/330, 20/36, 6 index years, by-market table, 29.5/24.9, 33.8/23.2, 26.4/29.4 all follow from the new months. OWN: 204, 20, waits 36+26 (36+25), sold 1447 (1446), won 697 (698), middle -0.8, lost>20 159 (159), orders 106 a year; lead since end 2021 8.66 (8.74), since 28 Jun 2024 1.41 (1.49). OPEN: mean winner own 45.9%, page 50.8%.
## 5 TRIED
- "42 of these 61 waits also traded at other prices": raw NSE/BSE bars (v2/raw61.py): 42 high<>low, 19 one price; all 36 purchases closed at the day's high, 25 sales at its low. AGREE.
- "8.7 points since 2022, only 1.5 since July 2024": own account 8.66 and 1.41 -> 8.7/1.4. AGREE (my 1.4).
- dividends of 10% or more: since 2010 3 of 3 (JAGRAN 2026, PTC 2026, FMGOETZE 2026) taken out of the price, 73 between 5 and 10% none (v2/divs.py; the two "misses" were my double count). 
- waits without new best lead July 2024 - Oct 2026 = 27 months: weekly lead best 5 Jul 2024 (25.0x), next best 9 Oct 2026: AGREE.
- mean winner 51%: rests on one trade, UNITECH Nov 2004 +4,966% (own 1,287%: sold a place earlier) = 7 of the 51 points.
- FOUND small, old: "682 different shares were bought in all" (page.js:158, F.diff = len(codes), build script :600): the page's own list of purchases holds 681; the 682nd is Dabur Pharma (FKONCO), chosen 27 Jun 2008, got no money (sector full), never bought; shown as "bought instead" for 10 shares sold on 30 Jun 2008.
## FOUND (new, heavy): own test with "Money from a sale: Buys the next share at once" + a stop or trail takes MINUTES: 1~stop_5~next_on and 1~trail_10~next_on 11% after 40 s (v2/slow.txt); without `next` 5 s. Cause (profile, v2/prof.txt): account.py next_shares -> readings -> panel.average works out the 50- and 200-day lines of all 1,502 shares over all years anew for EACH evening with a sale, 0.28 s a time (panel.py:232-240). The test holds the site's compute gate meanwhile (own_test.py docstring: "while a test runs, a page waits"). Measuring in browser next.
## SLOW TESTS, second round (coordinator: next_on+stop is mended in d40e6dd8 = copy p6a). TRIED with the mended panel.py (v2/times2.py; ta/tc/td.out; cpu seconds, load 6-8)
- next_on + stop/trail/daily now: stop_10 13, stop_5 19, trail_10 26, trail_v2.5 10, daily_all 30, daily_avg 10. Same trades as before the mend on 5 settings (v2/same.py: md5 equal).
- STILL MINUTES, not reached by the mend: (a) next_on + `value` (company's worth): 7% done after 70 s cpu -> panel.company_value works out the whole table of companies' values anew each evening (files.py:92 caps=own_test_tables.company_values); (b) next_on + `base`: 15% after 65 s -> panel.rested has its own ewm(200) + ffill over all shares and years.
- Over 30 s: review_d1 71 s cpu (85 wall; in the browser 130 s wall with "Usually about 6 seconds"), review_d2 36; daily_all+rsikeep_60+next 66; stop_1+trail_1+daily_all+next 76.
- MEMORY: review_d1 takes ~790 MB more than the monthly run (1,645 v 860 MB); the app's own peak in the browser 1,914 MB (1,025 before), site's guard line 1,800, container ~2.7 GB (src/core/memory.py:257-260).
- browser, before the mend: stop_10+next 278 s (machine loaded); a second reader's Sectors/Market page came after 4 s both times.
- rest of the list (cpu s): daily_all+rsikeep_40+next 35, +everkeep_10 61, +keephigh_10 42; 200 shares+place 750+stop_5+next 41; review_d1+traded+wild+mintrade: 82 s of preparing, stopped; review_d3 25; all others under 30. (The n50 line in tc.out is void: wrong list's panel.)
- A stop by the reader is heeded only between two batches of 12 reviews and not while a daily review is being prepared (beat: account.py:785): read.
- While I measured, p6a's owner mended both (uncommitted there at my last look): base+stop_5+next 15 s, value+stop_10+next 11 s. TRIED. Left over 30 s: review_d1, review_d2, daily_all+next with more selling rules.
- CLEANED UP: app on 8597 stopped, no browser left, p6b clean at 41336728, file server 8803 untouched.
