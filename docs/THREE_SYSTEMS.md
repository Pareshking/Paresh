# Three systems from January 2027: Nifty 750, Nifty 1000, Ultra Nano Cap

One strategy (`TRACK_RECORD_CONFIG`), three universes. What differs (who may be held, since when, where frozen months are kept) is in
`src/engine/systems.py` and nowhere else. Update this file with every PR that changes a system. The history and measurements are in
[`archive/THREE_SYSTEMS_2026-12-24.md`](archive/THREE_SYSTEMS_2026-12-24.md) (search it).

_Last updated: 1 Jan 2027 (S330)_

## The systems

| | Nifty 750 (default) | Nifty 1000 | Ultra Nano Cap |
|---|---|---|---|
| Key | `750` | `1000` | `nano` |
| Who | NSE's Nifty Total Market | NSE's Nifty 1000 | main-board stocks of ₹1,000 Cr or more outside the Nifty 1000, no upper cap (owner, 6 Dec); BSE-listed shares NSE permits to trade included (owner, 27 Dec) |
| Until the January 2027 book | the same | the same | "> ₹2,000 Cr": ₹2,000 Cr or more outside the 750 |
| Membership | `data/membership_history.json` | the same file, `indices.nifty_1000` | month-end list, `data/nanocap_membership.json` |
| Record from | Jan 2026, `data/track_record.json` | Nov 2026, `data/track_record_1000.json` (November reconstructed) | Oct 2026, `data/track_record_nano.json` |
| Sector for the cap | NSE | NSE | NSE from the January 2027 book, TradingView before |

- **The switch is by data:** the names and rules change the night the 30 Dec sync writes the first Ultra Nano list (S198).
- **Ultra Nano's floor:** bought from ₹1,000 Cr, sold at the rebalance below it, tracked to ₹500 Cr, prices collected from ₹800 Cr
  (`src/engine/ultra_nano.py`).
- **Combined** (`combined`: the 750 and > ₹2,000 Cr as one list) retires: its last month is December 2026, its ledger kept read-only
  (`data/track_record_combined.json`).
- **Names:** "Nano Cap" is NSE's other 250 inside the Nifty 1000 (owner, 23 Nov). The key `nano` and `ind_nanocap_list.csv` are older than that
  and do not mean it.
- A stock entering the 750 leaves the `nano` universe at once (`extra_universe_loader.system_universe`); past months are not rewritten.

## Choosing a system

Configuration → System, held in the session (`cfg_system`) and in the address as `?sys=` (nothing for the 750); every stock link carries it
(`src/ui/system_param.py`). A system that cannot be loaded shows the 750 and says so. **Backtest does not follow it:** its universes are in
`src/engine/index_universe.py`, on NSE's long file. Holdings and the watchlist are shared.

## Lists, prices, nightly tables

- The 750's and the Nifty 1000's lists are NSE's files with its due notices applied, so a signal night ranks the list the book is made on, whenever NSE
  changes the file (S309, S330; [`MEMBERSHIP_FROM_NOTICES.md`](MEMBERSHIP_FROM_NOTICES.md)).
- A list is in force from the session it was built on, the close that signals the next book. `scripts/build_extra_universe.py` builds the `nano` list in
  the daily sync from NSE's market-cap file; a failed or short Nifty 1000 download keeps the committed list.
- Prices: Screener first, NSE for gaps, for every system; what is gated and what is best effort is in `docs/PRICE_PIPELINE.md`.
- `scripts/precompute_systems.py` ranks each system nightly. The app takes a table only when every contract term matches, else it ranks live.

## Records

- Each system has its own append-only ledger, frozen by `monthly_track_record.yml` (1st-5th). A month is frozen for the Nifty 1000 only when every
  member has a close on its signal day.
- Shadow records (never traded) are in `SHADOWS`, `src/engine/track_record.py`; `docs/TRACK_RECORD.md` §9-14.
- The liquidity floor (Configuration, off by default) applies to Portfolio's book and Backtest, never to the record (`src/engine/liquidity.py`).
