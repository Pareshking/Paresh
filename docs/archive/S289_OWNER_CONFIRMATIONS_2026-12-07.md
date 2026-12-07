# Decisions waiting for your confirmation, with examples (S289, 7 Dec 2026)

You asked on 7 Dec 2026: "There are about 30 rows in HANDOVER marked 'decided by rule, owner to confirm' ... I would
love to understand each one with examples." This file explains each of them.

## What "owner to confirm" means

Some choices would otherwise have waited for you. The agent took each one in one of two ways, built it, and listed it
for you:

- **Decided by rule.** A rule of yours already on record settles the choice. Examples are your S245 timing rule and
  PAGE_DESIGN's phone rule. Your 4 Dec instruction covers these: "Unless you feel it's my mistake, don't ask."
- **Decided by benchmark.** No rule of yours covers the choice, so it follows what established sites or standards do,
  dated and quoted (CLAUDE.md, 23 Nov 2026).

Either way, the change is built. All but one are live on the site: the exception is item 48, a plan due before the
31 Dec signal. Reversing one is meant to be cheap, usually one wording or one setting in one PR. None of them moved a
published rank, the frozen track record or money in the model book. Those are never decided this way.

**Count.** HANDOVER's roughly 30 rows hold **62 separate decisions**. One row can hold several; the 4 Dec wording round
alone holds six. **12 have no example on record**, and each of those says so.

**A short way to answer.** Give the numbers you want reversed or changed. A number you do not mention is kept.

**Sources.** The sources are:

- `docs/HANDOVER.md` item 6, "Pending approvals" (lines 138-215), and item 4
- `docs/archive/S264/ALL_FINDINGS.tsv`
- `docs/TODO.md`
- the write-ups in `docs/archive/`

All were checked against the code and `origin/main` on 7 Dec 2026.

**Words used below:**

- **EMA**: exponential moving average.
- **52W**: 52-week.
- **bps**: basis points; 100 bps is 1%.
- **FFill**: the share of a stock's days carried forward from an earlier close.
- **SS**: the second price source, which gives daily open, high, low and close.
- **R2**: the cloud store the pages read from.
- **CI**: the automatic checks on every pull request.
- **Production QA**: the check of the live site after each merge.
- **The record**: the frozen track record.
- **The 750, the 1000 and Nano**: the three ranked universes.

## Checked against practice (7 Dec 2026)

You answered on 7 Dec: "I am with you for all 62 if you took standard practice followed in Industry, books etc". Items
5 to 62 were then checked against published practice, each with a dated, quoted source:
[`S289_PRACTICE_CHECK_2026-12-07.md`](S289_PRACTICE_CHECK_2026-12-07.md). The result:

- **Answered by you (6):** 1-4; then 5 (the preview approved, 7 Dec) and 42 ("A. Keep the gap rule", 7 Dec).
- **Confirmed, practice agrees (31):** 6, 9, 10, 11, 13, 16, 18, 22, 23, 26, 27, 30, 33, 40, 41, 43, 44, 45, 46, 48, 49,
  50, 51, 52, 53, 54, 55, 56, 57, 58, 60.
- **Your own rules, standing as they are (13):** 8, 12, 14, 17, 20, 21, 24, 31, 34, 35, 36, 38, and 29 (your S166 TRI
  decision, 24 Nov: "we don't need TRI if not available").
- **Agrees on the figure (1):** 47. GIPS ends a month at its last business day, as our returns do; the page shows the
  month once the next session is on file, as the frozen record does.
- **No reviewer source (2):** 28 (GIPS: no yearly rate under a year, quoted in TODO S264 C05-002) and 37 (OWASP: no
  secrets in URLs), from the standards themselves; no reviewer fetched them on 7 Dec.
- **Practice split, kept (7):** 7, 15, 19, 25, 32, 61, 62. Sources disagree, so the built choice stands.
- **Changed to practice (3):** 39 (built 7 Dec), 59 (built 7 Dec) and 5 (option B, a page change; you approved the
  preview on 7 Dec).
- **Back to you (1), answered:** 42. You chose A, keep the gap rule (7 Dec).

Leads the check found, recorded in TODO S293: 22, 40, 44, 53, the 2025 holiday list, and two small ones (9, 16).

## Index

