# S349: shares locked at a price limit. Results, 28 Dec 2026

[The plan and its marks](S349_PRICE_LIMIT_PLAN_2026-12-28.md) were written first. January rule unless said; before tax; average of five review
days; "site's day" is the site's own. **Our tests have been slightly too kind: they traded shares that could not be traded.**

| A year | Purchases / sales locked, of 100 | Trade anyway | Wait, locked at the close | Wait, locked all day | Site's day: anyway / close |
|---|---|---|---|---|---|
| Nifty 500, Jul 1999 on | 2.4 / 1.6 | 27.8% | 26.7% | 27.3% | 28.6 / 27.1% |
| - to 2009 / from 2010 | | 32.1 / 24.2% | 30.5 / 23.4% | 31.8 / 23.6% | |
| 750, Nov 2021 on | 1.4 / 0.8 | 24.7% | 24.2% | 24.3% | 23.8 / 23.7% |
| Nifty 1000, Mar 2024 on | 6.0 / 4.2 | 18.4% | 16.0% | 16.8% | 20.1 / 15.7% |
| Ultra Nano, Mar 2024 on | 7.8 / 4.4 | 27.6% | 24.9% | 26.6% | 23.9 / 22.5% |

After tax the Nifty 500 goes from 23.6 to 22.7%; its worst fall from 64.7 to 66.0%. Before tax December's rule loses 1.1 there, Best mix 0.8.
Nifty 1000 and Ultra Nano: under three years, lists before October 2026 rebuilt by market cap, 0.3% cost. **Too short for a verdict.**

## The marks
- **Mark 1, met.** 92 days since 2020 against NSE's own band files: 96.6% of locks found are real (99.8% at Rs 20 and over, 94.0% under it),
  99.9% of real ones are found; "locked all day" 100%. A day's file holds the bands of the **next** session: all 69 shares whose band changed say so.
- **Mark 2, met: on by default (user, 28 Dec: "yes, wait on locked shares by default").** In every run checked no trade was made at a locked price (the fee's own small
  trims apart), cash never went below zero, and the accounts add up to 0.03%. With the rule off, results equal the old ones to 14 places.
- **Mark 3: no decision changes.** The January rule's lead over December's and over Best mix keeps its sign in both periods on both long lists
  (when buying the next in rank, which was not chosen, its small lead over Best mix before 2010 turns from +0.8 to -0.5).
- **Wait, or buy the next in rank?** Next is not ahead in both halves on either list: waiting stays.

## What it looks like (Nifty 500, site's day)
25 of 1,449 sales waited, 6.6 sessions on average, price 17.7% lower by then; 35 of 1,467 purchases, 2.6 sessions, 9.4% dearer.
22 more purchases waited for money from a stuck sale. The average is made by a few: Castex 31 Jul to 8 Oct 2015, Rs 176.70 to 18.95 (-89%);
Gitanjali 28 Jun to 7 Aug 2013 (-74%); Adani Total Gas 31 Jan to 1 Mar 2023 (-66%); STC India, a purchase, 31 Oct to 19 Nov 2007 (+71%).
BSE's prices give the same moves for Castex, Gitanjali and STC; its daily file shows Adani Total Gas falling the same way.
BSE closed at the day's extreme, at a band, on 236 of 263 days checked; some of the rest were purchases waiting for money, not locked.

## Bands in older years
Read from where locked closes pile up: 7, 8 and 10% to mid-1998; 8, then 10, 12 and 16% to mid-2001; 4, 5, 8, 10, 16 and 20% to 2002; 2, 5, 10 and 20% since.
The full daily list starts between 24 Dec 2019 and 1 Jan 2020, but NSE's band **changes** by day (`eq_band_changes_<date>.csv`) go back to 2008 at least
(found by the coordinating session). Checked on 89 days of 2008 to 2019, for the three sessions each side of a change: 123 locks found, 91.1% real
(95.6% at Rs 20 and over), all the real ones found. Four of the 11 misses were one price all day, a sign of a second change the sample does not
hold, so 91% is a low estimate. It is a small sample of shares whose band had just changed. **Before 2008 nothing official was read.**

## Not checked
Whether a buyer or a place in the queue could be had: daily prices cannot show it. Shares sold on BSE while locked on NSE. Penny shares under Rs 20
are the weakest part (94%). 455 member-days of 164,601 on the Nifty 500 have no high or low, nearly all 1999 to 2003: treated as not locked.
Ultra Nano's prices for 543 names outside the one price file were adjusted from the daily files without NSE's yearly action lists.

## For the build (S343, after 5 January)
The site's engine needs one small table: share, day, locked low or high, all day or at the close, built with the long price file from the same bars.
Read by the Backtest page only. The live record, its books and the ranks do not use it; whether the record should is the user's question.
Runs: 3 rules x 4 ways x 4 lists = 48, beside 12 with the rule off. Scripts: `S349_work/`.
