# Watchlist, Data, Guide: third repair, after the page's own experts (S371, check 3)

The four experts have seen the finished pages: `expert_{quant,investor,data_expert,teacher}.md`, in this folder. What stands here is decided; where I say nothing else, print the expert's own words. Read their files for the reasons and the cases. **What is not named here stays as it is.** First save the present pages as `tmp/r2/`.

## All pages
A. **One meaning of "stuck"** (checked by the coordinator against the raw prices): a share is **stuck** on a day it had **one price all day, at its lower limit** (high = low = close). A share that only *closed* at its limit but moved during the day is **"at its limit"**. So Ratnaveer, Hubtown and Agi Infra: closed at the limit on 22 December, stuck on the 23rd and 24th: "stuck, 2 days". Marsons: "at its limit, 3 days", never stuck (₹102 Cr changed hands). Reliance Infrastructure: "at its limit, 12 days", one price on 7 of them. Yellow tag for both; the sentence "Not a price you can count on" only for stuck; for the other: "It closed at its lowest price allowed three days running; it could be sold on the way." Word in the Guide: "Stuck: one price all day, the lowest allowed. Not: worth that price." The Screener and the stock page use the same meaning.
B. "your app showed −94%" becomes "your app **may have shown** −94%"; "will show" becomes "may show". Everywhere.
C. **The answer for a share without a place** (data expert, Data 1; the closes are in the files named there), the same words on Watchlist and Data:
 - ranked in the Nifty 1000 only (54): its close and "85th of the Nifty 1000";
 - not ranked, traded on the 24th (1,437): its close, "Not ranked here";
 - no trade that day (31): "no trade on 24 December. Last close ₹…, 28 August.";
 - renamed (Bajaj Nivesh, and 194 old codes of unranked shares from `symbolchange.csv`): "TAJGVK is now Krishna GVK: …";
 - split in two (HEG as Tata Motors);
 - really unknown (1): "Anjali LabTech is listed; we hold no close for it." A right is not a share: out of the search.
 Two names of one share cannot both stand on a list. Price and week's change stand in the Watchlist's row where we hold them; no place, no dot where the change is not known.

## Watchlist
1. **Marks (quant):** 10% times the square root of the weeks away: 1 week 10, 2 weeks 14, 3 weeks 17, a month 21, two months 29, a quarter 36; in between by the same rule, rounded. Beyond a quarter no mark: name the largest move.
2. **The headline states a fact, never an all-clear:** "None of your 4 moved 18% since 2 December." and under it "The most: Tanla, −18.9%" where one did, the headline names it. A week: "None of your 5 moved 10% this week. The most: …". "The other six moved less than 10%."
3. **The lines of our paper list** never read as a stop price: "It leaves our paper list if it closes below ₹438 on a check day; that is 14% lower." Past it: "It stands below its line of ₹412: at the check on 30 December it leaves our paper list."
4. Money traded: always in crore (`data_watchlist.py` line 85); a check that no day of any share is over 50 times its usual day without being looked at.
5. **Splits of the last year** from the log that reaches 28 December, not the older file: Bosch, Choice, Shivalik, Avenues AI. Note beside the name while it is under a month old: "1 became 20"; "now Bajaj Nivesh". The sentence "none of yours changed its number of shares" only where a list stands and it is true. Check: every changed day on Data stands here too.
6. **New state `?state=unchecked`:** on the evening of a split not checked yet: "1 became 20 today. Its change is counted when the split is checked."; no −94% anywhere, not in the headline.
7. Opened row of a share with a split-off within a year: "A part was split off on 30 April and is not counted here. You may own it too." Vedanta: "Its four new companies are not counted."
8. "eMudhra: 2 days at its limit." · "The calendar knows no dividend dates after 11 December." · "44.3% below its 200-day average."
9. The dark part: heading "With ten shares, about half of all weeks are quiet."

10. **Pasting a list (teacher, 1): the first thing a newcomer does.** Before the search: drop Ltd, Limited, -EQ, NSE:, .NS, BSE codes, quantities and prices, and the usual headings of a statement (Avg, Total, Qty, LTP, P&L, Invested, Current, Name, Symbol, Stock, Instrument). A whole name or code is added; half a name is **asked, never added**: "“Total”: do you mean Total Transport Systems?" Try at least 40 pasted lists as three brokers' files would give them (invented figures), in both orders of columns; count the wrong shares added: 0.
11. "On the paper list of smaller companies", "Your list works on every page", the test explained once with its link, Tata Motors' open circles ("Open: not answered yet"), "in 2020 only 30 of 100" (count it again): teacher 3 to 6.

## Data
1. As C.
2. **Three faults, not four:** the one on profit per share is out of the headline and the list, because the Screener corrects it; recount: 143 touched, 1,012 without a known fault. Under Older days: "Our file of profits knows no split since 25 November. The Screener corrects it." Every sentence with "four" changes, on all three pages.
3. "Three faults, not mended yet."
4. The table of shares at their limit: columns "Days at its limit" (3, 3, 3, …) and "Days at one price" (2, 2, 2, 0, 0, 7).
5. "Ten of the last eleven splits of our companies"; "nine of these twelve are ranked".
7. `unchecked`: the table below must agree with the headline (teacher, 1); his 2 to 5 as written. The search box over the full width, its buttons under it, its hint never cut, at every width.
6. "about 50 of them over 3%": count it again from the notices; print what you find.

## Guide
1. **"How far can it fall?"** Wait: the statistician words it, the user decides. Leave "37%" until told.
2. "Does it move to cash?": "Not by choice. If too few pass, places stay empty: at the end of October 2008 nine tenths of the money lay in cash in a replay, at the end of March 2020 about half." (two runs agree: the quant's and the Backtest's month-end lists, 89% and 47%; Nifty 500)
3. "When does the test sell?": "Never just to make room for a better one."
4. "Can I always sell at the price shown?": "After a day at one price, about one in three did not close at its limit the next day. If it still moved that day, two in three." (counted by the coordinator on the 1,155 since April 2016: 32 and 68 of 100; since November 2021: 36 and 69). The figure 66 stands for all days at the limit together, on Market.
5. "Of the 0.3%, about 0.22% goes to the state and the exchange." · "At ₹38 the company would be worth about 12 times what it was then." (count it again) · "Between 51 and 59 by months; in 3 of 10 months fewer than half did." · three lists: "1,209 shares are ranked: 54 of the Nifty 1000 stand in neither other list."
6. "'87 times its profit'": say whether a split since 25 November is in it, as the Screener does it.

7. "Is this advice? Should I buy these?": the "No" goes. "It is not advice, for or against." and the rest as the teacher writes it.
8. Teacher 4 to 7 as written; among the eighteen words the test, the Nifty Total Market and the close must stand (say what goes for them, if anything).

## Not now (they go to the vote, check 5)
"Every year?" (53, 54, 55, 50, 59 of 100 by year) · "Not only yours" (several shares at their limit on the same days) · "If a trade cost 1% instead of 0.3%, 2 to 3 points a year less" · the dividends of the share one checks · leaving out "Can I have the figures?", "One at random", the squares.

## Checks before you hand back
All of `src/all_checks.sh` on the final build, with the new ones: the groups of C each with three shares, on both pages; the state `unchecked`; Bosch, Choice, Shivalik, Vedanta, Bajaj Nivesh, HEG, MTNL, Tanla and Raymond with `?visit=2026-12-02`; no "four faults" left; jump and press 0 on all three. Copy the texts of all states once more and read them as a stranger. Notes: by number, what is done, what differs and why.
