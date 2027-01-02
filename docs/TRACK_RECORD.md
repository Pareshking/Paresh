# Track Record — contract and operations

`data/track_record.json` is the append-only monthly record of what the strategy
posted, from **January 2026**, measured against **Nifty 500 (`^CRSLDX`)**.

---

## 1. Why it exists

The Backtest tab recomputes everything from live prices on every run. That is
correct for a backtest and useless as a track record: a vendor price revision,
an index constituent change, or a nudged weight slider silently rewrites what
January returned. A record that changes when you change your mind is a rolling
opinion, not a record.

So the ledger is **append-only**. A closed month is written once and frozen.

---

## 2. The contract

| Rule | Enforced by |
|---|---|
| A stored month is never rewritten | `finalize_months()` skips any month already present |
| Re-running changes nothing | Idempotent by construction; the scheduled workflow runs 4 days a month and is a no-op after the first success |
| Only **closed** months enter | Months `>= current_month` are refused; MTD is never stored |
| Nothing before inception enters | Months `< 2026-01` are refused |
| A settings change cannot rewrite history | Each entry stores the config fingerprint that produced it |
| A corrupt ledger is never silently reset | `load_ledger()` raises rather than returning an empty ledger |
| Rewriting requires deliberate intent | `--force`, which is opt-in and loud |

`tests/test_track_record_ledger.py` pins all of the above — including a test
that freezes January at +10%, re-runs with a curve where January recomputes to
−40%, and asserts the stored +10% stands.

### Drift

`drift_report()` reports where a recompute now disagrees with what was frozen.
It is a diagnostic, not a correction: prices get revised and universes change.
**The stored value always wins.** The monthly updater prints any drift it finds.

---

## Portfolio performance relationship

The pinned replay (`record_run()`) is the source for the current model book and
live month-to-date return. Portfolio consumes that book and presents the same
account-level performance series: frozen monthly returns from this ledger,
plus the pinned replay's live MTD return until the month is frozen. The benchmark
uses the corresponding frozen/live benchmark series.

Portfolio equity must be the starting capital compounded by that same monthly
series. The displayed since-inception strategy and benchmark returns must
therefore reconcile to Track Record for the same system and as-of date. Internal
returns are decimal fractions; only the UI converts them to percentages.

Do not compare account-level return with the current holdings table's
unrealised P&L as if they were the same measure. Current-book unrealised P&L
excludes realised gains/losses on sold positions; total account performance
includes the full sequence of monthly portfolio returns and modeled costs.
Day P&L is a third measure, calculated from current positions between marks.

The holdings table's unrealised P&L runs from the **latest fill**, where today's
share counts were set, not from a holding's first entry price. The record keeps
no rupee cost for a holding's life: the ledger stores one return a month and the
replay a weight and a price per rebalance, never shares, rupees or lots. Under
the reset that ran until the 30 Nov 2026 signal a kept name was re-struck to 5%
every month, so "shares today × the first entry price" is neither its cost nor
the money the account has in it, and Portfolio prints no such column
(TODO S111, owner 8 Nov 2026).

The current month may be **live MTD**, or **closed but awaiting freeze** after
the calendar month changes. It remains visible until the scheduled updater
freezes it. Existing frozen months remain immutable during normal runs; drift
is diagnostic and a history rebuild must be deliberate and recorded.

See [`archive/track_record_portfolio_architecture.md`](archive/track_record_portfolio_architecture.md)
for exact invariants and required cross-view reconciliation tests.

---

## 3. Entry shape

```json
"2026-08": {
  "strategy":     0.126,
  "benchmark":   -0.0003,
  "alpha":        0.1263,
  "origin":       "recorded",
  "finalized_on": "2026-09-03",
  "config":       "5b356a6ba93b",
  "data_as_of":   "2026-09-03"
}
```

### `origin` — how much the month is worth

- **`recorded`** — frozen the month it closed, from the data as it stood then.
- **`backfill`** — reconstructed later from *today's* universe and prices.

This is not a formality. A backfilled month applies today's index membership to
a month before some of those stocks joined it, so it carries the backtest's
survivorship bias and flatters results by an unknown amount. Assigned
automatically: the month that just closed is `recorded`, anything older in the
same write is `backfill`. No flag to remember.

The Jan–Aug 2026 block was first backfilled on 2026-09-03 (only August recorded),
on today's index list and under the earlier accrual convention. **It was rebuilt on
2026-10-01** with `--force`, because two things had changed underneath it:

1. the pinned config gained `accrual: buy_and_hold` (fingerprint `5b356a6ba93b` ->
   `2aa2cb53f4d1`), so the old months and any new month would have been two series;
2. point-in-time membership now reaches back to 2025-12-31 (built from NSE's own
   notices, `docs/MEMBERSHIP_FROM_NOTICES.md`) and the stocks the index has since
   dropped have prices (`data/former_member_prices.parquet`), so every month is
   scored on the index as it stood (`universe: point_in_time`, 8 of 8 rebalances).

A forced rewrite is a reconstruction, so every rebuilt month is `backfill`,
August included. The ledger's `rebuilds` log keeps when, which months, the config
replaced and each month's previous value. Residual limits: four stocks that merged
away have no prices (`former_members.unavailable()`), and the prices are today's
vintage. Treat the block as a careful reconstruction, not as a record frozen as
each month closed.

