# The end of January 2027, rehearsed (S458)

2 January 2027. The month-end of 28 January to 2 February was run through with the clock set forward, in a marked sandbox.
Nothing was published. The prices after 1 January are made up (a seeded random walk), so every name and figure below only
shows that the machine does what the rules say. It is no forecast.

## The days

| What | Day | Clock (UTC) |
|---|---|---|
| The signal: each list is ranked | Thu 28 January | the evening, about 17:05 |
| The trades, at the close | Fri 29 January | |
| The index list the book is ranked on | that of Mon 1 February | |
| First night January can be saved | 1 February, 19:00 (2 February, 00:30 in India; GitHub starts it up to five hours late) | 19:00 |
| The next check and its trades | Thu 25 and Fri 26 February | |

NSE's only holiday in those weeks is 26 January. `python scripts/rehearse_january.py dates --month 2027-01` prints this for any month.

## The tool

`scripts/rehearse_january.py` takes its dates as arguments now. New: `dates`, `plans` (what each list will sell and buy), `traded` (whether
it did), `freeze` (every record the monthly job saves, in its order, each bundle replayed; twice, or a day late), `--skip` and `--closes-through`.
Check of the tool itself: December 2026 made again on today's files gave all ten saved records and all ten stored books unchanged.

## Step by step

