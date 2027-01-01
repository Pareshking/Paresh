# The page of one share: what its numbers can say in a minute (data scientist)

Closes to 24 December 2026. Written as checked; code in `code/` (s5.py, s6.py, s7.py, locks.py). The same three shares throughout: **Sai Life Sciences** (6th of the 1,155 ranked, 4th of the 750), **ITC** (262nd of the 750), **Ratnaveer Precision** (90th of the 405 smaller companies).
Past counts use each date's members, Nifty 500 since 2010 (203 checks, 16 separate years) or Total Market since 2021.

## 1. "It is stuck at its lower limit and I cannot sell. What usually comes next?" (Ratnaveer; shown only when it is so)
**Answer.** Ratnaveer closed at 514.55 on 21 December, then 411.65, 329.35, 296.45: -42% in three sessions. On the 22nd it still traded over a range (Rs 156 crore); on the 23rd and 24th there was one price all day, the lowest allowed, and Rs 22 and 7 crore changed hands.
I counted every share on the exchange since 2016 with a second such locked day in a row (usual trading over Rs 3 crore a day): **422 cases, 222 shares, in 110 different months.**

| From that close | One in ten worse than | Middle | One in ten better than | Higher in |
|---|---|---|---|---|
| Next session | -5% | -5% | +5% | 18 of 100 |
| 1 month | -47% | **-14%** | +16% | 28 |
| 3 months | -59% | -21% | +25% | 24 |
| 1 year | -79% | -32% | +74% | 25 |

63 of 100 were locked again the next day. The middle case traded freely again after 2 sessions, one in five after 5 or more, one in twenty after 15. From that first free day it still lost 13% over three months in the middle case.
Of the 41 that had already lost over 25% in three days, as Ratnaveer has: a month later -36% in the middle, higher in 19 of 100 (only 33 months).
**What is normal.** Any share of similar trading on any day: a month later 0%, higher in 51 of 100; a year later +4%, higher in 54. The weakness holds in 2016 to 2020 and in 2021 to 2026 alike (28 of 100 higher after a month, both times).
**Does not tell.** Why it fell (no news in our files), or which case this is. One in ten made 74% or more in the year.
**How to show.** A banner at the top, on such a day only: "Stuck at its lowest allowed price: the close is not a price you could have sold at", then "of 422 such shares since 2016, 63 of 100 were stuck again the next day; 28 of 100 stood higher a month later." No advice. Daily while it lasts and for the first free week.
**Sure: 87.** Raw daily prices; splits taken out by cutting moves over 25%; shares that left the exchange drop out of the later rows, which flatters them.

## 2. "Is that its own doing, or the market's?"
**Answer.** Almost wholly their own, all three.

| Year to 24 Dec 2026 | The share | Market (Total Market index) | Its sector, middle share | Days' moves explained by the market |
|---|---|---|---|---|
| Sai Life | +150% | 0% | healthcare +27% | 11% |
| ITC | -27% | 0% | everyday goods -6% | 18% |
| Ratnaveer | +94% (still, after the fall) | 0% | capital goods +15% (my stand-in) | 8% |

Last month: Sai Life +24% (sector +5%), ITC -2% (sector -3%), Ratnaveer -27% (sector -1%).
**What is normal.** The market explains 19% of a usual share's daily moves (one in ten under 7%, one in ten over 39%). "It fell because the market fell" is therefore wrong for four fifths of what a share does; adding its sector gives only a few points more.
**Does not tell.** What the own part is: results, news, one large seller.
**How to show.** Three bars for one chosen period (month, half-year, year): share, sector, market. Under them one of three sentences: "mostly its own", "with its sector", "with the market". Daily.
**Sure: 92.** Prices, sector labels of today.

## 3. "It is 27% under its high and down 27% in a year. Is it recovering?" (ITC: figures that will move by themselves)
**Answer.** Watch the calendar, not the share. ITC's one-year high is the close of 24 December 2025, exactly a year ago, and it dropped 9.7% on 1 January 2026. If its price does **not move at all**:

| ITC at 296.50 | Today | In one month | In two | In three |
|---|---|---|---|---|
| Under its one-year high | 27% | **11%** | 8% | 6% |
| Return over 12 months | -27% | **-7%** | -8% | +2% |

