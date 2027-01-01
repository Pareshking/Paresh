# Portfolio and Actions: test every claim before anything is drawn

Four specialists wrote `work/pf_*/list.md` (Portfolio) and `work/pf_*/actions_list.md` (Actions), then `round2.md` after seeing the final Dashboard. The merged tables are at the end of `work/pf_fund_manager/one_table.md`: test their rows from the top. Struck items need no test.

**Your task:** compute each kept, changed or new claim again yourself, from the files, with your own code. Never copy their number, never reuse their script. Files: `portfolio_step2/BRIEF.md` and `actions_step2/BRIEF.md` list them; traps: `portfolio_step2/traps.md`, `data/portfolios/facts.md`.

Write `verdicts.md`, one row per claim **as soon as it is decided**, the most important first:

| # | Claim, as the page may say it | Their figure | Mine | Ruling | Must be said beside it |
|---|---|---|---|---|---|

Rulings: **true**, **true if reworded** (give the wording), **not proven** (why), **false**.

For every claim check:

1. **Record, worked-out months, replay.** January to September 2026 were worked out in October; only October and later were lived through. The years before 2026 are a replay. No sentence may join two of these without saying so. The years before come only from the site's own engine (`pf_ac_step3/engine_years.json`), never from a specialist's rebuild.
2. **Which selling rule?** The record used the old rule until December; the new one starts with the 30 December check. A figure of one must not stand for the other.
3. Members of the time, or today's? A portfolio beside an index must use the same days.
4. How many **separate** cases stand behind "how often"? Under 10: the count is in the sentence. Total Market and Nifty 500 replays overlap: never "two proofs".
5. Does it hold in both halves?
6. Cost: 0.15% on each purchase and each sale (0.3% covers a pair). Before or after tax: said.
7. Two specialists counted "how settled is the plan before the check" (5 of 59 and 7 of 60 whole plans unchanged one evening before). Settle it: one count, one definition.
8. Does it agree with the Dashboard for the same thing and the same day (`market_step3/dashboard_text.txt`)?
9. Would the sentence read as advice to buy or sell? Then reword it. The site shows a model; it does not advise.

End with: what no one may write on this page; what you did not check.

Then `approved.json`: one entry per true or reworded claim: id, sentence, figures, date, files, history start, caution; and for anything drawn as a chart, the series itself, ready to plot.

Doubles are one claim. No price website or data vendor by name. The repository `/home/user/Paresh` is read-only; no git. Each command under a minute; save as you go. Reply in at most twelve lines.

**Known disagreements to settle first** (they decide sentences on the page):
- Bought against sold, until the next check, Total Market: +0.9 points, ahead in 51% of 59 checks (strategist) against -1.7 points, ahead in 39% of 61 (data scientist). Nifty 500: +0.5 and +0.6. Same rule? Same exit reasons (index leavers)? Same trade day (next close) and same end day? Find the cause, give one figure, or "no difference that can be told from chance" with the range.
- Whole plan unchanged one evening before: 5 of 59, 7 of 60. And: how is "unchanged" defined (names only, or the count of sales too)?
- 2025: the specialists' rebuilds gave -26 to -28%; the site's own engine gave -23% (old rule) and -21% (new). Only the engine's is printed.
- "January's list left alone made +8% in 2026 where the rules made about +55%" (data scientist): check it, with the same start day, closes and corporate actions; it may be the most useful sentence on the page, or wrong.
- Chance to leave by place and by distance to the line: three tables with different cells (data expert, strategist, data scientist). One table.
- "The list never goes to cash" (fund manager, item D): read `facts.md`, last part, on sizing: a little can stay in cash between the March and September resets. How much would it have been in the engine's run?
- The ranking windows: lists up to 1 December opened on or after the calendar date, from 30 December on or before (`portfolio_3_engine_years.md`). A sentence on December's purchases must not be explained with today's ranks.
