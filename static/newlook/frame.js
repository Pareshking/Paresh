/* The browser's half of the new look's frame (S388). src/newlook/frame.py mounts it twice in every run:
     the frame    {page, pages, menu, theme, …}: the page's files, its header and grey places, the way from page to page
     the figures  a line of JSON, then the figures packed: the same version again changes nothing on the screen
   One copy runs for as long as the reader stays. A page's own script runs inside scope(), so that it leaves nothing behind. */

/* set: what the server said last. page, key: what the reader asked for. drawn: the key that is on the screen. kept: figures by key */
const S = {set: null, root: null, body: null, page: '', key: '', drawn: '', search: '', html: '', run: null, life: null, kept: new Map(), parts: new Map(), timers: [], stale: false, telling: false};
const $ = (s, r = S.root) => r.querySelector(s), $$ = (s, r = S.root) => [...r.querySelectorAll(s)];
const store = {get(k) {try {return localStorage.getItem(k)} catch {return null}}, set(k, v) {try {localStorage.setItem(k, v)} catch {}}};
/* a list the browser kept: what has not the form of a line (a name, or an object) is left out, so one odd piece does not stop a page */
const list = (k, d) => {try {const v = JSON.parse(store.get(k) || 'null'); return Array.isArray(v) ? v.filter(x => typeof (k === 'watch' ? x?.c : x) === 'string') : d} catch {return d}};
const jump = o => scrollTo({behavior: 'instant', ...o});
/* the steps of a visit, for the tools that measure it: newlook-frame, -header, -figures, -drawn (the page's script has ended), -whole (its last picture is drawn) */
const step = name => performance.mark('newlook-' + name);
const say = t => {$('#ld-say').textContent = t};
const here = () => new URL(location.href);

/* ---------- which page an address means: the same rule as pages.named ---------- */
const word = u => u.pathname.split('/').pop();
const plain = w => {try {return decodeURIComponent(w)} catch {return w}};      // as the server reads it: a space, a letter of another script
const pageOf = u => {const w = u.searchParams.get('stock') ? 'stock' : S.set.moved[word(u)] ?? word(u); return w};
const keyOf = (u, page = pageOf(u)) => [page, ...(S.set.pages[page]?.asks || []).map(k => u.searchParams.getAll(k).at(-1) || '')].join('|');        // named twice: the last one counts, as on the server
const folder = p => p.replace(/[^/]*$/, '');
const inside = u => u.origin === location.origin && folder(u.pathname) === folder(location.pathname);

/* ---------- a page's files ---------- */
const text = u => fetch(u).then(r => r.ok ? r.text() : Promise.reject(Error(`${r.status} ${u}`)));
const compile = async (name, js) => {const u = URL.createObjectURL(new Blob([js, `\n//# sourceURL=newlook-${name}.js`], {type: 'text/javascript'})); try {return (await import(u)).default} finally {URL.revokeObjectURL(u)}};
const OWN = 'addEventListener,removeEventListener,document,matchMedia,setTimeout,setInterval,requestAnimationFrame,ResizeObserver,IntersectionObserver,MutationObserver,performance';
/* the theme's functions and the page's script in one closed function, as in the drawings. It gives back the theme's queue: the pictures below the first
   screen are drawn after the script (theme.js, "whose turn it is"), and the frame has them drawn before it goes somewhere. FAULT hears of a picture that fails then */
function parts(name) {
  let p = S.parts.get(name);
  if (!p) {
    const {files: f} = S.set.pages[name];
    p = Promise.all([text(f.html), f.css && text(f.css), Promise.all([S.theme, text(f.js)]).then(([t, js]) => compile(name, `export default (FIGURES,{${OWN}},FAULT)=>{\n${t}\nQUEUE.guard(()=>{\n${js}\n},FAULT);return QUEUE}`))]).then(([html, css, run]) => ({html, css, run}));
    p.catch(() => S.parts.delete(name));
    S.parts.set(name, p);
  }
  return p;
}
/* what a page's script reaches by these names is its own copy: whatever it listens to or waits for ends with the page */
function scope(whole = () => {}) {
  const c = new AbortController(), {signal} = c, pops = [], alive = fn => (...a) => {if (!signal.aborted) fn(...a)};
  const on = t => (type, fn, o) => t === window && type === 'popstate' ? pops.push(fn) : t.addEventListener(type, fn, {...(typeof o === 'object' ? o : {capture: !!o}), signal});
  const off = t => (...a) => t.removeEventListener(...a), its = {addEventListener: on(document), removeEventListener: off(document),
    /* the page's own parts first: 'main' is not the app's <main> round it */
    querySelector: s => S.root.querySelector(s) ?? document.querySelector(s),
    querySelectorAll: s => {const all = S.root.querySelectorAll(s); return all.length ? all : document.querySelectorAll(s)}};
  /* an observer that still watches something keeps its whole page in memory */
  const watch = Kind => class extends Kind {constructor(...a) {super(...a); signal.addEventListener('abort', () => this.disconnect())}};
  /* what a page draws anew when its width changes moves what stands below, which is watched too: in the next frame, or Safari reports a loop */
  const Sized = watch(ResizeObserver), Later = class extends Sized {constructor(fn) {super((...a) => requestAnimationFrame(() => alive(fn)(...a)))}};
  /* how the reader came decides what is drawn first; in the frame that is not the browser's own word for it. 'drawn': the queue is empty */
  const came = [{type: S.hold ? 'back_forward' : 'navigate'}], clock = {now: () => performance.now(), mark: (n, o) => n === 'drawn' ? signal.aborted || whole() : performance.mark(n, o),
    getEntriesByType: t => t === 'navigation' ? came : performance.getEntriesByType(t), getEntriesByName: (...a) => performance.getEntriesByName(...a)};
  return {pops, end() {c.abort()}, names: {performance: clock,
    ResizeObserver: Later, IntersectionObserver: watch(IntersectionObserver), MutationObserver: watch(MutationObserver),
    addEventListener: on(window), removeEventListener: off(window),
    document: new Proxy(document, {get(d, k) {if (its[k]) return its[k]; if (k === 'startViewTransition' && S.putting) return; const v = d[k]; return typeof v === 'function' ? v.bind(d) : v}, set(d, k, v) {if (k === 'title') S.title = v; d[k] = v; return true}}),
    matchMedia: q => {const m = matchMedia(q); return {media: q, get matches() {return m.matches}, addEventListener: on(m), removeEventListener: off(m)}},
    setTimeout: (fn, ...a) => setTimeout(alive(fn), ...a), requestAnimationFrame: fn => requestAnimationFrame(alive(fn)),
    setInterval: (fn, ...a) => {const id = setInterval(fn, ...a); signal.addEventListener('abort', () => clearInterval(id)); return id}}};
}
/* what a page sets on <html> and <body>, and what it hangs under <body>, goes with it */
const attrs = e => new Map([...e.attributes].map(a => [a.name, a.value]));
function tidy() {
  for (const [e, was] of S.bare) {for (const {name} of [...e.attributes]) if (!was.has(name)) e.removeAttribute(name); was.forEach((v, k) => {if (e.getAttribute(k) !== v) e.setAttribute(k, v)})}
  for (const e of [...document.body.children]) if (!S.first.has(e) && !/^(SCRIPT|STYLE|LINK)$/.test(e.tagName) && ![e, ...e.querySelectorAll('*')].some(x => x.dataset.testid || /\bst[A-Z-]/.test(x.getAttribute('class') || '') || [...x.attributes].some(a => /^data-(floating|base|radix)/.test(a.name)))) e.remove();
}

