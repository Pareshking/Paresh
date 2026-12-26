# Point-in-time index membership

Who was in each index on each date, so a backtest never holds a name before the index did. Rules only; the evidence, the rebuild's story and the
corrections are in [`archive/MEMBERSHIP_FROM_NOTICES_2026-12-24.md`](archive/MEMBERSHIP_FROM_NOTICES_2026-12-24.md) (search it).

_Last updated: 24 Dec 2026 (S312)_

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
- **The Nifty 1000 follows NSE's notices where NSE's file lags them** (S309 L0; `src/engine/index_notices.py`): notices due by the next session are
  applied to the file and recorded on their own date. The Ultra Nano list and band apply the same ones first. Other indices are not overlaid.
- `nse_reference_sync.yml` (daily): NSE's symbol, name, listing and action feeds; `scripts/nifty1000_notices.py` reads new notices into
  `data/reference/nse/nifty1000_notices.json` (the whole ledger again when its `PARSER` rises); `scripts/check_index_anchor.py` compares our current lists with NSE's.
- CI's `nse-index-membership-rebuild.yml` replays the reconstruction and cross-checks it with NSE's `IndexInclExcl.xls`.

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