Two further rebuilds on 2026-10-01 moved the price basis to NSE as published and
then to Screener-primary (`docs/archive/NSE_PRICE_BASIS.md`). **The fourth, for the owner's
decision of 2026-10-02, made the 5% stock and 40% industry caps hard** (config
`4cc739e503d7`): previously the replay passed no sector map and no industry cap
bound at all. Jan–Sep moved by −1.77 to +1.96 pp; cumulative +46.57% → +44.40%.
Full record: `docs/archive/CANONICAL_RECONCILIATION_2026-10-02.md`.

---

## 4. Conventions

Matching the reference tracker:

| Aggregate | Definition |
|---|---|
| Q1 / Q2 / Q3 / Q4 | Calendar quarters — Jan·Feb·Mar, Apr·May·Jun, Jul·Aug·Sep, Oct·Nov·Dec |
| CY Return | Jan–Dec compounded |
| FY Return | **Apr of the row's year through Mar of the next** (Indian financial year) |

All are chain-linked products of the monthly returns available, not sums.

Monthly returns are derived from the backtest's **equity curve resampled to
month ends**, not from its per-rebalance period table. The period table runs
fill-to-fill (03 Aug → 31 Aug), which is right for attributing a rebalance and
wrong for a column headed AUG.

### Volatility — one standard deviation, everywhere

Every standard deviation on the site is the **population** standard deviation,
`std(ddof=0)`: the Backtest tab's Sharpe denominator, the Dashboard's book and
Nifty 500 volatility, the RRG's cross-sectional z-scores, the momentum-crash
research reading, the ranking's own `volatility_m`, and the sizing path
(`portfolio.inverse_volatility`, which the backtest's inverse-vol weighting
calls, and `calendar_momentum`). Owner, 11 Nov 2026: **"OK, match
everything."**

Until that date the sizing path spelled out `ddof=0` while every reported figure
took pandas' default — the *sample* SD, `ddof=1` — simply because nobody had
written the argument. The figures moved by about a quarter of one percent of
themselves when they were unified (the book's volatility 16.945% → 16.878%, the
Nifty 500's 12.412% → 12.363%, the ten-month backtest's 23.428% → 23.371%, which
lifts its Sharpe from 1.5787 to 1.5825); shorter windows move more, because the
two differ by exactly `sqrt((n-1)/n)`. **Nothing in the ledger moved**: no
recorded return, `alpha`, benchmark or config fingerprint involves a standard
deviation, and the record is sized equal weight, so the sizing estimate is not
in its path at all.

Do not "fix" a bare `.std()` back in. `tests/test_volatility_convention.py`
reads every call site with `ast` and fails if one omits `ddof=0`; the two
exempt files are named there with their reasons (a paper replication, and a
script that must follow an external vendor's RRG rather than ours).

### Month-to-date

Never stored. Computed live from the close the current book was filled at, on
the book actually held this month, and struck under the **pinned** record
configuration — not the Backtest tab's sliders. Measuring the running month on a
different strategy from the frozen months beside it would make the year-to-date
column silently mix two series.

MTD appears in its month's cell and compounds into the quarter and CY figures —
a year-to-date that ignored the running month would be wrong the other way — and
is labelled as unfrozen wherever it is shown.

---

## 5. Configuration

Pinned in `TRACK_RECORD_CONFIG` and, for the selling rule of January 2027, `RECORD_CONFIG` (`src/engine/track_record.py`).
The Backtest page opens on the rules as they stand from that book (section 15):

```
top_n 20 · monthly rebalance · 50 EMA · 80% of 52W high
equal weight · 30 bps cost · 2× persistence buffer (top 40)
weights 10/30/30/20/10 · benchmark ^CRSLDX
hard caps: 5% per stock · 40% per NSE industry (≤ 8 of 20 names), never relaxed
from the 30 Nov 2026 signal: six-monthly reset (hold_cap 0.15, buy_size 0.05, weight_reset_months [3, 9], hold_cap_from 2026-11-30)
from the 30 Nov 2026 signal: the day's index members only are scored (members_only_scoring_from 2026-11-30)
from the 30 Dec 2026 signal: a holding is sold below its 200 EMA or past the top 90 (exit_rule_from 2026-12-30; section 15)
from the 30 Nov 2026 signal: 30 prints before any EMA is quoted (EMA_MIN_PRINTS 30, ema_warmup_from 2026-11-30)
from the January 2027 book: the move across a gap in a stock's prices counts in its volatility (gap_returns_from 2026-12-01)
the 52-week high is measured on the price source's own basis (PriceFrames.high_basis): closes where the feed carries no intraday highs
```

**Six-monthly reset (owner, 8 Nov 2026: "6 monthly reset final").** Until the 30 Nov 2026
signal every rebalance reset each holding to 1/20 = 5%. From that signal:
- at the March and September signals every holding goes back to 5%;
- between them a kept holding keeps the weight its price gave it, trimmed only above 15%;
  each new buy is 5% of the account at the last reset, paid from cash (fewer shares when
  cash is short; no kept name is sold to fund a buy; leftover stays cash);
- at the change-over the last reset is the 30 Sep 2026 signal's (the account at the 1 Oct
  fill), so the December 2026 to February 2027 buys are 5% of that account, about 4.8% of
  the account at the 1 Dec fill (owner, 2 Dec 2026, S264 D2-005: "Keep 1 Oct, write it down");
- the 40% industry cap stays hard at every rebalance (`backtester._fixed_buys`).