/* ---------- the reader's own shares ----------
   Today's site keeps a watchlist and holdings under names of its own; the new pages keep one list (mine and watch, theme.js). What stands under
   the old names is taken over once, and after that only what was added there since. The old names are read, never changed or deleted.
   ?wl= is a list that came with a link. */
function adopt() {
  /* a list that cannot be read would stop every page: it is put aside, whole, and the Watchlist says so */
  for (const k of ['mine', 'watch']) {const t = store.get(k); if (t && t !== 'null' && !list(k, null)) {store.set(k + '_unread', t); store.set(k, 'null')}}
  const codes = t => [...new Set((t || '').split(/[,;\s]+/).map(p => p.split('@')[0].toUpperCase().replace(/[^A-Z0-9&._-]/g, '')).filter(Boolean))];
  const u = here(), seen = new Set(list('newlook_taken', [])), holds = codes(store.get('mt_holdings_v1')), looks = codes(store.get('mt_watchlist_v1'));
  const held = holds.filter(c => !seen.has(c + '*')), add = [...new Set([...held, ...looks.filter(c => !seen.has(c)), ...codes(u.searchParams.get('wl'))])];
  if (add.length) {
    const mine = list('mine', []), watch = list('watch', null) || mine.map(c => ({c, h: true, d: ''})), d = new Date().toLocaleDateString('en-CA');
    add.forEach(c => {const x = watch.find(x => x.c === c), h = held.includes(c); if (x) x.h ||= h; else watch.push({c, h, d})});
    store.set('mine', JSON.stringify([...new Set([...mine, ...held])])); store.set('watch', JSON.stringify(watch));
    store.set('newlook_taken', JSON.stringify([...new Set([...seen, ...looks, ...holds.map(c => c + '*')])]));
  }
  if (u.searchParams.has('wl')) {u.searchParams.delete('wl'); history.replaceState(history.state, '', u)}
}

/* ---------- while it loads (S383): name, header and tabs at once, grey places of the page's own shape, a line after 4 and after 15 seconds ---------- */
const width = () => document.documentElement.clientWidth;
/* where the words, pictures and buttons of the first two and a half screens stand: x, y, width, height, 1 a box + 2 in the dark part */
function shape() {
  const r = [], W = width(), end = innerHeight * 2.5, y0 = scrollY, main = $('main');
  const add = (b, box, deep) => {const x = Math.max(0, b.left), w = Math.min(W, b.right) - x, y = b.top + y0; if (w >= 3 && b.height >= 3 && y <= end) r.push([x, y, w, b.height].map(Math.round).concat((box ? 1 : 0) + (deep ? 2 : 0)))};
  const walk = e => {
    const b = e.getBoundingClientRect();
    const s = getComputedStyle(e);      // a box that is not drawn itself (.push) still holds what is
    if (b.top + y0 > end || e.matches('.kick,.vh,[popover]') || s.display !== 'contents' && !e.checkVisibility?.({opacityProperty: true, visibilityProperty: true})) return;
    const deep = !!e.closest('.deep');
    if (/^(svg|img|canvas)$/i.test(e.tagName)) return add(b, b.width > 24 && b.height > 24, deep);
    if (/^(BUTTON|INPUT|SELECT)$/.test(e.tagName) || b.height < innerHeight * .3 && (parseFloat(s.borderTopWidth) > 0 && parseFloat(s.borderLeftWidth) > 0 || s.backgroundColor !== 'rgba(0, 0, 0, 0)')) add(b, 1, deep);
    for (const n of e.childNodes) if (n.nodeType === 1) walk(n); else if (n.nodeType === 3 && n.textContent.trim()) {
      const g = document.createRange(); g.selectNodeContents(n);
      for (const t of g.getClientRects()) {const h = t.height * .6; add({left: t.left, right: t.right, top: t.top + (t.height - h) / 2, height: h}, 0, deep)}}
  };
  [...main.children].forEach(walk);
  const d = document.createRange(), a = $('.asof'); if (a) d.selectNodeContents(a);      // the date's room in the header, so that the choice beside it stays where it is
  return {w: W, asof: a ? Math.ceil(d.getBoundingClientRect().width) : 0, r};
}
/* kept in this browser for the next visit, until the page's script changes */
const shapeOf = p => {try {const s = JSON.parse(store.get('newlook_shape_' + p)); return s.v === S.set.pages[p].files.js && Math.abs(s.w - width()) < 40 ? s : null} catch {return null}};
function keepShape() {
  const {page, key} = S; if (shapeOf(page)?.w === width()) return;
  document.fonts.ready.then(() => (window.requestIdleCallback || setTimeout)(() => {if (S.drawn === key) store.set('newlook_shape_' + page, JSON.stringify({v: S.set.pages[page].files.js, ...shape()}))}, {timeout: 3000}));
}
/* the first visit has none of its own: the one that came with the page for the nearest width */
const shapeFor = async page => {
  const W = width(), f = S.set.pages[page].files.shapes;
  return shapeOf(page) || f && (await text(f).then(JSON.parse).catch(() => [])).sort((a, b) => Math.abs(a.w - W) - Math.abs(b.w - W))[0];
};
async function ghosts() {
  const {key} = S, W = width(), s = await S.shape;
  if (!s || S.key !== key || S.root.className !== 'ld') return;
  S.root.style.setProperty('--ld-asof', s.asof + 'px'); S.root.style.setProperty('--ld-end', Math.max(0, ...s.r.map(r => r[1] + r[3])) + 'px');
  $('#ld-ghost').innerHTML = s.r.map(([x, y, w, h, c]) => `<i class="${c & 1 ? 'b' : ''}${c & 2 ? ' d' : ''}" style="left:${x * W / s.w}px;top:${y}px;width:${w * W / s.w}px;height:${h}px"></i>`).join('');
}
function tell(html, {again, bad} = {}) {
  const line = $('#ld-line'), u = here(); u.searchParams.set('look', 'today'); u.hash = '';
  line.className = bad ? 'bad' : ''; line.setAttribute('role', bad ? 'alert' : 'status');
  line.innerHTML = `<p>${html}</p>` + (again ? '<button type="button">Load again</button>' : '') + (bad ? `<a href="${u.pathname}${u.search}">Open the old page</a>` : '');
  line.hidden = false; if (again) $('button', line).onclick = () => location.reload(); aside(); setTimeout(aside, 1200);      // again when its last pictures have pushed what is under them
}
/* that line lies over nothing that can be pressed: it goes up to the lowest free height, past the pictures that are read by touch too where there is
   one. Where the screen has none it stays, and a press goes through its words (frame.css) */
