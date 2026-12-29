# Brief: layout samples of the stock page (started 29 December 2026, 23:00 IST)

Rules, look, sources of the look, deliverables, sizes and command limits: as in `pf_step4/BRIEF.md`; what the finished pages taught: the last part of `ix_sec_step4/BRIEF.md`. What differs is below. You have not seen today's stock page and must not look for it.

**The user:** "current stock page is having very less information, i would love to see it made very beautifully like other pages". So this page may be the richest of the site, and must still be read in five minutes on a phone.
**A reader** opens it from a list: he holds this share or thinks of it. He asks: how is it doing, what does the company earn, what is paid for that, is the money there, who else holds it and can I sell?

**Content:** `work/stock_stat3b/one_table_stock.md`, rows 0 to 12 in five groups, every row has a place. **Figures and sentences only** from `work/stock_stat3b/approved.json` (read `read_me` first) and, where it names them, T1 to T14 of the older list. Series ready to plot are in it and in `work/stock_stat3b/series/`.
**One page, three companies:** a switch above the page changes it from Sai Life (default) to ITC to Ratnaveer (stuck, new shares, on paper): the same page must hold all three without a jump and without an empty hole. In your notes: how it looks for a bank and for a share two months old (last table of the same file).

**Decided by the user:** growth by quarter and by year (sales, profit, profit per share, margin; against the same quarter a year before first, against the quarter before small and marked); the latest result with its day, its age and how the price moved; no rank by it. Charts answer to touch; nothing moves when touched.
**One rule for all:** profit for each share first, total second. Company figures before March 2026 are not yet checked against annual reports: the sample prints one line about it at the foot.

**What makes this page beautiful:** one large price line that carries most of the first group (the high, the level mark back to the day it first cost this, notes such as a split-off, results days as small marks that open the result); quarters in pairs; money in and out as two bars of one width. Few numbers in sight, all of them one touch away. No table in sight except in "Figures".
Never: a score, stars, a traffic light, "cheap", "strong", a target, "similar shares".

Three samples, three ideas of order and form, not three colours: (1) the price line as the spine of the whole page; (2) five questions with a short answer each on the first screen, each opens into its part; (3) the company first (what it makes, earns, spends), the share second.

## Added on 29 December, 23:00: other income is not growth (user: "We must exclude it, isn't it ?")

- **Growth of profit is counted without other income**, after tax: `work/profit_rule/profit_xoi.parquet` (rule in `work/profit_rule/count.py`; banks and lenders as reported). Profit as filed stands beside it when touched and in "Figures".
  A quarter whose tax lies outside 0 to 60% breaks the rule: that company is taken as filed and the page says so.
- **Show other income as its own part of the quarter's bar** (hatched), so that a one-off gain is seen for what it is: ITC, January to March 2025: 15,391 crore of other income against about 750 in a usual quarter
  (`data/companies/quarterly_results.csv`, column `other_income`). One line says how much of the last four quarters' profit it is.
- **It is not always one-time:** for 35 of 100 companies it comes every quarter (interest, dividends). So price in times of profit stays on the profit as filed; when a quarter or more of the yearly profit is other
  income, the page says it beside that figure (142 of 639 companies of the 750 today). Draw this line once; the user has not decided it yet, so name it in your notes.
- No jump: `cd /tmp/claude-0/s/737984279691/scratchpad/jump && node jump_page.js /absolute/page.html 320,390,1280`. At most **one** browser at a time: four designers share this computer. Save early and often: a limit can stop you.
- Your folder: `work/stock_layout_<number>/`; the page `stock.html`, `src/`, `shots/`, `notes.md` (at most 5 KB: where each row 0 to 12 stands, what you left out and why, what you are least sure of). Figures you took yourself: named there.
