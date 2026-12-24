# Point-in-time membership from NSE's own notices

**Date:** 2026-10-01 · **Status:** applied. The Total Market notices ledger below covers 2025-12-31 onward; the file itself now reaches back to 2010 for seven indices (see "Extension to 2010" near the end)

## The problem

The daily sync only began recording the Nifty Total Market list (the app's
750-stock universe) on **2026-08-19**. Every backtest rebalance before that was
scored on *today's* list, so the book could hold names before the index did.
Index additions skew toward recent winners and this screen buys exactly those,
so the bias runs in a known direction. Seen in the Backtest on 1 Sep 2026:
MBAPL, PAISALO, SHREEJISPG and SIGMAADV were "sold" as `Rebalance Exit` although
none was in the index (all four joined on 2026-09-30).

## The fix

NSE Indices announces every change to every Nifty index in a press release
(<https://www.niftyindices.com/press-release>). Each notice has a
"Nifty Total Market" table of the names included and excluded, with symbols.
The list on an earlier date is the later list with those changes undone.

```
data/membership_notices.json                 the changes read from the notices (+ URL, SHA-256)
scripts/parse_index_notices.py               notice text -> included / excluded symbols
scripts/extend_membership_from_notices.py    ledger | apply | check
data/membership_history.json                 baseline now 2025-12-31, then every change
```

Rewound from the 2026-08-19 list through four notices:

| effective | notice | change |
|---|---|---|
| 2026-03-30 | `ind_prs23022026.pdf` | semi-annual review, 59 in / 59 out |
| 2026-05-12 | `ind_prs04052026.pdf` | GSPL → RATNAMANI (amalgamation) |
| 2026-05-15 | `ind_prs08052026.pdf` | CIGNITITEC → SANOFICONR (amalgamation) |
| 2026-07-17 | `ind_prs13072026_1.pdf` | JBCHEPHARM → GRINDWELL (amalgamation) |

A change takes effect **on** the notice's effective date ("effective from
March 30, 2026 (close of March 27, 2026)" means the 30th's list is the new one).

## How it is checked

Nothing is guessed. `apply` stops unless all of these hold:

1. **Every step fits.** Rewinding a change needs each symbol it included to be in
   the list after it and each symbol it excluded to be absent. The list stays at
   750 names at every date.
2. **Independent notices agree.** The rewound 2025-12-31 list must match the last
   thing each of 73 symbols was told by the notices from the 2025-09-30 review,
   2025-10-28, 2025-12-26 and 2025-12-31. Those are separate documents on the
   other side of the start date, so this is a forward check on the backward walk.
3. **A known answer.** The parser reproduces the 2026-09-30 change the daily sync
   recorded on its own, symbol for symbol (53 in, 53 out, no difference).
4. **The March Total Market table equals what its Nifty 500 and Microcap 250
   tables imply**, and every table's serial numbers run 1..n (a dropped row is an
   error, not a shorter list).
5. Replaying the new history reproduces the 2026-08-19 list exactly.

`tests/test_membership_from_notices.py` holds these, and `check` re-verifies the
committed files at any time.

## What it does not cover

- **Ticker changes** are not exits, so NSE issues no notice for them. The one in
  the window, `SUNDARMHLD` -> `TSFINV` (Sundaram Finance Holdings -> TSF Investments,
  ISIN INE202Z01029, effective 2025-10-16), is recorded under `symbol_aliases` in the
  ledger. It is visible in our own data: `TSFINV` is in the list continuously from
  2025-12-31 to 2026-09-29, and the 30 Sep notice lists it among the exclusions. The
  NSE approval reference (NSE/LIST/362) comes from the owner and was not fetched.
- **Demerger placeholders** (`DUMMYVEDL1…4`, `DUMMYHDLVR`, `DUMMYALCAR`,
  `DUMMYINXGN`, `DUMMYTRVN`, `DUMMYHEG`, `DUMMYINGL1/2`) are held at zero price
  for a few weeks and are not tradeable. The central `is_tradeable_symbol` filter
  drops them everywhere, and with no price they could never be selected anyway.
- **Before 2025-12-31** there is no record, so `members_on` answers `None` and the
  backtester reports those rebalances as scored on today's list.

## Extending further back