function aside() {
  const line = $('#ld-line'); if (!line || line.hidden || S.root.className) return; line.style.insetBlockEnd = '';
  const r = line.getBoundingClientRect(), top = Math.max(0, $('header')?.getBoundingClientRect().bottom || 0) + 8;
  const free = what => {const B = $$(what).filter(e => !line.contains(e)).map(e => e.getBoundingClientRect()).filter(b => b.width && b.height && b.right > r.left && b.left < r.right); let y = r.top;
    for (let hit; y >= top && (hit = B.filter(b => b.bottom > y - 6 && b.top < y + r.height + 6)).length;) y = Math.min(...hit.map(b => b.top)) - 7 - r.height; return y >= top ? y : null};
  const press = 'a[href], button, input:not(.scrub), select, textarea, summary', y = free(press + ', .scrub, [tabindex="0"]') ?? free(press);
  if (y != null && y < r.top) line.style.insetBlockEnd = innerHeight - y - r.height + 'px';
}
const stop = () => {S.timers.forEach(clearTimeout); S.timers = []};
function state(name) {stop(); S.root.className = name; $('main')?.toggleAttribute('aria-busy', name === 'ld'); $('#ld-ghost').innerHTML = ''; $('#ld-line').hidden = true}
function wait() {
  const p = S.set.pages[S.page], k = $('.kick b');
  state('ld'); if (k && !k.textContent.trim()) k.textContent = p.title;
  menu(); header(); ghosts();
  /* a page may take a second to draw itself, and nothing shows meanwhile: the header is put on the screen first */
  S.seen = new Promise(yes => {requestAnimationFrame(() => setTimeout(yes)); setTimeout(yes, 200)});
  S.timers = [setTimeout(say, 50, `Loading ${p.title}`), setTimeout(tell, 4000, p.what), setTimeout(tell, 15000, 'Still loading. The first visit after a quiet spell can take a minute or two.', {again: true}),
    /* the run broke off before the figures were sent: the app's own error box is there, unseen (frame.css) */
    setInterval(() => {if (document.querySelector('.stException')) none('<b>This page could not be made just now.</b> Nothing saved is lost; load again in a minute.')}, 700)];
}
/* nothing to show: the header and the tabs stay, and a sentence with two ways on */
function none(html) {state('ld none'); tell(html, {again: true, bad: true}); say('')}
/* a fault in the page's script: the reader gets the sentence, the server's log the fault */
function fault(e) {console.error(e); S.life?.end(); none('<b>This page could not be drawn just now.</b> Nothing saved is lost.'); if (S.told !== S.page) {S.told = S.page; S.tellServer?.('fault', `${S.page}: ${e?.message || e}`)}}

/* ---------- the name in the browser's tab ----------
   Two write it: a page's script (Portfolio: Nifty 1000), and the app at each of its runs, which may end later and knows an address only by its first name ("Stock link").
   The page's own name stands, here and in the outer page, whose tab it is that the reader sees */
function titled() {
  const o = outer(); if (!S.title) return;
  for (const d of [document, o?.document]) try {if (d && d.title !== S.title) d.title = S.title} catch {}
}
const nameOf = page => `${page === 'stock' && here().searchParams.get('stock')?.trim().toUpperCase().slice(0, 20) || S.set.pages[page].title} \u00b7 Paresh Patel`;

/* ---------- the header ---------- */
/* what each page holds, in at most five words: under its name where the menu opens on a phone; the row of a wide screen has the names alone */
const HOLDS = {dashboard: 'the day on one page', actions: 'what the rule would trade', screener: 'every share, strongest first', portfolio: 'the shares held on paper', market: 'how most shares are doing',
  indices: 'groups of shares compared', sectors: 'which industries do better', watchlist: 'your own shares', backtest: 'the rule in past years', data: 'prices checked, faults told', guide: 'words and rules explained'};
const entry = (name, holds) => `<span style="white-space:normal;line-height:1.25">${name}${holds ? `<small class="slim"><br><span style="display:inline-block;padding-block:.15rem .45rem;font-weight:var(--w-text)">${holds}</span></small>` : ''}</span>`;      // a box of its own: the line under this page's name stops at the name
function menu() {
  const m = $('#menu'), html = S.set.menu.map(([n, t, a]) => `<li><a href="${a}"${n === S.page ? ' aria-current="page"' : n === 'screener' && S.page === 'stock' ? ' aria-current="true"' : ''}>${entry(t, HOLDS[n])}</a></li>`).join('') +
    `<li class="to-find"><a href="${S.page === 'screener' ? '' : 'screener'}#find">${entry('Find a share', 'by name or code')}</a></li>`;       // behind the button only: the row on a wide screen has the Screener
  if (m && m.innerHTML !== html) m.innerHTML = html;
}
/* its form (the menu in a row, or behind a button) is settled by the theme before the page's script runs, so that it does not change when the page comes */
async function header() {
  const {key} = S, wake = await (S.head ||= S.theme.then(t => compile('header', `export default ({${OWN}})=>{\n${t}\nreturn header}`)));
  if (S.key === key && S.drawn !== key && $('#menu')) {S.life?.end(); S.life = scope(); wake(S.life.names)()}
}

/* ---------- figures in files of their own (src/newlook/lib/pieces.py) ----------
   _with: tables that several pages share (the names of the shares); without them there is no page. _each: rows share by share, cut into pieces
   by the code. The pieces of the reader's own shares come before the page is drawn; for others it asks _take(codes): null when they are here,
   else a promise. A piece that does not come leaves its shares out of _rows, and the page says so. The list itself stays in the browser. */
const unpack = b => new Response(b.stream().pipeThrough(new DecompressionStream('gzip'))).json(), packed = u => fetch(u).then(r => r.ok ? r.blob() : Promise.reject(Error(`${r.status} ${u}`))).then(unpack);
const piece = (code, of) => {let h = 0; for (const c of code) h = (h * 31 + c.codePointAt(0)) % 65521; return h % of};
function more(d) {
  if (!d || !d._each && !d._with) return Promise.resolve();
  return d._more ||= (async () => {
    const {at, of, first = [], own} = d._each || {}, rows = Object.assign(Object.create(null), d._each?.rows), asked = new Map(), on = c => rows[c]?.to || [];
    const get = i => {if (!asked.has(i)) asked.set(i, packed(`${at}/${i}.bin`).then(t => {Object.assign(rows, t)}).catch(e => {console.error(e); asked.delete(i)})); return asked.get(i)};
    const take = async codes => {await Promise.all([...new Set(codes.map(c => piece(c, of)))].map(get)); const next = codes.flatMap(on).filter(c => !(c in rows)); if (next.length) await take(next)};
    d._rows = rows; d._take = codes => !at || codes.every(c => c in rows && on(c).every(k => k in rows)) ? null : take(codes);
    let mine = []; if (own) {let draft; try {draft = JSON.parse(sessionStorage.getItem('watch-draft'))?.b} catch {}; mine = [...list('watch', []), ...draft || []].map(x => x?.c).filter(c => typeof c === 'string').concat(list('mine', []))}
    await Promise.all([d._take([...new Set([...first, ...mine])]), ...Object.entries(d._with || {}).map(async ([k, v]) => {d[k] = typeof v === 'string' ? await packed(v) : v})]);
  })().catch(e => {d._more = null; throw e});
}

