/* A new page as plain files, without Streamlit (S394): what the app's server does for static/newlook/frame.js, done by this script, which scripts/plain_pages.py
   writes into each page's file. It hands the frame its settings and then the figures, from a file instead of a socket; leads links to pages that are not
   here to the live site; and when the newest figures do not come, hands over the last good ones, under their date and with the frame's own sentence. */
import run from './app/static/newlook/frame.js';
const {set, figures, live} = JSON.parse(document.getElementById('plain').textContent), asked = new Map();
const word = u => u.pathname.split('/').pop(), pageOf = u => u.searchParams.get('stock') ? 'stock' : set.moved[word(u)] ?? word(u), now = () => pageOf(new URL(location.href));
/* the root, and market.html: the page stands at the address it has on the live site, so that every link on it means the same */
if (!set.pages[now()]) history.replaceState(history.state, '', set.page + location.search + location.hash);

/* a page that is not among these files is the live site's, and so is the earlier form of every page. The list the reader chose here is kept in this address's own
   storage, which the live site cannot read: it goes along in the address */
const led = new WeakMap();        // a link, and [what was written into it, what stood there]: the reader may choose another list between two touches
function lead(e) {
  const a = e.target.closest?.('a[href]'), was = a && led.get(a), u = a && new URL(was?.[0] === a.href ? was[1] : a.href);
  if (!u || u.origin !== location.origin || a.hasAttribute('download') || set.pages[pageOf(u)] && !u.searchParams.has('look')) return;
  const to = new URL(live + word(u) + u.search + u.hash); let list; try {list = localStorage.getItem('list')} catch {}
  if (list && !to.searchParams.has('list')) to.searchParams.set('list', {tm: 'total', n1000: 'nifty1000'}[list] || list);
  a.href = to; led.set(a, [a.href, u.href]);
}
for (const t of ['pointerover', 'pointerdown', 'focusin', 'click', 'auxclick', 'contextmenu']) addEventListener(t, lead, {capture: true, passive: true});

/* the file holds the figures as Streamlit would send them: the JSON packed, after a line that names them */
function send(page, head, packed = new Uint8Array()) {
  const line = new TextEncoder().encode(JSON.stringify({page, asked: {}, ...head}) + '\n'), all = new Uint8Array(line.length + packed.length);
  all.set(line); all.set(packed, line.length); return run({data: all});
}
async function bring(page) {
  const {sorry} = set.pages[page];
  for (const [i, {v, as_of, at}] of figures[page].entries()) try {
    const r = await fetch(at); if (!r.ok) throw Error(`${r.status} ${at}`);
    return await send(page, {v, as_of, ...(i && {sorry})}, new Uint8Array(await r.arrayBuffer()));
  } catch (e) {console.error(e)}
  asked.delete(page); send(page, {v: '', as_of: '', sorry});
}
const want = () => {const p = now(); if (set.pages[p] && !asked.has(p)) asked.set(p, bring(p))};
run({data: set, parentElement: document.getElementById('page')}); want();
addEventListener('popstate', want);       // the frame tells the app of a step to another page by this event; here the app is this script
