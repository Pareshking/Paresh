# What the reader asks, and what this data can answer

Prices to 24 December 2026; written 28 December. Returns leave out dividends and tax. Figures, series and script: `figures.json`, `scripts/build_figures.py`.

## 1. The reader

A person with their own savings in Indian shares, mostly in a list of 20 that a rule picks and changes once a month. They fear falling behind the index and missing a change. They judge the rule by its last two months, check too often, sell after bad weeks and read reasons into every move. They look for a minute or two, on a phone, before the market opens or after it closes; ten minutes, perhaps on a laptop, in list week. (My judgement: no reader was asked and no usage data is held.)

## 2. Their questions, in order

| Ordinary morning | Week of a new list | After a bad week | Year's end |
|---|---|---|---|
| Am I up, and against the index? | Which day do I act? | How bad was it, really? | What did I make, against the index and a deposit? |
| Must I do anything today? | What leaves, what comes in, why? | Did my shares fall more than the market? | Was it skill, luck or small companies? |
| What changed? Was it normal? | Can I buy them easily? | Is one share broken, or is everything down? | How much of the record is real? |
| Is a share I hold in trouble? | What will it cost, with tax? | What happened after weeks like this? | Stay, add or stop? |
| What is next? | Should I still follow it? | Should I sell? | What is a usual year? |

## 3. Twelve items, best first

"November list" means the 20 shares held from 2 November. **The 1 December list is not in the files**, so nothing here shows what the reader holds today.

**1. How am I doing against the index, and why?**
- *Now:* over the two live months (October, November) the rule made +3.9%, the Nifty 500 +10.5%. The rise belonged to giants: Nifty 50 +15.6%, small companies +0.8%, micro companies -4.4%, the middle share of 750 -1.0%. The list was 90% small and micro. It beat its own kind and lost to the giants. Since 30 November it has reversed: November list +4.5%, Nifty 500 -3.0%.
- *Yardstick:* in the 20 months since 2010 when the index rose 7% or more, the 50 strongest shares trailed it in 14. But a two-month gap this wide (6.6 points) is rare: 3 of 201, this one included.
- *So:* do not drop the rule because giants had a good autumn. Compare it with a small-company index too.
- *Method:* chain `record_total_market.json`; `momentum_and_broad_indices.csv`; December is the plain average of 20 adjusted closes.
- *Form:* one sentence, then a line chart of five lines from 1 October. *Changes:* daily; the record monthly.

**2. Must I do anything, and when?**
- *Now:* no. The next list is due on Friday 1 January 2027, the fifth session from 28 December.
- *Yardstick:* the last two lists replaced 7 and 9 of 20. Ten of the November list are in today's top 20; five are below 40th.
- *So:* the reader stops trading between lists and keeps that day free.
- *Method:* first session of the month (the pattern of all 11 dates) and `holidays.csv`; zero weights in `holdings_by_month.json`; `Rank`. The selling rule is not held, so do not predict who leaves: Syrma was already 103rd a month ago.
- *Form:* a date and one line. In list week it becomes a table: out, in, reason. *Changes:* monthly.

**3. What changed since I last looked, and was it normal?**
- *Now:* in four sessions to 24 December the Nifty 500 fell 1.9% and the November list 1.1%. Shares above their 50-day average went from 50% of the 500 to 36%. On 24 December, 14 of 750 closed at a one-year high and 43 at a low.
- *Yardstick:* a week this bad comes about eight times a year.
- *So:* nothing. "Normal" is the useful word.
- *Method:* store the last visit's date on the reader's device; compare closes, `breadth_daily.csv` and the list. Weekly falls since 2010 from `nifty500_nifty50_1999_on.csv`.
- *Form:* three short sentences, each ending "normal" or "unusual, once in N". *Changes:* each visit.

**4. Is a share I hold in trouble?**
- *Now:* SG Mart is the one to read about: 10th to 132nd in a month, 27% below its high, though profit doubled. Profit fell at Shreeji Shipping (-14%) and Anand Rathi Wealth (-11%); the other 18 earned more than a year ago. Founders' stakes fell by over a point in nine of 20.
- *Yardstick:* 74% of the 750 earned more than a year ago.
- *So:* read one company's news, not twenty. The rule still decides the sale.
- *Method:* series `november_list_health_check`; ranking, results, `promoter_holding.csv` (sale and dilution not separated), traded value. Only Madhya Bharat Agro trades under Rs 37 crore a day (Rs 9.7 crore).
- *Form:* table of 20, trouble first; words, not only colour. *Changes:* daily for price, quarterly for profit.

**5. Is the market dear or cheap? Is my list?**
- *Now:* the Nifty 500 costs 22.1 times yearly profit and small companies 32.3. The middle share of the November list costs 81; the middle share of the 750 costs 31.
- *Yardstick:* since April 2021 the usual figures are 23.8 and 29.0. The market was cheaper than now on 16% of days, small companies on 77%.
- *So:* "the market is cheap" is no reason to put more into this list. Expect harder falls if its profits slip.
- *Method:* NSE P/E from 1 April 2021 only (the rule changed the day before). Shares: price / last four quarters' EPS, corrected for later splits.
- *Form:* two sentences and a small line with its usual level. *Changes:* slowly; show weekly.

**6. Are profits supporting prices?**
- *Now:* yes. Since the peak of 26 September 2024 the Nifty 500 is down 3.4% while the profit behind it is up 23%, so its price fell from 28.0 to 22.1 times profit. In the September quarter the middle company's profit grew 20%.
- *Yardstick:* growth was 12% to 14% in five of the six quarters to December 2025, then about 20% in three. The share of companies growing, 74%, is the best of nine quarters.
- *So:* 27 flat months were not wasted; the reader stops calling the market a bubble or broken.
- *Method:* close / P/E for the index; median of 745 companies from `quarterly_results.csv`. Never lead with the total: one company's one-off swings it.
- *Form:* two-line chart from the peak, price and profit. *Changes:* in results season.