/* ---------- show a page, draw it, draw it again ---------- */
const dayOf = d => new Date(d + 'T00:00').toLocaleDateString('en-GB', {day: 'numeric', month: 'long'});
async function show(page, key) {
  if (S.lost?.push(key) > 2 && S.lost[1] !== key) S.lost = null;      // the line on a wrong address stands until the reader goes on
  S.life?.end(); tidy(); S.title = nameOf(page); titled(); Object.assign(S, {page, key, base: null, want: null, plain: null, at: null, drawn: '', run: null, life: null, stay: null, search: location.search, shape: shapeFor(page)}); stop();
  try {
    const [p] = await Promise.all([parts(page), S.css]); if (S.key !== key) return;
    S.style.textContent = p.css; S.html = p.html; S.run = p.run; S.body.innerHTML = p.html; step('header');
    const c = $('[data-body]')?.dataset.body; if (c) document.body.classList.add(...c.split(' '));
    jump({top: 0}); wait(); ready();
  } catch (e) {console.error(e); if (S.key === key) {S.body.innerHTML = '<main></main>'; none('<b>This page could not be loaded just now.</b>')}}
}
/* the figures are here and the page's files too: draw, once the letters are there and the header has been seen */
async function ready() {
  const {key} = S, f = S.kept.get(key); if (!f || !S.run) return;
  const rest = more(f.data).catch(e => e); await S.letters; await S.seen; const lost = await rest;
  if (S.key === key && S.kept.get(key) === f && S.at !== f) {S.at = f; if (lost) return fault(lost); draw()}
}
function draw() {
  const f = S.kept.get(S.key), back = S.drawn === S.key ? place() : null;
  if (back) S.body.innerHTML = S.html;
  if (!f.data) return none(`<b>${f.sorry}</b> Nothing saved is lost; load again in a minute.`);
  S.hold = !!back || history.state?.y != null;
  const {key} = S; S.life?.end(); S.life = scope(() => {if (S.drawn === key) whole()}); S.root.className ? state('') : stop();      // the clock of the draw before too: "has not come yet" is not said once it has
  f.data._busy = !!f.busy;      // newer figures are on their way: a page does not call these late
  let bad = null; const failed = e => {if (!bad) {bad = e || Error('?'); fault(bad)}};
  try {if (f.data._main != null) $('main').innerHTML = f.data._main; S.queue = S.run(f.data, S.life.names, failed)} catch (e) {failed(e)}
  if (bad) return;
  menu(); earlier(); S.drawn = S.key; asItCame(); titled(); say(document.title); step('drawn');
  const nopage = () => {const p = document.createElement('b'); p.textContent = `There is no page \u201c${S.lost[0]}\u201d here.`; return p.outerHTML + ' '}, no = S.lost ? nopage() : '';      // said before what else there is to say, never in its place
  if (f.sorry) tell(`${no}<b>Prices could not be read just now.</b> These are the last good figures${f.as_of ? ', of ' + dayOf(f.as_of) : ''}.`, {again: true, bad: true});
  else if (f.busy) {tell(no + (f.busy === 'part' ? 'The rest of this page is still being read.' : `Newer figures are being read. Until they are here, this is the page ${f.as_of ? 'of ' + dayOf(f.as_of) : 'as it was'}.`));
    S.timers.push(setTimeout(tell, 60000, `${no}${f.busy === 'part' ? 'The rest has' : 'Newer figures have'} not come yet.`, {again: true}));
    if (f.busy === 'old') S.timers.push(setTimeout(() => {$('#ld-line').hidden = true}, 10000))}       // the page stands and names its day: the line has been read, and lies over nothing longer. It comes again when a minute is over
  else if (no) tell(`${no}The menu at the top leads to the others.`);
  else $('#ld-line').hidden = true;
  if (back) back(); else {putBack(history.state?.view ?? asked()); land()} if (!S.queue) whole();
  arrive()
  bar(); S.timers.push(setTimeout(bar, 1000), setTimeout(bar, 3000));       // again after the app's own messages to that page
}
const whole = () => {step('whole'); names(); keepShape(); if (S.want) putBack(S.want); if (!S.stay) settled(); itself()};
/* all that can come is here: what is still asked for is not on this page any more */
const settled = () => {if (!S.kept.get(S.key)?.busy) S.want = null};
/* for who listens: a small sign beside words is no picture of its own, and a table without a name takes the heading it stands under (S422: sixty tables said "table") */
function names() {
  $$('svg:is(.ic,.ln):not([role],[aria-hidden])').forEach(s => s.setAttribute('aria-hidden', 'true')); const H = $$('main :is(h1,h2,h3,summary b)').reverse();
  $$('main table:not([aria-label],[aria-labelledby])').forEach(t => {const h = !t.caption && H.find(h => h.compareDocumentPosition(t) & 4); if (!h) return;
    const c = h.cloneNode(true); c.querySelectorAll('.slim').forEach(x => x.remove()); t.setAttribute('aria-label', c.textContent.trim().replace(/\s+/g, ' '))});
}
/* who came by a link reads on with the page's first part, or the part the link names: the keys begin there, not at the head of the document. Who came by Back stands where he was,
   and his keys too: on the link he left by, if he left by keys (mark). Otherwise the next Tab would throw him to the top of the page */
const KEYS = 'a[href],button,summary';
const keysOn = () => {const e = document.activeElement, es = e?.matches(KEYS) && e.matches(':focus-visible') ? $$(KEYS) : []; return signs(es)[es.indexOf(e)]};
function arrive() {
  const on = history.state?.on, es = on && document.activeElement === document.body && $$(KEYS);
  if (S.came !== S.key) return void (es && es[signs(es).indexOf(on)]?.focus({preventScroll: true}));
  S.came = ''; const e = document.activeElement; if (e && e !== document.body && S.root.contains(e)) return;
  const part = location.hash.length > 1 && $('main ' + CSS.escape(decodeURIComponent(location.hash.slice(1))).replace(/^/, '#'));
  ((part && part.closest('[tabindex="-1"]')) || $('main section[tabindex="-1"]'))?.focus({preventScroll: true});
}
/* a page's own script goes to the part the address names each time it is drawn; when the frame knows where the reader stood (hold), that goes before,
   until he touches the page */
