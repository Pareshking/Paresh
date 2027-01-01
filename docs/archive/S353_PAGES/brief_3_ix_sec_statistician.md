# Indices and Sectors: test every claim before anything is drawn

The merged tables are `work/market_fund_manager/one_table_ix_sec.md` (14 rows a page), from `work/market_*/{indices_list,sectors_list,round2_ix_sec}.md`. **Your task:** compute each claim again yourself, from the files, with your own code. Never copy a number, never reuse a script. Files: `data/README.md`; traps: `portfolio_step2/traps.md` and the traps table named in `BRIEF.md`.

`verdicts.md`, one row per claim as soon as it is decided, the most important first: claim as the page may say it · their figure · mine · **true / true if reworded (give the wording) / not proven / false** · what must be said beside it.

Check for every claim: members of the time or today's; price or with dividends, never mixed in one comparison; the first day an index was really printed against its made-up past; closed indices missing from the file (it flatters the averages: say so); how many separate periods stand behind "how often" (under 10: the count is in the sentence); both halves of the history; breaks in how a figure is counted (price to earnings March 2021, price to net worth September 2023, dividend yield October 2026); the same figure as the Dashboard (`market_step3/dashboard_text.txt`) and Market (`ix_sec_step3/market_text.txt`) for the same thing and day; averages count recent days more.

First: the user's five parts for Indices (rows 1, 2, 3, 7, 10), and compute the missing one: price against profit of each index that has one, its place in its own history since April 2021 (or its first day), now, on 23 November and on 24 September. Then sector strength with the method in the table (it will also stand on Portfolio), then the rows the fund manager marked as unsettled, then the rest from the top.

End with: what no one may write on each page; what you did not check.
Then `approved.json`: `read_me` first (what no one may write), then one entry per true or reworded claim: id, page ("indices" or "sectors"), sentence, figures, date, files, history start, caution; for anything drawn, the series or table itself, ready to plot.

Doubles are one claim. No price website or data vendor by name. `/home/user/Paresh` is read-only; no git. Each command under a minute; save as you go.
