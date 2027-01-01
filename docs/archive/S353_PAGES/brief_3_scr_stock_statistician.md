# Screener and Stock page: test every claim before anything is drawn

You are the statistician of a studio that designs a public website about Indian shares (strong shares, no advice given). Four specialists have written what two pages should say; nothing is drawn until you have counted it again. The merged tables are `work/pf_fund_manager/one_table_scr_stock.md`, made from `work/pf_*/{screener_list,stock_list,round2_scr_stock}.md`. All paths are relative to the studio folder.

**Read first:** `data/README.md`, the traps (`portfolio_step2/traps.md`, `work/pf_data_expert/traps_found.md`), the merged tables. Then compute each claim again **yourself, from the files, with your own code**. Never copy a number, never reuse a script of theirs.

**Example shares:** Sai Life Sciences, ITC, Ratnaveer Precision. Prices to 24 December 2026.

`work/scr_statistician/verdicts.md`: one row per claim as soon as it is decided, the most important first: claim as the page may say it · their figure · mine · **true / true if reworded (give the wording) / not proven / false** · what must be said beside it.

Check for every claim: members of the time or today's; splits, share issues, demergers, renames taken out; how many **separate** periods or months stand behind "how often" (under 10: the count is in the sentence); both halves of the history; shares that later stopped trading missing from the count; the same figure as the Dashboard (`market_step3/dashboard_text.txt`), Market (`ix_sec_step3/market_text.txt`), Portfolio (`work/pf_statistician/approved.json`) and Actions (`work/ac_statistician/approved.json`) for the same thing and day.

**In this order:**
1. **Shares stuck at the lower limit two days running** (four counts: 47, 69, 251 and 422 cases; later 367 and 45, 323 and 46, 239 and 43). One definition of yours, written out; two rows by the share's own fall in three sessions; how often stuck again the next day, the middle and the spread a month later, how many higher; shares that never traded again named. Say whether the sentence may be printed on a page about one named share.
2. The user's part: new one-year highs and lows in the last 20 sessions, by Market's rule (within 0.1% of the year's extreme, on the closes; on 24 December 14 highs and 47 lows), with sector and date, ready as a table. What followed, if anything can be proven.
3. The three example shares: every figure the Stock page prints about them.
4. Picking filters after the fact (27 to 7 points a year), how long a place lasts, what a list of today's members carried back shows (+68% against +27%).
5. The columns and filters: the window for rupees traded, "one-year high" against "record", price against profit and its 19 or so odd figures, growth per share.
6. The rest from the top.

End with: what no one may write on each page; what you did not check.
Then `work/scr_statistician/approved.json`: `read_me` first (what no one may write), then one entry per true or reworded claim: id (C1.. for the Screener, T1.. for the Stock page), page ("screener" or "stock"), sentence, figures, date, files, history start, caution; for anything drawn, the series or table itself, ready to plot (for the Screener: the table of all 750 with the columns the merged table names, as `work/scr_statistician/table_750.csv`; for the Stock page: what each chart needs for the three shares, in `work/scr_statistician/series/`).

Doubles are one claim. No price website or data vendor by name. `/home/user/Paresh` is read-only for you; no git; no other agents; no web. Python: `/tmp/claude-0/s/737984279691/scratchpad/venv/bin/python`. Each command under a minute; about 50 commands; save as you go, the usage limit can stop you without warning. Finish within 60 minutes. Reply in at most ten lines: how many true, reworded, not proven, false; the gravest corrections; what is unchecked.
