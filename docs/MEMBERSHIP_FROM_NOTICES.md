# Point-in-time index membership

Who was in each index on each date, so a backtest never holds a name before the index did. Rules only; the evidence, the rebuild's story and the
corrections are in [`archive/MEMBERSHIP_FROM_NOTICES_2026-12-24.md`](archive/MEMBERSHIP_FROM_NOTICES_2026-12-24.md) (search it).

_Last updated: 1 Jan 2027 (S330)_

## The record

`data/membership_history.json`: a baseline per index, then every change. Read it through `src/engine/index_universe.py` (`members_on`) or
`systems.membership_for`.

| Index | From |
|---|---|
| Nifty 50, Next 50, 500 | 1 Jan 2010 |
| Midcap 150, Smallcap 250 | 1 Apr 2016 (launch) |
| Microcap 250 | 30 Sep 2021 |
| Nifty Total Market (the 750) | 29 Oct 2021 |
| Nifty 1000 | 30 Oct 2026; reconstructed until NSE's first recorded list |

It is rebuilt from NSE's press releases and adopted by the owner; it is not an NSE-certified record. Before its start `members_on` answers `None`
and the backtester says so. The Nifty 500 back to 1 Aug 1998 is in `nse_index_rebuild/pre2010/` for research only (S331).

- **A change takes effect on the notice's effective date** ("effective from March 30 (close of March 27)" means the 30th's list is new).
- **A rename is not an exit.** `aliases` and `symbol_changes` in the file carry them. Mergers and demergers are exits and entries.
- **DUMMY placeholders** (a demerger's unlisted company) are dropped everywhere by `is_tradeable_symbol`, so the 750 can read 751 or 752 names
  for a few days (`docs/DATA_FINDINGS.md`, F16-F18, F42).
- **The past is frozen** through 30 Sep 2026: `freeze_history.py --check` fails on an edit not recorded with a reason.
- **A notice is dated by the day it takes effect,** not by the first date it quotes (S311, parser 3).
- **Two lists on one day** are recorded as the day's net change (S311).

## Each night and each day

- `scripts/update_membership_history.py` (daily sync) records NSE's lists. A list breaking NSE's size or sum rules is held back (DATA_CORRECTNESS §4),
  and it warns when the Nifty 1000 does not hold 1,000.
- **The Nifty 1000, the Nifty Total Market and the Nifty 500 follow NSE's notices, not the hour NSE changes its file** (S309 L0, S330, S446;
  `src/engine/index_notices.py`). A notice counts for a night's list when it takes effect by the next session; from a month's signal to its end, by
  the session after the next 1st (below). The Nifty 1000's change is recorded on its notice's date, the two others' on the night it is taken.
  The Ultra Nano list and band apply the same notices first. The Total Market's parts (the Nifty 50, Next 50, Midcap 150, Smallcap 250, Microcap 250)
  are recorded as NSE serves them; the sum rule compares all seven with the due notices applied.
- **The notices:** `scripts/nifty1000_notices.py` and `scripts/total_market_notices.py` read them into `data/reference/nse/nifty1000_notices.json` and
  `total_market_notices.json`, each morning (`nse_reference_sync.yml`) and each evening before the lists are used (`daily_sync.yml`); a ledger is
  read whole again when its `PARSER` rises. `scripts/check_index_anchor.py` compares our lists with NSE's two hosts and marks a notice both carry.
- **A notice that is not used** ("hold": no day, an unreadable table, a Total Market table that is not the net of its Nifty 500 and Microcap 250 tables, a
  company without a code) leaves the list to NSE's file, with a warning each morning. So does a notice we never read.
- **Once NSE's file carries a notice,** it stops ruling a week after its day: what the file says later is newer. A file that never follows stays
  overruled, with a warning each night from the eighth day.
- **Once a month** `scripts/index_notices_month.py` sets every recorded change of all eight lists against the notices and reads each notice from NSE again
  (S197 (b), `index_notices_month.yml`, by hand only, writes nothing; not switched on). It adds to the daily readings and replaces none: they decide
  the list a signal night ranks.
- `nse_reference_sync.yml` also brings NSE's symbol, name, listing and action feeds.
- CI's `nse-index-membership-rebuild.yml` replays the reconstruction and cross-checks it with NSE's `IndexInclExcl.xls`.

## After a signal

The book signalled at a month's second-last session is ranked on our list of the next 1st (`rebalance_calendar.member_day`), so a change recorded
between the two moves that book after its Actions page was shown. Signal 28 Jan 2027, fill 29 Jan, list of 1 Feb: a notice effective by 2 Feb is taken on
the signal night already. What no run can know is a notice issued after it. The nightly then warns: "recorded on ..., after the signal of ...".

1. Read the notice the warning names, or look for it on niftyindices.com.
2. Compare the record's trades with the signal night's Actions page. One name out, and one in, is the most a single swap moves.
3. Tell the owner before anyone trades on the page. Nothing is corrected by hand.

In the 16 months to December 2026, 6 had a change inside those days; its notice was out before the signal every time.

## Adding older notices

```
python scripts/extend_membership_from_notices.py ledger --pdf-dir <dir>   # keep every notice from the earliest wanted to today
python scripts/extend_membership_from_notices.py apply --start 2025-09-30
python scripts/extend_membership_from_notices.py check
```

NSE's CDN wants a browser User-Agent and `https://www.niftyindices.com/` as Referer. `apply` stops unless every step fits, the size holds on every
date and independent notices agree. The other indices' rebuild: `nse_index_rebuild/PROTOCOL.md`.

## Prices for names an index dropped

Membership alone leaves survivors only. `data/former_member_prices.parquet` (`scripts/sync_former_member_prices.py`) holds the leavers' closes;
`src/loaders/former_members.py` joins them. The backtester's membership mask still decides who may be held.

## Joining a bhavcopy to the history

A bhavcopy carries the ticker of its day, the history today's. `python scripts/index_symbol_map.py NIFTY_50 2025-03-28` maps one to the other; a member
with no bhavcopy row is reported, never guessed.