let into;
function intoView(...a) {if (!(S.hold || S.putting) || !S.root.contains(this)) into.apply(this, a)}
/* where to stand in a page that has just come: where the reader was (Back, a reload), or the part the address names, its fold open */
function land() {
  const h = history.state, y = h?.y, id = (() => {try {return decodeURIComponent(location.hash.slice(1))} catch {return ''}})(), part = () => id && document.getElementById(id); if (y == null && !part()) return;
  if (y != null) {S.queue?.all(); return stay(stand(y, h.at?.y === y ? h.at.seen : []))}
  S.queue?.to(part()); stay(toPart(id));
}
const toPart = id => () => {const e = document.getElementById(id); if (!e) return; for (let d = e.closest('details'); d; d = d.parentElement.closest('details')) d.open = true; into.call(e, {behavior: 'instant', block: 'start'})};
/* the reader is put somewhere, and again when the header, the letters and the pictures have settled: a page grows for a moment yet (a picture that
   waits until the machine is free). For three seconds, or until he moves (a hand at the
   scroll bar tells nobody: then the page stands where nobody put it); newer figures that come meanwhile put him there too.
   `later`: he is on his way there already (a tap on a tab), so nothing is done until the page grows */
function stay(go, later) {
  const {key} = S, main = $('main'), now = () => {if (S.want && Object.keys(S.want).length) putBack(S.want); go(); S.put = set ? [scrollY, document.documentElement.scrollHeight] : null}, again = () => {if (S.stay === go && S.drawn === key && !S.hands) now(); else end()}, end = () => {o.disconnect(); if (S.stay === go) {S.stay = null; if (S.drawn === key) {settled(); mark()}}};
  let tall = main.offsetHeight, set = !!later; const o = new ResizeObserver(() => {if (!later || main.offsetHeight !== tall) {tall = main.offsetHeight; again()}});
  S.hands = false; S.stay = go; S.put = null; o.observe(main); if (later) return void setTimeout(end, 3000);
  now(); requestAnimationFrame(() => {again(); requestAnimationFrame(() => {set = true; again()})});      // the browser itself may move a page just drawn, for a frame or two
  document.fonts.ready.then(() => requestAnimationFrame(again)); setTimeout(end, 3000);
}
/* new figures under a reader: what stands in the middle of the screen stays there, the folds stay as they are, the choices too. A part is found again
   by its name, never by its number: fuller figures bring rows and lines of their own. Who stands at the top stays at the top, and the foot of a short
   first part is nobody's place */
const signs = es => {const n = new Map(); return es.map(e => {const s = `${e.tagName} ${e.id || e.dataset.s || (e.name ? `${e.name}=${e.value}` : e.textContent.trim().slice(0, 24))}`, i = n.get(s) || 0; n.set(s, i + 1); return `${s} ${i}`})};
const held = (sel, of) => {const es = $$(sel), was = new Map(signs(es).map((s, i) => [s, of(es[i])])); return put => {const now = $$(sel); signs(now).forEach((s, i) => {if (was.has(s)) put(now[i], was.get(s))})}};
/* it moves with the page: not a head that stays under the header, not a line at the foot of the screen */
const moves = e => {for (; e && e !== S.root; e = e.parentElement) if (/fixed|sticky/.test(getComputedStyle(e).position)) return false; return true};
const PARTS = 'main :is([id],h2,h3,figure,summary,p,li,tr)';
/* the parts on the screen, the one nearest to its middle first, and how high each stands */
function seen(most) {
  if (scrollY < 2) return []; const all = $$(PARTS), names = signs(all), off = ([, r]) => Math.abs(r.top - innerHeight * .45);
  return all.map((e, i) => [names[i], e.getBoundingClientRect(), e]).filter(([, r, e]) => r.height > 1 && r.bottom > 0 && r.top < innerHeight && !e.closest('footer')).sort((a, b) => off(a) - off(b)).slice(0, most).filter(([, , e]) => moves(e)).map(([s, r]) => [s, r.top]);
}
const stand = (y, was) => () => {
  const es = $$(PARTS), now = new Map(signs(es).map((s, i) => [s, es[i]])), k = was.find(([s]) => now.get(s)?.getBoundingClientRect().height > 1);
  jump({top: y}); if (k) jump({top: scrollY + now.get(k[0]).getBoundingClientRect().top - k[1]})};
function place() {
  if (!S.stay || S.hands) mark();      // for the page's own script: with a height kept it does not go to the part the address names
  const to = S.stay && !S.hands ? S.stay : stand(scrollY, seen(30));
  const was = chosen(true), focus = held('a[href],button,input,summary,select,textarea,section[tabindex]', e => e === document.activeElement);
  return () => {
    putBack(was); S.queue?.all();
    focus((e, had) => {if (had) e.focus({preventScroll: true})});
    stay(to);
  };
}

/* ---------- what the reader has chosen and opened (S433) ----------
   One way for all pages; no page does it for itself. It is read from the controls: switches and lists, sliders, the order of a table, marks, folds, opened rows and
   tables of figures. What is not as it was when the page came is kept with this step of the visit, beside the height (mark), and done again when he comes back to the
   step, loads the page again, or newer figures take the place of these. Words he typed are kept for the last of the three only, but for a field that searches the page;
   data-once: a page says of this that it is not kept. His marks on shares are theme.js's, his list stands in the address.
   The switches one sees when the page comes (S.plain) stand in the address, too, by their own names: who gets the link sees the same. What lies in a fold does not. */
/* the Screener writes its whole choice into the address itself; the words in Backtest's sentence open boxes that are nobody's place */
const ITSELF = {screener: ['pick', 'from', 'dial', 'word', 'sort', 'tell'], backtest: []};
const hear = e => {for (const t of ['input', 'change']) e.dispatchEvent(new Event(t, {bubbles: true})); return true};
const flat = t => (t || '').trim().replace(/\s+/g, ' ').replace(/[\d.,+\u2212%\u20B9-]+/g, '#').slice(0, 32);
/* the name of a row, a fold, a button: its own, or that of the share or the part it stands in; its words where a share has no name here (a line of a table that is sorted anew) */
const called = e => {
  if (e.id && !/^fig\d/.test(e.id)) return e.id; const row = e.closest('[data-s],[data-k]'), box = row || e.parentElement.closest('[id]');
  const words = row ? null : e.tagName === 'DETAILS' ? e.querySelector('summary') : e.tagName === 'TABLE' ? null : e.closest('tr,[role=group]') && e;      // a button that stands by itself may say something else once it is pressed
  return `${row ? row.dataset.s || row.dataset.k : box?.id}/${e.classList[0] || e.tagName}${words ? ' ' + flat(words.textContent) : ''}`;
};
const says = (e, a) => e.getAttribute('aria-' + a) === 'true', press = (e, a, v) => says(e, a) !== v && (e.click(), true);
/* of each kind: [the control, its name, how it stands, what puts it so], in the order in which they are put: a switch draws the rows anew, a row brings its folds */
const KINDS = {
  pick: () => $$('main input[type=radio][name]:not([name=list]):checked').map(e => [e, e.name, e.value, v => {const i = $$('main input[type=radio]').find(i => i.name === e.name && i.value === v && !i.disabled); return !!i && (i.checked = true, hear(i))}]),
  from: () => $$('main select[id]').map(e => [e, e.id, e.value, v => [...e.options].some(o => o.value === v && !o.disabled) && (e.value = v, hear(e))]),
  dial: () => $$('main input[type=range][id]').map(e => [e, e.id, e.value, v => (e.value = v, hear(e))]),
  word: typed => $$(typed ? 'main :is(input[type=search],input[type=text],textarea)[id]' : 'main input[type=search][id]').map(e => [e, e.id, e.value, v => (e.value = v, e.matches('[role=combobox]') || hear(e))]),
  sort: () => $$('main table').filter(t => t.querySelector('th[aria-sort]')).map(t => {const H = $$('th', t), i = H.findIndex(h => /cending/.test(h.getAttribute('aria-sort'))); return [t, called(t), i < 0 ? '' : `${i} ${H[i].getAttribute('aria-sort')}`, v => {const h = H[parseInt(v)]; return !!h && ((h.querySelector('button') || h).click(), true)}]}),
  tell: () => $$('main button[aria-pressed]:not([id])').map(e => [e, called(e), says(e, 'pressed'), v => press(e, 'pressed', v)]),
  fold: () => $$('main details,.foot details').map(e => [e, called(e), e.open, v => (e.open = v, true)]),
  open: () => $$(ITSELF[S.page] ? 'main .figs' : 'main button[aria-expanded]').map(e => [e, called(e), says(e, 'expanded'), v => press(e, 'expanded', v)])};
