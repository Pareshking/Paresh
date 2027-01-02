# Notes of helper dag (Dashboard, Actions, Guide), base 622bc18c
## Step 1: S438, the rule for selling, and "what is so now, then when it is decided" (commit 684bb1c9 and the one after)
Rule checked in src/engine/exit_watch.py (assess): a holding below the 200-day average but above the 50-day one is kept; below both it is sold. Unchanged.
Places that named "both averages": Guide 5 (leave, rules, averages fold, picture of the lines, its table), Actions 15 (91, 112, 162, 165 x2, 184, 197, 201 x2, 241, 244, 245, 268, 289, 291, all columns) + 2 in figures/actions.py, Dashboard 4 (79, 380, 399, 423).
Places "On ...'s prices ... would leave / If decided tonight": Dashboard 3 (head h-next, next line on the first screen, nextSub), Actions 3 (head), Guide 0.
Left: the words "Would leave / Would come in / would stay" inside the Actions picture and plan: names of columns of a plan that is called "Not decided yet" beside them.
Shared, not touched: lib/record.py 220, lib/stock_words.py 405 and 450 still say "both its averages, of 200 and 50 days" (Stock, Portfolio). Actions turns the sentence of record.py itself (in_order).
Tests changed because the order asks for the new sentence: test_s388_actions (why B leaves), test_s401_other_days (head of Actions). New: tests/test_s438_dashboard_actions_guide.py

## Steps 2 to 7 (commits eab8186a, c1ed881c and the last one)
S438, readings without words for what they count: Dashboard 9 (live, steps, beads, profit, leaders, price to profit, dots, fall x2, waits), Actions 6 (plan, yours, climb tip, climb rest, fall rest, since the change), Guide 6 (the year from 100, lines, cloud, sum, averages and its words). All mended.
S437: spans in words: Dashboard 1 (ways: 12 months -> 1Y), Actions 1 (All columns: in three months, in six -> table 3M, 6M), Guide 0. One date or span repeated in every row: Dashboard 1 (phone rows, "this month"), Actions 2 (phone figures of the plan "7th on 1 Dec"; next in line had two dates and no word "Place"), Guide 0. Left: between 768 and 1023 px each row of the Dashboard is a card with words beside each figure.
S439: Dashboard 0, Actions 0, Guide 2 mended (cloud began at the 4th place; ITC now called an example); left with reason: the sum starts at the 4th share, which the answer on "a place" above leads to; Ratnaveer and Vodafone Idea are dated examples.
S441: Dashboard 10 (days without a year: 7; months of foreign money; two years to November; 13 of 17 years), Actions 1 (trading limited since), Guide 1 (live since). A day says its year once it is more than ten months old.
S442: Dashboard 1, Actions 3 (Screener, watchlist, way to Portfolio on the other two lists), Guide 6. All pressed but the Dashboard one (shown only when more than 8 results dates are known: not today).
Finds mended: D2, D3, D4, D6, A1, A2, A3, A4, A5, A6, All columns touched the frame, words for an unreadable file, opened rows shut by a change of order. Not mine: D7 and D1 (theme.js). D5 left: what one chose does not stand in the address.
Tests changed: test_s415_pages (the Guide's sentence says "one-year high" now). New: tests/test_s437_s442_dashboard_actions_guide.py