It will pass the "within 20% of the high" filter in January without rising. Sai Life stays at 0% (its high is today); Ratnaveer stays at 42% under for a year, since its high is of 21 December.
**What is normal.** Of 3,067 times since 2021 that a share came back inside 20% of its high within a month, in **one of four its price had risen less than 5%**: the old high had simply dropped out of the window.
**Does not tell.** Whether it recovers for real.
**How to show.** Under the figure, only when it applies: "The high is from 24 December 2025. In a month it drops out; at today's price it would then be 11% under." In the price picture mark the day a year ago. Daily, on few shares.
**Sure: 95.** Adjusted closes. Nobody else will tell the reader this; it belongs near the top for such a share.

## 4. "What became of shares like it?"
**Answer.** Nearly everything, and the range hardly differs from any share's. One year on, Nifty 500 members since 2010:

| | One in ten below | Middle | One in ten above | Higher | Lost 30% or more |
|---|---|---|---|---|---|
| Like Sai Life: top 25 by score, lively, up over 75% (1,038 cases, 345 shares) | -33% | +9% | +96% | 59 of 100 | 12 |
| Like ITC: heavily traded, calmest fifth, down 15 to 40% (312 cases, 62 shares) | -19% | +14% | +63% | 70 | **3** |
| Any share | -38% | +4% | +77% | 55 | 15 |

Ratnaveer: see item 1; no list of past members exists for shares its size.
**What is normal.** Being strong lifted the middle by about 5 points, being calm cut the bad end. The range between good and bad year stays 80 to 130 points wide.
**Does not tell.** Which end this one meets. The cases crowd in some years: 16 separate years.
**How to show.** One bar from bad to good with the middle marked, the same bar for "any share" below it. No arrow, no single number, never the word forecast. Yearly.
**Sure: 78.** The groups are my choice, made once and not adjusted; on the Total Market since 2021 the first is lower (middle +7%, any share +7%). s6.py.

## 5. "It moved 12% today. Is that much?"
**Answer.** Measure it by the share's own ordinary day (half a year): Sai Life 2.4%, ITC 1.5%, Ratnaveer 4.5%. A usual share: 2.1%. Sai Life's +12% on 6 November (results) was five ordinary days in one; ITC's -9.7% on 1 January was its largest since March 2020.
For a month: about 4.6 ordinary days, so Sai Life 11%, ITC 7%, Ratnaveer 21% up or down. That width held the next month in 72 of 100 cases, double the width in 94.
**What is normal.** A day over four times the ordinary comes in 6 of 1,000 share-days, three times as often upward as downward. The month after, such shares **trailed** the average: -1.3 points after a jump, -2.3 after a drop (61 months, t -3.6 and -5.0).
**Does not tell.** Why it moved.
**How to show.** "Today +0.9%: an ordinary day for it", in words; on a large day the multiple. A band "where it usually is a month on" is honest only with its 7 in 10 beside it. Daily.
**Sure: 85.** Total Market since November 2021. Ratnaveer's figure is young: its ordinary day will soon be larger.

## 6. "How deep can it fall?"
**Answer.** ITC: 57% from July 2017 to March 2020, back only in September 2022, more than five years. Ratnaveer: 52% from November 2024 to May 2025, back in August 2026; now 42% again. **Sai Life: 19%** in January 2026, which says nothing: it has traded for two years only.
**What is normal.** Of 371 shares with seven years of prices, the middle one fell 49% at worst in its first two years and 59% in the five after. 24 shares had stayed within 25% in their first two years, as Sai Life has: their later worst fall was 54% in the middle. 98 of 100 fell over 30% at some time.
Of today's 750, 45 of 100 had their highest close more than two years ago, 11 of 100 more than five.
**Does not tell.** When.
**How to show.** The "below its high" line under the price, with one mark: the usual worst fall of such shares. For a young share the sentence "Traded for two years only; most shares fall by half at some time." Daily line, yearly sentence.
**Sure: 88.** Shares that died early are missing from the 371, so the truth is worse. s7.py.

## 7. "Its price multiple and profit: what is that worth?"
**Answer.** Price in times of a year's profit: Sai Life 127, Ratnaveer 33, ITC 19 (middle of the 750: 30).
Profit over four quarters: Sai Life 286 to 375 crore (+31%, while the price rose 150%), Ratnaveer 52 to 76 (+46%). **ITC 35,351 to 19,226 crore: -46%, and that is false.** The March 2025 quarter held a one-off of about Rs 15,000 crore from splitting off its hotels; without it the profit fell by about 7%.
**What is normal.** A quarter that makes over half of a year's profit is the sign of such a case.
**Does not tell.** Whether a price is right. "Cheap" and "dear" are not in our data.
**How to show.** Eight small bars of quarterly profit, the odd one hatched and named; growth left blank where one is in the sum. After each result.
**Sure: 88.** Profit before minorities' share for all three; Ratnaveer reports for the company alone, not the group. quarterly_results.csv.