/* every control of a kind; those of one name are told apart by their number */
const controls = (kind, typed) => {
  const n = new Map(); if (ITSELF[S.page]?.includes(kind)) return [];
  return KINDS[kind](typed).filter(([e]) => !e.closest(typed ? 'dialog' : 'dialog,[data-once]')).map(([, s, v, put]) => {const k = `${kind} ${s}`, i = n.get(k) || 0; n.set(k, i + 1); return [i ? `${k} ${i}` : k, v, put]});
};
/* what the page's last pictures changed themselves (a list that is filled with them) is no choice of the reader's, as long as he has touched nothing */
function itself() {if (!S.touched) for (const kind in KINDS) for (const [k, v] of controls(kind, true)) if (!S.given.has(k)) S.base[k] = v}
/* what is not as the page came; what was asked for and is not here yet is asked for still */
function chosen(typed) {
  const b = S.base || {}, out = {...S.want};
  for (const kind in KINDS) for (const [k, v] of controls(kind, typed)) if (k in b ? b[k] !== v : v) out[k] = v; else delete out[k];
  return out;
}
/* put it so again: round after round, for one thing brings the next. What is not here yet (the rest of the page is still being read, a fold fills itself) stays asked
   for, until the page has grown (stay). First what is on, then what is off: of some groups one is always on */
function putBack(want) {
  S.want = {...want}; if (!Object.keys(want).length) return; Object.keys(want).forEach(k => S.given.add(k)); const had = document.activeElement, tried = {}; S.putting = true;
  try {
    for (let n = 0, more = true; more && n < 9; n++) {
      more = false;
      for (const kind in KINDS) for (const on of [true, false]) for (const [k, v, put] of controls(kind, true)) {
        const w = S.want[k]; if (w == null || (w !== false) !== on) continue;
        if (v === w) delete S.want[k]; else if ((tried[k] = (tried[k] || 0) + 1) < 4 && put(w)) more = true;
      }
    }
  } catch (e) {console.error(e)} finally {S.putting = false}
  const t = $('#say'); if (t) t.textContent = ''; if (document.activeElement !== had) document.activeElement?.blur?.();
}
/* the page has just been drawn: how it stands by itself, and which of its switches are seen */
function asItCame() {
  S.want = null; S.given = new Set(); S.touched = false; S.base = Object.fromEntries(Object.keys(KINDS).flatMap(k => controls(k, true)).map(([k, v]) => [k, v]));
  S.plain = S.page === 'screener' ? [] : $$('main input[type=radio][name]:not([name=list]):checked,main select[id]').filter(e => !e.closest('dialog,[data-once],details:not([open])')).map(e => e.name ? ['pick ' + e.name, e.name] : ['from ' + e.id, e.id]);
}
/* what the address says of them; an address without them; the address of what is chosen, or null when it stands there already */
const asked = () => {const q = here().searchParams; return Object.fromEntries((S.plain || []).filter(([, n]) => q.has(n)).map(([k, n]) => [k, q.get(n)]))};
const bare = search => {const q = new URLSearchParams(search); S.plain?.forEach(([, n]) => q.delete(n)); if (q.get('list') === 'total') q.delete('list'); return q.toString()};
function named(view) {
  const u = here(); let other = false; for (const [k, n] of S.plain || []) {const v = view[k] ?? null; if (u.searchParams.get(n) !== v) {other = true; v == null ? u.searchParams.delete(n) : u.searchParams.set(n, v)}}
  /* a page with four lists: who gets the link may have another one kept in his browser */
  const l = history.state?.list; if (other && l && !u.searchParams.has('list')) u.searchParams.set('list', {tm: 'total', n1000: 'nifty1000', n500: 'nifty500', nifty_500: 'nifty500'}[l] || l);
  return other ? u : null;
}

/* ---------- from page to page ----------
   A link to another new page changes the address and lets the app change its page in the same session, as its own Back does; the page's name,
   header and grey places stand at once, or the whole page when it was seen before. Any other link is a plain one. */
/* On paresh.streamlit.app the site stands in a frame (/~/+/market) inside the page whose address the reader sees and copies (/market). Page and
   question reach that address by the app's own messages; the part does not, so it is written there, and read from there when the reader arrives. */
const outer = () => {try {return top !== window && location.pathname.startsWith('/~/+/') && top.location.origin === location.origin ? top : null} catch {return null}};
const shown = (at = location.href) => {const u = new URL(at, location.href); u.searchParams.delete('owner'); return u.pathname.slice(4) + u.search + u.hash};
function bar() {
  const o = outer(), to = shown(); if (!o) return;
  try {if (o.location.pathname + o.location.search + o.location.hash !== to) o.history.replaceState(o.history.state, '', to)} catch {}
}
/* the way to this page in its earlier form: a tab of its own, and nothing of it is asked for before the press. Its address is made then: the
   reader may have chosen another portfolio since (S452) */
function earlier() {
  const end = $('.foot .legal'); if (!end || $('#ld-earlier')) return;
  const p = document.createElement('p'), a = document.createElement('a'), o = outer();
  a.onfocus = a.onpointerdown = () => {const u = new URL(o ? shown() : location.href, o ? o.location.origin : undefined); u.searchParams.delete('owner'); u.searchParams.set('look', 'today'); u.hash = ''; a.href = u};
  a.onfocus(); p.id = 'ld-earlier'; p.className = 'fine'; a.target = '_blank'; a.rel = 'noopener'; a.textContent = 'See this page in its earlier form'; p.append(a, ' (opens in a new tab)'); end.before(p);
}
/* There the steps of a visit are the outer page's, one for each of ours, with its address and what was kept with it (nl: {u, s}). In the frame's own history
   they were lost with the frame: after a reload, and a phone reloads a page that lay in the background, Back did nothing as many times as there had been
   steps. The outer page's own writing (its router's count, a push for every question the app tells it of: src/ui/host_history.py turns that into a
   replace) keeps what stands there. Back is the outer page's in any case: a frame like this one may not undo a step of the page around it (S433) */