| Step | What came out | Against the rules |
|---|---|---|
| 28 January, evening | The 750: PVRINOX (96th) and SHYAMMETL (123rd) leave, HONASA and ITCHOTELS come. Nifty 1000: KRISHANA (119th) leaves, HONASA comes. Smaller companies: MANAKSTEEL leaves (below ₹1,000 Cr), SCPL comes | Worked out a second time from NSE's long file, with averages, highs, the sector limit and the 90 places counted apart from the site's code (the score itself is the site's): the same in all three |
| Its pages, new and earlier form (24) | All drawn, no error. "Decided tonight: two leave, two come in. It changes at the close of Fri 29 Jan" | Right |
| 29 January, evening | Every trade as planned in all three lists, at that day's close | Right |
| 1 February, evening | January stands as finished, not yet saved; next check 25 February | Right |
| The saving, 1 February 19:00 | 13 records run: January in 12 of them, nothing in Combined, which ended in December. No older month moved. The stored January and February books are the traded ones | January counted apart from the stored book and NSE's closes: the 750 −0.89% before costs, −0.91% saved; the other eleven fit too, their costs taken off |
| Practice books | 25 shares, long look back and "Best mix" get their first month (since the close of 31 December). Best mix +0.33%, 1.2 points ahead of the 750's list | The nine books' sells and buys of 29 January worked out apart, on the site's score: the same in all nine |
| The ranking after the saving (S419) | The saving publishes NSE's closes. Where that fills a hole, the app ranks anew for each first visitor ("price fingerprint differs"); after the next daily sync the stored one fits again | As built |
| 2 February, evening | February so far, January "final since 1 February", the practice table with nine books | Right |

## The ugly cases

| Case | What happens |
|---|---|
| The price source is a day late on the signal night | The pages stay at 27 January and say so: "The check was at the close of Thu 28 Jan. Its prices are not here yet"; on the morning of the 29th, "These prices are one trading day late … The portfolio is due to change at today’s close. We cannot show it until the prices arrive." When the prices come, the plan is the same to the last place |
| NSE changes its list after the signal night | With a notice (made up: GLENMARK out, RAYMOND in from 29 January) the plan already follows it; plan and record are the same whether NSE changes its file before our run or after. Without any notice they differ by one trade, and the night job warns |
| A share without a close on 28 January, in no source | The held one is sold, the one to be bought is not. Plan and record agree in the 750 and the 1000. Among the smaller companies the plan left the held one out: mended, below |
| The same, and NSE has the close (S324) | For the smaller companies NSE's close is filled in that evening and the plan is the whole one. For the 750 and the Nifty 1000 it is not: see "For the user", 1 |
| The saving run twice | Nothing written the second time |
| The saving a day late | The same twelve months, the same books |
| The index file behind the prices on the saving night | The saving refuses, so the alert comes; nothing written |
| Two saving runs in the queue | The second writes nothing |

## Mended on the branch

1. **A held smaller company without a close vanished from the plan.** Actions said "sells one and buys two, the other 18 are not touched":
   nineteen of twenty. The record sold it. The gate that compares plan and record would have been red on every pull request. Cause: ELCIDIN has had no
   price since 30 December, and one such stock switches off "ranked on its last price" for its whole list. The plan, both Actions pages, both
   dashboards and the gate now name it, with "no close on the day of the check" (`src/ui/model_plan.py`, `without_a_close`).
2. **A stock page said "no longer in its index"** of a smaller company; those are a list of our own. It names the list now (`src/newlook/lib/stock_words.py`).
3. **Two faults of the rehearsal itself:** its short-index night called a right saving a fault on a day-late run; it left the stamp behind that the
   new pages read for "splits after … are not checked".

No rank, saved month or book of today moves: on today's files the plan, the assessment and the ranking of all three lists are equal, line by line, with the code before and after (2,282 lines); nothing in the ranking or the record was touched.

## For the user

1. **A share of the 750 or the 1000 that the price source misses on the evening of 28 January while NSE has it.** The page that evening sells it (or does not buy it). Since the
   saving reads NSE's closes, the record of 2 February keeps it. In the rehearsal the page sold GLENMARK and bought FORCEMOT and ICIL; the record kept
   GLENMARK and bought ITCHOTELS. The rule "NSE wins if we don't have it" (24 December) was built for the smaller companies only. Giving it to all three lists is one argument in
   `scripts/sync_screener.py` (`fill_extras_from_nse(merged, fetched, sorted({*symbols, *extras}), …)`); tried in the sandbox, the plan became the whole one. It moves ranks on such an evening, so it is not built.
2. **From 29 January one smaller company without a close holds the whole list's ranking back a day,** up to five sessions: on 25 February too, if one has none. The cause is ELCIDIN again: `carried_symbols`
   in `src/engine/pipeline.py` carries all or none. It should leave a stock without a price for over five sessions out of the question. Not built, for the same reason.

## For the account that holds the new pages

- `static/newlook/pages/portfolio/page.js`, lines 44 and 96 (`crossed`, `how`): "no longer in its index" also for the smaller companies. The Dashboard has the right words (`goneFrom`, line 76 of its page.js).
- `static/newlook/pages/stock/page.js`, line 157: the same.
- `src/newlook/figures/stock.py`, `outgrown()`: add `"no_close": s in y.plan.no_close` to the row. The words for it are in `stock_words.py`, tested. Without it the stock page of a held smaller company
  without a close says "It is no longer one of the smaller companies", and its head "on none of our lists".
- `static/newlook/pages/actions/page.js`: late on the evening of the check, while its prices are missing, "It is decided on Thursday" stands on that Thursday. The Dashboard says it better.
- Backtest stays at 31 December: no job makes `data/backtest_page.json` (S457, known).

## The Nifty 500 (S446)

Both branches merge with this one but for two neighbouring lines of `src/newlook/lib/stock_words.py`: theirs for `norules` ("our four groups"), this branch's for `rulehead`; a test says if it went wrong. Their record joins the saving as a fourteenth run, and the tool reads it from the workflow. Their own rehearsal step stands. Nothing of theirs was run here.

## Once a month, all notices (S197 (b))

`scripts/index_notices_month.py` sets every change in our eight lists against NSE's notices and reads each notice again. December: every change accounted for, 92 readings, none differs; one
minute. Its workflow is started by hand only. The wish "its daily step removed" cannot be met any more: since S309 and S330 the daily readings decide the list a signal night ranks.

## Left for the real nights

- 28 January, 22:30: three plans on Actions; ELCIDIN's price; no share of the 750 or 1000 without a close (item 1).
- 29 January, morning: the plan unchanged. Evening: the trades.
- 2 February, about 06:00: January saved in twelve records; the practice books' first month (a failed practice book is a warning only, no alert); by 09:30 the ranking stored again.
  The to-do list calls this "the lock of 29 January" (S418, S419): it is the night from 1 to 2 February.

## Not checked

The downloads themselves, R2 and the release; the commit and push of the saving job (the queued-run case does use its own commit step); GitHub's start times; the index file missing on the signal night itself; the price source late on 29 January; the sheets of whole
shares; phones (only 1,400 pixels wide); real prices.
