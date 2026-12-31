# S351: twenty-one corrections on today's live pages, 7 January 2027

Every one approved by the user (dates below). Words and labels only: no rank, record or book moves. One pull request, after the freeze has been read on 5 January. **Built on 1 January, rows 22 and 23 apart: [the patch and its report](S351_BUILD/README.md).**

| # | Page | Today | Right | Approved |
|---|---|---|---|---|
| 1 | Dashboard | "+54.5%", "9 of 12" | Says that January to September were worked out later | 29 Dec |
| 2 | Dashboard | "4 point to a stronger month" | Goes | 29 Dec |
| 3 | Dashboard | "Better months for momentum next" | Goes | 29 Dec |
| 4 | Dashboard | The typical-stock table, with today's members | Members of a year ago | 29 Dec |
| 5 | Dashboard | Foreign money by reporting day | By trading day | 29 Dec |
| 6 | All pages, the strip | "Near 52W high" | "Within 20% of 52W high" | 29 Dec |
| 7 | Actions, Watchlist | Board-meeting file missing: "none announced" | Says that the file is missing | 29 Dec |
| 8 | Actions | "What swaps have added so far" | The live months apart; the first list left out | 29 Dec |
| 9 | Indices | Dividend yield, "one basis throughout" | It changed on 31 March 2021, 9 and 27 October 2026 (F100) | 29 Dec |
| 10 | Indices | Usual yearly fall: micro 18.9%, small 21.9% | The same four years: 19.0 and 18.0 | 29 Dec |
| 11 | Sectors | The 750 lead the Total Market by 6.2 points | With the members of a year ago: 0.9 | 29 Dec |
| 12 | Sectors | "12 months, summed": metals −1.1, healthcare +16.2 | −13.1 and +29.7 on the same page; months do not add up to a year | 29 Dec |
| 13 | Actions | "The buys share the 4.7% the sells free up" | 4.9% is freed, 4.7% bought, the rest is cash | 29 Dec |
| 14 | Stock page | Ladder: labels in a fixed order, marks by price (`stock_view.py:336`) | Labels in the order of the marks | 30 Dec |
| 15 | Stock page | "Has almost tripled" at 2.5 times (`stock_lines.rs_words`) | "Two and a half times" | 30 Dec |
| 16 | Stock page, Screener, Watchlist | The keep rule with one or two of its three parts (`stock_lines.py:344`, `ranking_view.py:923`, `watchlist_view.py:252`) | Top 90, not more than 20% below the high, not below both its 200-day and its 50-day average | 30 Dec |
| 17 | Screener, Market, Sectors, Actions (foot) | "0 with a short history" | 17 of the 750 (24 December) are scored on three or four of five periods (`formats.ranked_counts`) | 30 Dec |
| 18 | Configuration | A button "Recommendation" | "30 holdings", as on the Backtest (decision F, 21 November) | 30 Dec |
| 19 | Data | S. P. Apparels "−78.3%" | −78.2% (984.00 to 214.05): rounded once, not twice | 30 Dec |
| 20 | Watchlist | "Fails a filter: not bought; a holding is sold" | "Not bought; a holding is sold only past one of the three lines" | 30 Dec |
| 21 (S380) | Backtest | "What was tested" and the note under a run by the old rule name two ways of selling: the average and the place (`backtest_view.tested_items`, `live_rule_note`) | All three: also more than 20% below the one-year high, which every run applies (`backtest_export.py:195`) | 30 Dec ("yes, correct the Backtest line on 7 January with the others") |

**Two more, found on 31 December, worded and waiting for the user's yes on 7 January:**

| # | Page | Today | Proposed | Why |
|---|---|---|---|---|
| 22 (S384) | Actions, first line, on the evening of the check and until the close of the fill | "2 sells and 2 buys at the 30 Dec check, **filled on** 31 Dec." | "2 sells and 2 buys at the 30 Dec check; **they fill at the 31 Dec close.**" After that close, once the prices are in: "filled at the 31 Dec close." | Reads as done a day before the trades. The Dashboard has said "they fill at" since S284 (`dashboard_home_view.py:550`); the same words, one function (`actions_page.title`) |
| 23 (S382) | Market, two parts | "20 new 52W highs, 103 lows" in one, "21 and 107" in the other, same evening | One count for the year: a share counts once it has most of a year of prices (`market_questions._hl_flags`). For the shorter windows (52 and 126 days) the second part keeps its own count | A share listed three months ago has no one-year high. The second part (`compute_hl_timeseries`) counts it |

Where each was found: 1 to 8 [comparison of the 39 items](S350_PANEL_2026-12-28/comparison_39_items.md); 9 to 13 [Indices and Sectors](S353_PAGES/ix_sec_5_table.md); 14 to 16 [stock page](S353_PAGES/stock_5_table.md); 17 [Screener](S353_PAGES/screener_5_table.md); 18 to 20 [four small pages](S353_PAGES/four_pages_5_table.md).
To look at the same day: why Data dates the lists 29 December and Configuration 30 December, 03:15.
