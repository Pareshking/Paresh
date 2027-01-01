# The sandbox of S401, as it was used on 1 January 2027 (not to be merged)

`mkday.sh` makes a copy of the code in which `scripts/rehearse_january.py` carries the closes on to a day and runs the night's writers under
`faketime`; `mkext.sh` carries such a copy further; `mknight.sh` runs `scripts/newlook_night.py` in it; `dfreeze.sh` freezes the ledgers as the
monthly job does; `nightfiles.py` carries the newer nightly files on; `mkvar.sh` with `variant.py` takes files away or makes them old or empty;
`appup.sh` starts the app of that day, `dumpall.sh` with `dump.cjs` writes the words and pictures of every page, `checkday.sh` runs `newlook_check`.
Paths are those of the computer it ran on: set `Q` and `X` in `denv.sh`. Needed beside it: `serve/` with the closes, the long files of the release
(`nse_long_*`, `nse_early_*`, `own_test_tables.parquet`) and `screener_prices.parquet`; no keys.

For a day of the **past** nothing is made up: cut the closes, the long files and every dated file under `data/` at that day instead of `prepare`,
take the ledgers as they stood in git on that day (`git log --before`), then `nightfiles.py` is not needed.
