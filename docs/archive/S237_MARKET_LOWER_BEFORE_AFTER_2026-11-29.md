# S237 Market, "Today's charts" down, before and after (29 Nov 2026)

Preview on real data (closes of 27 Nov 2026), local run; **approved by the owner 30 Nov ("Approved")**, MARKET_REQUIREMENTS row 23. Inventory:
`docs/archive/S238/D_market_indices_sectors.md` M8-M12. Owner rule kept: MARKET_REQUIREMENTS row 8 (participation 3M, 6M, 1Y;
EMA or SMA; 10D to 200D; by index; new highs against new lows) and the 21 Nov decision on members-of-the-day lines.

| # | Section or figure | Before (main) | After (preview) | Status |
|---|---|---|---|---|
| M8 | "Today's charts" heading and Chart settings (average, periods, by index, high/low window, % or count) | heading, no answer | same, with one answer sentence under it: the shares above the first two averages chosen and the day's new 52W highs and lows (only the two counts coloured) | **added** (sentence) |
| M8 | Empty state "Pick at least one EMA or SMA" | kept | same | kept |
| M9 | Participation: share above each average, 3M/6M/12M chips, 60% broad and 40% narrow lines, members-of-each-date names | lines | same, with the 200D EMA share's usual range shaded (the middle half of days since Oct 2021, 43% to 74%) and a caption saying so; EMA only | changed (band added) |
| M9b | Participation by index (Chart settings → By Index) | bars | same | kept |
| M10 | New highs against new lows: daily bars, highs up, lows down, chips | bars | same, with a caption naming the period's extremes (most highs 79 on 7 May 2026; most lows 229 on 23 Mar 2026) | **added** (caption) |
| M11 | Stocks making new highs and lows: All / Highs / Lows, table, "last 20 sessions" | table | same, with a count above it: stocks that made a new high and a new low, and how many times (a stock can make several) | **added** (sentence) |
| M12 | Footer | kept | same | kept |

section_diff: nothing missing, nothing new among headings, charts and tables (the three additions are sentences).

## Weak points, not checked

- The band is the 200D line's range, shown behind both lines; the caption names it. Not drawn for SMA (no record held).
- The answer sentence counts today's ranked stocks for the day's shares (as the chart's last point); the evidence above uses
  members of each date. On the last day the two are the same stocks.
- The new-highs list counts events from `get_recent_hl_events`; the stock counts (110 highs, 127 lows) were not checked
  against an outside list.
- The design critique and accessibility skills were not run.
