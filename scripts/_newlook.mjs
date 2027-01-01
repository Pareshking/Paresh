import { readFileSync } from 'node:fs';

// What the page audits need to know of a page of the new look (S388). Its words and pictures stand in the page itself,
// inside #nl, the frame's component; a page of today's look has no #nl, and everything here then does nothing.

export const isNewLook = f => f.evaluate(() => (document.querySelector('#nl') ? 'newlook' : '')).then(x => x === 'newlook').catch(() => false);

// The page is drawn to its last picture (the mark newlook-whole), or says that it cannot be. The mark of an earlier
// page stays in the browser after a step inside the frame, so the frame's own word for what is on the screen counts too.
export async function whole(f, { maxMs = 180000 } = {}) {
  if (!(await isNewLook(f))) return false;
  await f.waitForFunction(() => {
    if (document.querySelector('#ld-line.bad')) return true;
    const n = document.querySelector('#nl'), S = window.__newlook?.S;
    return !!n && !n.className && !!S?.drawn && S.drawn === S.key && performance.getEntriesByName('newlook-whole').length > 0;
  }, undefined, { timeout: maxMs }).catch(() => console.error(`newlook: ${f.url()} was not drawn whole within ${maxMs / 1000} s; measured as it is`));
  await f.evaluate(() => document.fonts.ready).catch(() => {});
  return true;
}

// Every fold opened and every "Figures" table filled: pictures and tables in a shut fold are drawn only then.
export async function unfold(f) {
  if (!(await isNewLook(f))) return false;
  await f.evaluate(() => document.querySelectorAll('#nl details').forEach(d => { d.open = true; }));
  await f.waitForTimeout(800);
  await f.evaluate(() => document.querySelectorAll('#nl button.figs[aria-expanded="false"]').forEach(b => b.click()));
  await f.waitForTimeout(800);
  return true;
}

// The page a URL names, and the owner-approved drawing of it (docs/archive): where a house rule and the drawing's
// wording differ, the drawing's stands.
export const pageName = url => { try { return new URL(url).pathname.replace(/^\/+|\/+$/g, '') || 'dashboard'; } catch { return ''; } };
export function drawing(name) {
  const file = name === 'dashboard' ? 'docs/archive/S350_PANEL_2026-12-28/design_d/dashboard.html'
    : `docs/archive/S353_PAGES/${name}_6/${name}.html`;
  try { return readFileSync(new URL(`../${file}`, import.meta.url), 'utf8'); } catch { return ''; }
}

// "Total Market" without "Nifty" is approved in the list switch and in the line that repeats its choice ("Actions:
// Total Market"), and after the page has said "Nifty Total Market" once. A first mention without it stays.
export function withoutListWords(text) {
  const t = text.replace(/(Which [\w ]*?list to show|Which portfolio to show)(\s+)Total Market/g, '$1$2')
    .replace(/^((?:Paper list|Actions|Portfolio): )Total Market$/gm, '$1the list');
  const at = t.indexOf('Nifty Total Market');
  return at < 0 ? t : t.slice(0, at) + t.slice(at).replace(/(?<!Nifty )\bTotal Market\b/g, 'it');
}