const native = (w, how) => w.History.prototype[how].bind(w.history);
function steps(o) {
  const put = native(window, 'replaceState'), push = native(o, 'pushState'), replace = native(o, 'replaceState'), nl = (s, u) => {const n = {u, s}; try {sessionStorage.setItem('newlook-step', JSON.stringify(n))} catch {} return n};
  /* the new step first, then this frame's own address: the other way round Firefox kept the new address with the step before, and after a reload Back led there (2 January 2027) */
  history.pushState = (s, t, u) => {const to = shown(u ?? location.href); push({idx: (o.history.state?.idx ?? 0) + 1, nl: nl(s, to)}, '', to); put(s, '', u ?? location.href)};
  history.replaceState = (s, t, u) => {put(s, '', u ?? location.href); replace({...o.history.state, nl: nl(s, shown())}, '', shown())};
  history.back = () => o.history.back();
  o.history.replaceState = (s, t, u) => {const to = window.__newlook?.shown?.(); return to ? replace({...s, nl: o.history.state?.nl}, '', to) : replace(s, t, u)};
  /* after a reload. The app names its page to the outer one before this runs, and that page's answer wipes the note off the step: then the copy in this tab counts */
  let had = o.history.state?.nl; if (!had && o.performance?.getEntriesByType('navigation')[0]?.type === 'reload') try {had = JSON.parse(sessionStorage.getItem('newlook-step'))} catch {}
  /* and it goes back on the step: a step without a note that leads to the address already shown counts as an empty one (moved), and Forward to this page after the reload
     turned back at once where Firefox had moved the frame first (2 January 2027) */
  if (had?.u === shown()) {put(had.s, '', location.href); if (!o.history.state?.nl) replace({...o.history.state, nl: had}, '', shown())}
  /* Firefox, after a reload, loads this frame anew at a step back or forward, and then at the address the frame had under another step. The frame before it wrote down where that
     step leads (moved): one that began to load within a second and a half of it goes there (2 January 2027: Forward after a reload stayed on the page) */
  try {const go = JSON.parse(sessionStorage.getItem('newlook-go')); sessionStorage.removeItem('newlook-go'); if (go && Math.abs(performance.timeOrigin - go.at) < 1500 && go.u !== shown()) location.replace('/~/+' + go.u)} catch {}
}
/* a step the outer page took, back or forward: the frame takes the address and what was kept with it, and hears of it as of a step of its own */
function moved(e) {
  const o = outer(), n = S.steps, had = e.state?.nl; if (!o || !S.root?.isConnected) return; const to = had?.u ?? o.location.pathname + o.location.search + o.location.hash;
  if (!had && to === shown()) return void setTimeout(() => {if (S.steps === n) o.history.back()}, 60);       // an empty step, from before these pages stood here
  try {sessionStorage.setItem('newlook-go', JSON.stringify({u: to, at: Date.now()}))} catch {}
  native(window, 'replaceState')(had?.s ?? null, '', '/~/+' + to); dispatchEvent(new PopStateEvent('popstate', {state: history.state}));
}
/* where the reader stands, kept with the address: the height, and what he sees there, for a page that is longer or shorter when he comes back. To bring
   him there is the frame's work alone (land, stay): the browser would do it as well, Firefox softly, so that its way and the jump here added up. The
   browsers keep that wish with each address, and Safari begins afresh with every tap on a tab (an address with a part of its own): so it is told here too */
