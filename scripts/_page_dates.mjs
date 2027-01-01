// S164 (owner, 21 Nov 2026: "market breadth page must be having live data till yesterday atleast ... must be strict
// audit"): every chart, table and sentence ends on the page's session, or says why, by rule.
//
// Read off a page as the reader sees it (number_format_audit.mjs and page_dates_audit.mjs pass the read of
// _page_text.mjs): the main document's text, and each chart frame's text and the last date of its spec.
//
//   1. The page's session: the header pill "Prices · closes of D Mon", the year from the footer "Data to D Mon YYYY"
//      (or the footer alone). A page with data and neither is a finding.
//   2. Every end a reader can see: a chart readout at rest ("Latest · 30 Oct 2026", "Latest · Oct 2026"), the footer,
//      "to D Mon [YYYY]", "to Mon YYYY", "until / through", "2–19 Nov" (or "2-19 Nov"), "as of D Mon", and each chart spec's last
//      date ("dates", lightweight-charts "time"). A month-only date ends on its last day.
//   3. An end before the session passes only when the element states its rule: one of RULES below in the same
//      sentence (for a chart, anywhere in its frame), or an ALLOW entry, each with its reason and TODO id.
//   Text ranges that end more than a year before the session are history ("its deepest fall, December 2024 to
//   September 2025"), not a figure that stops early, and are left alone. A future end ("board meetings to 5 Dec")
//   passes, and so does a readout a session ahead of the prices (NSE's index file has the day's closes before the
//   price sync moves the session), but a readout at rest dated after today in India ("Latest · 4 Dec 2026" on
//   Thursday 3 Dec) is a finding: no reading exists for a day still to come. `read.today` (YYYY-MM-DD) sets today
//   for the tests.
// Not checkable from the text and so not checked: the owner's stricter half, that a rule's figure also shows today's
// reading beside it (tests/test_staleness_verdicts_2026_11_21.py checks the two verdicts it applies to); dates in
// a figure's hover readouts away from rest; an element with no date at all (S193 E: it ends on the session).

// Today's date in India, at 00:00 UTC like the dates read from the page.
const istToday = () => { const d = new Date(Date.now() + 5.5 * 3600e3); return new Date(Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate())); };

const MONTHS = ['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec'];
const MON = '(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*';
const DAY = `(\\d{1,2}) (${MON})(?: (20\\d\\d))?`;          // 20 Nov, 20 Nov 2026
const MONTH = `(${MON}) (20\\d\\d)`;                           // Oct 2026, October 2026
const DATE = `(?:${DAY}|${MONTH})`;

// The words that state a rule for an end before the session. Each is a reason a reader can check.
export const RULES = {
  month_end: /\bmonth-ends?\b|\b(?:finished|completed) months?\b|\blast (?:finished|completed) month\b/i,
  source_lag: /\bnot in yet\b|\bprovisional\b|\blatest day published\b|\bpublishes? .{0,40}\blate\b/i,
  weekly: /\bweekly\b|\bonce a week\b|\bweek to\b|\beach week\b/i,
};