Download the notices (the site's CDN may refuse a request that has no referer):

```
curl -A "Mozilla/5.0" -e https://www.niftyindices.com/ -O \
  https://www.niftyindices.com/Press_Release/ind_prs23022026.pdf
python scripts/extend_membership_from_notices.py ledger --pdf-dir <dir>
python scripts/extend_membership_from_notices.py apply --start 2025-09-30
python scripts/extend_membership_from_notices.py check
```

`ledger` rebuilds the notices from the PDFs in the folder, so keep every notice
from the earliest one wanted through today. It keeps `symbol_aliases` and
`known_unexplained` from the file it replaces, since those are typed in by hand. The press-release page lists every
notice with its title and date.

## Prices for the names the index dropped

Membership alone is half of it. The deep price history is the *current* 750's, so a
name the index held in March and dropped by September had no prices, and the
backtest could only pick from survivors (the mirror image of the hindsight bias:
the dropped names are mostly the weaker ones). Measured on the 2026 month ends,
54 to 98 of the 750 members had no prices at all.

- `data/former_member_prices.parquet` (+ `.json`): adjusted closes from Yahoo for
  the 104 former members that have history, filed under their current ticker.
  `scripts/sync_former_member_prices.py` rebuilds it; the monthly workflow runs it
  before freezing a month.
- `src/loaders/former_members.py` joins it onto a price frame, adding only names the
  membership record lists. The backtester's mask still decides who may be held on
  each date; the extra columns select nothing on their own.
- Wired in at the Backtest page, `record_run` (Track Record, Actions and Portfolio)
  and `scripts/update_track_record.py`.
- **Ticker changes** are recorded in the history's `aliases` and followed by
  `members_on(..., canonical=True)`: `HEG` -> `HEGAM` on 2026-09-23 (identical
  prices on every overlapping day). Yahoo files a renamed stock's whole past under
  its new ticker.
- **Merged away:** `CIGNITITEC`, `GSPL`, `GUJGASLTD`, `JBCHEPHARM` have nothing on Yahoo,
  but NSE's own record has all four (see `docs/archive/NSE_PRICE_BASIS.md`), so none is unpriceable now.
- **Sector cap:** a former member has no NSE industry on file, so its TradingView
  industry is mapped to the NSE industry most current members with that
  TradingView industry carry (82% correct leave-one-out on the 750).


## Extension to 2010 and to the other indices (2026-10-02)

`nse_index_rebuild/` rebuilds every index announcement by announcement, backward from NSE's current lists, and
`nse_index_rebuild/merge_into_history.py` folds the result into `data/membership_history.json`:

| index | history now starts |
|---|---|
| `nifty_50`, `nifty_next_50`, `nifty_500` (new entry) | 2010-01-01 |
| `nifty_midcap_150`, `nifty_smallcap_250` | 2016-04-01 (launch) |
| `nifty_microcap_250` | 2021-09-30 |
| `nifty_total_market` (flat keys kept identical) | 2021-10-29 |

Existing baselines and changes are untouched; the reconstruction is prepended after checking that it lands on each
existing baseline exactly, with the last prepended change keeping its real date. Symbols use today's ticker (a rename is
not an exit), except tickers this file already records under their old name (`HEG`, `GUJGASLTD`); `aliases` is left as it
was because the price stores are keyed by the tickers they were built with. Tata Motors DVR, an additional security above
the nominal size, is a member while NSE counted it.

What the file carries besides membership (all top-level keys, read by nothing that existed before):

