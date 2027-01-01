# The approved parts that were missing on the new pages (S396), 1 January 2027

The list is step_17_row_check.md. Pages: Market, Screener, Watchlist, Guide, Indices, Data. Nothing was removed or moved. Own test server, figures of
31 December. Every new figure was counted a second way from the files; both numbers are in the table below.

## Weak points (read first)
- **One evening only.** Days that did not happen (no new high, a list with no share, a sync that fails) were played in the browser or in tests.
- **The owner's button "Sync the lists now" was never pressed against the real exchange.** Its download was replaced by a made-up one in all tries.
- **"Clear cached files" does what Configuration's button does, no more.** The figures of the new pages are kept under the names of their files; while
  no file changes, those stay, so after a press a new page shows the same figures. If the button is to make them anew too, that is a decision.
- **The third tool of the drawing, "Sync everything behind", was added the same morning** (07:00 IST) by the coordinating session: a question first, its
  own rest of ten minutes, and words for no start key, refused and unreachable. It was never pressed against the real job service: only its states were
  played. In the same step the buttons learned how things stand when the page opens (they had shown themselves ready until the first press).
- **One figure already on the page changed.** Indices had counted Rajesh Exports in the sales of an index; the owner decided on 25 November to leave it
  out. It is out again, on Market too (see "Found on the way"). Owner to know.
- **The value of the market is today's**, also beside what foreigners did over 12 months, and their figure covers smaller companies too. Said on the page.
- **Two usual ranges:** the strongest fifth's range is eight months in ten, as elsewhere on the new pages; the Dashboard of today shows the middle half.
- **Seven signs are seven tries, and the first four are nearly one reading.** Said on the page. None is called a better time to buy.
- **The reason beside "no place" on the Watchlist** is worked out in the browser from the same closes; the place itself comes from the server.
- One test is red on this branch alone: test_v1_hardening_regressions.py wants the fill in lib/systems.py listed. The line is on the main working
  branch already. No fill was added here.
- CHANGELOG.md and docs/TODO.md are not touched: they were outside the files given.

## What is in
| Row | Where | What a reader sees |
|---|---|---|
| Configuration 24 to 28, 51 | Screener, "What if the months counted otherwise?" | The five periods to set, ready choices, back to the site's own. It opened empty; it opens full, by address too, and nothing moves |
| Dashboard 22 | Market, "Does any sign say what comes next?" | Seven signs about the 100 strongest: three months ago, a month ago, now, its place among past days, yes or no, and what it told |
| Dashboard 24 | Market, "Who bought" | All 750 are worth ₹448 lakh Cr; of every ₹1,000 foreigners bought 64 paise in December, sold ₹3.30 in 12 months |
| Dashboard 18, 19 | Market, new fold "And the strongest fifth of all 750, month by month?" | One picture of 61 months with the usual range; 12 months, three months, last month |
| Dashboard 32 | Market, table of 1, 3, 6, 12 months | The average share beside the middle one |
| Market 37, Screener 43 | Foot of both pages | Shares without a close of the day, shares with many closes missing, shares too young for a high |
| Screener 31 | Flag, opened row, "What does the flag say?" | "It has no close of 31 December. Its last one is of 30 Dec"; more than one close in ten missing |
| Screener 6 | File for download | Four columns: the place of those that passed one, two, three and six months ago (75 columns, 71 before) |
| Watchlist 16 | Opened row | "Among those that pass: 85th", or which of the two checks fails |
| Indices 48 | Guide, new question "How are the indices counted?" | Level, price to profit, what companies earned, without finance. Linked from Indices |
| Configuration 20, 21 | Data, "The lists on disk", open to every reader | Six lists: rows, size, time read, placeholders, and why a list can hold more rows than its name |
| Configuration 22, 23 | Data, the owner's part | Two buttons (and the third, see above) with a question before, a line while it works, the result, the hour of the next press |

Also: "none in 100" instead of "0 in 100" (Market); no button to none and "The one new high" (Screener); a list that sold all its shares is no longer
called unreadable (Screener and Stock). A new check in scripts/newlook_check.mjs opens every fold of a page and finds an empty one: two faults on the
old Screener, none now on all eleven pages.

## Figures, counted twice
| Figure | On the page | The other way |
|---|---|---|
| Seven signs, 21 readings | | 18 the same as the Dashboard of today. Foreign money −40, +167, +29 thousand Cr by trading day; the Dashboard's −30, +156, +29 by day of report |
| "Few shares pass", place | 61 of 100 month ends | 62 on the Dashboard, which counts one month end more |
| The 750 together | ₹447.85 lakh Cr | nse_market_caps.csv by the exchange's own list: the same |
| Strongest fifth, December | +4.66 points | From the places published a month ago: +4.61 |
| Its range, middle month, months better | −2.1 to +2.8; +0.9; 42 of 61 | The same from data/momentum_health_750.csv by hand |
| Average share, 1, 3, 6, 12 months | −3.6, −3.3, −3.8, +1.1% | With the members of today −3.6, −3.3, −3.2, +6.8%. The page counts those of the first day: today's are there because they rose |
| Places among those that pass (Watchlist) | 226, 266 and 81 shares | From price, high and average of each share: no difference |
| Places among those that passed before (file) | 965 and 540 places | The old file's own function: no difference |
| Smaller companies, missing closes | One without a close, four with gaps | From the ranking's own columns: the same |
| Microcap 250, sales July to September 2025 | +11% | Without Rajesh Exports by hand +11.1%; with it +47.7% |

## The owner's buttons: how they are guarded (src/newlook/lib/owner_tools.py)
- The page decides nothing. It sends which button was pressed and a number. At every run the server first asks `config_view.owner_mode`, the check of
  Configuration: the key against the app's secret, in constant time, kept for this visit only. Without it nothing is sent, mounted or done.
- The address cannot press: it takes the button, and "Yes". The same number twice is one press. An odd message is none.
- Both buttons and both pages share one rest of 15 minutes for the whole site.
- Nothing of the key is in a message, a file or the log; tests hold each of these. A reload of the page needs the key again, as on Configuration.
- Tried: no key, a wrong key, the right one; done, in part, a fault, pressed again too early; the page drawn anew after a sync stays where it was.

## Found on the way
- **Rajesh Exports.** Its reported sales were 38% to 48% of the whole Microcap 250's in 2025. With it Indices showed that index's sales up 41%, 30% and 48%
  in three quarters; without it 6%, 4% and 11%. Smallcap 250, two quarters of 2024: 14% is now 8%. Profits hardly change; the last quarter not at all.
- "Within the Nifty 50": the strongest shares' weight could be rounded twice (65 or 64). It is sent once now.

## Checks
565 tests passed (new ones: tests/test_s396_missing_rows.py, tests/test_s396_owner_tools.py), ruff clean, newlook_check.mjs without a fault on the six
pages at both widths. Each part looked at by day and by night at 1280 and 390. Time to make the figures: Market 11.7 s (11.9 before), Data 25.6 s,
Screener 36.8 s (the new columns 0.4 s of it). Items 2 to 5 are one commit, for they share the same lines of Market.