## 8. "It is up 150%. Could I have had that?"
**Answer.** Only by holding through every day. Without its five best days of the year Sai Life made +77%, Ratnaveer +8% instead of +93%, ITC -42% instead of -27%.
**What is normal.** So with all: the shares that rose over 50% this year made +93% in the middle, without their five best days +25%.
**Does not tell.** The five worst days, left out, would flatter as much. It is about waiting for the "right day", nothing else.
**How to show.** The five best days as dots on the price line, one sentence on touch. Daily.
**Sure: 92.**

## 9. "How has its place changed, and does it matter?"
**Answer.** Month ends: Sai Life 151 in December 2025, 241 in January, about 100 to April, 33 in July, 18 in October, **4** now. ITC 408, then 692 to 749 from January to September, 530 in October, **262** now. Ratnaveer 90 of 405, after 8th a month and 22nd three months ago: the score still holds last year's rise, so a share that cannot be sold stands in the upper quarter. The place must carry the note of item 1.
**What is normal.** ITC's zone moves 20 to 25 places in one session, 88 to 107 in twenty: from 749 to 262 is real, from 300 to 262 would not be. Sai Life's 2 a session. A place says nothing about the next year for a middle share (kept order after a year: 0.07 to 0.10).
**Does not tell.** Part of ITC's climb is its January fall leaving the shorter periods (item 3).
**How to show.** A line of month ends, highest place on top, with a band as wide as the usual wobble. Daily.
**Sure: 90.**

## 10. "It is at a record. Since when is our record?"
**Answer.** Sai Life closed at its highest ever on 24 December, at 2,250.60; ever means since 18 December 2024. ITC's highest close is 26 September 2024: 480.5 or 490.0 depending on how the split-off of its hotels in 2025 is taken out of old prices; two of our own files differ. Ratnaveer's: 21 December, 514.55, since September 2023.
**What is normal.** Our table of highs knows nothing before 2017; for at least 38 of the 750 it is too low.
**Does not tell.** Intraday highs: these are closes.
**How to show.** "Highest close since it was listed in December 2024", always with the start. Daily.
**Sure: 90.**

---

## When a figure is missing or the share is too young (once, for the whole page)
- **Say why, in the place of the figure, never a dash alone:** "traded for 7 months: no 12-month return" / "made a loss: no price in times of profit" / "results of the September quarter not filed with us" / "not in the 750 on that date" / "split up in the period: not comparable".
- **Under 12 months of prices:** the score uses 3 or 4 of its 5 periods (17 of the 750): print the place in brackets, "on 3 of 5 periods". No worst fall, no "usual day" under three months.
- **Under two years:** no "how deep can it fall" from its own past; use the sentence in item 6.
- **Outside the 750** (Ratnaveer): place among the 405 smaller ones, never the 750 scale beside it; no "shares like it".
- **On a locked day:** the close is shown pale and is not used for "what is it worth". All distances carry the note.

## A reader would ask, our data cannot answer
- Why did it fall (or rise)? No news in any file; for Ratnaveer this is the only question that counts.
- Who is selling; are the promoters' shares pledged? Only the promoters' share by quarter is held.
- Debt, cash, orders, customers.
- When does it trade freely again?
- What should I do?

## Ideas that failed
- **"It moves with ..." (closest companion).** Market taken out, Sai Life goes with Laurus (0.26), ITC with Godfrey Phillips (0.34). But the best companion of the first half-year was the best again in the second for only 14 of 100 shares, and its link fell from 0.42 to 0.18. Show the sector, not a twin.
- **Results-day forecasts:** moves on results days (middle): Sai Life 4.6% (8 days), ITC 1.6% (31), Ratnaveer 5.3% (5). True, but the count is too small for two of three. A sentence at most.
- **A single "how sure" mark per share:** it only said how old the share is.
- **"Shares like it" for small companies:** no members of past dates, so no honest group.

## Not checked
- Ratnaveer against real peers; its sector name comes from another list ("Non-Energy Minerals"), I used capital goods.
- The locked cases by reason (fraud, results, pledged shares sold), and shares delisted while locked.
- ITC's one-off to the rupee: taken from "other income" of that quarter (Rs 15,391 crore against about 700 usually).
- Item 5's "trailed after a large day" on the Nifty 500 before 2021.