// Ends before the session that the page explains elsewhere than in the sentence, or a fault still open. Each entry:
// where (a URL pattern, or null for every page), re (matched on the element's text), todo, why. A fault is listed
// with its TODO id and comes out when it is fixed; never add one silently.
export const ALLOW = [
  { where: /\/configuration/, re: /Nifty 500 as it stood, Jan 2010 to Nov 2026, 20 holdings/, todo: 'S263',
    why: 'not a figure: the window of the 28 Nov 2026 rule study (S243), named in the expander\u2019s title; a past '
      + 'study keeps the history it ran on' },
  { where: /\/(\?|$)/, re: /^Latest · \d{1,2} \w+ 20\d\d\nForeign, on the exchanges\n/, todo: 'S263',
    why: 'rule shown: finished months, sums over 12 months at each month-end; the caption above the chart says so and '
      + 'its note "Finished months only"; the chart itself does not say it, as momentum\u2019s lead' },
  { where: /\/backtest/, re: /the record’s rule to Oct 2026/, todo: 'S263',
    why: 'not a figure: a rule period, not a data end; the monthly reset was the track record\u2019s rule until the six-monthly reset '
      + 'took over (S111); the row is a test of that rule over the same window as the run' },
  { where: /\/indices/, re: /^Latest · \d{1,2} \w+ 20\d\d\nNifty 50\n[+−-]?[\d.]+%\nNifty 500\n[+−-]?[\d.]+%\n/, todo: 'S171',
    why: 'rule shown: company profits by quarter, from NSE’s latest earnings review (about 2½ months after the quarter); ' +
      'the chart’s label and note say "each quarter, dated at the quarter end", and the Earnings table above names the quarter and its publication date' },
  { where: null, re: /Domestic institutions, \d{1,2} to \d{1,2} \w+, on NSE/, todo: 'S164',
    why: 'open: NSE posts its category workbook about two sessions late (scripts/collect_nse_dii.py); the tile ' +
      'names its end, but the provisional all-exchange figures to the session (data/fii_dii_flows.csv) are not shown' },
  { where: null, re: /domestic, \d{1,2}–\d{1,2} \w+/, todo: 'S164',
    why: 'open: the same DII figure in the flows chart readout (see the tile)' },
  { where: null, re: /pts, momentum’s lead/, todo: 'S164',
    why: 'rule shown: the bars are finished months of the system’s own record ("Each finished month" in the ' +
      'chart’s note) and the "Month so far" tile beside them reads to the session; the chart itself does not say it' },
  { where: /\/(\?|$)/, re: /^Latest · \d{1,2} \w+ 20\d\d\nTop 50\n[+−-]?[\d.]+\nRanks 51–100/, todo: 'S239',
    why: 'rule shown: finished months, 12 months to each month-end; the caption above the chart says "12 months to the ' +
      '<month> month-end" and the chart’s label "at each month-end"; the chart itself does not say it, as momentum’s lead' },
  { where: null, re: /What heavy foreign buying has meant · \w+ 20\d\d to \w+ 20\d\d/, todo: 'S164',
    why: 'rule shown: a study of finished months (audit: RULE, SHOWN); the month so far is in the tiles above it' },
  { where: /\/actions/, re: /\w{3} 20\d\d to \w{3} 20\d\d: a short record, measured on the record itself/, todo: 'S284',
    why: 'not a figure: the months of the trades the swaps line measures; the last is the last rebalance, which fills on '
      + 'a month\u2019s last session (S245), so from the next session to the next fill the span ends in the month before '
      + '(rehearsal 0, 2 Jan 2027: "Jan 2026 to Dec 2026"); each trade is measured to the session' },
  { where: /\/guide/, re: /track record.s months to\s+December 2026 were ranked that way/, todo: 'S211',
    why: 'not a figure: a rule period, not a data end; windows opened on the first session on or after the date until '
      + '5 Dec 2026 (S211) and the record\u2019s months to December 2026 keep that rule; from 1 Jan 2027 the month is behind '
      + 'the session (rehearsal 1, 2 Jan 2027), as the Backtest\u2019s "the record\u2019s rule to Oct 2026"' },
  { where: null, re: /\brules? to Dec(?:ember)? 2026\b/i, todo: 'S329',
    why: 'not a figure: a rule period, not a data end; the record sold by its first rule to December 2026 and by the later one from '
      + 'the January 2027 book, so from 1 Jan 2027 the month is behind the session (rehearsal of 25 Dec 2026, on 1 Jan\u2019s closes)' },
  { where: /\/backtest/, re: /^A year, compounded, from \d{1,2} \w+ 20\d\d to \d{1,2} \w+ 20\d\d\.$/, todo: 'S329',
    why: 'rule shown: the stored test of other review days; its note says "Worked out once a week (run of <date>)" further on. '
      + 'From a month\u2019s first session until the next weekly run it ends a month before the page\u2019s own footer' },
  { where: /\/(\?|$)/, re: /\w{3} 20\d\d to \w{3} 20\d\d stay as recorded against the Nifty 500/, todo: 'S329',
    why: 'not a figure: which months of the record are frozen; the last is the month before the session\u2019s, and a year is written once '
      + 'the span crosses one (rehearsal of 25 Dec 2026, on 1 Feb 2027\u2019s closes: "Jan 2026 to Jan 2027")' },
  { where: /\/(\?|$)/, re: /\bto \w+ 20\d\d worked out later\b/, todo: 'S351',
    why: 'not a figure: which months of the record were worked out after the fact (January to September 2026); the tile\u2019s return reads to the session' },
  { where: /\/actions/, re: /\b(?:Worked out later|Live), \w{3} 20\d\d to \w{3} 20\d\d\./, todo: 'S351',
    why: 'not a figure: the months of the trades each line measures, as "a short record, measured on the record itself" above; each trade is measured to the session' },
  { where: /\/indices/, re: /\bYield (?:\w{3}|9 Oct) 20\d\d to (?:9|27) Oct 2026\b/, todo: 'S351',
    why: 'rule shown: the days NSE counted its dividend yield anew (F100), which the caption above the chart names; the line after them runs to the session' },
  { where: /\/(portfolio|track-record)/, re: /were worked out from the rules on \d{1,2} \w+ 20\d\d/, todo: 'S164',
    why: 'not a figure: which months of the record were replayed and which recorded live (/track-record, the old ' +
      'address, draws the Portfolio page)' },
];

