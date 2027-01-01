# Backtest, step 1: what today's page holds (29 December 2026)

Read in the code of `main` on 29 December (`src/ui/views/backtest_view.py`, `backtest_rules_view.py`), not on the live site. It renews
[the list of 28 November](../S238/C_portfolio_backtest.md), rows B0 to B19.
The experts do not get it before step 5. Each number is a row of the user's before-and-after list.
"You asked": the row of [BACKTEST_REQUIREMENTS](../../BACKTEST_REQUIREMENTS.md). Items are for the run the page opens on, unless said.

**Against the older list, row by row.** Every section is still there. Gone or changed:
- the "Source:" lines under charts are gone (B5c; the user's rule);
- the page opens on other rules since 25 December: keep to rank 90 and sell below the 200D EMA, so the top of the page reads differently (B1, B3, B4); the old rules are a choice in section 10, and "Sell later" is no longer a name on the page;
- trust table (B9a): the index before February 2012 reads "Checked", so the heading counts two checks not made, not three;
- added: a second row of trade tiles and the rebalance periods (B10a, B12; restored 28 November), "Never buy" (B2), more error messages (B14), and "Not investment advice" under every page;
- year and cost rows are still line bars; the preview of 28 November ([PAGE_INVENTORY](../../PAGE_INVENTORY.md)) is not on the page.

## A. On the page today (70 items)

| # | Item | You asked | Goes back to |
|---|---|---|---|
| 1 | Top bar: brand link, page links or menu, the "Prices · closes of" pill; a "Late:" line when the night's update failed; a line naming stocks that cannot be ranked | | today |
| 2 | Market strip: the index against its 200-day average, its level, stocks, above the 50-day average, "Near 52W high" (label to be corrected on 7 January) | | today |
| 3 | **"What was tested"**, first, above the title: universe, months, holdings, keep rank, when it rebalances, days skipped, score, buy rules, sell rule, the six-monthly reset, caps per share and sector, cost. Longer when a setting adds one (all-time high, never buy, sell rules, weighting, weights, floor, before-2010 choices) | 3 | |
| 4 | A note under it when the run sells by the rule to December 2026, pointing to section 10 | 4 | |
| 5 | **Change the test**, folded; stays open or shut for the session; one form, nothing runs until Apply. Controls carry a "?" help line | 4 | |
| 6 | Window: Universe (Nifty 50, 100, 500 (default), Midcap 150, Smallcap 250, Microcap 250, Total Market); start and end month slider (opens January 2010 to the last full month); minimum traded value, ₹ Cr (0 = off, or Configuration's) | 4 | July 1999 |
| 7 | "Before 2010": price a failed share is sold at (50%), smallest share of all trading in millionths (0), costs of the time (on) | 4 | July 1999 |
| 8 | Portfolio: holdings 20 (1 to 100); keep while rank within 90 (to 750); rebalance every 21 trading days (1 to 252); weighting Equal weight or Inverse volatility | 4 | |
| 9 | Rebalance rule: six-monthly reset (default) or monthly reset; cut back above 15%; trading cost 30 bps | 4 | |
| 10 | Rules, two columns "To buy" and "To keep holding": EMA 50 and 200 sessions; within 20% of the 52-week high (keep: blank); all-time high (blank); years before it applies (3); never buy from: No rule, Nifty 50, Nifty 100. A caption sends to Configuration | 4 | |
| 11 | Score: Sharpe (default) or plain return; sessions left out (0); five weights 1M to 12M (.10, .30, .30, .20, .10); a caution on choosing after seeing; Apply | 4 | |
| 12 | A note when another portfolio system is chosen: it does not change these runs | | |
| 13 | While computing: "Running the backtest…"; a queue message, one wording for your own earlier run, one for another reader's | | |
| 14 | Kicker "Backtest"; headline: "Since January 2010, this rule made X% a year, against a gain of Y% for the Nifty 500, before tax." Verdict in colour. Under 12 months: the total instead | 1 | 2010 |
| 15 | Lede: whose rules, universe as it stood each month, dates, NSE's closes, cost, price returns both sides, "not a forecast", the selling rule was picked on this history | 2 | |
| 16 | Fold **"How to read this page"**: Max drawdown, Sharpe, Turnover, Basis point, Rolling period, Review day | 39 | |
| 17 | When needed: the start moved to where a universe's list begins; "Warning:" these settings differ from the live rules | 5 | |
| 18 | **1 · Ahead of the Nifty 500**: heading "ahead by N points a year; ahead in N of M months"; a reading note (as under all ten) | 6, 38 | 2010 |
| 19 | Four tiles: a year compounded; lead in pts a year; ₹100 became; months ahead of the index, with % and months up. The index beside; also the Nifty 500 on another universe | 6, 7 | 2010 |
| 20 | Chart: growth of ₹100 on a log scale, rule and index, weekly; below, distance under own peak, daily. Touch: pointer, tap or arrow keys give date and every value in the headings; no period buttons | 8 | 2010 |
| 21 | "What it is, how to read it" (folded on a phone) | 8 | |
| 22 | Fold "Show the table": total return, a year, before costs, volatility, Sharpe ± one standard error, Sortino, turnover a month; rule and index | 13 | 2010 |
| 23 | Note "Price returns, both sides": which dividends count, the index's yield, how much the lead shrinks against dividends | 10 | Feb 2012 |
| 24 | Note: a year is over calendar time, N years; what pts means | 9 | |
| 25 | Note "Why the Nifty 500 and not Nifty Total Market" (another universe: why its own index; a line when its closes start late or cannot be read) | 11 | |
| 26 | Note "The two halves": lead a month before and after the midpoint; the median month | 12 | 2010 |
| 27 | **2 · Falls from a peak**: heading says how far below the peak now and whether the deepest fall was made back | 14 | 2010 |
| 28 | Four tiles: below its peak now; Max DD (both with the index); days below the peak; recovered, or "Not yet" and the rise needed | 14 | 2010 |
| 29 | Table "Deepest drawdowns": three of the rule, two of the index: fall, peak, low, back at the peak, days below | 15 | 2010 |
| 30 | Note: how a fall is measured; names `metrics.drawdown` | | |
| 31 | **3 · Year by year**: heading: ahead in N of M whole years, the worst year, the part year | 16 | 2010 |
| 32 | One row a year: line bar of the lead (step said, "Each line is 2.5 pts" or as fits), the rule, the index, other indices (universe's own, Total Market from 2022), lead. Touch, hover or Tab on a row: lead, rule, index above | 16, 17 | 2010 |
| 33 | Note: the zero line; first fill; Total Market from 2022; the month in progress, in words | 16, 28 | |
| 34 | Fold "Show the table · month by month": per year This rule, index, Lead; Jan to Dec, Year; note on "–" | 18 | 2010 |
| 35 | **4 · What the result depends on**: heading: what tax costs the lead; costs or the rebalance rule, which matters more. Other settings: "tested for the default run only" | 19 | |
| 36 | Line bars, a year: As tested, Monthly reset, Costs 60 bps, Costs 100 bps, After tax, Nifty 500, Nifty 500 after tax; second column "From 1 Mar 2012"; dashed line at the index. Touch on a row reads it out | 19, 20 | 2010, 2012 |
| 37 | Note: re-run weekly (date), tax rates, a line when the tests end earlier than the page, what the 2012 column is | 19, 20 | |
| 38 | Table "Against what you could buy", a year and Max DD: since Momentum 30 went live (rule, that index, Nifty 500); since Total Market went live (the rule on both universes, both indices) | 21 | Aug 2020, Oct 2021 |
| 39 | Note: nearest index a fund tracks, price only; the windows are short | 21 | |
| 40 | **5 · Can it be trusted**: heading built from the statuses (handled, soft spots, checks not made) | 22 | |
| 41 | Table Check, What this run shows, Status: Survivorship, Look-ahead, Stocks that stopped trading, Cash, Costs, Tax, Rules chosen after looking, Sector cap, The index before Feb 2012, A second source. A run before 2010 adds Prices before 2010 | 22, 23, 24 | run |
| 42 | **6 · Trades**: heading: trades closed, share won, gains against losses (or "No trade closed") | 25 | 2010 |
| 43 | Five tiles: trades closed (still held), won, median holding, median trade (mean), gains over losses | 25 | 2010 |
| 44 | Four tiles: average win, average loss, best trade, worst trade (with stock) | 33 | 2010 |
| 45 | Note: the detail is below; the live record's trades are on Portfolio (link) | 27 | |
| 46 | **Download** button: rules and every trade, ZIP of 2 CSV files; a caption if it cannot be built | 26 | run |
| 47 | Fold "Show the table · every trade, the rebalance log and the periods". Trades view; chips All, Winners, Losers, Open: stock, signal and buy date, price, rank when bought, signal and sell date, price, return, days, why it closed; note: before costs | 26 | 2010 |
| 48 | Second view, Rebalance lines; chips All, Buy, Sell, Hold: month, action, stock, price, weight, why | 26 | 2010 |
| 49 | Rebalance periods: heading "beat the Nifty 500 in N of M"; from and to fill, rule, Nifty 500, lead, turnover, costs, buys, sells, holdings; scrolls; note | 33 | 2010 |
| 50 | **7 · Was each sale right**: heading: right N% of the time; what the sold and the bought made next month | 34 | 2010 |
| 51 | Table by every combination of sell rules broken (under 5 sales share a row; "All sales"): sales, share, its own trade; next month and next 3 months: right, stock sold, bought instead, index | 34 | 2010 |
| 52 | Notes: what each rule means; how measured, costs not counted; chance or not; sales too close to the end | 34 | |
| 53 | Table "Five each way": most wrong and most right sales: stock and rules, buy and sell dates and prices, returns, price a month later, names bought instead; note on adjusted prices | 34 | 2010 |
| 54 | **8 · Rolling returns**: heading: the worst 12 months; share of 3-year periods that made money | 35 | 2010 |
| 55 | Table for 12 months, 3 and 5 years (count, how many do not overlap): median, worst, best, made money, ahead; rule and index | 35 | 2010 |
| 56 | Note: when each worst period ended; periods overlap, not odds | 35 | |
| 57 | Chart "Return over the 12 months to each month's end", rule and index, line at 0. Touch and arrow keys give date and both; no buttons | 35 | 2010 |
| 58 | "What it is, how to read it" and fold "Show the table" (every month end) | 35 | 2010 |
| 59 | **9 · On another day of the month**: heading: the range a year over five review days; table: the site's day, 4, 8, 12, 16 sessions earlier, average, lowest, highest; this rule and the rule to December 2026. Other settings: default run only | 36 | 2010 |
| 60 | Note: dates, luck of the calendar, on how many days it beat the old rule, date of the weekly run | 36 | |
| 61 | **10 · Compare with another rule**: heading asks; a line for each rule the page cannot run, with why; box "Rule to set beside this run", none chosen: the rule to December 2026, 30 holdings and the other practice books | 37 | |
| 62 | After a choice (only this section reruns): heading with its yearly figure and the gap; a caution on rules found on this history | 37 | run |
| 63 | Chart: ₹100 for this rule, the other and the index, with falls; touch as item 20 | 37 | run |
| 64 | Side by side: a year, both halves, Max DD, best and worst year, rolling 12M and 3 years ahead, turnover, trades, won, average loss; beside it each year with the other's lead | 37 | run |
| 65 | Note: how it differs, rolling shares, same list, days, cost and caps | 37 | |
| 66 | Foot: "Data to" last full month, long price file; prices to; indices to. Says so, date in red if late, when on the backup copy | 29 | |
| 67 | "Not investment advice." and its paragraph | | |
| 68 | Cannot run: no long price file; no completed month; no list for the universe or none in the window; Nifty 500 closes missing; too little history; never-buy list too short for the window; nothing could be bought | | |
| 69 | Parts missing, each said in a line: prices or traded value before 2010; floor off; Total Market, comparison or dividend yield unread; weekly tests not yet run (sections 4, 9); nothing sold (7); too short (8); no comparison (10) | 19, 36 | |
| 70 | Phone: nothing is dropped. The trust table stacks, its column heads hidden; line bars go under their name; sales tables keep the first column while scrolling; trade tables scroll sideways | 32 | |

## B. Arriving from other pages (3, all need work)

Rows headed Backtest in [PAGE_MOVES](../../PAGE_MOVES.md). "There today" is its statement; the last column is what this reading found.

| From | # | What arrives | There today | Seen here |
|---|---|---|---|---|
| Dashboard | new | "When have strong shares led?" | No | Not on the page. Its [engine check](dashboard_engine_check.md) is about holding cash after weak months; section 10 says the page cannot run a book that keeps cash |
| Portfolio | 34 | Which rule closed each trade | Not checked | Partly: items 51 and 47, but of the replay, not of the model book's trades; 51 names every rule broken, 47 only the first |
| Portfolio | new | "What if January's list had been left alone?" | No | Not on the page |

The new Dashboard also links here: "How the rule was tested, on Backtest".

## C. What January changes by itself

- Once the weekly long file holds a January session, December 2026 is the last full month: items 3, 14, 19, 27 to 29, 43, 55 and 66 move.
- Section 3: 2026 counts as a whole year and its "to Nov" sentence goes; the sentence "January so far" sits under the chart; from February the heading names "2027, to Jan".
- Items 36 to 39 and 59 come from a stored weekly file: until the next Sunday run they can end earlier than the page, and say so.
- "From the January 2027 book" starts to be true of real money; the page itself stays a replay.
- The strip's label changes on 7 January (item 2).

## D. Seen while reading (for step 5, no decision taken)

- **Said many times:** the yearly figure (items 14, 19, 22, 36, 38, 59, 64); the deepest fall (27, 28, 29, 38, 64); "chosen on this history flatters" (15, 11, 17, 41, 62, and "a result worth trusting" in 59).
- **One fall, many names:** "Max DD", "max drawdown", "drawdown", "fall", "below its peak". The requirements' naming table still says "Largest fall from a peak".
- **Two monthly counts:** months ahead (19, calendar months) and periods beaten (49, fill to fill). Item 49 and item 33's month in progress use the Nifty 500 even when the universe has its own benchmark.
- **One rule, many names:** "this rule", "the live rules", "the record's rules", "As tested", "the site's own day". The practice records are "shadow books" (41), a "shadow book" or "practice record" (form), "the book" (10).
- Item 11 says the 30-holding settings are "not offered here as advice"; item 61 offers "30 holdings" to compare.
- In item 36 "As tested" can be below "Monthly reset" (stored file of 26 December: 24.6% against 25.2%), whose sub-line calls it "the record's rule to Oct 2026".
- **Colours:** the gain colour also means "Checked" and "Buy"; the loss colour also "Sell" and every fall; amber means warning, late, "Not yet", soft spot and check not made.
- "Share" is a column of percentages of sales (51) while shares are stocks; "Price" heads two columns in 53.
- Internal words: `metrics.drawdown`, "long file", "fill", "signal". "Rs 1.25 lakh" where the site writes ₹.
- Words a reader may not know: EMA, "200D", bps, pts, Sharpe, Sortino, standard error, volatility, turnover, survivorship, look-ahead, point in time, median, inverse volatility, millionths, LTCG, STCG, review day.
- The headline does not say the sell rule; the tested line does, and the lede only that it was picked on this history.
- No "On this page" links, though there are ten numbered sections; the trades and download sit between sections 6 and 7.
- Requirement row 19 still says a 0 to 20% scale; the code fits the scale to the figures.
- For the builder: the default page is stored; the first visit after a change pays the full run.

## F. Approved already, comes in whatever the design

The user approved the content on 28 December (S343, all 42 requests, and S349); the eight steps decide how it looks and in what order, not whether it comes.
The list is on the Backtest branch (`docs/archive/S343_BACKTEST_OPTIONS_2026-12-27.md`): 19 settings, 11 results, 12 more items saved by the user, 5 offered; from another public app the ideas 43 to 50, to be discussed.
Most that touches a reader: after-tax result for any settings; no trade in a share locked at its limit (on by default); rule sets at one click; the odds of luck for the chosen settings; the count of all rules tried; before and after 2020; which sizes earned it;
each sale's rule and what the share did 1 to 3 months later. Items above that S343 widens: 6 to 11 (settings), 22, 26, 36, 50, 55, 59, 61.

## E. Not checked

The page was not run: today's wording, phone width, night colours and touch were not seen; figures here are from the stored weekly file. Other universes, older and custom runs were read only in part. The download was not opened. Item 48 gets no counts for its bar strip; what that draws was not seen. Section F was added by the coordinator from the list itself.