The owner first chose "winners run to 15%" (merged in #492 with buys sized from freed
money), then clarified that every buy is a fixed 5% and asked for the realistic options
tested before tax and after an estimate of it (TODO S111,
`scripts/research/rebalance_rules_after_tax.py`). Nifty 500 2010-26, Rs 1 crore, a year
pre-tax / after tax paid: monthly reset 18.95 / 15.41; six-monthly 18.67 / 15.30; the
owner's fixed buys 17.98 / 14.69; yearly reset 17.87 / 14.58. 2026 on the 750: six-monthly
best. Forward-dated with its companion keys: months governed by earlier signals keep the
monthly reset and their fingerprints (`track_record.config_for_month`); re-run with the
rule, the record to date is identical to the last decimal (205 points).

**The 30-print EMA warm-up (owner, 10 Nov 2026).** `EMA_MIN_PRINTS = 30` and
`EMA_WARMUP_FROM = "2026-11-30"` (`src/engine/backtester.py`), mirrored as
`ema_warmup_from` in the config above. The Screener has always required 30
prints before it quotes a 50-day EMA (`momentum.py`: `ewm(span=50,
min_periods=30)`); the backtester and `rank_history` required none, so a name
with ten prints could pass "above its 50-day EMA" in the model and fail the
same gate on the Screener (BAGMANE, BIRET and ICICILIFE all did on 5 Nov 2026).
From the 30 Nov 2026 signal a stock with fewer than 30 prints has **no EMA at
all** and therefore cannot pass the trend filter, so it cannot qualify and
cannot be bought. It is a gate, not a penalty: the stock is absent from the
qualified list, not ranked low in it. Forward-dated like its companions, so
every frozen month keeps its fingerprint and replays unchanged
(`FORWARD_DATED_KEYS`).

**A gap in a stock's prices (S264 C04-031; owner, 4 Dec 2026: "rankings from then on").** A period's return
always counted the move across a day with no price; until 1 Dec 2026 its volatility did not, so a stock with
gaps read as too smooth and scored too high (EMBDL on 6 May 2026, Screener's closes: a one-month Sharpe of
4,320, against 1.2 with the move counted). From a signal on or after 1 Dec a gap of up to five sessions gives one
return, on the next real close. January 2027's book, ranked on 30 Dec, is the first struck under it. The rule
was in the engine but not in the settings above, so December and January read as the same rules; it was added
on 24 Dec 2026, before January was frozen (user: "yes, add it to January's record"). January's fingerprint is
d83c63400288, not 838b028c72a0; no return, rank or frozen month changed.

**The 52-week high is measured on closes.** The gate is "the close at or above
80% of the 52-week high", and that high is taken from the same series the
ranking is struck on. Screener's feed, the record's primary basis
(`prices: screener_primary`), carries no intraday highs, so on it the 52-week
high is the **highest close** of the last year, not the highest price touched
(`PriceFrames.high_basis`, `src/loaders/price_source.py`). A close-based high
is never above the intraday one and usually below it, so every stock reads as
nearer its high than a chart drawn from intraday data would show, and **every
count of names near their high is a count on that basis**: on the live universe
the Screener's "within 5% of the 52-week high" chip stands at 50 names on
closes against 22 on intraday highs (the measurement recorded at
`src/ui/components.py:566-570`). Any such figure moves with the basis, so it is
only comparable against another figure measured the same way. The basis in
force is published on the freshness ribbon beside the price date.

The caps are enforced at **selection** (`backtester._select_holdings` with
`sector_slots`): an over-full industry keeps its best-ranked names and the free slot
goes to the next-ranked name in an industry with room. The weight projection
(`portfolio.apply_caps`) never raises a cap; anything it cannot place is cash.
Between rebalances the book is held, so prices can carry an industry past 40% until
the next rebalance. Industry labels are the NSE index file's (TradingView mapped
only for former members) — today's labels, not point-in-time.

It is pinned rather than read from the UI because a track record must come from
one fixed setup or its months are not comparable. **Changing anything in this
dict changes the fingerprint**, which marks every month written afterwards as a
new regime and leaves earlier months untouched. The Track Record tab warns when
the record spans more than one fingerprint.

---

## 6. Operations

Automatic: `.github/workflows/monthly_track_record.yml` runs at 19:00 UTC on the
**1st–5th** of each month. Five days rather than one because the 1st can fall on
a weekend, a holiday, or a missed sync; re-running is free precisely because the
ledger only appends. It commits the ledger back to the repo — the same
persistence path the daily data sync uses, and the only durable one, since
Streamlit Cloud's filesystem is ephemeral.

Manual:

```bash
python scripts/update_track_record.py --dry-run   # report, write nothing
python scripts/update_track_record.py             # freeze closed months
python scripts/update_track_record.py --force     # rewrite history (destroys the guarantee)
python scripts/update_track_record.py --system 1000   # another system: 750 (default), 1000, nano, combined
```

**Note on running locally:** the script reads Screener's store, with NSE's closes
(`data/nse_prices`) under it for what Screener lacks (`--prices screener`, the
default for every system; no Yahoo since 2 Oct 2026). Without the store it
refuses to freeze ("Screener's store is unavailable"); use the workflow instead,
triggered by hand from the Actions tab.

---

## 7. Known limitation — backfilled months are a backtest

