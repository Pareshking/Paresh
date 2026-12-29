# Market page: the statistician tests every claim

Four specialists wrote `work/market_*/list.md`, then `round2.md` after seeing the final Dashboard (`market_step3/dashboard_text.txt`).
Read `BRIEF.md`, the traps table (`/home/user/Paresh/docs/archive/S350_PANEL_2026-12-28/data_expert.md`, section 1) and the tables at the end of
`work/market_data_expert/list.md`. Struck items need no test.

**Your task:** compute each kept, changed or new claim again yourself, from the files, with your own code. Never copy their number, never reuse their script.

Write `work/market_statistician/verdicts.md`, one row per claim **as soon as it is decided**, the most important first:

| # | Claim, as the page may say it | Their figure | Mine | Ruling | Must be said beside it |
|---|---|---|---|---|---|

Rulings: **true**, **true if reworded** (give the wording), **not proven** (why), **false**.

For every claim check:

1. Members of the time, or today's? An index beside its middle company must use the same days and the same members.
2. How many **separate** periods stand behind "how often" and "what came after"? Under 10: say so in the wording.
3. Does it hold in both halves of the history?
4. Do two files disagree? Then rule which one the page uses, and why. Two known cases to settle: December's foreign money (same-evening file against depository file, opposite signs) and the September quarter's profit growth.
   Also fix one meaning for each of these and use it everywhere: "near the high" (the lists use 3.5%, 4% and 5%) and "foreign money" (the exchange alone, or new issues too).
5. A long line across a break in how a figure is counted (price to net worth, September 2023; dividend yield, October 2026): allowed or not.
6. Does it agree with the Dashboard's figure for the same thing and the same day?

7. "After a fall" is counted on the Dashboard's four trading days, not by calendar week.
8. A question for the Dashboard itself: its "middle share 21% below its high" may improve with nobody recovering, as highs older than a year drop out. Is that so in our history, how large is the effect, and what words would be right?

Start from the table at the end of `work/market_fund_manager/round2.md`: test its rows from the top. The first two specialists had not seen the Dashboard's folded answers: strike what those already say.

End with: what no one may write on this page; what you did not check.

Then `work/market_statistician/approved.json`: one entry per true or reworded claim: id, sentence, figures, date, files, history start, caution.

Doubles are one claim. No price website or data vendor by name. Do not touch git. Keep each command under a minute. Reply in at most twelve lines.