const monthIndex = m => MONTHS.indexOf(m.slice(0, 3).toLowerCase());

// A date token's end: a day, or a month's last day. A day written without its year is the one nearest the
// session, within six months either way, as a reader takes it: on 30 Nov 2026 "to 5 Dec" is ahead, and so is "to
// 18 Jan" (2027, not ten months gone: NSE's board-meeting calendar crossed the year on 1 Dec 2026); on 4 Jan 2027
// "to 20 Dec" is 20 Dec 2026, ended early.
function endOf(day, mon, year, monOnly, monYear, session) {
  if (monOnly) {
    const m = monthIndex(monOnly);
    return new Date(Date.UTC(Number(monYear), m + 1, 0));
  }
  if (year) return new Date(Date.UTC(Number(year), monthIndex(mon), Number(day)));
  const near = [-1, 0, 1].map(k => new Date(Date.UTC(session.getUTCFullYear() + k, monthIndex(mon), Number(day))));
  return near.reduce((a, b) => (Math.abs(b - session) < Math.abs(a - session) ? b : a));
}

const iso = d => d.toISOString().slice(0, 10);
const words = d => `${d.getUTCDate()} ${MONTHS[d.getUTCMonth()][0].toUpperCase()}${MONTHS[d.getUTCMonth()].slice(1, 3)} ${d.getUTCFullYear()}`;

// The page's session from its header pill and footer, and any disagreement left to the end check. With a pill and no
// footer, the pill's day is the one nearest `now` (S264 C10-003: the runner's own year dated a "closes of 31 Dec" pill
// read on 1 Jan a year ahead, so every end on the page was "before the session").
export function pageSession(text, now = new Date()) {
  const chip = new RegExp(`closes of (\\d{1,2}) (${MON})`).exec(text);
  const foots = [...text.matchAll(new RegExp(`Data to (\\d{1,2}) (${MON}) (20\\d\\d)`, 'g'))];
  const foot = foots.length ? foots[foots.length - 1] : null;
  if (chip) {
    // With a footer, the pill's day nearest the footer's date, either way across the year: a December footer with a
    // January pill, and "closes of 31 Dec" with "Data to 1 Jan 2027" on Indices, whose footer is dated by NSE's index
    // file, a session ahead of the prices (S309, U13-03: only the first was handled; the second read 31 Dec 2027).
    const near = foot ? new Date(Date.UTC(Number(foot[3]), monthIndex(foot[2]), Number(foot[1]))) : now;
    return endOf(chip[1], chip[2], null, null, null, near);
  }
  if (foot) return new Date(Date.UTC(Number(foot[3]), monthIndex(foot[2]), Number(foot[1])));
  // A page of the new look (S388) has neither: its header says "Prices to the close of Wed 30 Dec 2026", on a phone
  // "Close of Wed 30 Dec".
  const head = new RegExp(`(?:Prices to the close of|Close of)\\s(?:[A-Z][a-z]{2}\\s)?(\\d{1,2})\\s(${MON})(?:\\s(20\\d\\d))?`).exec(text);
  return head ? endOf(head[1], head[2], head[3], null, null, now) : null;
}

