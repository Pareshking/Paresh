# Notes of helper dag (Dashboard, Actions, Guide), base 622bc18c
## Step 1: S438, the rule for selling, and "what is so now, then when it is decided" (commit 684bb1c9 and the one after)
Rule checked in src/engine/exit_watch.py (assess): a holding below the 200-day average but above the 50-day one is kept; below both it is sold. Unchanged.
Places that named "both averages": Guide 5 (leave, rules, averages fold, picture of the lines, its table), Actions 15 (91, 112, 162, 165 x2, 184, 197, 201 x2, 241, 244, 245, 268, 289, 291, all columns) + 2 in figures/actions.py, Dashboard 4 (79, 380, 399, 423).
Places "On ...'s prices ... would leave / If decided tonight": Dashboard 3 (head h-next, next line on the first screen, nextSub), Actions 3 (head), Guide 0.
Left: the words "Would leave / Would come in / would stay" inside the Actions picture and plan: names of columns of a plan that is called "Not decided yet" beside them.
Shared, not touched: lib/record.py 220, lib/stock_words.py 405 and 450 still say "both its averages, of 200 and 50 days" (Stock, Portfolio). Actions turns the sentence of record.py itself (in_order).
Tests changed because the order asks for the new sentence: test_s388_actions (why B leaves), test_s401_other_days (head of Actions). New: tests/test_s438_dashboard_actions_guide.py
