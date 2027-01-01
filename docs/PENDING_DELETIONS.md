# Deletions waiting on the owner

Nothing in the repository, on R2 or on GitHub is deleted without the owner's yes. This page holds what is still to decide and what must
never go. What was deleted, when and why (to 24 Dec 2026) is in
[`archive/PENDING_DELETIONS_2026-12-24.md`](archive/PENDING_DELETIONS_2026-12-24.md).

## To decide

| What | Size | Suggested |
|---|---|---|
| `scripts/owner_cleanup.py` and `owner_cleanup.yml` (T02-015): the one-tap clean-up a phone can run | 2 files | Keep: a cloud session cannot delete a branch, a tag or an R2 object, and it was used again on 24 Dec |
| 16 research scripts nothing runs (audit of 23 Dec, `archive/AUDIT_2026-12-23/U14_research.md` §4) | 2,086 lines | Keep: most are the evidence behind a decision, and they cost no run time |
| Old versions of the app pack on R2 (`app/pack`, audit U07-07) | about 2 GB a year | Keep the last 30 days once the launch is over. The bucket held 2.24 GB of the free 10 GB on 24 Dec |
| Old full copies of the index store on R2 (`indices/nse_close_all`): each night saves the whole history again, 12 MB | 30 copies, 352 MB on 28 Dec; about 3 GB a year | A rule after the freeze: the newest 7 and each month's last. The user, 28 Dec: "You can delete anything from R2 also, if required". Not required yet: 3.96 GB of the free 10 |
| The price files before 2010 of 26 December and the morning of 27 December on R2 (`prices/nse_early_*`) | about 122 MB | After part 3 of the January merge is live and checked; until then they are the way back |

Dated: the old `screener_ultra_nano.parquet` asset goes on 6 Jan, after the freeze check (owner, 6 Dec; HANDOVER's dated checks).

## Never deleted

- `ref_*` files on the `data-latest` release, such as `ref_long_price_audit_2026-10-03.zip`: the 3 October reference set
  (`docs/R2_RECOVERY_AND_RETENTION.md`).
- `nse_index_rebuild/` (owner, 11 Nov 2026): it proves the index membership history, and code reads it.
- `scripts/research/rrg_vs_stockcharts.py` and `fetch_sector_index_closes.py`: the evidence for removing the RRG page.
- `main`, any branch in use, and the `archive/*` tags, which hold the old branches.

## How the owner deletes from a phone

A list goes into `.github/cleanup/` (branches, or branches to tag first). Then: Actions, **Owner clean-up (one tap)**, Run workflow on
**dry-run**, read the log, and run it again on **delete**. The job checks each item again and skips anything that changed.
