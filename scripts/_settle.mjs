// One "the page has finished drawing" rule for every page audit (S205, 23 Nov 2026).
// The audits waited fixed times (layout 8 s after load, 4 s after a resize, 2.5 s per section opened,
// requirements 4 s + 5 s per tap, the others 3 s after a once-a-second idle check): 15 min 37 s of the
// validation run's 18 min 51 s (run 45107993629). These wait for the things the sleeps stood in for:
//   1. Streamlit's run is over: the app element's data-test-script-state reads "notRunning" for 1 s in a row
//      (4 reads 250 ms apart). The audits used to look for the "Running..." status widget, which this app
//      never shows (probed 23 Nov 2026 on /backtest: absent for the whole 6 s run while the state read
//      "running"), so their idle checks passed at once and only the fixed sleeps made them work;
//   2. every frame's web fonts have loaded (a frame drawn in the fallback font is sized wrong, then shrinks);
//   3. the page's height and every frame's size have stopped changing (Streamlit sizes a component frame
//      after it draws, and adds sections below as the run goes on).
// Each wait has a ceiling (240 s for the run, 15 s for the frames). A wait that reaches it prints one line on
// stderr naming the page and returns { settled: false, waitedMs }, and the page is measured as it is (S264 C10-002:
// until 2 Dec 2026 the ceilings were hit silently, so no caller could know a page never settled).

// A page of the new look (S388) is then waited for until its own mark says it is drawn (_newlook.mjs).
import { whole } from './_newlook.mjs';

const poll = (p, ms) => p.waitForTimeout(ms);

// The frame that holds the app: the page itself locally and in CI, an inner frame on the live site, where
// streamlit.app wraps the app in an iframe. Read only on the page, a live audit found no app, counted it busy
// to the 240 s ceiling on every settle and ran past its time limit (found 25 Nov 2026, S173).
export async function appFrame(p) {
  for (const f of [p.mainFrame(), ...p.frames()]) {
    const has = await f.evaluate(() => !!document.querySelector('[data-testid="stApp"]')).catch(() => false);
    if (has) return f;
  }
  return p.mainFrame();
}

const pageName = p => { try { return p.url(); } catch { return 'the page'; } };

export async function runFinished(p, { quiet = 4, every = 250, maxMs = 240000 } = {}) {
  let q = 0, f = await appFrame(p);
  const t0 = Date.now();
  while (q < quiet && Date.now() - t0 < maxMs) {
    if (f.isDetached()) f = await appFrame(p);
    const busy = await f.evaluate(() => {
      const app = document.querySelector('[data-testid="stApp"]');
      return !app || app.getAttribute('data-test-script-state') !== 'notRunning'
        || !!document.querySelector('[data-testid="stStatusWidget"]');
    }).catch(() => true);
    q = busy ? 0 : q + 1;
    await poll(p, every);
  }
  const out = { settled: q >= quiet, waitedMs: Date.now() - t0 };
  if (!out.settled) console.error(`settle: the Streamlit run on ${pageName(p)} did not finish within ${maxMs / 1000} s; measured as it is`);
  return out;
}

async function frameSizes(p) {
  const f = await appFrame(p);
  return f.evaluate(() => {
    const main = document.querySelector('[data-testid="stMain"]') || document.scrollingElement;
    return [main.scrollHeight, ...[...document.querySelectorAll('iframe')]
      .map(f => { const r = f.getBoundingClientRect(); return `${Math.round(r.width)}x${Math.round(r.height)}`; })].join(',');
  }).catch(() => '');
}

export async function framesStill(p, { every = 300, same = 3, maxMs = 15000 } = {}) {
  for (const f of p.frames()) await f.evaluate(() => document.fonts && document.fonts.ready).catch(() => {});
  let last = await frameSizes(p), n = 0;
  const t0 = Date.now();
  while (n < same && Date.now() - t0 < maxMs) {
    await poll(p, every);
    const now = await frameSizes(p);
    n = now === last ? n + 1 : 0; last = now;
  }
  const out = { settled: n >= same, waitedMs: Date.now() - t0 };
  if (!out.settled) console.error(`settle: ${pageName(p)} was still changing size after ${maxMs / 1000} s; measured as it is`);
  return out;
}

// After load, a tap, a resize or a section opened: the run is over and every frame is still.
// Each wait takes its own options ({ run: { maxMs }, still: { maxMs } }), so one ceiling never sets the other.
export async function settle(p, { run = {}, still = {} } = {}) {
  const r = await runFinished(p, run);
  await whole(await appFrame(p));
  const s = await framesStill(p, still);
  return { settled: r.settled && s.settled, run: r, still: s };
}