_Rewritten 11 Nov 2026 (audit `docs/archive/AUDIT_2026-11-11.md`, Q-H1): the text that stood
here said Jan–Jul 2026 were scored on September's constituent list, which stopped being
true on 1 Oct 2026 (section 5's rebuild)._

**Survivorship** is handled for every month in the ledger: since the 1 Oct 2026 rebuild
each is scored on the index as it stood (`universe: point_in_time`), with prices for the
stocks it has since dropped.

**Hindsight is not handled, and cannot be.** Jan–Sep 2026 were rebuilt on 1 Oct 2026
under a configuration settled then (the 5% / 40% caps were decided on 2 Oct, the price
basis on 1 Oct), after those months had happened. The rebuilds of 1-2 Oct moved the same
Jan–Aug block between +38.7% (before the first) and +45.2% (before the second); it stands at
+44.2% today (`rebuilds[].previous_values`). That shows how far choices made with the result
in view can move it. That is not an accusation of
cherry-picking; each rebuild has its stated reason. It does mean the backfilled months
are an in-sample backtest. As of 11 Nov 2026, **one month (October 2026) of ten is
`recorded`**: -4.25% against the Nifty 500's -0.80%. The since-inception figure on Portfolio
compounds the nine backfilled months with it (the ten frozen months: +38.3% against -8.4%,
before the running month is added). Portfolio shows no note saying so (owner, 11 Nov 2026:
"Remove the notes"); the monthly table's Origin column marks each month.

The recorded series grows one month at a time from October 2026 and is the only
evidence here that is free of hindsight.

Survivorship is handled by point-in-time membership and the leavers' prices
(`docs/MEMBERSHIP_FROM_NOTICES.md`).

---

## 8. Four systems

Since 2026-09-27 the app runs three systems on the same pinned configuration,
and since 2026-11-21 four: the Nifty 1000 was added and Nano Cap is shown as
"> ₹2,000 Cr", same key `nano` (S175, #594; `docs/THREE_SYSTEMS.md`). Each has
its own ledger and inception:

| System | Ledger | First month |
|---|---|---|
| Nifty 750 | `data/track_record.json` | Jan 2026 (unchanged) |
| Nifty 1000 | `data/track_record_1000.json` | Nov 2026, **reconstructed**: its 30 Oct book uses a membership list NSE did not publish until 16 Nov (`src/engine/nifty1000_backfill.py`) |
| > ₹2,000 Cr (formerly Nano Cap) | `data/track_record_nano.json` | Oct 2026 |
| Combined | `data/track_record_combined.json` | Oct 2026 |
| Nifty 500 (S446, on the new pages) | `track_record_500.json` beside them, not on disk until its first write by hand; until then the new pages count its months on each reading | Jan 2026, **worked out** (`backfill`) to December 2026, recorded from Jan 2027 (`systems.recorded_from`) |

The Nifty 1000's freeze (`update_track_record.py --system 1000`) refuses a month
while any member of its signal close has no close that day, so a book is never
formed from the part of the index we hold prices for (58 members on 30 Oct, #594).
Its ledger file does not exist until a freeze passes. The Nifty 500 waits the same way from its first recorded month;
a worked-out month goes on and its gaps are named in the log (RELINFRA, traded on Mondays only, 30 Dec 2025 and 30 Jan 2026).
It also waits when the portfolio being formed has a member without a close on its signal day, when NSE's list changed after the signal
night with no notice on record, and when the month before has no evidence file; so its record never begins by itself. Its
2026 is written once, by a run a person starts ([how, and the days](archive/S446_NIFTY_500/REHEARSAL.md)).

`src/engine/systems.py` names the ledger, the inception and the point-in-time
membership for each; `load_ledger(path, inception)` and `finalize_months` start
from the ledger's own inception.

### Pre-inception ledger behavior

Nano Cap and Combined ledger files are intentionally absent before their
October 2026 inception. Their first live book is signalled at the 30-Sep-2026
close and filled on 1-Oct-2026. Therefore a missing Nano/Combined ledger on
30 September is not evidence of a failed publication.

As of PR #263 (merge commit `3529e834352156fafbd8f8f8b359ac8fb13219fc`),
`load_ledger(path, inception)` distinguishes the two cases:

- **before inception:** return an empty ledger anchored to its declared
  inception and log informationally;
- **at/after inception:** log a warning because the ledger should now exist;
- **corrupt existing ledger:** raise/report the error and never silently reset
  it.

This distinction is deliberate: "not started yet" and "missing after start"
are different operational states.

Nano Cap and Combined have no backfilled months at all: their first book is
signalled at the 30 Sep 2026 close. The Nifty 1000 has none either; its first
book is signalled at the 30 Oct 2026 close.

### Parity gate

`.github/workflows/canonical_parity.yml` runs `scripts/canonical_parity_check.py` on
every push/PR to `main` and after each daily sync and monthly freeze. It fails when
any frozen month stops reproducing, when the ledger was struck under a config other
than today's, when a rebalance breaches the hard caps, when Portfolio and Actions
would show different books, when Actions' planner, on the prices of the session the latest
rebalance was signalled on, disagrees with that rebalance (S311; the 750, Ultra Nano and the
Nifty 1000), or when the research defaults stop reproducing the account. A failure
after a scheduled sync opens an issue. A failing `ledger_parity` after a vendor
restatement is expected: the stored value stands until the owner decides to rebuild.

### Stored books (S185 phase 2, 10 Dec 2026)

Owner, 10 Dec 2026: "B" (build it before the 24 Dec freeze), the gate "Stop if new book moves", and the
pages "Pin pages too".

- **Held as stored.** Every period whose book is in `data/record_books.json` is held at its fill with the
  stored names and weights. Today that is what the November 2026 freeze stored: the October and November
  books of the 750, Combined and Nano, and the November book of the Nifty 1000 and the Recommendation
  (`run_backtest(pinned_books=freeze_bundle.pins(...))`). The next month is formed from the book the record
  held, not from a replay of every month since inception. A stored book that agrees with
  today's rule changes nothing. A name or a day the run cannot meet is reported (`pins_unmet`, `pins_unused`),
  and the freeze refuses on it (`parity_audit.pins_refusal`).
- **The freeze and the pages.** The freeze holds the stored books (`--force` takes none: a rebuild strikes
  its months again from the rule). So does every page's record run (`model_record`). Two stored copies of one
  period that disagree hold neither: the freeze refuses, and the pages fall back to the rule and log it.
- **What this does not stop.** It stops a restated price from changing the books of past months, so it can no
  longer move a later month that way. It does not stop two other paths. A restated close inside the ~12-month
  lookback still reaches a new month's scores. And the buy size reads the account since the last reset, so a
  restated return can still shift the weights a little.
- **The gate.** A drift in a month whose own book is stored (October 2026 on) stops the freeze, as before.
  A drift in a month with no stored book (the 750's January to September 2026) is listed instead of refused
  when each new book the month is struck on is the one formed at the time. That book comes from the month
  before's bundle (its live book), replayed. The names and weights must agree (`freeze_bundle.book_moves`).
  The freeze stops as before when any of these holds:
  - the book has moved;
  - the bundle is missing;
  - the bundle does not replay its own month to 1e-12;
  - the month before is struck in the same run.
- **The gate with no drift** (rehearsal 1, 15 Dec 2026; decided by the owner's rule, owner to confirm). A
  restated close inside a new book's ~12-month lookback can move the book without moving any stored month.
  Then nothing drifts, the gate above never ran, and the moved book was struck (rehearsal trial "moveclean":
  ABDL's closes before 1 Nov raised 1.5x, December frozen on a book November's freeze never formed). The same
  comparison now runs with no drift (`_books_formed_then`, not strict), and a moved book stops the freeze; so
  does a bundle the ledger names (`freeze_revision`) that cannot be read or replayed. It says, and does not
  stop, when there is nothing to compare with: every book of the month is stored, the month before was frozen
  with no bundle (before S185, or `--no-archive`), or the month before is struck in the same run (a missed
  freeze caught up). Both books are read under today's tickers (`book_moves(aliases=...)`), so a stock renamed
  since the bundle was built is one name. A moved book passes only when it is the one book the owner accepted for that
  record and month (`load_accepted_book`: the same names, each weight within 0.01 pp; an entry with no reason or no
  decision does not count). A `--force` rebuild compares nothing. A rehearsal (`--archive-dir`)
  has no R2: a bundle it cannot read is said, not refused, unless a drift is being cleared. A held stock's
  weight drifts with its closes, so a restated close of a held stock is a moved book. The same trial now stops
  ("the 2026-12 book moved since 2026-11's freeze formed it (INDHOTEL in, ABDL out)"); with no price moved it
  says "the 2026-12 book is the one 2026-11's freeze formed (20 names)" and freezes.
- **Measured 10 Dec** (local, nothing written to `data/`):
  - The pages: the 750, the Nifty 1000 and Combined are unchanged. Nano's October book holds RPEL, which the
    record held. The pages had picked RATNAVEER: before the 30 Nov signal a score reads the whole price frame,
    and the pages gave Nano the app's whole frame where the freeze gives it the Nano list
    (`DATA_CORRECTNESS.md`). Its November then reads −1.8551%, the ledger's figure, and the model book ends
    1.0% lower (growth of ₹1: 0.9155, was 0.9248).
  - The gate on real data: October struck on data cut at 2 Nov, then a November dry run with a +1.00% drift
    added to February 2026. It listed the drift and would freeze November at +8.47% (the ledger's figure).
    With GLAND's closes before 1 Oct raised 1.5x, it refused: "NAZARA in, GLAND out".
  - December's book formed on data cut at 1 Dec equals today's, names and weights.
- **CI.** A pull request that changes `src/engine/` or the freeze scripts replays each record's latest frozen
  month from R2 under its own code (`replay_frozen_month.py --latest`). A change that breaks the bundles the
  gate reads is found before the freeze. Its first run did (CI 48458088537): see "Bundles built before a rule".
- **Bundles built before a rule.** The November 2026 bundles were built on 1-2 Dec and record no defaults.
  A setting added since then is replayed as the code ran before it, not at today's default
  (`freeze_bundle.AS_BEFORE_ADDED`: `window_rule_from`, S211, and `gap_returns_from`, S264 C04-031, both from
  5 Dec). The rule date is the day after the bundle's last session, so every signal takes the old branch.
  Without it the 750's and Nano's November replayed with S211's window on the 30 Sep signal (AKUMS for AVALON,
  RATNAVEER for RPEL), and December's gate would have refused both. The replay prints each such line, on a
  PASS too.

---

## 9. Shadow record: the Recommendation

Owner, 2026-10-12 (TODO 6 and 9; `docs/archive/REGIME_SETTINGS_2026-10-12.md`): the
settings research's Recommendation is recorded forward beside the live system,
never traded, so that it is judged on months nobody could tune it on.

| | |
|---|---|
| Configuration | `SHADOW_CONFIG` (`src/engine/track_record.py`): `TRACK_RECORD_CONFIG` with 30 holdings, keep while in the top 90 (`buffer_n` 90) and a 200-day EMA; everything else as the live record, including the hard caps (12 names an industry at 30) |
| Universe | the Nifty 750, on its point-in-time membership and price basis |
| Ledger | `data/track_record_shadow.json`, its own fingerprint |
| First month | November 2026: the book signalled at the 30 Oct close, filled 2 Nov. Like Nano Cap's first month it starts at the fill, so 2 Nov itself is in no month |
| Frozen by | `monthly_track_record.yml`, "Freeze the shadow record" (`update_track_record.py --shadow`), after the live records; a failure only warns |
| Shown | named, with its first month, in the note under Portfolio's "Three systems, side by side" (`portfolio_page.section_systems`; the table's rows are the live systems). Frozen months only: no month to date, so the page runs no extra backtest |

The live records, Actions and Portfolio are untouched by it. Review after 12
months (Nov 2027): turnover about half the live record's, max drawdown no worse,
return not clearly behind. A year's return cannot separate the two settings; the
review asks whether the Recommendation behaves live as it did in the backtest.
A switch, if the owner makes one, happens at a 1 January boundary.

Rehearsed on 12 Oct 2026 as a dry run with the start moved to September 2026:
a 30-stock book, survivorship-free, September +0.19% against the Nifty 500's
-5.43% (the live record froze +0.17%; its September starts at the August close,
so its index month includes 1 Sep).

---

## 10. Two more shadow records: the overlay-study leads

Owner, 19 Nov 2026 ("Both, separately"; TODO S144; `docs/archive/RISK_OVERLAYS_2026-11-19.md`).
Neither passed the study's fixed bar; both are recorded forward so they are judged on
months nobody could tune them on. Same machinery as section 9 (`SHADOWS` in
`src/engine/track_record.py`), never traded, the live records and the Recommendation
untouched.

| | Near-high 90% | Breadth + long lookback |
|---|---|---|
| Configuration | `TRACK_RECORD_CONFIG` with `high_pct` 0.90 (buy only within 10% of the 52-week high) | the same plus lookback weights 0/10/20/30/40 |
| Overlay | none | 50% invested (rest in cash at 6.5% a year) for a month whose signal close had 60% or fewer of the point-in-time Nifty 500 above their 200D SMA (a simple average of 200 closes, not the Market page's 200D EMA); a change of exposure pays 30 bps on the share moved. The first month pays no switch: the engine's own entry cost is already in it (S311, the audit's D3, approved 24 Dec 2026 before December was struck; it read December from an assumed 100%, 15 bps) |
| Ledger (written from its first freeze, January 2027) | `data/track_record_shadow_high90.json` | `data/track_record_shadow_breadth_long.json`; each month holds the engine's month (`strategy`, so ledger parity is the engine's) and `overlay` (breadth, exposure, the overlay's return) |
| First month | December 2026: the book signalled at the 30 Nov close | the same |
| Frozen by | `monthly_track_record.yml`, "Freeze the near-high and breadth shadow records" (`update_track_record.py --shadow high90` / `breadth_long`); a failure only warns | |
| Shown | named in the note under Portfolio's "Three systems, side by side" (section 9); the breadth book's figure is the overlay's return | |

Review after 12 months (Dec 2027), with the same caution as section 9: a year cannot
separate them from the live record; the review asks whether each behaves live as it
did in the backtest (the gate holds fewer names when few stocks are near their highs;
the breadth book is at 50% in weak breadth and keeps most of the return otherwise).

Rehearsed on 19 Nov 2026 as a dry run with the start moved to October 2026 (nothing
written): Near-high 90% October -5.35% (benchmark +0.17%); Breadth + long lookback
engine -2.69%, breadth 43.1% on 30 Sep so 50% invested, overlay -1.20%.

## 11. Shadow record: Skip 5 days

Owner, 20 Nov 2026 ("Record skip 5 as a shadow book"; TODO S160;
`docs/archive/MOMENTUM_ABC_2026-11-20.md`). Same machinery as sections 9 and 10, never traded,
the live records and the other shadows untouched.

| | Skip 5 days |
|---|---|
| Configuration | `TRACK_RECORD_CONFIG` with `score_skip` 5: the composite is read 5 sessions before the signal close; the 50-day EMA and 52-week-high gates, the index membership and the next-session fill stay on the signal date (`run_backtest`'s `score_skip`, passed by `run_backtest_kwargs`) |
| Overlay | none |
| Ledger (written from its first freeze, January 2027) | `data/track_record_shadow_skip5.json` |
| First month | December 2026: the book signalled at the 30 Nov close |
| Frozen by | `monthly_track_record.yml`, "Freeze the skip-5 shadow record" (`update_track_record.py --shadow skip5`); a failure only warns |
| Shown | named in the note under Portfolio's "Three systems, side by side" (section 9) |

Why forward: from 2010 in the engine it earned 23.3% a year against 19.3% (Sharpe 0.79
vs 0.65, max drawdown -32.1% vs -35.4%), passing the study's bar by a hair (+0.103
Sharpe in 2018-26 against +0.10), but skip 5 was picked on that same history, skips 3
and 7 did not clear the bar, and 2025-26 showed no gain. Review after 12 months (Dec
2027): a year cannot prove it; the review asks whether it keeps up with the live record
and trails it in no more than about half the months.

Expectation after the 21 Nov universe tests (`docs/archive/MOMENTUM_ABC_2026-11-20.md`): about +1 pp
a year over the live record, not +4: on random Nifty 500 universes skip 5 led in 92% of
draws by a median 1.6 pp, and the full list's gap was luckier than every draw; no size
segment showed it.

`score_skip` is not a key of `TRACK_RECORD_CONFIG`, so no live month's configuration
fingerprint changes.

Rehearsed on 20 Nov 2026 as a dry run with the start moved to October 2026 (nothing
written; the NSE file brought to 20 Nov with `sync_nse_prices.py --update --source nse`
and restored afterwards): Skip 5 days October -3.52% (benchmark +0.17%); Near-high 90%
re-run as a control gave -5.35%, the same as its 19 Nov rehearsal.

## 12. Shadow records: Loose exits, and Loose exits + skip 5

Owner, 28 Nov 2026 ("Both (a) and (b) as separate shadows"; TODO S243;
`docs/archive/INDICATOR_SEARCH_2026-11-28.md` round 3). Same machinery as sections 9-11, never traded, the live
records and the other shadows untouched.

| | Loose exits | Loose exits + skip 5 days |
|---|---|---|
| Configuration | `TRACK_RECORD_CONFIG` with `exit_ema_period` 200 and `buffer_n` 90: buying unchanged (above the 50D EMA, within 20% of the 52-week high, top 20); a holding is sold only below its 200D EMA or once it ranks below 90 | the same plus `score_skip` 5 |
| Ledger (written from its first freeze, January 2027) | `data/track_record_shadow_loose_exit.json` | `data/track_record_shadow_loose_exit_skip5.json` |
| First month | December 2026: the book signalled at the 30 Nov close | the same |
| Frozen by | `monthly_track_record.yml`, "Freeze the loose-exit shadow records" (`update_track_record.py --shadow loose_exit` / `loose_exit_skip5`); a failure only warns | |
| Shown | named in the note under Portfolio's systems table (section 9) and in the Backtest's "Can it be trusted" | |

Why forward: in the book's history the month-end sales were about neutral (a sold stock did as well as the ones
kept), so selling later held winners longer. In the engine from 2010: 24.4% a year against 18.8% (+5.1 in 2010-17,
+6.1 in 2018-26), worst fall -36.8% against -38.7%, turnover 22.6% a month against 40.2%; with skip 5, 27.6%. Every
neighbour (sell EMA 100-200, keep within 60-120) gained 3.2 to 5.8 pts; a second implementation written separately
gave +6.0. But it was found on the same history, and the October sweep (section 9) had already pointed this way.
It does not avoid the book's own crashes. Review after 12 months (Dec 2027), as section 11: a year cannot prove it;
the review asks whether each keeps up with the live record, holds names longer, and trades about half as much.

`exit_ema_period` is not a key of `TRACK_RECORD_CONFIG`; `run_backtest_kwargs` passes None for the live records, so
no live month's configuration fingerprint changes.

Rehearsed on 28 Nov 2026 as a dry run with the start moved to October 2026 (nothing written; the NSE file brought to
27 Nov with `sync_nse_prices.py --update --source nse` and restored afterwards): Loose exits October -4.51%, Loose
exits + skip 5 -3.52% (benchmark +0.17%). In a book's first month the keep rules have nothing to keep, so these must
equal the live settings (-4.51% by the same path) and skip 5 (-3.52%): both do.

## 13. Shadow records: the rule-search candidates B and E

Owner, 9 Dec 2026 ("A"; TODO S292): candidates B and E of the 7 Dec rule-set search (`scripts/research/strategy_search.py`,
402 of 1,296 rule sets on the Nifty 500 2010-26, probability of backtest overfitting 18.8%) are recorded forward from the
January 2027 book. Same machinery as sections 9-12, never traded, the live records and the other shadows untouched.

| | Mid lookback, 25 names | Long lookback, 20 names |
|---|---|---|
| Search label | `mid\|25\|3x\|EMA200\|20%\|monthly` | `long\|20\|3x\|EMA200\|30%\|drift` |
| Configuration | `TRACK_RECORD_CONFIG` with lookback weights 0/25/50/25/0, 25 holdings, keep while in the top 75, 200D EMA; every holding back to its target (4%) at each rebalance (`hold_cap`, `buy_size` and `weight_reset_months` None) | `TRACK_RECORD_CONFIG` with lookback weights 0/0/30/30/40, keep while in the top 60, 200D EMA, buy only within 30% of the 52-week high (`high_pct` 0.70); the live drift rule (15% cap, 5% buys, back to target in March and September) |
| Ledger (written from its first freeze, about 1 Feb 2027) | `data/track_record_shadow_mid25.json` | `data/track_record_shadow_long20.json` |
| First month | January 2027: the book ranked at the 30 Dec close and bought at the 31 Dec close (S245). Like every first month it is measured from the fill (S193 A12), so its benchmark differs from the live record's | the same |
| Frozen by | `monthly_track_record.yml`, "Freeze the rule-search shadow records" (`update_track_record.py --shadow mid25` / `long20`); a failure only warns | |
| Shown | named, with its first month, in the Backtest's "Can it be trusted" and the note under Portfolio's systems table (both read `SHADOWS`); no preset on Configuration (`rule_settings._presets` lists only books whose changes it can set) | |

`tests/test_shadow_books.py` checks that each book's engine arguments are the ones `strategy_search.kwargs` builds from its
label, so the recorded book is the searched one.

Why forward: after tax (the search's tax replay) the record earned 15.6% a year, B 20.3% and E 21.6%; both were ahead of the
record on the Nifty 100, Midcap 150 and Total Market, and B on the Smallcap 250 too. They were picked on that same history,
so expect a smaller lead live. Review after 12 months (Jan 2028), as section 11: a year cannot prove either; the review asks
whether each keeps up with the live record after costs and trails it in no more than about half the months. A switch, if the
owner makes one, happens at a 1 January boundary (section 9).

The Recommendation (section 9) is the search's candidate D in name only from the December 2026 book: the search ran D with
every holding back to its target each month (19.1% after tax), but `SHADOW_CONFIG` takes the live record's drift rule, which
applies from the book signalled at the 30 Nov close: 15% cap, 5% buys (a twentieth, in a 30-name book) and back to target in
March and September. Re-run 9 Dec by the search's session (Nifty 500, Jan 2010 - Dec 2026, the long file): as recorded
22.73% a year, 18.94% after tax, worst fall -35.7%; as tested 23.11%, 19.07%, -34.8%; the live rule 19.26%, 15.60%, -38.8%.
The difference is about 0.1 point a year after tax, so the Recommendation is left as recorded (TODO S292).

Rehearsed on 9 Dec 2026 as a dry run with the start moved to November 2026 (nothing written; the local NSE file ended
4 Dec, so the trial read the frame's end as the file's): both books ran end to end through the freeze path. November: Mid
lookback, 25 names +5.43%, Long lookback, 20 names +5.45% (benchmark +9.66% from the 2 Nov fill, the same as the
Recommendation's frozen November). The 1 Dec rebalance left the first with 25 names at 4.0% each and the second with 20 at
drifted weights (2 bought, 2 sold, 18 kept).

## 14. Shadow record: Best mix

User, 24 Dec 2026 ("Have it from Jan 01 onwards"; TODO S329) and 25 Dec ("best mix (removing nifty 100)"; then "yes, approve both": the live score in place of 3, 6 and 9 months; then "Use best of all, in practice
book to maximize return": that score read 5 sessions early). Fixed on 25 Dec, before the 30 Dec signal of its first month, and not changed after it. The rule of 24 Dec scored 3, 6 and 9 months and left out
the most traded 20% (`docs/archive/S327_STRATEGIES_2026-12-24.md` section 10); the full backtest found nothing in the first and
a steadier rule than the second (`docs/BACKTEST_RECORD.md` section 4). It is "Loose exits + skip 5 days" (section 12) with one rule more, so
the two records side by side show what leaving out the Nifty 100 is worth. Same machinery as sections 9-13, never traded, the live records and the other
shadows untouched.

| | Best mix |
|---|---|
| Configuration | `TRACK_RECORD_CONFIG` with `score_skip` 5, `exit_ema_period` 200, `buffer_n` 90 and `no_buy_index` "nifty_100": a stock on the Nifty 100's list is not bought; one already held may stay when it joins |
| The Nifty 100's list | dated, the Nifty 50 and Nifty Next 50 of `data/membership_history.json` together (`index_universe.index_history`), read for the day the book's own list is: the first day of the book month (section 5) |
| Ledger (written from its first freeze, 1-5 Feb 2027) | `data/track_record_shadow_best_mix.json` |
| First month | January 2027: ranked at the 30 Dec close, bought at the 31 Dec close |
| Frozen by | `monthly_track_record.yml`, "Freeze the rule-search shadow records" (`update_track_record.py --shadow best_mix`); a failure only warns |
| Shown | the Screener's "Best mix" preset (`src/engine/best_mix.py`: what these rules would buy at the last close with nothing held); named in the note under Portfolio's systems table and in the Backtest's "Can it be trusted" |

**It refuses rather than guess.** Without the Nifty 100's list, or with one that does not reach a signal day, the freeze stops with the
reason and writes nothing; the next scheduled run tries again.

**The evidence** (`freeze_bundle` version 4) holds that list as `no_buy_list.json`; the replay reads it from there. No other book's
bundle has it.

---

## 15. The selling rule from the January 2027 book

Owner, 25 Dec 2026 ("Will follow from Jan 01 onwards"; TODO S329). A holding is sold below its 200D EMA or past the 90th qualified
(to the December 2026 book: the 50D EMA and the 40th), or more than 20% below its 52-week high. Buying does not change.

| Item | Setting |
|---|---|
| Rules | `track_record.live_config(month)`, `live_config_at(check)`; first signal 30 Dec 2026, first book January 2027 |
| Recorded months | unchanged: the settings are left out of the fingerprint of every month before January 2027 |
| A holding between its two averages | above the 200D and below the 50D EMA: kept, with a qualified place, though it could not be bought (`exit_watch.qualified_ranks`, `held`). Below the 200D and above the 50D: kept too, because it still passes the buying rule (`run_backtest`, `valid \| keep`); so it was in every test. Below both: sold |
| Prices of the 200D EMA | the freeze's own (`model_record.record_frame`), on every page and in every live book: on the pages' prices it was up to 3.0 points away on the 750, 4.4 on the 1000 and 7.5 on Ultra Nano (rehearsal, 25 Dec 2026; DATA_FINDINGS F75) |
| Practice records | unchanged: each keeps the settings it was fixed with. "Loose exits" then records the same rules as the live record, from a month earlier |
| Backtest and Configuration | since 25 Dec 2026 the Backtest's opening run, Configuration's boxes and the weekly stored tests use these rules for every month of their run (`backtest_page.DEFAULT_CONFIG`); "Rules to Dec 2026" is a one-click set and an entry of the Backtest's section 10. "Loose exits" is not offered beside "Live rules", as they are the same |
| Evidence | [BACKTEST_RECORD](BACKTEST_RECORD.md) sections 4 and 5: ahead after tax by 3.3 points a year on the Nifty 500 (2010-26) and 1.4 on the 750 (2021-26); not proven by the plan's own line |