**7. Is a fall like this normal? Should I sell?**
- *Now:* 3.4% below the peak, for 819 days: the third-longest wait since 1999. The worst fall inside 2026 was 14.8%.
- *Yardstick:* the usual year has a fall of 14.6% somewhere in it. After weeks down 3% or more (four a year), the index was higher a year later 76% of the time; after any week, 77%.
- *So:* a bad week is no signal, to sell or to buy.
- *Method:* daily closes; Friday-to-Friday weeks since 2010; next 52 weeks (these overlap).
- *Form:* sentence; show it only after a bad week. *Changes:* rarely.

**8. Which sectors lead, and which are turning?**
- *Now:* healthcare leads: 30 points ahead of the Nifty 500 over a year, 9 over three months, 72% of its shares above their 50-day average. IT is turning up but only at the top: 7 points ahead in three months after trailing by 18 over the year, with 20% of its shares above that average. Metals are turning down: 7 ahead over the year, 17 behind in three months.
- *Yardstick:* of three leading sectors, 1.2 still led six months later; chance gives 1.1.
- *So:* do not chase the leader. The list already had 30% in healthcare, against 8% of the market's value.
- *Method:* headline indices in `sector_to_index.csv` less Nifty 500; shares by today's sector.
- *Form:* table of 18 sectors: year, three months, share rising. Seven have no one-year index figure; leave blank. *Changes:* weekly.

**9. What is coming up?**
- *Now:* TCS and HCL Technologies report on 12 January, Infosys on 13 January, HDFC Bank, ICICI Bank and Axis Bank on Saturday 16 January. 37 of the 750 have named a date, 13 of the Nifty 50 among them, none of the November list. Stylam splits on 8 January. Next holiday: Tuesday 26 January.
- *Yardstick:* a share typically moved 4% either way, against the index, in the three sessions around last season's results.
- *So:* expect jumps; do not trade ahead of them.
- *Method:* `board_meetings.csv`, `corporate_actions_log.json`, `holidays.csv`.
- *Form:* five dated lines, own shares first. *Changes:* daily.

**10. Who is buying?**
- *Now:* foreigners bought Rs 1,62,177 crore in November, the most of 131 months and over twice the next best. Domestic institutions sold Rs 57,114 crore, their most since 2021. In the last four sessions it turned: foreigners sold Rs 13,805 crore, domestic bought Rs 13,358 crore (first estimates).
- *Yardstick:* foreign buying moves with the same month (link 0.57 of 1) and says nothing about the next (-0.05).
- *So:* stop trading on flow headlines.
- *Method:* depository file moved back one session; recent file for the last days. Never add the two.
- *Form:* paired monthly bars and that sentence. *Changes:* daily; read monthly.

**11. Is it only a few shares?**
- *Now:* yes. 39% of the 500 are above their 200-day average. In October and November 22% of 750 shares beat the index.
- *Yardstick:* usually 55%; lower on 25% of days since 2010.
- *So:* do not blame your picks for the gap.
- *Method:* `above_200`, nifty500 rows. *Form:* one number beside item 1. *Changes:* weekly.

**12. How was my year, and what if I stay?**
- *Now:* Nifty 500 -0.9% in 2026; the middle share -4.7%; 44% rose. The rule shows +50.0% to November against +2.0%, but nine of those 11 months were worked out afterwards.
- *Yardstick:* the usual year is +14.7%. The 50 strongest shares beat the index in 13 of 17 years, before costs. Since 2000 the index showed a loss on 44% of days, 40% of months, 25% of one-year spans and 1% of five-year spans.
- *So:* look less often. Research calls the harm of frequent checking "myopic loss aversion" (Benartzi and Thaler, NBER paper 4369, 1993).
- *Form:* small bars, "how often you would see a loss". *Changes:* yearly.

## 4. What this data cannot answer honestly

| Question | What the page should say |
|---|---|
| **Is now a good time to put money in?** (asked most) | "We cannot tell you. After bad weeks the index was higher a year later about three times in four, the same as after any week." No green light, no score. |
| Why did it fall today? | "We do not hold news. Here is what moved." Never give a cause. |
| How much have *I* made? | Only the rule's result is known. Say so beside the figure; let the reader enter purchases, kept on their device. |
| What is left after tax and costs? | "Before tax and your costs." |
| Is this better than a deposit, gold, or inflation? | Not held. Leave it out. |
| Does the rule work? | "Two live months." Mark worked-out months differently on every chart. |
| Did results beat expectations? | No forecasts held: say "grew", never "beat". |
| Is a company in debt, or its founders' shares pledged? | Not held: "check the annual report". |

## 5. The first three

**Items 1, 2 and 3.** They answer what people open the page for, in the order they feel it: am I all right, must I act, is this normal. They fit one phone screen as three sentences. All else explains them. In a bad week item 7 joins them; in list week item 2 goes first.

This needs the current list of 20. Without it the first screen describes last month's shares.

## 6. Not checked

Nothing was compared with an outside source. I did not see the rule's text, so its buying and selling conditions are unknown. December's list result assumes the November 20 were kept; printed closes give the same +4.45%. Rebuilding November (old list for one session, then the new) gives +8.56% against the recorded +8.47%; costs may explain the rest. The 50 strongest shares stand in for the rule's history: a list of 20 swings more. Index "profit" also moves when members change; companies' own filings also show a rise (+33%, flattered, as today's members are the winners). SG Mart's founders' stake rose from 36% to 58%: unexplained. The NBER page refused my request, so I read only a search summary of the paper.
