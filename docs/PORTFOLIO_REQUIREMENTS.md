# Portfolio requirements: everything agreed, in one list

Built 20 Nov 2026 from the Dashboard's rules (`docs/PAGE_DESIGN.md`), the
owner's messages about Portfolio, and the review of the live page that day.
A mock-up or a build is not shared until every row passes:

    node scripts/check_dashboard_requirements.mjs <page.html | url> docs/PORTFOLIO_REQUIREMENTS.md

Each row's **Marker** is text that must appear on the rendered page (case
insensitive, `|` separates alternatives, ` + ` joins texts that must all appear:
a row that asks for two things tests both). Change a row only with the owner's
word.

Order: current book → sector & size → returns → equity, drawdown & risk → calendar returns → day by day against Nifty Total Market → trades → systems, side by side

| # | Requirement | Source | Where | Marker |
|---|---|---|---|---|
| 1 | A verdict first: since inception after costs against the market, months ahead, where it stands today | PAGE_DESIGN §2 | Top | after costs |
| 2 | The live record against Nifty Total Market, named | Owner 20 Nov (S149) | §1, §2 | Nifty Total Market |
| 3 | Frozen months stay as recorded against the Nifty 500; Total Market beside, labelled | Owner 20 Nov | §2 | as recorded |
| 4 | Drawdown: three measures, each named (today below the peak, worst daily, worst month-end) | S146, settled 20 Nov | §1 | Below its peak today |
| 5 | The worst fall named as peak to trough on daily closes, with its dates and recovery, beside the worst single day (owner, 20 Nov: "Check worst fall daily"; −13.5% is 29 Jan → 23 Mar, the worst day −4.2%) | S146, S154 | Equity & drawdown | Max drawdown + , recovered \|, not yet recovered + Worst day |
| 6 | The worst month-end fall named as such | S146 | §1 | Worst month-end |
| 7 | ₹100 since 1 Jan: the book, the market and a momentum index, with the drawdown under it | Moved from the Dashboard, owner 19 Nov | §1 | ₹100 on 1 Jan |
| 8 | Month by month: the book, the market, the lead; losing months read leftward | Owner 20 Nov (line bars) | §2 | Month by month |
| 9 | Daily movement against the index, kept (owner) and given context: today, 5 sessions, sessions ahead in 20, capture | Owner 20 Nov ("day's P&L was kept to measure daily movement vs index") | §3 | Last 20 sessions |
| 10 | Up-day and down-day capture | Proposed 20 Nov | §3 | capture |
| 11 | Holdings: one figure per cell; industry status, weight, return since entry, rank trail | PAGE_DESIGN §3 | §4 | 3M · 1M · now |
| 12 | The rupee mark explained in one short note | Live page | §4 | so rupee figures are a mark |
| 13 | The book by industry status and by size | Dashboard §5, §6 | §4 | The book by size |
| 14 | Trades: win rate, average win against average loss, holding period | 20 Nov review | §5 | Average win |
| 15 | Which exit rule fired, and what each earned | 20 Nov review | §5 | Trend breakdown |
| 16 | Best and worst trades | 20 Nov review | §5 | Best trades |
| 17 | Systems: only months with a record. Shadow systems (S243, user, 24 Dec 2026): a table of finished months only, each beside the Nifty 750 book over the same months and its lead in points; those without a month on one line; no count of how many lead | 20 Nov review; S243 | §6 | Shadow systems |
| 18 | Rebalances: turnover per rebalance, newest first; the full log one tap away, with export | 20 Nov review | Rebalances | Rebalance lines + Export CSV |
| 19 | Every chart gives values on touch and pointer | Owner 20 Nov | Charts | Latest|DashCharts.render( |
| 20 | Every chart: what it is, how to read it, its table | Owner 20 Nov (tipsheet) | Charts | Show the table |
| 21 | No duplicated figure: since inception and the month once each | Owner 19 Nov ("don't show repeated information") | Page | Month so far\|Whole month |
| 22 | Data date only, no sources | Owner 20 Nov | Foot | Data to |
| 23 | The page reads as a portfolio: the live page's name, the holdings first, plain section names (owner, 20 Nov: "a real portfolio hides in plain sight") | Owner 20 Nov | Top | Portfolio + Current book |
| 24 | Holdings like a broker's: quantity, entry price, price, value, weight, today, P&L since the fill, return since entry; sortable; a totals row | Owner 20 Nov | Current book | Qty + Entry price + P&L from + 20 holdings |
| 26 | Holdings' return since the fill, before costs | Live page | Current book | pre-costs|before costs |
| 27 | How the holdings move together (average correlation) | Live page | Current book | How they move together |
| 28 | Sector exposure by name, with each sector's holdings and status (wording per docs/GLOSSARY.md, 23 Nov 2026) | Live page | Current book | Sector exposure now + holdings |
| 29 | Returns by period: today to since start, FY included; annualised once past a year | Owner 20 Nov ("next year how are we going to show that data?") | Returns | By period + FY 2026-27 |
| 30 | The book against size-matched indices, not only the market | Review 20 Nov (90% small and micro) | Returns | size split + Microcap 250 |
| 31 | Calendar returns: one row group per year, months, quarters, CY and FY (April to March) | Live page; owner 20 Nov | Calendar returns | Calendar years + Financial years + Jan–Mar + FY 2026-27 |
| 32 | Risk: volatility, beta and tracking error, marked as an early reading | Review 20 Nov | Equity & drawdown | Volatility + Tracking error + Since 1 Jan 2026, + also the last 12 months and each year\|>Window<\|Last 12 months |
| 33 | Trades filtered (all, winners, losers, open) with export | Live page | Trades | Trade history + Winners + Losers + Open + Export CSV |
| 34 | Rebalance lines filtered (buy, sell, hold) | Live page | Rebalances | Buy + Sell + Hold |
| 35 | Systems compared over the same window, not month columns (owner, 20 Nov: "difficult for past months when next year data will be there"). A system joins the window only after its first full month (owner, 22 Nov 2026: "first full month"): one that started this month shows its own figures and "joins from" the next month, so it never shrinks the others' window to a few weeks; the heading counts the systems in the window (S183) | Owner 20 Nov; owner 22 Nov; S203 pf.sys.1 (owner, 24 Nov: a frozen month, S194 F5) | Systems, side by side | compared over the same window + once its first full month is frozen |
| 37 | Column widths fit their content: numbers sized to fit, the name column takes the rest (owner, 20 Nov: "abnormal spaces") | Owner 20 Nov | Tables | Current book |
| 38 | Holdings show the entry date and days held | Owner 20 Nov ("Portfolio must have entry date column") | Current book | Entry date + days |
| 39 | Holdings show how close each is to a sell rule: against the average it is sold below (200D EMA), from its 52-week high, rank against #90 (50D and #40 to the December 2026 book; owner, 25 Dec 2026: sell later, S329); a holding past a line is marked | Owner 20 Nov ("which other columns we should add, why?") | Current book | vs 200D + From 52W + past a sell rule |
| 40 | Industry and size kept at every rebalance and shown over time; size by NSE's index lists on that date | Owner 20 Nov ("we should record and save, it gives trend") | Industry & size | each rebalance |
| 41 | Industry exposure against the 750's own weights, with the large industries the book does not hold | Owner 20 Nov ("Industry exposure etc required new design") | Industry & size | The 750 + Not held |
| 42 | The market's drawdown drawn with the book's | Owner 20 Nov ("Showing only portfolio DD, not index benchmark") | Equity, drawdown & risk | market below peak |
| 43 | Drawdown terms defined: fall from a peak, largest fall from a peak, worst day, worst month-end | Owner 20 Nov ("Is our daily % fall wording correct") | Equity, drawdown & risk | (value ÷ peak) − 1 |
| 44 | Tracking error explained in one line (it was a +10% example until the owner chose the definition, 24 Nov 2026, S203 answer 7) | Owner 20 Nov; owner 24 Nov | Equity, drawdown & risk | A tracking error of |
| 45 | Risk measured on all the record's history, named; from January 2027 also the last 12 months and each year | Owner 20 Nov | Equity, drawdown & risk | from January 2027 also the last 12 months\|Last 12 months |
| 46 | Calendar returns last for years: a row group per year with months, quarters and the year; the momentum index beside | Owner 20 Nov ("people visiting after 5 years") | Calendar returns | each new year adds a row + Momentum 50 |
| 47 | Trades and rebalance lines in one section, hidden until opened, each view with its CSV of every field | Owner 20 Nov ("Can't it be one and hidden?", "CSV export of past trades ... so people can verify") | Trades | Trade history + 15 fields + lines |
| 48 | How the holdings move together: their pairwise correlation over 90 sessions, folded, the three most alike pairs named | Owner 13 Oct (collapsed); restored 28 Nov ("Restore the 9", S239 item 2) | Exposure | How they move together |
| 49 | How each month was made, folded under the calendar: recorded or worked out, the list ranked, frozen on, rebuilt on; the summary answers how many were recorded as they closed | Restored 28 Nov ("Restore the 9", S239 item 3); PAGE_DESIGN §2b | Calendar returns | How each month was made |

**Dropped by the owner, 20 Nov:** the cash tile and row (row 25) and the note that Backtest can differ from the record (row 36).

**Not on this page, by decision:** the Dashboard's market sections (signals,
flows, size leadership). **Dropped (owner agreed, 21 Nov 2026):** the 13-column "Ranks by month" table;
its ranks are the rank trail in Current book, under one definition (S154).
