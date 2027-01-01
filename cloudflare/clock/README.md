# The outside clock (F4, S307)

A Cloudflare Worker that asks GitHub to start the price catch-up (`.github/workflows/screener_catchup.yml`) at
fixed times on weekdays. GitHub starts its own scheduled runs hours late (30 Nov-17 Dec 2026: the Screener sync
a median 14.4 hours after its slot), but starts a run asked for through its API within a minute or two
(`docs/archive/DATA_SYNC_REVIEW_2026-12-17.md`).

| UTC | IST | What the catch-up does |
|---|---|---|
| 17:07 | 22:37 | First call after the session settles (22:30 IST, `DOWNLOAD_SETTLES` in `src/core/market_time.py`): starts the Screener sync, and the daily sync and the rest chain after it |
| 18:37 | 00:07 | Starts whatever the first call's chain left behind; nothing if all is current |
| 20:37 | 02:07 | The same, and names in an issue any file still behind its rule (as the catch-up's own 02:07 IST slot) |

GitHub's own schedules stay as they are, as the backup. A call while a Screener sync is running starts nothing.

**Not added yet (S413):** `7 13,14,15 * * MON-FRI` (18:37, 19:37 and 20:37 IST), for evenings when the session settles before 22:30 IST.
Useful only once `EARLY_SETTLE_FROM` is set; the Worker reads these hours as evening calls already, and it would be the fourth trigger of five.

**Deployed 24 Dec 2026** by the owner, with a token that has no expiry date.

## Deploy (owner, once, about 10 minutes)

The token is pasted only into Cloudflare. Never into this repository, a pull request or a chat.

**Cost: none.** The Workers Free plan has 100,000 requests a day, 10 ms of CPU a call and 5 Cron Triggers per account; this makes 3
calls a weekday. Over a limit the Free plan refuses the call and charges nothing (Cloudflare's pricing and limits pages, read 24 Dec
2026). Do not take the Workers Paid plan (5 USD a month) for this.

### 1. GitHub token

GitHub, Settings, Developer settings, Personal access tokens, Fine-grained tokens, Generate new token:

- Name: `outside-clock`.
- Expiration: 366 days (write the date down; the alarm below also flags it).
- Repository access: Only select repositories, `Pareshking/Paresh`.
- Repository permissions: Actions, Read and write. Nothing else.

Copy the token.

### 2. Cloudflare Worker

In the Cloudflare account that holds the R2 bucket: Workers & Pages, Create application, Start with Hello World.

- Name: `outside-clock`. Deploy.
- Edit code: replace everything with the contents of `cloudflare/clock/worker.mjs`. Deploy.
- Settings, Variables and Secrets, Add: type Secret, name `GITHUB_TOKEN`, value the token from step 1. Deploy.
- Settings, Trigger events, Cron triggers, Add: these three, one at a time. The window opens on "Schedule" (every 30 minutes): choose
  "Cron expression" each time, and check the dates it lists before saving (times are UTC; a new one takes up to 15 minutes to start):
  - `7 17 * * MON-FRI`
  - `37 18 * * MON-FRI`
  - `37 20 * * MON-FRI`
- Optional: turn off its `workers.dev` address in Settings (the Worker answers every web request with "Not found" anyway).

The free plan allows 5 Cron Triggers per account; this uses 3. If the account already has others, count them first.

Command-line alternative, from `cloudflare/clock/`: `npx wrangler deploy`, then `npx wrangler secret put GITHUB_TOKEN`
(`wrangler.toml` holds the three times).

`worker.mjs` was run in Cloudflare's own engine (workerd) with GitHub stubbed on 24 Dec 2026: it starts, answers a visit with 404,
and each of the three times sends one call.

Do not press "Trigger" or test it: a test call is a hand dispatch. The first weekday evening is the test.

## How we know it works

- Actions, "Price sync catch-up": a run named **Price sync catch-up (outside clock)** starts within a few minutes
  of 22:37 IST on a weekday.
- Prices are live by about 23:45 IST.
- Cloudflare, the Worker, Logs: one line per call, `"ok": true`.

## The alarm

Once the clock has called at least once, every catch-up run checks that the clock called after the last weekday
session settled. A catch-up run after 23:30 IST that finds no such call opens the issue "Outside clock did not start
the catch-up (cloudflare/clock)" (label `scheduled-failure`); the first run after the clock calls again closes it.
If the clock is down, that run is one of GitHub's own late slots, so the issue can come hours late; it is a
reminder to renew or redeploy, not a minute-by-minute watch. The usual causes: the token expired, was regenerated or was deleted,
or the Worker or its triggers were removed. A failed clock run alerts like any scheduled run.

## Renew the token

Generate a new token as in step 1, then in Cloudflare replace the `GITHUB_TOKEN` secret and Deploy. Delete the old
token in GitHub.

## Stop it

Cloudflare, the Worker, Settings: delete the three Cron Triggers, or delete the Worker. Nothing else changes:
GitHub's own schedules carry on.
