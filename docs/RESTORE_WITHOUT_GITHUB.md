# If GitHub is gone: how to get everything back

For the owner. A copy of the whole repository is kept in the private R2 storage, under `backup/repository/<date>/`. The
job is `.github/workflows/repository_backup.yml`, every Sunday; what is kept is explained in `scripts/repository_backup.py`
(the newest two copies and one older month's last). S332.

**Tested on 28 December 2026:** the site was started from the copy of that day alone, with all internet access cut. The
Dashboard, Actions, Portfolio, Market, Sectors, Screener and Backtest all opened without an error.

## First, ask GitHub

Its terms (read 28 Dec 2026) say an owner whose account is closed can ask for a copy "within 90 days of cancellation,
termination, or downgrade". So write to GitHub support at once. Do not open a second free account to carry on: the same
terms allow one free account per person.

## What a copy holds

| File | What it is |
|---|---|
| `paresh.bundle` | All code and data files in the repository, with the full history: every branch, tag and pull-request version |
| `data_only_on_github.tar` | The release's files that R2 does not hold elsewhere |
| `github_text.tar.gz` | The text of all issues and pull requests, and the comments |
| `manifest.json` | Sizes and checksums, and where on R2 each of the release's other files is (`release`, `on_r2`) |

**Not in it:** passwords and keys (GitHub never gives them back; the list is below), the logs of past runs, and two
large files that come back another way: `bse_daily.parquet` (R2 keeps its monthly copies under `archive/bse/daily/`) and
`nse_raw_pack.parquet` (`scripts/build_nse_long_prices.py` builds it from NSE's daily files on R2).

## 1. The code

In Cloudflare: R2, the bucket, `backup/repository/`, the newest date. Download the four files, then:

    sha256sum paresh.bundle                      # must equal the figure in manifest.json
    git clone paresh.bundle Paresh               # main, ready to use

To move everything to another git host, make an empty repository there and send all branches and tags:

    git clone --mirror paresh.bundle all.git && cd all.git
    git push <address of the new repository> 'refs/heads/*:refs/heads/*' 'refs/tags/*:refs/tags/*'

The pull-request versions stay in the bundle: `git show refs/pull/<number>/head` inside `all.git`.

## 2. The release's data files

Put them in one folder, `files`: unpack `data_only_on_github.tar` there, and download from R2 every file `on_r2` names in
`manifest.json`, under its own name (the site needs `screener_prices`, the four `rankings` files, `nse_long_close` and
`nse_long_value`, `nse_early_close`, `nse_early_value` and `nse_early_full`, all `.parquet`).

## 3. The site

Streamlit's free cloud reads the code from GitHub, so the site needs another home: any machine or host that runs the
repository's `Dockerfile`, or plain Python 3.14 (`pip install -r requirements.txt`). Serve the folder and point the site at it:

    python -m http.server 8790 --directory files &
    cd Paresh
    UMIYA_SCREENER_URL=http://127.0.0.1:8790/screener_prices.parquet \
    UMIYA_NSE_LONG_URL=http://127.0.0.1:8790 \
    UMIYA_RANKINGS_URL=http://127.0.0.1:8790/rankings.parquet \
    streamlit run app.py

## 4. The nightly jobs

These stop with GitHub: prices, rankings, the monthly record. Each file in `.github/workflows/` is a list of
commands that also run on an ordinary Linux machine with Python 3.14, but its publishing steps write to GitHub's release and
would have to be changed to the new home. **This step is not tested.** Start with `screener_sync.yml`, then
`daily_sync.yml`, then `nse_long_prices.yml`; around a month's end also `monthly_track_record.yml`. The outside
clock (`cloudflare/clock/`) starts GitHub's jobs only, so switch it off.

A month that ends while the jobs are down is frozen late and must be marked so in the record.

## Keys to enter again

Names only. Never write a value in the repository, a pull request or a chat.

| Where | Names | Where a new value comes from |
|---|---|---|
| The jobs, to write to R2 | `R2_ACCOUNT_ID`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY`, `R2_ENDPOINT`, `R2_BUCKET` | Cloudflare: R2, Manage API tokens |
| The jobs, to read only | `R2_RO_ACCESS_KEY_ID`, `R2_RO_SECRET_ACCESS_KEY` | The same page, a read-only token |
| The jobs, a price site's address | `SS_BASE_URL` | The owner's own note |
| The jobs, a setting | `SCREENER_OUTVOTE_LIMIT` (optional) | See `screener_sync.yml` |
| The site | the five `R2_` names above, `OWNER_KEY`, `GITHUB_DISPATCH_TOKEN` (GitHub only) | Any new password; not needed without GitHub |
| The outside clock | `GITHUB_TOKEN` | Not needed without GitHub |