const alone = () => {history.scrollRestoration = 'manual'};
const mark = () => {try {alone(); const view = chosen(), u = named(view); history.replaceState({...history.state, y: scrollY, at: {y: scrollY, seen: seen(12)}, view, on: keysOn()}, '', u || location.href); if (u) S.search = location.search} catch {}};
/* soon after the last touch, and when he rests; not while the frame itself is bringing him to his place */
const markSoon = () => {clearTimeout(S.rest); S.rest = setTimeout(() => {if (S.drawn && S.drawn === S.key && (!S.stay || S.hands)) mark()}, 150)};
const link = e => {const a = e.target.closest?.('a[href]'); return a && S.root.contains(a) && (!a.target || a.target === '_self') && !a.hasAttribute('download') ? a : null};
function clicked(e) {
  S.hold = false; S.hands = true; const a = link(e); if (!a || e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
  const u = new URL(a.href), page = inside(u) && pageOf(u);
  /* a share's page while it is still today's: straight to its own address there, or Back would run into a redirect */
  if (page === 'stock' && !S.set.pages.stock && word(u) === 'stock') {e.preventDefault(); mark(); u.pathname = folder(u.pathname) + 'screener'; location.href = u; return}
  if (!page || !S.set.pages[page] || S.stale || u.searchParams.has('look')) return;
  /* this page again, or a part of it: the switches stay as they are. A part is the browser's own work, held while the page grows */
  const same = u.pathname === location.pathname && bare(u.search) === bare(location.search) && !S.plain?.some(([, n]) => u.searchParams.has(n)); if (same) u.search = location.search;
  if (u.hash && u.pathname === location.pathname && u.search === location.search) {if (a.href !== u.href) {e.preventDefault(); location.hash = u.hash} return void (S.drawn && stay(toPart(decodeURIComponent(u.hash.slice(1))), true))}
  e.preventDefault(); mark(); S.search = location.search; if (u.href !== location.href) history.pushState({newlook: 1, from: S.page}, '', u); bar();
  if (keyOf(u) === S.key) return again(u.hash);
  S.came = keyOf(u); show(page, keyOf(u)); S.telling = true; dispatchEvent(new PopStateEvent('popstate', {state: history.state})); S.telling = false;
}
/* the same page and figures under another address (?list=): the page reads its choice from there */
function again(hash) {if (location.search !== S.search && S.drawn) {S.search = location.search; S.drawn = ''; S.body.innerHTML = S.html; draw()} if (!hash) jump({top: 0}); else land()}
/* Back and Forward, before the app's own listener hears of them */
function popped(e) {
  if (S.telling) return; S.steps = (S.steps ?? 0) + 1;
  const u = here(), page = pageOf(u), key = keyOf(u);
  if (!S.set.pages[page] || u.searchParams.has('look')) {e.stopImmediatePropagation(); location.reload(); return}
  if (key !== S.key) {bar(); show(page, key); return}
  /* a page that keeps steps of its own (the Screener's filters: a key in each) reads the address itself */
  bar(); e.stopImmediatePropagation(); if (bare(location.search) !== bare(S.search) && history.state?.key == null) again(u.hash); else {S.search = location.search; markSoon()} S.life?.pops.forEach(f => f(e));      // a step inside the page undoes no switch: the address takes them as they stand
}
const soon = e => {const a = link(e), u = a && new URL(a.href), p = u && inside(u) && pageOf(u); if (p && S.set.pages[p]) parts(p).catch(() => {})};

/* ---------- what the server sends ---------- */
function frame(c) {
  const d = c.data, was = S.set; S.set = d; S.tellServer = c.setTriggerValue;
  if (d.keep) document.cookie = `${d.keep.name}=${d.keep.mark}; path=/; max-age=2592000; samesite=lax${location.protocol === 'https:' ? '; secure' : ''}`;
  if (was) {if (JSON.stringify([was.pages, was.theme]) !== JSON.stringify([d.pages, d.theme])) {S.stale = true; S.set = {...d, pages: was.pages, theme: was.theme}}}
  else if (d.afresh) {location.assign(d.afresh); return}       // the address bar still names the page the reader came from
  else {
    step('frame'); S.root = document.createElement('div'); S.root.id = 'nl'; S.root.innerHTML = '<div></div><style></style><div id="ld-ghost" aria-hidden="true"></div><div id="ld-line" hidden></div><p id="ld-say" role="status"></p>';
    [S.body, S.style] = S.root.children; S.first = new Set(document.body.children); S.bare = [document.documentElement, document.body].map(e => [e, attrs(e)]);
    S.theme = text(d.theme.js); S.css = new Promise((yes, no) => {const l = document.createElement('link'); Object.assign(l, {rel: 'stylesheet', href: d.theme.css, onload: yes, onerror: no}); S.root.prepend(l)});
    /* the letters are asked for at once, and no picture is measured before they are there; three seconds at most */
    for (const href of d.theme.letters) S.root.prepend(Object.assign(document.createElement('link'), {rel: 'preload', as: 'font', type: 'font/woff2', crossOrigin: '', href}));
    S.letters = Promise.race([S.css.then(() => Promise.all(['A', '\u20B9'].map(x => document.fonts.load('400 16px Anek', x)))), new Promise(yes => setTimeout(yes, 3000))]).catch(() => {});
    c.parentElement.append(S.root); adopt();
    /* the app's own <main> stands round the page's: for keys and screen readers there is one, the page's */
    S.around = S.root.closest('.stMain'); S.around?.removeAttribute('tabindex'); S.around?.setAttribute('role', 'none');
    const o1 = outer(); if (o1) steps(o1); if (o1?.location.hash && !location.hash && o1.location.pathname === location.pathname.slice(4)) history.replaceState(history.state, '', location.pathname + location.search + o1.location.hash);
    S.own = history.scrollRestoration; alone();
    into = Element.prototype.scrollIntoView; Element.prototype.scrollIntoView = intoView; S.ears = new AbortController(); const o = {signal: S.ears.signal};
    addEventListener('click', clicked, o); addEventListener('popstate', popped, {...o, capture: true}); o1?.addEventListener('popstate', moved, o); addEventListener('scroll', () => {if (S.stay && S.put && Math.abs(scrollY - S.put[0]) > 2 && document.documentElement.scrollHeight === S.put[1]) S.hands = true; markSoon()}, {...o, passive: true});     // a reload brings the reader back to where he rested
    for (const t of ['change', 'input', 'click', 'toggle']) addEventListener(t, e => {if (e.isTrusted && t !== 'toggle') S.touched = true; markSoon()}, {...o, passive: true, capture: true});
    let rest; for (const t of ['scroll', 'resize', 'click']) addEventListener(t, () => {if (!$('#ld-line')?.hidden) {clearTimeout(rest); rest = setTimeout(aside, 150)}}, {...o, passive: true});      // looked for again once the page stands still
    addEventListener('pagehide', () => {if (S.drawn && S.drawn === S.key && (!S.stay || S.hands)) mark()}, o);
    const head = new MutationObserver(titled); for (const d of [document, o1?.document]) try {const t = d?.querySelector('title'); if (t) head.observe(t, {childList: true, characterData: true, subtree: true})} catch {}
    o.signal.addEventListener('abort', () => head.disconnect());
    for (const t of ['wheel', 'touchmove', 'keydown', 'pointerdown']) addEventListener(t, () => {S.hands = true; S.hold = false}, {...o, passive: true});
    for (const t of ['pointerover', 'touchstart', 'focusin']) addEventListener(t, soon, {...o, passive: true});
    addEventListener('change', () => setTimeout(names, 400), {...o, passive: true});       // another list is another set of tables: they want their names too
  }
  /* an address that is no page (S415): the page it means (/Screener), else the Dashboard, with a line that says so. Streamlit may have put the Dashboard's address there before this runs */
  if (d.lost) {
    const [was, to] = d.lost, now = plain(word(here())), first = S.was !== was; S.was = was;
    if (!to && (now === was || first && !now)) S.lost = [was];
    if (now === was) {history.replaceState(history.state, '', folder(location.pathname) + to + (to ? location.search + location.hash : '')); bar()}
  }
  const part = d.part?.[word(here())]; if (part && !location.hash) history.replaceState(history.state, '', location.pathname + location.search + '#' + part);       // an old address whose page is now a part of another
  const u = here(), page = d.pages[pageOf(u)] ? pageOf(u) : d.page, key = keyOf(u, page);
  if (key !== S.key) show(page, key);
  return () => {if (!S.root.isConnected) leave()};
}
function leave() {history.scrollRestoration = S.own; for (const k of ['pushState', 'replaceState', 'back']) delete history[k]; try {delete top.history.replaceState} catch {} if (Element.prototype.scrollIntoView === intoView) Element.prototype.scrollIntoView = into; S.around?.setAttribute('tabindex', '0'); S.around?.removeAttribute('role'); S.life?.end(); stop(); S.ears.abort(); tidy(); S.key = ''; if (window.__newlook?.S === S) delete window.__newlook}
async function figures(c) {
  const b = c.data, cut = b.indexOf(10), head = JSON.parse(new TextDecoder().decode(b.subarray(0, cut))), key = [head.page, ...Object.values(head.asked)].join('|'), had = S.kept.get(key);
  if (had && had.v === head.v && had.sorry === head.sorry && had.busy === head.busy) return;
  step('figures');
  const data = cut + 1 < b.length ? await unpack(new Blob([b.subarray(cut + 1)])) : had?.data;     // no figures now: what this browser still has
  S.kept.set(key, {...(data === had?.data && had), ...head, sorry: head.sorry, busy: head.busy, data});
  if (S.key === key) ready();
}
/* after an update of the site the copy already running goes on until the reader's next page */
/* a page that asks the server something (a reader's own test on Backtest): it says 'newlook-ask' with its message, the answer comes back as 'newlook-told' */
let speak = null;
function told(c) {if (!speak) addEventListener('newlook-ask', e => speak('ask', e.detail)); speak = c.setTriggerValue; dispatchEvent(new CustomEvent('newlook-told', {detail: c.data.test}))}
export default c => {const run = window.__newlook ||= {S, frame, figures, told, shown: () => outer() && shown()}; return c.data instanceof Uint8Array ? run.figures(c) : c.data?.test ? run.told(c) : run.frame(c)};