| No. | ID | Name | Page or area | Recommendation |
|---|---|---|---|---|
| **A** | | **Pages: wording and figures** | | |
| 1 | S284 | Check evening and closed-month wording | Actions, Dashboard, Portfolio, stock page | Keep |
| 2 | S261 (#750) | Headline on the night the book is bought | Dashboard | Keep (weak evidence) |
| 3 | C08-016 | One phrase for when the book trades | Backtest, Guide | Keep |
| 4 | C04-038 (b) | A month within 0.1 points is "level" | Dashboard | Keep |
| 5 | C08-043 | Foreign-buying label, failed-test reasons | Dashboard | Keep |
| 6 | S263, S270 | "The latest day published" | Dashboard, Backtest, Market | Keep |
| 7 | C09-009 | A 0.0% trade is neither win nor loss | Portfolio, Backtest | Keep (weak) |
| 8 | S272, C06-011 | ⏸ for an old close; "–" for no price | Actions, Portfolio, footers | Keep |
| 9 | C09-008 | A missing month is a gap, not 0.0 | Portfolio | Keep |
| 10 | C08-005 | My holdings: "Now" at equal weight | Actions | Keep |
| 11 | C05-045 | Name a trade not measured over 3 months | Actions | Keep |
| 12 | C09-023 | One footer sentence for ranked counts | Market, Sectors, Screener, Actions | Keep |
| 13 | C06-008, C08-029, C09-042 | "Date unknown" when the date check fails | Header, Configuration, Screener | Keep |
| 14 | C08-056 | "New high" everywhere; 520-week caption | Indices, Sectors, Actions | Keep |
| 15 | C06-028 | A missing FFill reads "–" | Screener | Keep |
| 16 | C06-012 | Data Gap column in words | Screener download | Keep |
| 17 | C09-041, T04-013 | Stop Loss, Chand Exit and ATR removed | Screener, download | Keep (weak) |
| 18 | C07-013 | "Has no qualified place" | Watchlist | Keep |
| 19 | C05-019 | 10-month percentile among daily readings | Market | Keep (judgement call) |
| 20 | C09-028 | Long heading words its larger side | Market | Keep |
| 21 | C05-017 | Pages use the ranking's EMA and 52W window | Market, Indices, stock page | Keep |
| 22 | S263 C-F6, C-F7 | Members of each date | Market, Nano tiles | Keep |
| 23 | C09-022 | By-index card stays on 50D | Market | Keep |
| 24 | S237 | Two changes after the approved preview | Indices | Keep |
| 25 | C06-004 | "At its 200D EMA" at 0.0% | Header bar | Keep |
| 26 | C01-020, C02-008 | A stamp with no zone is read as UTC | Configuration | Keep |
| 27 | C08-052 | What "about 22 bps" covers | Guide, Backtest | Keep |
| 28 | C05-002, C04-023 | No yearly rate under a year | Record summary, Backtest | Keep |
| 29 | C08-024 | Dividend note on non-default runs | Backtest | Keep |
| 30 | C08-022 | "Equal weights"; costs below statutory | Backtest | Keep |
| 31 | C08-025 | A missing index is named, not dropped | Backtest | Keep |
| 32 | C08-020, C08-021, C08-038, C06-023, C08-028 | Rounding: half up, compared as shown | Backtest, Dashboard | Keep |
| 33 | C04-019 | The download states the run's own rules | Backtest download | Keep |
| 34 | C06-031 | "At least 126 sessions"; "not checked" | Stock page | Keep |
| 35 | S277 | A dividend named only where rescaled | Stock page | Keep |
| 36 | S273 | Configuration on a phone | Configuration | Keep (weak) |
| 37 | C08-034 | The owner key leaves the address bar | Configuration | Keep |
| 38 | C07-024 | TradingView's attribution in the Guide | Guide | Keep |
| 39 | C09-034, C06-016 | Failures logged; two wordings still yours | Stock page, holdings | Keep the fix; wording yours |
| **B** | | **Data rules** | | |
| 40 | C04-034 | A split after a missing session | Price adjustments | Keep |
| 41 | C01-005 | Corporate actions on the deep history | Screener store | Keep |
| 42 | X00-013 | Prints before a gap of over a year | Screener store | Keep |
| 43 | S263 C-F2 | The NSE middle file keeps every column | NSE prices | Keep |
| 44 | C10-047 | TradingView label changes dated | Sectors in replays | Keep (weak) |
| 45 | C04-026 | Book's traded value needs 15 of 20 sessions | Model book risk | Keep |
| 46 | C04-018 (b) | Left as is: unranked holding's money | Model book plan | Keep |
| 47 | D2-006 | Left as is: when a month counts complete | Record | Keep |
| 48 | S198 (e) D1-D6 | The Ultra Nano Cap switch | Prices, record, pages | Keep; check at rehearsal 1 |
| 49 | S279 | SS's Friday run takes the lists first | Price fetch | Keep |
| 50 | C10-045 | An empty Screener store is held back | Publishing | Keep |
| 51 | C10-026, C10-030 | Refuse a list that shrinks or changes too much | Membership sync | Keep |
| 52 | C02-007 | Refuse a list under 90% of the last | Membership sync | Keep (weak) |
| 53 | C07-037 | Membership update's loss bound | Membership sync | Keep (weak for the 1000) |
| **C** | | **Internal checks** | | |
| 54 | S278 | Rehearse January on synthetic sessions | Launch rehearsal | Keep |
| 55 | K01-003 | A manual price build stops on a failed check | Price build | Keep |
| 56 | S271 | The alert scan names a failed catch-up run | Alerts | Keep |
| 57 | C12-001 | Production QA's severities | Production QA | Keep |
| 58 | X00-004 | Which docs the path check skips | Doc check | Keep |
| 59 | (round 9) | Continuity audit: gaps over 5 days in a year | R2 price audit | Keep |
| 60 | S263 | The date audit's three allowed dates | Date audit | Keep |
| 61 | T01-021, T02-012 | Two checks moved from tests to the sync | Corporate-action log | Keep |
| 62 | K01-021 | Left as is: two publishers' race | Publishing | Keep |

---

## A. Pages: wording and figures

### 1. S284: the check evening and a closed month

**What we decided.** Under your S245 rule, the book is ranked at the second-last close. On the evening after that
close, the pages now say the check has happened, not that it is still to come. A finished month no longer reads
"so far". Portfolio names the next check by its date. The note "a rough guide until the book has a year" shows only
while the book spans less than a calendar year.

**Example.** The figures below are from rehearsal 0's sandboxes on 30 Dec, 31 Dec and 2 Jan (S278), not from the live
site. Source: `docs/archive/S284_BEFORE_AFTER_2026-12-05.md`.

| Page | Before | After |
|---|---|---|
| Actions | "What the model book would trade at the next rebalance, if today's prices hold." | "What the model book trades at the 31 Dec close, ranked at the 30 Dec close." |
| Actions | "0 sessions away · fills Thu 31 Dec" | "checked at the 30 Dec close · fills Thu 31 Dec" |
| Dashboard | "The book is up 0.4% so far in December" | "The book was up 0.4% in December" |
| Portfolio | "Month so far · Dec" | "Whole month · Dec" |
| Stock page | "The rules are checked at the month-end close, next on 30 Dec 2026" | "… checked once a month, next at the 30 Dec 2026 close" |

**Why.** Your S245 rule (1 Dec): from the January 2027 book, "ranked on the month's second-last close, bought at its
last close". The old words described the old timing. Rehearsal 0 found all four faults.

**If you reverse it.** The four wordings go back. Then 34 tests and the 13 requirement markers that now accept both
wordings would need trimming. Work: not recorded (one PR). Your four sub-answers of 6 Dec (A, A, A, then B
"Approved") are not part of this question.

**My recommendation: keep.** From 30 Dec the old words are wrong under your own S245 rule.

### 2. S261 (#750): the Dashboard headline on the night the book is bought

**What we decided.** On the day the book is bought, it has no return yet. The headline now says so instead of
disappearing.

**Example.** On 1 Dec 2026 the Dashboard's headline and its date line were missing, and the Dashboard requirement check
failed. After the fix: "The December book was bought at the 1 Dec close; its first move is the next session's."
Sources: commit 0351111 (#750), `src/ui/views/dashboard_home_view.py` `brief_head`.

**Why.** HANDOVER line 144 calls this "decided by benchmark". The only benchmark on record is S237 G1's headline form,
taken from tipsheet.markets ("The Nifty 50 fell 1.1%; small caps rose 0.5%"). That covers the shape of the headline,
not the night the book is bought. No dated benchmark covers this case.

**If you reverse it.** Not recorded. The sentence is one line in `brief_head`. Removing it would bring back the empty
headline and the failed check.

**My recommendation: keep (weak evidence).** The benchmark is thin, but a missing headline is worse than this sentence.

### 3. C08-016: one phrase for when the book trades

**What we decided.** Four places now use one phrase for the trade timing: the Backtest's settings help, its "What was
tested" line, its download and the Guide's five steps.

**Example.** On the Backtest's help, "21 = monthly: the signal is each calendar month's last close, the purchase the next
session's close (the live system)" and "rebalanced monthly, at the month's last close" now read "ranked on the
month's second-last close, bought at its last close". A run that used the old rule says "ranked on the month's last
close, bought at the next month's first session". Sources: commit 0d12718 (#763), `src/engine/rebalance_calendar.py`
`TIMING`.

**Why.** Your S245 rule (1 Dec). HANDOVER and ALL_FINDINGS call this "decided by benchmark", but the commit says
"Wording decided by the owner's own S245 rule and the pages' existing sentences". The commit is right.

**If you reverse it.** Not recorded. One constant feeds every place, so a new wording is a one-line change.

**My recommendation: keep.** It states your own rule.

### 4. C04-038 (b): a month within 0.1 points of the market is "level"

**What we decided.** The Dashboard now compares the book's month with the market to 0.1 points, as it already did with
the momentum indices. A month within 0.1 points is called "level" and named.

**Example.** Before, the book counted as "behind" whenever its return was equal to or below the market's, even by 0.01
points. After, the tile reads in the form "Behind in Feb; level in Jan". No 2026 month changes today: the closest gap
is 0.33 points (February, the 750). Sources: HANDOVER line 170; ALL_FINDINGS C04-038; #788.

**Why.** By rule: the momentum indices on the same page already use "within a rounded 0.1 is level". One page, one
rule.

**If you reverse it.** Comparison goes back to raw "equal or below is behind". Nothing shown today changes either way.
Work: not recorded.

**My recommendation: keep.** It gives one rule for the page and moves nothing today.

### 5. C08-043: the foreign-buying label and a failed test's reason

**What we decided.** (a) The "Heavy foreign buying" label now says what its "on" state measures. (b) A failed signal
test now gives the reason it actually failed. FPI means foreign portfolio investors.

**Example.** Source: HANDOVER lines 174-175.

- (a) "FPI net, last 20 sessions, ₹ thousand Cr · top quarter of months: on" → "… · month so far in the top quarter of
  months: on". The cells still hold the 20-session totals.
- (b) The page could only say "the halves disagree" or "under the 1-point bar". It can now also say "both halves point
  the other way" or "a half of the record has no months on or none off". The two failures stored today, the rebound
  and the participation jump, still read "the halves disagree", so the page does not change today.

**Why.** By rule: a label must say what it measures. The "on" state was always the month so far against the monthly
cut-off.

**If you reverse it.** Not recorded. It is one label and one function, `signal_tests.fail_reason`. Not built, and
yours to decide: showing the month so far as the "Now" cell, which would move a figure.

**My recommendation: keep.**

**Changed by practice, 7 Dec 2026 (option B). You approved the preview, 7 Dec: "approve item 5 as shown, including the
new "on" wording approved".** A bullet graph (Few) and Power
BI's KPI visual show the measure that sets a state beside its target. The row's last cell now shows the month so far
beside the cut: "Dec so far +₹12.7 thousand Cr; ₹14.6 thousand Cr in the month turns it on". An "on" row in the month
says what turns it off; "settled for the month" only once the month has ended. The "Now" cell is unchanged.

**Written to rule 2 after the approval (7 Dec).** The preview printed "₹12.7 thousand Cr". Your number sheet's rule 2 (22 Nov) writes a sum under a lakh crore in whole crore, "₹38,000 Cr", and the number-format audit failed on the decimals. The row now reads "Dec so far +₹13,000 Cr; ₹15,000 Cr in the month turns it on"; within a thousand of the cut both are shown to the crore ("₹14,560 Cr" against "₹14,580 Cr"). What the row says is as approved; only the number form changed. Screenshot sent 7 Dec; the owner, 7 Dec: "Good, no approval required".

### 6. S263 and S270: "the latest day published"

**What we decided.** Some figures come from a file that ends a day before the page. Those pages now say the figure is
from the latest day the file has, instead of silently showing an older date. Market's long chart adds the sessions
after the file from today's prices.

**Example.**

- **Dashboard.** The Foreign tile's dates gain ", the latest day published" (NSDL publishes a day late; #750,
  0351111).
- **Backtest.** On 3 Dec, "December so far, to 2 Dec 2026" → "December so far, to 2 Dec 2026, the latest day
  published in NSE's long price file, is not in the table: …" (TODO S270, #776).
- **Market.** On 3 Dec the long chart ends on 47%, from that day's prices. The file ended on 2 Dec at 45.86%.

**Why.** S263 says "taken by industry practice". S270 uses S164's rule words: a date older than the page's session must
say why. CI's date check failed on main and on every PR on 3 Dec (run 47200210601).

**If you reverse it.** Not recorded. Wording in two places and the chart's added sessions go back, and the date check
fails again on any evening the file is a session behind. Not checked (S270): the live and file readings on a common
day.

**My recommendation: keep.** Without it, readers see an older day with no reason given.

### 7. C09-009: a 0.0% trade is neither a win nor a loss

**What we decided.** Portfolio and Backtest now both count a closed trade of exactly 0.0% as neither a win nor a loss.

**Example.** No example on record: no trade is named. What changed: Portfolio counted 0.0% as a loss and Backtest did
not, so the same flat trade was a loss on one page and not on the other. Illustration, not on record: a stock carried
at a flat close and sold at its buy price returns exactly 0.0%. No figure shown on 1 Dec changed (HANDOVER line 150).

**Why.** By benchmark. NinjaTrader 8's statistics, pyfolio's round_trips and the TradeStation report count it as
neither. QuantConnect LEAN counts it as a loss, and backtrader as a win.

**If you reverse it.** Pick one of the other two counts for both pages. Work: not recorded.

**My recommendation: keep (weak).** The benchmarks split three to two. The real gain, one rule on both pages, holds
whichever count you choose.

### 8. S272 and C06-011: ⏸ for a stock on an old close; "–" for one with no price

**What we decided.** Actions and Portfolio show ⏸ beside a stock that has no close on the page's day. The page footers
count such stocks. A holding with no price at all reads "–" and is left out of the totals.

**Example.** Source: HANDOVER line 172; #789, 0c8ca32.

- The hover text reads "No close on 3 Dec 2026; priced at its 30 Nov 2026 close."
- These footers add "1 on an old close": Market, Sectors, Screener, Actions, and Portfolio's "20 holdings".
- Before C06-011, a holding with no price at all stopped the Portfolio page.

**Why.** You chose "Mark + count" on 4 Dec. Two details were decided by rule:

- The clause shows only when the count is above 0, so the approved sentence is unchanged on other days.
- "–" is the house mark for a missing figure.

**If you reverse it.** Not recorded. One alternative is to show the clause always ("0 on an old close").

Left for you, because it touches model-book money: `book_series` still counts a holding with no print at all as cash
not invested.

Suggestion, not built: also name the stock in the footer ("1 on an old close (SHUKRAPHAR, 30 Nov)"), since a phone
shows no hover. Its cost is a longer footer on those days. I recommend it.

**My recommendation: keep.**

### 9. C09-008: a missing month is a gap, not a 0.0 bar

**What we decided.** Portfolio's "Month by month" chart shows how far the book was ahead of the market each month. A
month with no market return now shows as a gap.

**Example.** No example on record: no month is named. Before, such a month showed as a bar of 0.0 labelled "0.0".
Source: ALL_FINDINGS C09-008.

**Why.** By rule: a missing figure is not zero. Item 15 uses the same rule.

**If you reverse it.** Not recorded.

**My recommendation: keep.** A "0.0" bar claims the book matched the market.

### 10. C08-005: My holdings, "Now" at equal weight

**What we decided.** For your own holdings, Actions says its "Now" weights are assumed equal.

**Example.** "Now: each stock at its weight today, after it has moved since the last fill." → "Now: your holdings at
equal weight (your share counts are not known)". The model book's note is unchanged. Sources: #788; ALL_FINDINGS
C08-005.

**Why.** By rule: the page must not say what it does not know.

**If you reverse it.** Not recorded; it is one note.

**My recommendation: keep.**

### 11. C05-045: Actions names a trade it could not measure over 3 months

**What we decided.** A past trade measured over its month but not over the 3 months after it is now named, not left
out of the figures without a word.

**Example.** The page now says, under the 3-month figures: "… could not be measured over the 3 months after the trade
and is left out of the figures over 3 months." Source: HANDOVER line 209.

**Why.** By rule: S193 B's promise, "a name with no price is named, not dropped".

**If you reverse it.** Not recorded.

**My recommendation: keep.**

### 12. C09-023: one footer sentence for ranked counts

**What we decided.** Market, Sectors, the Screener and Actions say how many stocks are ranked in one sentence.

**Example.** "1,000 stocks ranked; 0 with a price gap, 1 with a short history." Actions had read "1000 … none with".
Source: #788; HANDOVER line 170.

**Why.** By rule: the newer approval wins. This is the wording of the S237 previews, just as your 4 Dec answer on "52W"
kept S237's wording.

**If you reverse it.** Not recorded; it is one function, `formats.ranked_counts`.

**My recommendation: keep.**

### 13. C06-008, C08-029, C09-042: "date unknown" when the date check fails

**What we decided.** Sometimes the check that dates the prices fails itself. The page now says the date is unknown,
instead of looking current.

**Example.** Before, the header dropped its date and the "Late:" warning, so the page looked current. Configuration's
footer then called the same check again and crashed the page. After:

- The header reads "Late: Prices · date unknown".
- The Screener reads "Prices carry no date, so they may be old".

Sources: ALL_FINDINGS C06-008, C08-029, C09-042; `src/ui/components.py`. No real failure is dated on record; this is a
failure path.

**Why.** By rule: the code's own promise that a page must never look current when it may not be.

**If you reverse it.** Not recorded.

**My recommendation: keep.**

### 14. C08-056: "New high" everywhere; the Indices table's 520 weeks

**What we decided.** (a) Every page uses the Screener's "New high". (b) The Indices value table says it lists ten
years.

**Example.** Source: HANDOVER lines 176-177.

- (a) "at high" (Indices, Sectors) and "at the high" (Actions), each used within 0.05% of the high → "New high". A gap
  under 0.05% now reads "0.0%", as on the Screener.
- (b) The table's text adds "The table lists the latest 520 weeks, ten years; the chart has every week."

**Why.** By rule: the Screener's word and rule (your 7 Nov rule, SCREENER_REQUIREMENTS row 8: at the high itself). Not
built: a table of every week.

**If you reverse it.** Not recorded.

**My recommendation: keep.**

### 15. C06-028: a missing FFill reads "–"

**What we decided.** On the Screener, a stock with no FFill figure shows "–" and does not sort.

**Example.** Before, a missing FFill read "0.0%" and sorted as zero, among the cleanest stocks. Source: HANDOVER line
179.

**Why.** By rule: missing is not zero.

**If you reverse it.** Not recorded.

**My recommendation: keep.**

### 16. C06-012: the download's Data Gap column in words

**What we decided.** The Screener's CSV file now gives its Data Gap column in words.

**Example.** Before, a stock flagged 🔴 got a blank cell, the same as a clean stock, and a carried stock kept the ⏸
symbol that the file is meant not to contain. After, the cell reads "Gap", "ranked on its last print", or both.
Sources: ALL_FINDINGS C06-012; `src/ui/export.py` `gap_words`.

**Why.** By rule: the download carries no emoji (S236 F19, which you approved on 28 Nov), so the marks need words.

**If you reverse it.** Not recorded.

**My recommendation: keep.**

### 17. C09-041 and T04-013: Stop Loss, Chand Exit and ATR removed

**What we decided.** These were removed from the code, the Screener and the download:

- the ATR, Stop Loss and Chand Exit columns
- the Screener's Exits group
- the ranking's intraday flag

**Example.** No page figure moved, because every price source is close-only and the pipeline already dropped these
columns. They showed nowhere. Source: ALL_FINDINGS T04-013.

**Why.** Your 22 Nov rule: "we don't have exit or SL so remove it". The weak point is scope: the open question was
whether your rule covered the download as well as the page. It was taken to cover both.

**If you reverse it.** Not recorded. Restored columns would stay empty on close-only prices.

**My recommendation: keep (weak on scope).**

### 18. C07-013: Watchlist, "has no qualified place"

**What we decided.** When the page cannot tell which filter a stock failed, it says so.

**Example.** For the same stock with both tick marks missing, the Watchlist row read "fails the 52W-high filter" and the
sentence for a renamed symbol read "fails both filters". Both now read "fails both filters", as the ranking reads a
missing tick as a failed filter; "has no qualified place" is said only when both ticks pass and the stock still has no
place (`src/ui/watchlist_lines.py` `fail_words`; `tests/test_s264_r11_ui_bugs.py`). Source: ALL_FINDINGS C07-013. The
cause was that two functions treated missing tick marks differently. (Corrected 7 Dec 2026: this item first said both
read "has no qualified place", which the code does not do.)

**Why.** By rule: the page must not say what it does not know.

**If you reverse it.** Not recorded.

**My recommendation: keep.**

### 19. C05-019: Market's 10-month percentile among daily readings

**What we decided.** Market's 10-month measure votes on today's reading. Its percentile is now also taken among daily
readings, not among month-end readings.

**Example.** On 2 Dec's data, four percentiles moved. The Nifty 50 went from 71st to 72nd and the Microcap 250 from 39th
to 36th. Source: HANDOVER line 158.

**Why.** By rule: compare like with like. The vote already uses today's reading; the 21 Nov staleness audit chose it.
The alternative is to keep the month-end history and add a page note "against month-end readings". That is a page
change, yours.

**If you reverse it.** Not recorded. The percentiles go back to month-end readings.

**My recommendation: keep (a judgement call).** Both are defensible. This one compares like with like and needs no
extra sentence.

### 20. C09-028: the long Nifty 500 heading words its larger side

**What we decided.** Market's long Nifty 500 heading states the larger share of days.

**Example.** "higher than on 38% of days" → "lower than on 62% of days". Source: HANDOVER line 182.

**Why.** By rule, after your 4 Dec "One rule: strictly higher".

**If you reverse it.** Not recorded.

Still open and yours: Indices' approved S203 template says "at or above" and the Dashboard's momentum split says "at or
below". Both count ties to one side, against your "strictly higher".

**My recommendation: keep.**

### 21. C05-017: the pages use the ranking's 50D EMA and 52W window

**What we decided.** You approved the change on 4 Dec. The direction was decided by rule: the pages take the ranking's
settings, not the other way round.

**Example.** Source: HANDOVER line 203.

- The 50D EMA counts a stock from its 30th print. The pages had asked for 40.
- The 52-week high and low use the last 365 days, rolling, from the last session on or before the same date a year
  back. The pages' window had started one session later.
- On 2 Dec's data the latest readings are unchanged. Total Market's net new highs differ on 250 of 1,263 sessions, by
  at most 1.08 points.

**Why.** By rule: the ranking is the product. The 30 prints are your 10 Nov setting (EMA_MIN_PRINTS).

**If you reverse it.** Put `breadth.ema_warmup` back to `ma_warmup`, and `rolling_year` back to a 365-day window in
`breadth._rolling_extremes` and `market_questions`. This is recorded.

**My recommendation: keep.**

### 22. S263 C-F6 and C-F7: count the members of each date

**What we decided.** Market's Today's charts and Nano's momentum tiles now count each index's members as they were on
each date, not today's members carried back.

**Example.** Source: TODO S263.

- **C-F6.** Market's Today's charts for the 750 count each date's members for every average and for the highs and
  lows. The new 50D and 200D EMA readings equal the file's to 0.01.
- **C-F7.** Nano's tiles price every member: 532 of 532, where the long file held 408. October's tile scores 396 stocks,
  not 332. On the 394 stocks in both sources, October's return differs by a median 0.00 points, with one over 1 point:
  VERANDA's 6 Oct demerger, a lead for a data check.

**Why.** "Taken by industry practice" (HANDOVER line 145). Measuring on today's members alone gives survivorship bias.
No benchmark site is named on record.

**If you reverse it.** Not recorded.

**My recommendation: keep.**

### 23. C09-022: the by-index card stays on 50D and says so

**What we decided.** Market's "Participation by index" card always uses the 50-day average, whatever periods the reader
picks. It now says "above 50D" so the reader knows.

**Example.** No before/after figure on record. Source: ALL_FINDINGS C09-022.

**Why.** By rule: following the reader's pick would be a new figure, not a fix.

**If you reverse it.** Not recorded.

**My recommendation: keep.**

### 24. S237: two changes after you approved the Indices preview

**What we decided.** Two changes were made after your "Approved" of 29 Nov, both by your earlier rules.

**Example.** Source: `docs/archive/S237_FULLPAGE_BEFORE_AFTER_2026-11-29.md` lines 54-55.

- The sign tint came off the calendar-year and quarter tables.
- The note "NSE's P/E for Nifty Total Market starts at its launch, 15 Oct 2021" was lost in the move. It is back
  under "Valuation, the whole record".

**Why.** INDICES_REQUIREMENTS #11, "Figures carry only the sign colour, no heat colours", and your 28 Nov rule against
silent drops.

**If you reverse it.** Not recorded.

**My recommendation: keep.**

### 25. C06-004: "at its 200D EMA" when the gap reads 0.0%

**What we decided.** The header bar says "at" when the gap rounds to zero.

**Example.** "0.0% below its 200D EMA" → "at its 200D EMA". Source: HANDOVER line 152.

**Why.** By rule, by analogy with S203 rule 4: "level" when a figure reads zero.

**If you reverse it.** Not recorded.

**My recommendation: keep.**

### 26. C01-020 and C02-008: a time stamp with no zone is read as UTC

**What we decided.** Configuration reads a sync time stamp that has no time zone as UTC, the clock of the machines that
write it. The writer now adds the zone too.

**Example.** 2 Dec's stamp, 14:33:05, sits in the sync commit dated 14:37:06 +00:00, so it is shown as 20:03 IST.
Source: HANDOVER line 152.

**Why.** By rule: a stamp is read in the clock that wrote it. The commit time shows it was UTC.

**If you reverse it.** Not recorded.

**My recommendation: keep.**

### 27. C08-052: what "about 22 bps" covers

**What we decided.** The Guide and the Backtest now use one sentence for the statutory part of trading costs.

**Example.** The Guide named STT and stamp duty only, and the Backtest's help listed four parts. Both now say: "STT
(0.1% on the buy and on the sell), stamp duty (0.015% on the buy), and the exchange and SEBI fees with GST on them take
about 22 bps". At zerodha.com/charges' rates, read 4 Dec 2026, it comes to 22.25 bps. Source: HANDOVER line 178.

**Why.** By rule: one fact, one sentence. Not checked: NSE's own circular for the exchange fee.

**If you reverse it.** Not recorded.

**My recommendation: keep.**

### 28. C05-002 and C04-023: no yearly rate under a year

**What we decided.** A return over less than a year is no longer scaled up to "a year".

**Example.** Source: HANDOVER lines 158 and 196; ALL_FINDINGS C05-002.

- **Record summary.** One month of +8.2% (Nifty 1000) became about +157% "a year". The Nifty 500 record's 11 months
  read +55.6% a year; it now reads none. No page reads this summary, so nothing shown changed there.
- **Backtest.** A run under a year shows "–" for "A year before costs", marked "needs 12 months". Before, it showed the
  part-year scaled to a year.

**Why.** By benchmark, the GIPS standards: "Returns for periods of less than one year must not be annualized" (GIPS
Q&A "Partial Period Returns Question 2", gipsstandards.org/?GIPSID=370, fetched 3 Dec 2026).

**If you reverse it.** Put `metrics.a_year_rate` back to `cagr` in `backtester.py`. This is recorded.

**My recommendation: keep.**

### 29. C08-024: the dividend note on runs other than the default

**What we decided.** The Backtest's dividend note subtracts the book's own dividend yield of 0.5% only on the default
run, where it was measured.

**Example.** The default run reads as before: 1.3%, 0.8 points. Other runs now say: "Against the index with every
dividend, the lead is up to {yield} points a year smaller than shown: these rules' own dividends were not measured
(the record's were about 0.5% a year, 2020–25)." The index yield comes from NSE's file, a mean of 1.252% from 21 Feb
2012 to 20 Nov 2026. Sources: HANDOVER line 159; `src/ui/views/backtest_view.py` `_dividend_gap`.

**Why.** By rule: the 0.5% was measured for the default rule only.

**If you reverse it.** Not recorded.

**My recommendation: keep.**

### 30. C08-022: "equal weights", and costs below the statutory part

**What we decided.** The Backtest's words follow the run's own settings.

**Example.** Source: ALL_FINDINGS C08-022; #784.

- "Monthly reset to 5%" was printed for any run → "monthly reset to equal weights". A 30-holding run resets to about
  3.3%.
- A 10 bps run read "10 bps … about 22 bps of it is statutory" → "10 bps a round trip, less than the statutory charges
  alone (about 22 bps), so every figure here is better than a real book would get."

**Why.** By rule: S203 rule 9, page numbers are read from the settings, not typed in.

**If you reverse it.** Not recorded.

**My recommendation: keep.**

### 31. C08-025: a missing index is named, not dropped

**What we decided.** When the Backtest cannot read an index's closes, it says so where the figure would have been.

**Example.**

- Round 1 (#763): "The Nifty Midcap 150's closes could not be read for this run, so the headline is against the Nifty
  500 and the universe's own index is not shown."
- Round 30 (5 Dec, HANDOVER line 208): "Nifty Total Market's closes could not be read for this run, so its column is
  not shown." The page also says that section 4's comparison and the dividend yield are not shown.
- Before, all of these dropped without a word.

**Why.** By rule: your 28 Nov rule that a universe run is measured against its own index, and the rule against silent
drops.

**If you reverse it.** Not recorded.

**My recommendation: keep.**

### 32. C08-020, C08-021, C08-038, C06-023, C08-028: rounding

**What we decided.** Figures are rounded half up, and two figures are compared as they are shown.

**Example.** Source: ALL_FINDINGS; TODO S264.

| ID | Before | After |
|---|---|---|
| C08-020 | "The rule is at its peak." above "Below its peak now −0.3%" | Both agree |
| C08-021 | A 49.95% win rate read "fewer than half won (50%)"; a run with no Sharpe printed "nan ± nan" | Both fixed |
| C08-038 | The split table's "53th" (seen on committed data) | "53rd" |
| C06-023 | 20.249 showed as "20.3" in the chart and "20.2" in the text | One rounding for both |
| C08-028 | Lookback weights ".00" and "1.00" beside ".25" | Two places, as "0.25" |

**Why.** By rule: the house formats (`src/ui/formats`) round half up.

**If you reverse it.** Not recorded.

**My recommendation: keep.**

### 33. C04-019: the Backtest download states the run's own rules

**What we decided.** The download's rules rows come from the run's own settings.

**Example.** Every run's file said "to the December 2026 book: signal on the last, filled on the next month's first",
though the Backtest's runs use the new rule throughout. The file now gives the run's own rows, for example "Weight
reset: At the March and September signals" and "New buys: 5% of the account at the last reset (or the first fill)".
Sources: ALL_FINDINGS C04-019; `src/engine/backtest_export.py`.

**Why.** By rule: the file promises it is "written from the settings of the run itself ... never from fixed text".

**If you reverse it.** Not recorded.

**My recommendation: keep.**

### 34. C06-031: "At least 126 sessions"; "not checked"

**What we decided.** Two phrases in the stock page's data check now read true at the boundary.

**Example.** "More than 126 sessions", shown for exactly 126 → "At least 126 sessions". A missing FFill read "none
carried forward" → "not checked". Source: ALL_FINDINGS C06-031; #784.

**Why.** By rule: the words must be true. This changed an approved template, st.data.1, so it needs you.

**If you reverse it.** Not recorded.

**My recommendation: keep.**

### 35. S277: a dividend is named only where the history was rescaled

**What we decided.** The stock page names a dividend as a corporate action only where its price history was rescaled at
it.

**Example.** On 5 Dec, 889 stock pages said their latest corporate action was a dividend and that "prices before it are
rescaled", which an ordinary dividend does not do. That live fault was fixed in #805. For large dividends, no page
qualifies today, so nothing more is built. The one large dividend NSE's adjuster took out, JAGRAN's ₹10 of 5 Jun 2026
(BSE: 78.20 to 66.81), is on a stock in none of the lists. Sources: TODO S277; HANDOVER line 213.

**Why.** By rule: the page says "rescaled" only where it is true.

You answered "Ok" on 5 Dec on whether the page names them, but HANDOVER still lists this as to confirm. If your "Ok"
covered it, this one is closed.

**If you reverse it.** Not recorded.

**My recommendation: keep.**

### 36. S273: Configuration on a phone

**What we decided.** On a phone, each freshness verdict sits under its date, and the Status column is hidden.

**Example.** Source: HANDOVER lines 189-194; #793.

- **Sources table.** Status was off the 412 px screen → it now sits under each date, and the column hides under 640 px.
- **Behind-rule label.** "… behind its rule" was grey → it is amber with "!".
- **Spacing.** The gaps between sections went from 56 and 50 px to 38 and 36 px. Two sliders that sat 63 px apart now
  sit 31 px apart.
- **Lost on a phone.** Sorting by Status.
- **Not met.** At 360 px the verdict is still cut by 13-21 px.

**Why.** By rule: PAGE_DESIGN §3, your 20 Nov rule: on a phone, a column that another cell already shows is hidden. Also
the 40 px spacing rule.

**If you reverse it.** Not recorded.

**My recommendation: keep (weak).** It fixes the 412 px phone in your screenshot, but 360 px phones still cut the
verdict.

### 37. C08-034: the owner key leaves the address bar

**What we decided.** Once Configuration reads your key, it removes the key from the address bar, and the match lasts
for the session.

**Example.** Before, the key stayed in the address bar, and so in browser history and in any link copied from it.
After, it is gone once read. The first request still carries it. Source: ALL_FINDINGS C08-034; #788. (The key itself
is never written here.)

**Why.** By benchmark: OWASP, no secrets in URLs.

**If you reverse it.** Not recorded.

Suggestion, not built: Streamlit's own sign-in (`st.login`, in the pinned version 1.67) instead of a key. It costs
setting up an identity provider and its secrets, and puts no key in any URL. It is recommended once the app has a
second user.

**My recommendation: keep.**

### 38. C07-024: TradingView's attribution in the Guide

**What we decided.** The Guide's questions end with TradingView's attribution notice and a link to tradingview.com.

**Example.** Before, the site had none. Source: ALL_FINDINGS C07-024.

**Why.** The charting library's licence requires it (its README, read 4 Dec 2026): "You shall add the 'attribution
notice' from the NOTICE file and a link to https://www.tradingview.com/ to the page of your website". It goes in the
Guide, not under each chart, because of your 20 Nov "Let's not show source". You are asked to confirm the place only.

**If you reverse it.** Not recorded. Removing it would break the licence.

**My recommendation: keep.**

### 39. C09-034 and C06-016: failures now logged; two wordings still yours

**What we decided.** The hidden failures were fixed or logged. The page words were left to you.

**Example.** Source: ALL_FINDINGS C09-034, C06-016; `src/ui/views/stock_view.py` lines 217-222.

- **C09-034.** When the stock page cannot read the results calendar, it shows "no events before the fill". The failure
  is now logged, but the page text is unchanged.
- **C06-016.** A buy price of ₹10,00,000 or more was saved as "1.23457e+06", and the holding was dropped on the next
  read. The storage is fixed. Entries that are skipped are still not named.

**Why.** By rule: log every fallback. The words themselves are yours (HANDOVER line 153: "Owner to choose").

**If you reverse it.** Not recorded.

**My recommendation: keep the fix.** For C09-034, I recommend the option already on record, "could not be read just
now", the words Actions uses.

**Done by practice, 7 Dec 2026.** GOV.UK's error-message pattern and NN/g's guidelines: say what failed and what to do,
and name what was skipped. C09-034: the stock page reads "The board-meeting calendar could not be read just now. Try
again later." where it said "no events"; the rule line before it stays. C06-016: Actions names the holdings it could
not read, "Not saved: “QUESS@abc”." (the first five, then "and N more"), with the form a holding takes ("e.g. HFCL
126.5, QUESS@340, TCS"), and says when entries past the first 200 were not saved.

---

## B. Data rules

### 40. C04-034: a split after a missing session

**What we decided.** A price step on the first print after a missing session counts as a split only when NSE's own
action file lists a split, bonus or consolidation inside the gap.

**Example.** Flagging every step across a gap would wipe out 63 real moves, among them PSB's fall in April 2025. Of
NSE's 250 such actions, 124 fall in a gap, and every one is already restated. The rule adds 0 new flags. Source:
commit 0d12718 (#763).

**Why.** By rule: NSE's file is the source for corporate actions, so a real fall is not erased.

**If you reverse it.** Not recorded.

**My recommendation: keep.**

### 41. C01-005: corporate actions on the deep history

**What we decided.** Screener's whole price store now gets the same corporate-action pass as the 400-day window. That
store is read by the stock page and the page statistics.

**Example.** No figure moved on 2 Dec, because Screener has restated all 37 logged events. Source: HANDOVER line 151.

**Why.** By rule: one basis for every reader.

**If you reverse it.** Not recorded.

**My recommendation: keep.**

### 42. X00-013: Screener prints before a gap of over a year are dropped

**What we decided.** If a stock has no Screener price for more than a year, the prices before the gap belong to another
listing and are dropped.

**Example.** Sources: ALL_FINDINGS X00-013; HANDOVER line 171.

- **PIRAMALFIN.** Its Screener page carried DHFL's history: 247 weekly closes from 23 Sep 2016 to 11 Jun 2021 (₹292.75
  to ₹16.70), then nothing until Piramal Finance listed on 7 Nov 2025 at ₹1,323. All 247 equal NSE's DHFL closes to the
  paisa.
- **Scope.** Ten stocks are affected in the 1 Dec store. Four match an earlier NSE ticker: PIRAMALFIN = DHFL, HEXT =
  HEXAWARE, ORCHPHARMA = ORCHIDPHAR, SWANDEF = RNAVAL.
- **Effect.** Ranked with and without the rule: the same 1,202 ranks and Short History flags. Only the stock page's All
  chart changes.

**Why.** By rule, not by symbol: more than a year with no price means a different listing.

Not checked: the other six (ALGOQUANT, DIACABS, DOLPHIN, EFCIL, ELLEN, VINCOFE) against BSE, and past months. It
applies from now on only.

**If you reverse it.** Not recorded.

**My recommendation: keep.** The six unchecked names are a small open item.

**Your answer, 7 Dec 2026: "A. Keep the gap rule."** The six names stay a small open item: their earlier prints match
no NSE ticker, so it is not shown that they are another listing. If one is the same company after a suspension of more
than a year, the rule drops its own history from the stock page's All chart; no rank changes.

### 43. S263 C-F2: the NSE middle file never drops a column

**What we decided.** A stock that leaves today's lists keeps its price history in NSE's middle file.

**Example.** No example on record: no stock is named. The rule in the code (`scripts/sync_nse_prices.py`
`merge_sessions`) reads: "A column already on file is never dropped, history included ... a stock that leaves today's
lists keeps the closes a past month's book or replay was priced on."

**Why.** "Taken by industry practice" (HANDOVER line 145): history without survivorship bias.

**If you reverse it.** Not recorded. Past books could no longer be repriced on the closes they used.

**My recommendation: keep.**

### 44. C10-047: TradingView label changes are dated

**What we decided.** A change to a stock's TradingView sector label is stored with its date. Replays use the label in
force at each signal.

**Example.** No example on record. No change has been recorded yet, so nothing moves, and labels before 4 Dec are
undated. Source: ALL_FINDINGS C10-047.

**Why.** By rule: a replay must use what was known at the time.

**If you reverse it.** Not recorded.

Note: S226 (your 24 Nov rule) replaces TradingView's sectors with NSE's four levels. Once that lands, check that this
file still has a reader.

**My recommendation: keep (weak).** There is nothing to see until a change is recorded.

### 45. C04-026: the book's traded value needs 15 of 20 sessions

**What we decided.** The model book's 20-day traded value uses the ranking's rule: 15 of the 20 sessions must have
trades. A stock below that is named as a gap.

**Example.** No stock example on record: 0 of 90 holdings were affected on 2 Dec, and no page shows the figure. Source:
HANDOVER line 197.

**Why.** By rule: the ranking's own `liquidity.MIN_SESSIONS`.

**If you reverse it.** Not recorded.

**My recommendation: keep.**

### 46. C04-018 (b), left as is: an unranked holding's money

**What we decided.** Nothing was changed. When a holding leaves the ranking, the plan frees its money the same way the
record does.

**Example.** No example on record. The finding's proposed fix would make the Kite basket buy less than the record. The
Kite basket is the order list made for Zerodha's Kite app. Source: HANDOVER line 206.

**Why.** By rule: the basket must match the record.

**If you reverse it.** The basket and the record would differ. It touches model-book money, so it is not taken alone.

**My recommendation: keep.**

### 47. D2-006, left as is: when a month counts as complete

**What we decided.** Nothing was changed. A month still counts as complete at the next month's first session.

**Example.** No example on record. Illustration, not on record: November counts as complete at December's first
session, one to three days after its last close.

**Why.** By rule: counting it at its last session would need a second valuation rule in the after-tax replay (HANDOVER
line 206).

**If you reverse it.** That second valuation rule would be needed. Work: not recorded.

**My recommendation: keep.**

### 48. S198 (e), D1 to D6: the Ultra Nano Cap switch

**What we decided.** Six decisions for the January 2027 switch. This is a plan, not yet merged; it is due before the
31 Dec signal.

**Example.** Sources: HANDOVER line 214; `docs/archive/S198E_PLAN_2026-12-05.md`.

- **D1, one store.** The band's names move into the Screener store the app loads, about 27% more names.
- **D2, dated.** The rule is dated from 2027-01, so October to December replay unchanged.
- **D3, Nano's own list.** Nano's former members are counted against Nano's own list, so PFIZER, a past member now in
  the 750, is priced on Nano's pages. Nothing moves today.
- **D4, Combined retired.** Combined's last month is 2026-12. Its record is kept and marked retired, under your 22 Nov
  "Combined retired".
- **D5, former members.** December's list counts as former members, tracked down to ₹500 Cr.
- **D6, Sell with a reason.** On Actions, a model-book holding off the month-end list reads Sell with its reason.

**Why.** By rule: each follows a rule already on record, as above.

**If you reverse it.** Each decision is its own PR: PR 1 prices, PR 2 record and freeze, PR 3 pages. Rehearsal 1,
around 18 Dec, shows you the January book before and after. This is recorded.

**My recommendation: keep, and look at rehearsal 1.**

### 49. S279: SS's Friday run takes the ranked lists first

**What we decided.** SS's weekly Friday run fetches the 750, the Nifty 1000 and the Nano list first, then the rest,
starting with the stocks served longest ago.

**Example.** The run covers 1,400 stocks, but it went A to Z through 1,645. So 48 of the 750 at the end of the alphabet
got no fetch on 4 Dec, and WIPRO had none since 7 Oct. Now the three lists come first (1,230 stocks, all reached), then
the rest every second Friday. It uses the same requests at the same pace. Source: HANDOVER line 215.

**Why.** By rule: the check before publishing needs the ranked stocks.

**If you reverse it.** Not recorded. Still yours: more rounds, for a weekly turn of the rest (TODO S279).

**My recommendation: keep.**

### 50. C10-045: an empty Screener store is held back

**What we decided.** A new Screener store that is empty is not published.

**Example.** No example on record. A missing SS or NSE store still only warns (S92). Source: HANDOVER line 154.

**Why.** By rule: never publish an empty dataset over a good one.

**If you reverse it.** Not recorded.

**My recommendation: keep.**

### 51. C10-026 and C10-030: refuse a list that shrinks or changes too much

**What we decided.** Two limits on index lists:

- A Nano Cap list more than 20% shorter than the month before is refused.
- A Total Market snapshot that adds or removes more than 15% of members is refused.

**Example.** The largest Nano Cap fall on file is 4%, from Sep to Oct 2026. The largest real Total Market change is 59
of 750 (7.9%), on 30 Mar 2026. Overrides: `--allow-shrink` and `--force`. Source: HANDOVER line 164.

**Why.** By rule: the general 10% limit is too tight for a list above a fixed market-cap floor, which moves with the
market.

**If you reverse it.** Not recorded.

**My recommendation: keep.** The limits sit well above the largest real change on file.

### 52. C02-007: refuse a downloaded list under 90% of the old one

**What we decided.** A downloaded index list shorter than 90% of the one it replaces is refused, and the old list is
kept.

**Example.** No example on record. A real reconstitution that shrinks a list by more than 10% would stop the sync
loudly and need an override. Source: HANDOVER line 165.

**Why.** By rule: the same 10% feed rule.

**If you reverse it.** Not recorded.

**My recommendation: keep (weak).** Unlike items 51 and 53, the 90% is not set against history on file.

### 53. C07-037: the membership update's loss bound

**What we decided.** The membership update refuses an index that would lose more than twice its largest one-date
removal on record. The bound is rounded up to 5% and is at least 20%.

**Example.** The bounds: Nifty 50 20%, Next 50 65%, Midcap 150 25%, Smallcap 250 35%, Microcap 250 60%, Total Market
20%. The Nifty 1000 has no history, so it takes the 20% floor, an estimate. The update prints an error but exits 0, so
the sync's later steps run. Source: ALL_FINDINGS C07-037.

**Why.** By rule: each bound comes from that index's own history.

**If you reverse it.** Not recorded.

**My recommendation: keep (weak for the Nifty 1000).**

---

## C. Internal checks

### 54. S278: rehearse January on synthetic sessions

**What we decided.** The January cycle is rehearsed with made-up sessions after the last real close, in a separate copy
of the code running on a faked clock. The switch dates are not moved back a month.

**Example.** Rehearsal 0 ran on 5 Dec. Ten ledgers froze and replayed PASS, and the pages were clean. It found the four
wording faults that became item 1. Source: `docs/archive/S278_REHEARSAL_0_2026-12-05.md`.

**Why.** By rule: test the code that will run. The alternative (plan, line 80) is to move the switch dates back one
month and use November's real closes. It is about half a day cheaper and uses real prices, but it gives up two things:

- It misses the year boundary.
- It tests edited code, since the dates live in at least five places. A date the edit misses would pass the rehearsal
  and fail on 1 Jan.

**If you reverse it.** Not recorded.

**My recommendation: keep.**

### 55. K01-003: a manual price build stops on a failed check

**What we decided.** A manual build of the long price file now stops on a failed step check, as the nightly build
already did. Passing it needs `steps_override` with a reason, and the reason goes into the run's summary.

**Example.** The check catches "a one-day move of 50% or more that Screener does not have". Source: ALL_FINDINGS
K01-003.

**Why.** By rule: one gate for every build.

**If you reverse it.** Not recorded.

**My recommendation: keep.**

### 56. S271: the alert scan names a failed catch-up run

**What we decided.** The alert scan runs three times a day. It now puts a failed catch-up run on the "Scheduled workflow
failing" issue, or opens one.

**Example.** On 3 Dec, fii_dii run 47199061122 was named on #772, and results_calendar run 47199065547 on #773. Before,
nothing alerted on such a run while an issue was open. Source: HANDOVER line 188.

**Why.** By rule: a failure is reported, never silent.

**If you reverse it.** Drop `unreported_failure` and `ran` from `scripts/alert_green_scan.py`. This is recorded.

**My recommendation: keep.**

### 57. C12-001: Production QA's severities

**What we decided.** Production QA sorts browser errors by whose they are.

**Example.**

- The app's own errors fail as APPLICATION.
- A 5xx from the hosting wrapper or CDN fails as INFRASTRUCTURE.
- No websocket fails as QA.
- Errors from third parties and the wrapper's 4xx only warn.

A known-noise list holds six 404 addresses seen across 100 runs, plus one 403. Source: commit 0d12718 (#763).

**Why.** By rule: a red run should mean our site is broken.

**If you reverse it.** Not recorded.

**My recommendation: keep.**

### 58. X00-004: which docs the path check skips

**What we decided.** A new check, `scripts/doc_refs_audit.py`, fails CI when a living doc names a file path that does
not exist. History is exempt:

- `CHANGELOG.md`
- `docs/archive/`
- `PENDING_DELETIONS.md`
- dated files
- docs marked Superseded

**Example.** The audit found 35 broken paths, 24 of them still there when the check was built. Source: commit 0d12718
(#763).

**Why.** By rule: history records what was true then. Every session reads the living docs.

**If you reverse it.** Not recorded.

**My recommendation: keep.**

### 59. The continuity audit: gaps over 5 days within a year

**What we decided.** `scripts/r2_session_continuity_audit.py` fails a gap of more than 5 days within 365 days of the
last session.

**Example.** The 1 Dec release has 34 older holes, from 23 Sep 2016 to 7 Jun 2024. The longest is 12 to 20 Jan 2024,
8 days. All fall before the window, so the release passes. Until 3 Dec the audit read no gaps at all, and an empty
dataset passed. Source: HANDOVER line 165.

**Why.** By rule: the 12-month lookback reads that year.

**If you reverse it.** Not recorded.

**My recommendation: keep.**

**Changed by practice, 7 Dec 2026.** Zipline checks a daily price file against every session of the exchange's
calendar, so one missing session fails. The audit now does the same for the last 365 days, from
`src/loaders/nse_calendar.py`, and names a held day NSE cannot have traded. NSE's holiday file holds 2026 only, so for
4 to 31 Dec 2025 it checks only that no held day is a weekend or a fixed holiday, and names 2025 as not listed. The
4 Dec release holds all 229 sessions NSE lists from 1 Jan to 4 Dec 2026. The gap rule over 5 days stays.

### 60. S263: the date audit's three allowed dates

**What we decided.** The page-date audit allows three dates that are not data ends.

**Example.** Source: `scripts/_page_dates.mjs` ALLOW.

- **Configuration:** "Nifty 500 as it stood, Jan 2010 to Nov 2026, 20 holdings", the window of the 28 Nov rule study.
- **Dashboard:** "Latest · … Foreign, on the exchanges", finished months summed over 12 months.
- **Backtest:** "the record's rule to Oct 2026", a rule period (S111).

**Why.** "Taken by industry practice" (HANDOVER line 145). These are periods, not stale data.

**If you reverse it.** Not recorded. The audit would fail on these three lines.

**My recommendation: keep.**

### 61. T01-021 and T02-012: two checks moved from the tests to the sync

**What we decided.** The checks on the corporate-action log and on `benchmarks.csv` now run as warnings on every sync,
not in the unit tests.

**Example.** No example on record: no caught hand edit is on file. The trade-off is that a hand edit to the log in a PR
is now caught at the next sync, not on the PR itself. Source: HANDOVER line 212.

**Why.** By rule: the tests check code. The data is checked where it is written.

**If you reverse it.** Not recorded.

**My recommendation: keep.**

### 62. K01-021, left as is: two publishers' race

**What we decided.** Nothing was changed. Two publish jobs can run at once, and that was left alone.

**Example.** No example on record. Both jobs write only objects that never change once written, and `current.json` goes
to whichever finishes last, between two valid versions of the same day. Source: HANDOVER line 206.

**Why.** By rule: the race is harmless, and running the jobs one at a time would queue behind a backfill of up to 350
minutes.

**If you reverse it.** Not recorded.

**My recommendation: keep.**

---

## Records that disagree

| What | Says | But |
|---|---|---|
| D2-002 | HANDOVER line 136 (item 4): "For the owner: D2-002" | Line 166 and ALL_FINDINGS: "D2-002 yes from 2027-01" (owner, 4 Dec) |
| Retirements, C04-045 | Line 136: "three keep-or-delete choices for the owner"; line 151: "For the owner: C04-045 ... three retirements" | Line 166: retirements answered 4 Dec; C04-045's premise answered 4 Dec ("is my requirements") |
| S236 F19 | HANDOVER line 149: "the export format is the owner's choice" | TODO S236: "owner, 28 Nov: 'With your recommendation ...'", built 28 Nov |
| C08-016 (item 3) | ALL_FINDINGS: "decided by benchmark" | Commit 0d12718: "decided by the owner's own S245 rule" |
| S261 headline (item 2) | HANDOVER line 144: "decided by benchmark" | The only benchmark on file (S237 G1) covers the headline form, not the night the book is bought |
| C09-034, C06-016 (item 39) | ALL_FINDINGS: "decided by rule, owner to confirm" | HANDOVER line 153: "Owner to choose"; `stock_view.py`: "the owner's wording (TODO)" |
| C06-011 (item 8) | HANDOVER line 153: "Owner to choose" | Lines 170 and 172 and ALL_FINDINGS: decided by rule into S272 |
| C04-018 (b) (item 46) | HANDOVER line 170: "Listed, not decided ... to be measured on past books first" | Line 206: "Left as is, by rule" |
| C09-018 | HANDOVER line 151: page wording for the owner | ALL_FINDINGS: a code comment fixed in #766; nothing for the owner |
| S277 (item 35) | HANDOVER line 213: "owner to confirm" | Same line: you said "Ok" on 5 Dec |
| HANDOVER date | Line 11: "Last updated: 1 Dec 2026" | Entries run to 6 Dec |
| Status words | ALL_FINDINGS gives only "fixed" for C05-019, C06-004, C01-020, C02-007, C10-026, C10-030, C12-001, X00-004 | HANDOVER lists them under pending approvals |

Fixed on 7 Dec 2026: HANDOVER and `docs/archive/S264/ALL_FINDINGS.tsv` now agree on each row above (S289). S277's
row reads "answered" on your 5 Dec "Ok"; if that "Ok" did not cover the rule itself, item 35 is still yours.

## Answered by you, so left out

| ID | Your answer | Date |
|---|---|---|
| S287 | "Apply 146"; "A. Raise it to 250 ... Approved" | 6 Dec 2026 |
| S284 sub-items 1-4 | "A", "A", "A"; item 4 "A", then "B" with "Approved" | 6 Dec 2026 |
| S286 | "A: Read off curve" | 6 Dec 2026 |
| Ultra Nano upper cap | No upper cap | 6 Dec 2026 |
| Old Ultra Nano parquet | Option B (keep until the January freeze read) | 6 Dec 2026 |
| S227 | "let's do it now only" | 6 Dec 2026 |
| S268 | "C" (accept the FII/DII gap); browser retries built on your ask of 4 Dec | 6 Dec 2026 |
| S198 (e) PR 3, weak point 1 | "Leave out + 750 link" | 5 Dec 2026 |
| S245 | "Yes" | 5 Dec 2026 |
| #638 / S211 | "Yes" | 5 Dec 2026 |
| D2-002 | Yes, from 2027-01 | 4 Dec 2026 |
| X00-008 | The tolerance | 4 Dec 2026 |
| D2-003 | The ranking's way | 4 Dec 2026 |
| C14-003 | Research reads the record | 4 Dec 2026 |
| C04-020 | "One builder, screen's names" | 4 Dec 2026 |
| C09-028 (the rule) | "One rule: strictly higher" | 4 Dec 2026 |
| K01-019 | (a) | 4 Dec 2026 |
| C10-037 (b) | After 6 Dec | 4 Dec 2026 |
| C11-036 | By the S212 group C rule | 4 Dec 2026 |
| C10-043 | Answered | 4 Dec 2026 |
| C11-013 | "Test: every file listed" | 4 Dec 2026 |
| C04-031 | "rankings from then on" | 4 Dec 2026 |
| Round 22 (C04-016, C05-006, C02-024, C05-017's change, C05-014 tie-break) | All five after the freeze | 4 Dec 2026 |
| Retirements | `fetch_nse_history.py`, the R2 historical-evidence job, the Screener-history step, `weekly_full_sync.yml` | 4 Dec 2026 |
| S272 | "Alias now"; "Mark + count" | 4 Dec 2026 |
| C09-025 | Keep "52W" | 4 Dec 2026 |
| 52W window | "rolling" | 4 Dec 2026 |
| C04-045 premise | "is my requirements" | 4 Dec 2026 |
| S264 (X00-001, D2-005, C09-004) | "Approved all" | 2 Dec 2026 |
| S263 C-F3/F4, C-F5, C-F8, B4 | "Agreed for all above" | 2 Dec 2026 |
| S261 order | "Ok", freeze then fix the rule | 1 Dec 2026 |
| S236 F19 | "With your recommendation ... you can keep them" | 28 Nov 2026 |

C07-036 and C02-017 were closed by measurement, with no decision needed.

## Still open, not decided (not in this list)

These wait for a decision and have no built answer to confirm:

- **Figures and options in TODO S264.** C04-005, C12-015, C10-015, C05-029, C02-026, C14-012, C14-008, C11-007, C08-053,
  C09-005, C06-030, C06-027, C08-003, C09-006, C04-048, C14-020, C04-028, C05-015, C08-041, C09-036/X00-003, C04-012,
  C05-024, C05-027, C04-004/D2-004, and C04-003's wording.
- **Ties.** Indices' "at or above" and the Dashboard's "at or below", against your "strictly higher" (item 20).
- **Suggestions.** `st.login` (item 37); naming the stock in the ⏸ footer (item 8); more SS rounds (item 49).
- **Other open items.**
  - the S243 Portfolio preview
  - the audit plan's 7 groups
  - S95 and S111
  - S268's runner route
  - the choices in `PENDING_DELETIONS.md`
- **Too thin to explain.** S263 B2 is "kept by benchmark (no market-hours guard)" in TODO only, with no detail on
  record. S263 C-F5's pushback kept the Screener's past-rank columns on the all-750 scale; it was reported to you, and
  no reply is on record.