// The sentence of `text` around position i: its line, cut at sentence ends.
function sentenceAt(text, i) {
  const ls = text.lastIndexOf('\n', i) + 1;
  const le = text.indexOf('\n', i);
  const line = text.slice(ls, le < 0 ? text.length : le);
  let at = i - ls, start = 0;
  for (const m of line.matchAll(/[.!?](?=\s)/g)) {
    if (m.index < at) start = m.index + 1;
    else return line.slice(start, m.index + 1).trim();
  }
  return line.slice(start).trim();
}

// Every visible end in a text: [{end: Date, shown: string, at: index, kind}].
function endsIn(text, session) {
  const out = [];
  const add = (m, kind, groupAt = 1) => {
    const g = m.slice(groupAt, groupAt + 5);
    if (!g[0] && !g[3]) return;
    out.push({ end: endOf(g[0], g[1], g[2], g[3], g[4], session), shown: m[0], at: m.index, kind });
  };
  for (const m of text.matchAll(new RegExp(`\\b(?:to|until|through|till|as of|closes of) ${DATE}`, 'g'))) add(m, 'to');
  for (const m of text.matchAll(new RegExp(`\\b\\d{1,2} ?[–-] ?${DAY}`, 'g'))) {   // "2–19 Nov", and "2-19 Nov" (S264 C10-003)
    out.push({ end: endOf(m[1], m[2], m[3], null, null, session), shown: m[0], at: m.index, kind: 'to' });
  }
  for (const m of text.matchAll(/Latest · ([^\n]{0,48})/g)) {
    let last = null, ahead = null;
    for (const d of m[1].matchAll(new RegExp(DATE, 'g'))) {
      const e = endOf(d[1], d[2], d[3], d[4], d[5], session);
      if (!last || e > last) last = e;
      if (d[1] && e > session && (!ahead || e > ahead)) ahead = e;     // a day, not a month: a reading, dated ahead
    }
    if (last) out.push({ end: last, shown: m[0].trim(), at: m.index, kind: 'readout', ahead });
  }
  return out;
}

function allowed(url, context) {
  return ALLOW.find(a => (!a.where || a.where.test(url)) && a.re.test(context)) || null;
}

// The new look (S388), as its approved drawings write a finished period: both ends named with their years ("January to
// September 2026", "Jul to Sep 2026"), a quarter by its last month, or a spell counted at month ends. An end that stands
// alone ("to August 2026") is still a finding.
const PERIOD = new RegExp(`\\b${MON}(?: 20\\d\\d)?,? to ${MON} 20\\d\\d\\b|\\bQuarter to ${MON} 20\\d\\d\\b`
  + `|\\bfrom ${DAY} to ${MON} 20\\d\\d\\b|\\b\\d{1,2} ${MON} 20\\d\\d, to ${MON} 20\\d\\d\\b|\\bcounted at month ends\\b|\\b(?:months|quarters) to ${MON} 20\\d\\d\\b`);
// A column head that is only "to November 2026": the last month summed, passed while it is the last or the one before.
const lastMonth = (context, end, session) => new RegExp(`^to ${MON} 20\\d\\d$`).test(context) && session - end < 62 * 864e5;
const periodNamed = (shown, context) => /^to |^as of /.test(shown) && new RegExp(`${MON} 20\\d\\d$`).test(shown)
  && PERIOD.test(context);

function ruleIn(context) {
  return Object.entries(RULES).find(([, re]) => re.test(context))?.[0] || null;
}

