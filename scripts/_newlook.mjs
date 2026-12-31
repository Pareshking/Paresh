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
