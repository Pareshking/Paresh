// The outside clock (F4, S307; owner, 17 Dec 2026: "build the Cloudflare clock").
//
// GitHub starts this repository's scheduled runs hours late (30 Nov-17 Dec 2026: the Screener sync a median
// 14.4 h after its slot), but starts a run asked for through its API within a minute or two
// (docs/archive/DATA_SYNC_REVIEW_2026-12-17.md). This Worker asks GitHub, at fixed times, to start the price
// catch-up (.github/workflows/screener_catchup.yml). The catch-up decides what is due: the Screener sync when the
// published prices lack the settled session (the daily sync and the rest chain after it), the daily sync when
// only that is missing, any other file behind its rule, or nothing when everything is current or a Screener sync
// is already running. GitHub's own schedules stay as the backup.
//
// A session is settled at 22:30 IST (DOWNLOAD_SETTLES, src/core/market_time.py): before that the catch-up and the
// Screener sync take the session before, so a call earlier in the evening would start nothing new.
//
// The times are in wrangler.toml, in UTC (Cloudflare runs Cron Triggers on UTC); the slot is told from the hour:
//   17:07 UTC  22:37 IST  evening: the first call after the session settles
//   18:37 UTC  00:07 IST  evening: starts what the first call's chain left behind
//   20:37 UTC  02:07 IST  night:   as the catch-up's own 02:07 IST slot, also names in an issue a file still behind
//
// One secret: GITHUB_TOKEN, a fine-grained token for this repository only, Actions read and write
// (cloudflare/clock/README.md). The Worker answers no web request: only its schedule starts it.

// Not exported: Cloudflare reads every export of this file as an entry point and refuses to start a Worker that
// exports a text or a number ("Incorrect type for map entry", found 24 Dec 2026 before the first deploy).
const REPO = "pareshking/paresh";
const WORKFLOW = "screener_catchup.yml";
const NIGHT_HOUR_UTC = 20;
const ATTEMPTS = 4;
// A refusal that asking again will not change: a bad or expired token, no such workflow, inputs it does not take.
const FINAL = new Set([401, 404, 422]);

export function slotFor(scheduledTime) {
  return new Date(scheduledTime).getUTCHours() === NIGHT_HOUR_UTC ? "night" : "evening";
}

export async function dispatch(token, clock, { fetchImpl = fetch, wait = (ms) => new Promise((r) => setTimeout(r, ms)) } = {}) {
  const url = `https://api.github.com/repos/${REPO}/actions/workflows/${WORKFLOW}/dispatches`;
  const init = {
    method: "POST",
    headers: {
      Authorization: `Bearer ${token}`,
      Accept: "application/vnd.github+json",
      "Content-Type": "application/json",
      "User-Agent": "outside-clock",
    },
    body: JSON.stringify({ ref: "main", inputs: { clock } }),
  };
  let detail = "no attempt made";
  for (let attempt = 1; attempt <= ATTEMPTS; attempt++) {
    try {
      const res = await fetchImpl(url, init);
      // 204 on the REST API's 2022-11-28 version (the default); 200, with the run's id, on later versions.
      if (res.status === 204 || res.status === 200) return { ok: true, status: res.status, attempt };
      detail = `${res.status} ${(await res.text()).slice(0, 300)}`;
      if (FINAL.has(res.status)) return { ok: false, status: res.status, attempt, detail };
    } catch (err) {
      detail = `network: ${err}`;
    }
    if (attempt < ATTEMPTS) await wait(2000 * 2 ** (attempt - 1)); // 2, 4 and 8 s
  }
  return { ok: false, attempt: ATTEMPTS, detail };
}

export default {
  async scheduled(controller, env) {
    const clock = slotFor(controller.scheduledTime);
    if (!env.GITHUB_TOKEN) {
      console.error(JSON.stringify({ clock, ok: false, detail: "the GITHUB_TOKEN secret is not set" }));
      return;
    }
    const out = await dispatch(env.GITHUB_TOKEN, clock);
    // Workers Logs keep this line; a missed call also opens an issue on GitHub (scripts/data_catchup.py).
    (out.ok ? console.log : console.error)(JSON.stringify({ clock, ...out }));
  },
  async fetch() {
    return new Response("Not found", { status: 404 });
  },
};