| key | content |
|---|---|
| `symbol_changes` | 105 ticker and name changes found while rebuilding: old and new symbol, company, last old date, first new date, status, evidence (NSE's symbol-change file or an NSE circular) |
| `caveats` | intervals resting on an open item; **empty** since 2026-10-02, when the last items were closed |
| `adjustments_applied` | the 160 hand-made rules (revocations, deferments, manual events), each citing its document |
| `notice` on a change | the NSE press release a prepended change comes from |

**Status: reconstructed from NSE press releases, cross-checked against NSE's own workbook, adopted for production use by the
repository owner.** It is not an NSE-certified record and nothing here certifies it for regulatory use.

How it is checked (CI job `reconstruct`, `nse-index-membership-rebuild.yml`):

1. `reverse2.py`: the chain closes at exact sizes on every date.
2. `validate_history.py`: the history file equals the reconstruction on all 384 end-of-day states.
3. `crosscheck_inclexcl.py --assert`: every event for Nifty 50, Next 50 and Nifty 500 (2010 to 2020) agrees with NSE's
   `IndexInclExcl.xls`, apart from 38 differences explained in `rules/inclexcl_known_differences.csv`.
4. `freeze_history.py --check`: the history through 2026-09-30 matches `data/membership_history.freeze.json`; an edit must be
   recorded there with a reason (the daily sync's later appends do not move the hash).

Daily (`nse_reference_sync.yml`): `scripts/sync_nse_reference.py` copies NSE's ticker-change, name-change, listed-equities and
corporate-action feeds into `data/reference/nse/`, and `scripts/check_index_anchor.py` compares today's lists on two NSE
hosts with the history (`data/reference/nse/anchor_checks.jsonl`). Evidence, rules and the protocol are in
`nse_index_rebuild/` (`PROTOCOL.md`, `OPEN_ITEMS.md`, `FEEDS.md`, `reference/blind_review/`).

## Nifty 1000: recorded from 30 Oct 2026, reconstructed until NSE's first list (2026-11-21, S175)

Not from notices. The daily sync downloads NSE's Nifty 1000 list
(`data/indices/ind_nifty1000_list.csv`, `RECORDED_INDICES_URLS`) and
`scripts/update_membership_history.py` folds it into `membership_history.json` as
`indices.nifty_1000` (#591). Owner, 21 Nov 2026: "start date is 01-Nov for us".

NSE launched the index on 12 Nov 2026 (`ind_prs12112026.pdf`) and first lists it in its daily index archive on
16 Nov 2026 (absent from every file to 13 Nov), so no published list exists for 1 Nov. The first time the
step meets the index it builds the entry from 30 Oct (the close that signals
November) by the index's own construction (`src/engine/nifty1000_backfill.py`):

```
member on day d  =  Nifty Total Market on d (our recorded history)
                    ∪  the 250 that NSE's first list we hold adds to the 750
```

That the 250 were the same on 30 Oct is an assumption no published list
confirms; the entry's `note` says so and that November 2026 is reconstructed,
not recorded. Later nights append changes as for the other indices.

It is recorded but kept out of the readers that union every index: the 750's
ranked universe, `all_ever_members` (so the long NSE price file does not take in
the 250 before their prices are audited; `index_universe.RECORDED_ONLY`), and the
freeze hash (an index first recorded after 2026-09-30 has no frozen past;
`freeze_history.frozen_view`). The Nifty 1000 system reads it through
`systems.membership_for("1000")`.

### Tracked like the other indices (S196, 22 Nov 2026)

Owner, 22 Nov 2026: "track historical indices constituent changes like we do for other existing indices for N1000".

- **Launch notice.** `ind_prs12112026.pdf` (12 Nov 2026): NSE launched the Nifty 1000 and Nifty1000 Equal Weight,
  base date 24 Sep 2007, reviewed each March and September, members chosen on full market capitalisation with
  liquidity screens. NSE publishes no constituent list before the launch, so there is no earlier history to rebuild:
  the record starts at the 30 Oct reconstruction above.
- **Notices.** `scripts/nifty1000_notices.py` (daily, `nse_reference_sync.yml`) reads every NSE Indices notice issued
  since the launch into `data/reference/nse/nifty1000_notices.json` with its SHA-256: a replacement notice's own
  "Nifty 1000" table, or a single-company notice whose table of indices names the Nifty 1000, or "mentions": false.
  It warns when the history records a change after the first list with no notice behind it, or when a due notice's
  change is not in the history. On 22 Nov: 7 notices read, none names the index, the history agrees.
- **Anchor.** `scripts/check_index_anchor.py` compares the history's current list with NSE's every day, as for the
  seven indices; nsearchives does not publish the Nifty 1000 (404 under every name), so the record names
  niftyindices only and says so. 22 Nov: 1000 = 1000, agrees.
- **A correction from the notices.** The reconstruction carried every Total Market change into the Nifty 1000, so
  ENNATURE and IGLSPIRITS (listed 4 Nov after India Glycols' demerger, in the Total Market until 16 and 17 Nov) made
  it 1,002 names. NSE's exclusion notices for both, issued after the launch (`ind_prs12112026_1.pdf`,
  `ind_prs13112026.pdf`), list every index each leaves, and the Nifty 1000 is not among them. The rule now leaves out
  names NSE's notices place outside the index (`nifty1000_backfill.NOT_IN_1000`, stored in the entry as
  `not_carried` with the notice), and the entry was rebuilt by
  `scripts/update_membership_history.py --rebuild-nifty-1000`: 1,000 names on every date, no changes before the first
  recorded list (22 Nov). `tests/test_nifty1000_recorded.py` holds the size on every recorded date.
- **Why the mistake, and what stops it now.** The 750's history never stores NSE's DUMMY placeholders
  (`is_tradeable_symbol`): a demerger's new company appears the day it lists, is held for a few days, and leaves when
  NSE excludes it, so the Total Market read 752 from 4 Nov (correctly: NSE's notices name the Total Market). The
  placeholders went to the indices that held India Glycols on 26 Aug, before the Nifty 1000 existed. The
  reconstruction assumed every Total Market change applied to the 1000 too, and nothing checked its size. Closed by:
  (1) from the first recorded list (22 Nov) the record is NSE's own Nifty 1000 file each night, so no Total Market
  change flows into it; the reconstruction runs only once, or by `--rebuild-nifty-1000` with the notices' exceptions;
  (2) every night `update_membership_history.py` warns, naming the names, when the 1000 (with NSE's placeholders)
  does not hold 1,000 (`SIZES`); (3) every day `nifty1000_notices.py` warns on any recorded change no NSE notice names
  for the Nifty 1000; (4) `tests/test_nifty1000_recorded.py` fails on a count other than 1,000 unless a notice names
  the extra names.
- **Not changed:** the Total Market's own record of IGLSPIRITS leaving on 14 Nov (a Saturday; NSE: w.e.f. 16 Nov) has
  no session between the two dates, so no figure moves. The freeze hash (through 2026-09-30) does not cover the
  Nifty 1000; the S185 freeze bundle stores the membership each month is struck on.

### NSE's file behind its own notices (S309 L0, 23 Dec 2026)

From the first recorded list the record was NSE's Nifty 1000 file each night. That file lagged NSE's notice of 3 Dec
(`ind_prs03122026_1.pdf`: HINDWAREAP out, MPIMANIPAL in from 11 Dec): on 23 Dec niftyindices.com still served the
file committed on 1 Dec. So the history, the Nifty 1000 system and the Ultra Nano list ("outside the Nifty 1000")
all followed the stale file, and `nifty1000_notices.py` warned daily with nothing acting on it. The notice of 11 Dec
(INDIAGLYCO out, MILKYMIST in from 31 Dec) was read as silent: it letters its sections ("g) Nifty 1000") and the
parser took only numbered ones.

- **The list follows the notices** (`src/engine/index_notices.py`). Each night `update_membership_history.py`
  applies every notice in the ledger that takes effect by the next session, in order, to NSE's file, and writes the
  file back (NSE's rows as served; a row for an added name from the Total Market file, else NSE's equity list and the
  classification file). A notice NSE's file already carries changes nothing, so the step falls silent once NSE
  catches up. Only the Nifty 1000 (`NOTICES`): the other indices' files have kept up with their notices.
- **Dated by the notice.** A name a notice moves is recorded on the notice's effective date when that is earlier
  than the night and after the history's last record of the name (HINDWAREAP and MPIMANIPAL on 11 Dec); on the close
  a notice names ("close of December 30") it is recorded that night, as the Total Market's change is when NSE
  updates its file that evening.
- **Before the download.** The Ultra Nano list and band run before the night's index download, so they apply the
  notices due for their own day: the list struck on 30 Dec counts MILKYMIST as inside the Nifty 1000.
- **The anchor check** records a difference the due notices account for exactly as `lags_notices` (NSE's file has
  not caught up) and warns only on any other.
- **The ledger is read again** whole, from each notice's URL, when `nifty1000_notices.PARSER` rises (2: lettered
  headings). Of the 30 notices since the launch, only `ind_prs11122026.pdf` reads differently. The same fix reads the
  Aug 2023, Aug 2024 and Feb 2025 reviews' lettered sections, which the history's own rebuild (`nse_index_rebuild/`)
  had read itself, so no recorded date moves. 3 (S311, audit U06-06): a notice is dated by the day it takes effect,
  not by the first date it quotes; HEG's exclusion "w.e.f. December 07, 2026" was dated 7 Sep, its earlier
  inclusion's date. Four of the 30 change, none about the Nifty 1000, so no list moves.
- **Two lists on one day** are recorded as the day's net change (S311, audit U06-05): a stock missing from the first
  run's list and back in the second's did not move. Both histories held it as out on that day.

## Joining a bhavcopy to the history (`scripts/index_symbol_map.py`)

`data/membership_history.json` files members under today's ticker; a bhavcopy carries the ticker of its day. The helper
turns one into the other with the dated ticker-change ledger (`symbol_changes`) in the same file.

```
python scripts/index_symbol_map.py NIFTY_50 2025-03-28
    ZOMATO    (history: ETERNAL)          # the bhavcopy of that day says ZOMATO
python scripts/index_symbol_map.py NIFTY_500 2012-01-02 --bhavcopy cm02JAN2012bhav.csv
    0 of 500 ... / "no bhavcopy row:" lines for members the file does not carry
```

Library calls: `members(h, index, date)`, `bhavcopy_symbols(h, index, date)` (`{ticker that day: history symbol}`),
`symbol_on(h, symbol, date)`, `coverage(h, index, date, tickers)`. Old (`SYMBOL`) and new (`TckrSymb`) bhavcopy layouts are read.

What it does not do: the ledger covers renames of index members found in NSE's notices, not every rename on the exchange, so
a member with no bhavcopy row is reported, never guessed (suspended, delisted, or renamed outside the ledger). Mergers and
demergers are exits and entries on their real dates, not renames. Joining on ISIN, where the bhavcopy has one, covers renames
the ledger misses.
