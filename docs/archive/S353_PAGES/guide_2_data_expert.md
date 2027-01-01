# Guide (market-data engineer, 29 Dec 2026; prices to Thu 24 Dec)

**First five seconds:** a search box and ten questions, each closed. The one he came for opens from the page he was on ("Does a high rank mean it will rise?" beside the rank).
**Does not belong:** a manual to read from top to bottom, formulas (one fold for those who ask), praise of the method, "how to profit", other people's sayings.
**When something is missing:** a word without an entry must not be a dead link; figures in answers carry their date, or go stale unseen. An answer that depends on a rule (90, 200 days) must change with the rule, on the same day.

## The ten questions, in order

| # | Question | Answer (40 words at most) | Comes from |
|---|---|---|---|
| 1 | What is this, and is it advice? | It ranks Indian shares by how strongly their prices have risen, and keeps a paper list of 20. No real money is in it. One private person runs it. He is not a registered adviser, and nothing here is advice. | Every page |
| 2 | What does "rank 4 of 750" mean? | Three of 750 shares score higher. The score looks at the rise over 1, 3, 6, 9 and 12 months; a steady rise counts for more than a jumpy one. It does not say the company is good or cheap. | Screener, share, Watchlist |
| 3 | Does a high rank mean it will rise? | No. Over 60 months, 54 of 100 shares in the top 20 beat the middle share of the list in the next month. A coin gives 50. In a usual month the worst of the 20 lost 17%. | Share, Dashboard |
| 4 | How does a share get in, and out? | In: among the 20 best that are above their 50-day average and within 20% of their year's high. Out: below its 200-day average, over 20% under that high, or no longer among the best 90 that pass. | Actions, Portfolio |
| 5 | When does the list change? | Once a month. Next: prices of Wednesday 30 December 2026, trades at the close of the 31st. In between, nothing is bought or sold, even if a share falls hard. In a usual month about 5 of 20 change. | Dashboard, Actions |
| 6 | Has it worked? | Too early to say. Recorded live, October and November 2026: +3.9%; the Nifty 500 +10.5%. Worked out afterwards: 2023 +54%, 2025 -28%. Deepest fall 41%, and almost two years to recover. After costs, before tax. | Portfolio, Backtest |
| 7 | What is a 50-day or 200-day average? | The average closing price of the last 50 or 200 trading days; recent days count more. Above it, the price has risen lately. It looks back, not ahead. Near the line, a share can cross and return within days. | Market, share |
| 8 | Why did an old price change? | One share became two, so the price halved and nobody lost anything. We halve the older prices too. Tech Mahindra, 27 November 2026: printed 1,813.90, shown as 906.95. The newest price is always the exchange's own. | Share, Data |
| 9 | When do new prices come? | Once an evening on trading days, not during the day. Each page names the day of its prices. Weekends and holidays bring none. If a trading day is missing, the page says so. | Dashboard, Data |
| 10 | What happens to what I type? | It stays in this browser, on this device. We do not receive it. Clear the browser or change phone, and it is gone: copy your list first. Your settings never change the paper lists. | Watchlist, Configuration |

## Items, best first

**1. Question 3 is the one that matters.** Own count, Nov 2021 to Nov 2026, members of each date: the 20 beat the middle share in 54%, the top 75 in 53%, the bottom 75 in 49%. In 65% of months the 20 together beat the average of all. A few large gains carry it. Misleads: leaving out the 54 and saying "strong shares tend to stay strong". Show: one row of 100 dots, 54 filled. Sure 85.

**2. Question 6 must lead with the live months,** though they are the weaker ones. January to September 2026 (+44%, against -8% for the Nifty 500) was worked out afterwards, by people who had seen part of those years. Never one joined figure. Sure 90. `record_total_market.json`, `pf_ac_step3/engine_years.md`.

**3. "Steady counts for more": show it, do not explain it.** Two real shares over six months to 24 Dec: Engineers India +31.5%, with a fall of 23% on the way; Anand Rathi Wealth +30.3%, with a fall of 9%. Strength for that window: 0.9 and 2.0. Rank: 103 and 6. Other windows differ too, so the ranks are not from this alone. Sure 95.

**4. Words, one line each, opened where they stand.**
- **Paper list:** a list we follow as if we had bought it.
- **Score:** strength over five periods, in one number.
- **Index:** the average of many shares, large ones counting more.
- **Deepest fall:** from the highest point to the lowest one after it.
- **Year's high:** highest close of the last 52 weeks.
- **Split, bonus:** one share becomes several; worth together what it was.
- **Split-off:** part of the company becomes a new share, given to holders. The old price falls; you own two things.
- **Rights issue:** holders may buy new shares below the market price.
- **Locked at the limit:** the exchange stops the price for the day; sellers may find no buyer.
- **Crore:** 10 million. **Lakh:** 100,000.
- Sure 95 on meaning; 70 that these are the ones people lack (no visit data).

**5. "Is 750 all of them?"** No. On 24 Dec the exchange's daily file had about 3,000 codes, funds included. We rank 1,155 in all, on three lists that overlap. Sure 85.

**6. "Why does your figure differ from my app?"** Three honest reasons: ours leaves out dividends; ours is the last close, not the price now; and it may count from another day. ITC, 12 months: -27.1% here, about -23.5% with its Rs 14.50 of dividends. Sure 90.

**7. "What if a share I follow vanishes?"** About 12 codes a year change their name here. TATAMOTORS became TMPV, and holders also got TMCV. The Guide needs this one answer, with a link to the Watchlist. Sure 85.

## Words to avoid
"Pick", "winner", "signal", "should", "opportunity", "safe", "proven", "exit now". Write "the paper list would sell", never "sell".

## How to show it
On a phone: ten closed questions, one open at a time, answer in one screen. Each answer ends with one link, "see it on: Portfolio". From another page, a touched word opens a small note in place, so nobody loses his spot.

## Asked, not answerable
Should I buy it? How much money do I need? Is it legal for me, what tax do I pay? (say: ask a professional). Will it work in the next fall?

## Tried and dropped
An answer with the score's formula: 40 words cannot hold it. A single "it returned X% a year": it changes by several points with the day of buying.

## Not checked
Whether readers ask these ten. The hour of the evening update. How the other pages word the same rules: they must match, above all 90 and 200-day, new from 30 December.
