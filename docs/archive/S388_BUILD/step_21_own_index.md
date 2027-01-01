# The Nifty 1000 list beside its own index (S372), 1 January 2027

Branch `s372-own-index`, nothing pushed, no data file touched. The store ends on 31 December 2026: every January evening below has made-up closes.

## Weak points first
1. **No real January close was seen.** The evenings of 1, 6 and 28 January and 16 March were played. The first real one is to be read against NSE's file.
2. **If only the Nifty 1000's close is late,** its figures are a dash, each page says that the close has not come, and finished months stand. On Actions the picture since
   the last change gives way to that line. We do not fall back to another index. NSE sends both in one file, so this should be rare.
3. **A day missing in the middle** of the Nifty 1000's closes is left open in the day-by-day line, but a month that ended on it would read the close before. So for every index, before this change too.
4. **On a phone with two warnings at the top** the Dashboard hides the small print under its first table, this line too (`.score.tight`, as before); it then stands under the
   table of months only, and the first table says "Its index". A matter of look, left alone.
5. The line stays for good: the list's record began on 2 November 2026. From 30 November 2027 it names the year.

## What was wrong, what is so now
Dashboard asked for a record that *begins* in 2027, Portfolio and Actions never changed. Now one function, `of` in `src/newlook/lib/yardstick.py`, gives all three the same
levels; the day of the change is its constant `JOIN` (31 December 2026).

| Span | Index |
|---|---|
| ends by 31 December | the Nifty Total Market alone, as before |
| begins at the close of 31 December or later | the Nifty 1000 alone, by name |
| crosses it | both, linked at that close; the column says "Its index", and one line says which when |

**31 December is unchanged:** the figures of the three pages made by the old and the new code are equal in every value.
By hand, since 2 November to a made-up 6 January: 13,313.80 / 12,554.75 x 0.993^4 = +3.1%; the page says +3.1%. 28 January and 16 March: equal too.

## Everywhere a list stands beside an index
| Place | Changed? |
|---|---|
| Dashboard: table, line, four days, months, deepest fall, shares that did better, a list in cash | yes |
| Portfolio: the younger list's card, its months, the line under it, the marks | yes |
| Portfolio, "And the other portfolios?": three lists and one row "market" | no: the market on every page is the Nifty Total Market |
| Actions: since the last change, the marks, a list in cash | yes |
| Dashboard: the market's own parts (four-day scale, cost, dots) | no; they now ask whether the market's close is here, not the list's index |
| Screener, Watchlist, stock page | no: single shares against the market |
| Market, Sectors, Guide, Data | no: no result of a list stands there |
| Indices | no: there the Nifty 1000 is an index among indices |
| The night's figures | follow by themselves: the same functions |
| Today's pages (`src/ui`) | not looked at |

## Tests
`tests/test_s372_own_index.py`, 24. On the old code, with the new file laid beside it, 10 of them fail (Actions through its own `make`, the sentences, the late close); the other 14
test the yardstick itself. NSE's own closes to 31 December, made-up ones after it in which the Nifty 1000 falls while the Total Market rises.