// The findings on one page. `read` is _page_text.mjs's read: {raw, frames?: [{text, specEnd}]} (frames[0] is the
// main document). Returns {session, findings: [{shown, end, context}], ruled: [{shown, rule}], allowed: [...]}.
export function pageDateFindings(url, read) {
  const frames = read.frames && read.frames.length ? read.frames : [{ text: read.raw || '', specEnd: null }];
  const all = frames.map(f => f.text).join('\n');
  const session = pageSession(all);
  const today = read.today ? new Date(`${read.today}T00:00:00Z`) : istToday();
  const res = { session: session && iso(session), today: iso(today), findings: [], ruled: [], allowed: [] };
  if (!session) {
    if (!/\/guide\b/.test(url)) res.findings.push({ shown: 'no session', end: null, context: 'no "closes of D Mon" pill, no "Data to D Mon YYYY" footer and no "Prices to the close of" header' });
    return res;
  }
  const yearAgo = new Date(session.getTime() - 366 * 864e5);
  // A footer that ends before the session and states its rule ("Data to 30 Oct 2026 · NSE’s long price file, the
  // last completed month") rules the whole page: every end in that month, up to the footer's date, follows it.
  const foot = [...all.matchAll(new RegExp(`Data to ${DAY}[^\\n]*`, 'g'))].pop();
  let pageRule = null;
  if (foot) {
    const fend = endOf(foot[1], foot[2], foot[3], null, null, session);
    const rule = fend < session ? ruleIn(sentenceAt(foot[0], 0)) : null;
    if (rule) pageRule = { rule: `${rule} (the footer)`, from: new Date(Date.UTC(fend.getUTCFullYear(), fend.getUTCMonth(), 1)),
      to: new Date(Date.UTC(fend.getUTCFullYear(), fend.getUTCMonth() + 1, 0)) };
  }
  const seen = new Set();
  frames.forEach((f, k) => {
    const chart = k > 0;
    const judge = (shown, end, context) => {
      const key = `${shown}|${context.slice(0, 80)}`;
      if (seen.has(key)) return;
      seen.add(key);
      const rule = ruleIn(chart ? f.text : context)
        || (pageRule && end >= pageRule.from && end <= pageRule.to ? pageRule.rule : null);
      if (rule) { res.ruled.push({ shown, rule }); return; }
      if (read.newlook && (periodNamed(shown, context) || lastMonth(context, end, session))) { res.ruled.push({ shown, rule: 'a finished period, both ends named' }); return; }
      const a = allowed(url, chart ? f.text.slice(0, 400) + '\n' + context : context);
      if (a) { res.allowed.push({ shown, todo: a.todo, why: a.why }); return; }
      res.findings.push({ shown, end: iso(end), context: context.slice(0, 160) });
    };
    for (const e of endsIn(f.text, session)) {
      // A reading at rest dated after today is a day no close exists for, whatever rule its frame states (S267:
      // Indices' weekly charts read "Latest · 4 Dec 2026" on 2 Dec's closes, each week dated by its Friday). One
      // dated after the session but not after today is a file a session ahead of the prices (3 Dec: NSE's index
      // closes in, the price session still 2 Dec), and passes.
      if (e.ahead) {
        const key = `${e.shown}|ahead`;
        if (e.ahead > today && !seen.has(key)) {
          seen.add(key); res.findings.push({ shown: e.shown, end: iso(e.ahead), ahead: true, context: `dated after today, ${iso(today)}` });
        }
        continue;
      }
      if (e.end >= session) continue;
      if (e.kind === 'to' && e.end < yearAgo) continue;                // history, not a figure that stops early
      judge(e.shown, e.end, sentenceAt(f.text, e.at));
    }
    if (chart && f.specEnd) {
      const end = new Date(`${f.specEnd}T00:00:00Z`);
      if (end < session) judge(`chart data to ${words(end)}`, end, f.text.split('\n').find(s => s.trim()) || '');
    }
  });
  return res;
}

// The report lines for one page, and the number of findings.
export function reportPageDates(name, read, verbose = false) {
  const r = pageDateFindings(name, read);
  const early = r.findings.filter(x => !x.ahead).length, ahead = r.findings.length - early;
  const said = [early ? `${early} ending early without a rule` : '', ahead ? `${ahead} dated after today` : ''].filter(Boolean).join(', ');
  const lines = [`${name}: session ${r.session || '–'}; ${said || 'every end on the session or ruled'}`
    + (r.ruled.length || r.allowed.length ? ` (${r.ruled.length} by a stated rule, ${r.allowed.length} allowed)` : '')];
  for (const x of r.findings) lines.push(x.ahead ? `  S164 dated ${x.end}, after today (${r.today}): "${x.shown}"`
    : `  S164 ends ${x.end || '?'} with no rule: "${x.shown}" in "${x.context}"`);
  if (verbose) {
    for (const x of r.ruled) lines.push(`  by rule (${x.rule}): "${x.shown}"`);
    for (const x of r.allowed) lines.push(`  allowed (${x.todo}): "${x.shown}": ${x.why}`);
  }
  return { lines, n: r.findings.length, result: r };
}
