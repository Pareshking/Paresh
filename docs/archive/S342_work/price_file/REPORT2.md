# S342: three follow-ups on the one price file (27 Dec 2026)

Branch s342-one-file, not pushed. 053867e: `price_actions` reads an amount written with "1,000%" (MFSL). The engine fix is its own commit after it. Suite 6,833 passed, 1 skipped.

## Problems first
- Two early factors are off by over 0.5% against C/(C+D): **MFSL +1.5%, GLFL +0.6%**. The six others differ by 0.13% at most. None is on a wrong day or a wrong amount. Nothing was changed in actions.csv.
- **IONEXCHANG's prices before 2005 are 10 times too high, NOVARTIND's 1.19 times**, but no index month and no trade reads across the gap.
- MFSL's payout has no company report behind it: BSE's list starts in 2010. GESHIP, GHCL, SCI and BALAJITELE rest on two dividend tables.

## 1. The eleven rows
P is the close before, C the close of the day, both NSE's as traded.

| Company, day | Action | P | C | Now | C/(C+D) | Change |
|---|---|---|---|---|---|---|
| BALAJITELE 5 Jan 2005 | interim Rs 16 | 126.55 | 104.65 | 0.8678 | 0.8674 | -0.05% |
| GESHIP 15 Jul 2002 | final Rs 4 | 39.05 | 33.85 | 0.8947 | 0.8943 | -0.04% |
| GHCL 9 Sep 2002 | final Rs 2.50 | 19.30 | 16.25 | 0.8663 | 0.8667 | +0.04% |
| GNFC 19 Jul 2001 | final Rs 2.70 | 26.40 | 22.90 | 0.8957 | 0.8945 | -0.13% |
| GTL 26 Sep 2006 | final 20% + special 180% = Rs 20 | 164.50 | 141.10 | 0.8755 | 0.8758 | +0.04% |
| SCI 9 Oct 2003 | interim Rs 17 | 140.05 | 121.55 | 0.8777 | 0.8773 | -0.04% |
| MFSL 17 Jun 1998 | special 1,000% of Rs 10 = Rs 100 | 212.80 | 116.45 | 0.5301 | 0.5380 | +1.49% |
| GLFL 27 Aug 1997 | bonus 1:4 and Rs 4 on the old shares | 37.85 | 28.80 | 0.7155 | 0.7200 | +0.63% |

- The first six are already C/(C+D), on a C slightly different from NSE's close (for GHCL it is BSE's, 16.20). I did not find which close the others used. GNFC: BSE's ex-date is 17 July, NSE's price fell on the 19th, so the 19th is right for NSE.
- MFSL is (P-D)/P; my reader had missed its amount.
- GLFL: one old share became 1.25 shares and Rs 4, so C/(1.25C+4). Its 1998 annual report proves both: 2,17,59,214 shares became 2,71,99,017, and the dividend, Rs 870.37 lakh, is Rs 4.00 on each old share.
  https://www.bseindia.com/HIS_ANN_RPT/HISTANNR/1998/GUJARAT_LEASE_FINANCING_LTD-500174-MARCH-1998.PDF
- **APTECH, BHARATFORG, CARBORUNIV: today's factor is right.** Their payout is under a tenth and stays in the price: Rs 3 on 1,842 (0.2%), Rs 12.50 on 1,595 (0.8%), Rs 2 on 154.55 (1.3%).
  What is taken out is the bonus or split alone: 0.5, 0.2, 0.5. Carborundum's face value was Rs 2 (split of August 2004); NSE's list says 1. So the switch to C/(C+D) leaves these three alone.

## 2. The three companies without a common session
**No split, bonus or other factor falls inside any gap.** BSE traded all three throughout: no day moved over 25%, its list has no split or bonus, and the largest dividend it lists was 4.5% of the price.
The false step is an action after the first long session, taken out of the long file only.

| Company | Last early day | First long day | NSE / BSE close that day, as traded | Action after it | Early prices should be |
|---|---|---|---|---|---|
| GOODYEAR | 22 Sep 2004 | 5 Oct 2020 | 846.10 / 846.55 | none taken out | as they are |
| IONEXCHANG | 22 Sep 2004 | 22 Feb 2022 | 1,869.55 / 1,865.40 | split Rs 10 to Re 1, 12 Jun 2023 (NSE's and BSE's lists) | x 0.1 |
| NOVARTIND | 20 Apr 2005 | 5 Oct 2020 | 678.70 / 678.25 | rights 5 for 12 at Rs 860, 11 Nov 2026 (both lists) | x 0.8415 |

**Rule I propose (not built):** a company with no common session is scaled by the long file's own factor on its first session (`price_factor` in nse_long_ohlcv.parquet), times each known action inside the gap.
The gap needs a committed row a company: "none" or the factor, with its source. Without that row the build names the company and leaves it, as now. A later split then moves the early prices too.

**Does anything read across?** No. All three left the Nifty 500 (and NOVARTIND the Nifty 50 and 100) in September 2002 or May 2003 and never came back. They returned only to the Microcap 250 and
Total Market in 2021 and 2022, which have no list before 2010, so no Backtest list holds both eras. The all-time highs on the pages skip a company without a common session (`ath_loader.older_peaks`).
Not covered: BSE's list of dividends in the gap starts in 2007-2008; before that only its prices were checked.

## 3. A buy with no cash
- Test: `test_a_buy_there_was_no_cash_for_is_bought_the_next_time` (fails before, passes after). Fix: in `_fixed_buys`, a standing weight under 1e-9 is no holding.
- **On today's files 1 of the 40 runs moves:** 6-month return only, from 1999, 25.29 to 25.31 a year (equity 0.5% apart at most, same trades, same worst fall). On the new file it is the 30-holding run,
  26.41 to 26.37. With the fix both files agree on both runs to about 1e-5.
- Four more runs meet a buy of exactly 0 (15, 1, 1 and 16 times); that case was right already and does not move. The 14 default runs meet neither.
- **The live plan and the track record do use this function:** the record through `run_backtest` from the 30 Nov 2026 signal, the plan through `actions.model_plan`. No stored book in data/record_books.json or
  the track_record files has such a weight, so no published figure moves. It could only arise when the account has no cash left and a buy is due.
- `_let_winners_run` has the same `> 0` test. The record does not use it, so I left it.
- It touches the record's code path, so whether it goes in before the 5 January freeze read is for you and the user.

Files: dust0.csv, dust1.csv (the 40 runs), rep/ (the GLFL report), gap.py, look*.py, dust.py.
