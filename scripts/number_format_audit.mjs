// Page style audit: the 8-rule sheet in docs/PAGE_DESIGN.md "Numbers and words" (S173; owner, 22 Nov 2026).
//
//   node scripts/number_format_audit.mjs [--report] [--save DIR] [--jobs N] http://localhost:8501/ [more URLs]
//   --jobs N reads N pages at once (default 1); what it prints is in the order given (S313).
//   --save DIR keeps each page's text for glossary_audit.mjs --cache DIR, so the pages both read load once (S205).
//
// Reads each page's text at 412 and 1400 px, chart frames included and collapsed sections opened, and checks
// what can be read off a page:
//   1/2/8  a ₹ figure with decimals (prices and ₹ Cr are whole rupees), a % with two or more decimals, a ₹ figure
//          grouped in threes ("₹123,456" for "₹1,23,456": rupees take Indian grouping; index levels keep NSE's own)
//   3      a date written otherwise than "20 Nov 2026" / "20 Nov" (ISO, slashes, "Nov 20, 2026", "20-Nov-2026",
//          "20 November 2026")
//   4      a hyphen-minus or a dash used as a minus sign ("-3.2%" or "–3.2%" for "−3.2%"; a range such as "2010–17"
//          is not one), and a sign on a figure that reads zero ("−0.0%", "+0.0 pts")
//   5      a missing value written "nan", "None", "NaN", "N/A" or "-" alone, or "—" alone in a table cell (the rule is "–")
//   6      a second word for one thing (see SYNONYMS)
//   7      no footer "Data to <date> · <source>". A page of the new look (S388) has no such line: its header says
//          "Prices to the close of <date>" ("Close of" on a phone) instead, and no source is named anywhere
//   9      a figure that ends before the page's session without a stated rule (S164; _page_dates.mjs, read at 1400 px
//          only: the dates do not change with the width)
// Not checkable from the text and so not checked: the explicit + on a change (rule 4), that a missing value's
// reason is in a footnote (rule 5), ranks and counts being whole (rule 8). Not read at all: text a chart draws on a
// canvas (the stock page's price chart, src/ui/lw_chart.py: its axis and price-scale labels) and a readout's values
// at points other than the latest, shown only under the pointer (S264 C11-019). Chart text drawn as SVG
// (static/dash_charts.js) is read with the page.
// Allowed, with the reason: a chart's scale note ("Each line is 0.25%"), statutory rates as the law writes them
// (stamp duty 0.015%). Ratios (beta 1.02, P/B 3.17), correlations and index levels (196.4) are not ₹ or %.
// Exit 1 on any finding, unless --report.
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
import { readPageText, savePageText, skippedLine } from './_page_text.mjs';
import { reportPageDates } from './_page_dates.mjs';
import { pageName, withoutListWords } from './_newlook.mjs';

const args = process.argv.slice(2);
const report = args.includes('--report');
const saveAt = args.indexOf('--save');
const saveDir = saveAt >= 0 ? args[saveAt + 1] : null;
const jobsAt = args.indexOf('--jobs');
const jobs = jobsAt >= 0 ? Number(args[jobsAt + 1]) : 1;
const urls = args.filter((a, i) => !['--report', '--save', '--jobs'].includes(a) && !(saveAt >= 0 && i === saveAt + 1)
  && !(jobsAt >= 0 && i === jobsAt + 1));
if (!urls.length || !(jobs >= 1)) { console.error('usage: number_format_audit.mjs [--report] [--save DIR] [--jobs N] URL [URL ...]'); process.exit(2); }

// "pts = percentage points: …" is the glossary's own explainer (glossary 4), the one place the long form is right.
const ALLOWED = [/Each line is [\d.]+%/g, /stamp duty \(?[\d.]+%/gi, /pts = percentage points/g];
const MON = '(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)';
const LONG = '(?:January|February|March|April|June|July|August|September|October|November|December)';   // May is both
const RULES = {
  '1 ₹ with decimals': t => t.match(/₹\s?[\d,]*\d\.\d+(?!\d|\s?(?:lakh|crore))/g),   // ₹1.22 lakh Cr, ₹34.1 lakh are units, not paise
  '1 % with 2+ decimals': t => t.match(/[+−-]?\d+\.\d{2,}\s?%/g),
  '1 ₹ grouped in threes': t => t.match(/₹\s?(?:\d{1,3}(?:,\d{3}){2,}|\d{3},\d{3})(?![\d,])/g),   // S264 C11-019
  '3 date format': t => t.match(new RegExp(`\\b20\\d\\d-\\d\\d-\\d\\d\\b|\\b\\d{1,2}/\\d{1,2}/20\\d\\d\\b|\\b${MON}[a-z]* \\d{1,2}, 20\\d\\d\\b`
    + `|\\b\\d{1,2}-${MON}-20\\d\\d\\b|\\b\\d{1,2} ${LONG} 20\\d\\d\\b|\\b${LONG} \\d{1,2} 20\\d\\d\\b`, 'g')),
  '4 hyphen as minus': t => t.match(/(?<![\w\d.])-(?=₹?\d)[₹\d][\d,.]*\s?(?:%|pts)?/g),
  '4 dash as minus': t => t.match(/(?<![\w.%)\]])[–—](?=₹?\d)[₹\d][\d,.]*\s?(?:%|pts)?/g),   // S264 C11-019
  '4 sign on a zero': t => t.match(/(?<![\d.,])[−+-]0(?:\.0+)?\s?(?:%|pts)(?!\w)/g),            // S264 C11-019
  '5 missing as nan/None': t => t.match(/(?:^|\t)(?:nan|NaN|None|null|N\/A|n\/a|-)(?=\t|$)|\bnan%/gm),   // a bare value, not the English word
  '6 synonym': t => t.match(/\b\d+ ?DMA\b|\bDMA\b|\bppts?\b|\bpercentage points\b|(?<!Nifty )\bTotal Market\b|\b(?:50|200)[- ]day (?:EMA|moving average)\b/g),
};
// A page of the new look (S388): forms its approved drawing has (docs/archive/S353_PAGES), each with its reason.
const PAISE = /₹\s?[\d,]*\d\.\d+(?!\d)/g;       // a share's price as the exchange gives it, as today's pages and the drawing
const DRAWN = {
  '': [/₹\s?\d[\d,]*\.\d\s?(?:Cr|lakh)\b/g],                      // crores and lakhs: a unit, not paise
  portfolio: [PAISE], watchlist: [PAISE],                              // prices paid and closes, share by share
  data: [PAISE, /(?:recorded at|worked out again,)\s[+−-]?\d+\.\d\d%/g],   // a recorded month and its correction, as frozen
  guide: [PAISE, /about 0\.22% goes/g],                                // prices; the taxes' share of the 0.3%
  actions: [/an equal part,\s3\.\d\d%|newcomer gets\s\d\.\d\d%/g],         // the part of the money an order is made from
  indices: [/[+−-]?\d+\.\d\d\s?%/g],                                     // dividend yields
};
const drawnForms = (url, t) => [...DRAWN[''], ...(DRAWN[pageName(url)] || [])].reduce((a, re) => a.replace(re, ''), t)
  .replace(new RegExp(`\\b\\d{1,2}\\s${LONG} 20\\d\\d\\b`, 'g'), '');          // "30 December 2026" in a sentence
const SIZES = [412, 1400];

const b = await chromium.launch();
let bad = 0;
// Every page at both widths, `jobs` reads at a time; the checks below take them in the order given.
const reads = urls.flatMap(url => SIZES.map(width => ({ url, width })));
let next = 0;
await Promise.all(Array.from({ length: jobs }, async () => {
  while (next < reads.length) { const r = reads[next++]; r.read = await readPageText(b, r.url, r.width); }
}));
for (const { url, width, read } of reads) {
  if (saveDir) savePageText(saveDir, url, width, read);
  let t = read.raw;
  const emCells = read.emCells;
  for (const re of ALLOWED) t = t.replace(re, '');
  if (read.newlook) t = drawnForms(url, withoutListWords(t.replace(/\xa0/g, ' ')));
  const found = {};
  for (const [rule, fn] of Object.entries(RULES)) {
    const m = [...new Set(fn(t) || [])];
    if (m.length) found[rule] = m;
  }
  if (emCells) found['5 "—" in a table cell'] = [`${emCells} cell(s)`];
  // The Guide holds no data, so it has no data date (rule 7 is for pages that show data).
  const dated = read.newlook ? new RegExp(`(?:Prices to the close of|Close of)\\s(?:[A-Z][a-z]{2}\\s)?\\d{1,2}\\s${MON}(?:\\s20\\d\\d)?`)
    : new RegExp(`Data to \\d{1,2} ${MON} 20\\d\\d · \\S`);
  if (!/\/guide\b/.test(url) && !dated.test(t)) found['7 footer'] = [read.newlook ? 'no "Prices to the close of <date>"' : 'no "Data to <date> · <source>"'];
  if (/Screener and NSE|Data from: |Ranked from: /.test(t)) found['7 source named'] = ['a vendor or internal source named (owner, 20-21 Nov: no source names)'];
  let dates = null;
  if (width === 1400) {
    dates = reportPageDates(url, read);
    if (dates.n) found['9 ends before the session with no rule, or is dated after today (S164)'] = dates.lines.slice(1).map(l => l.trim());
  }
  const n = Object.values(found).reduce((a, m) => a + m.length, 0);
  bad += n;
  console.log(`${url} @${width}: ${n ? n + ' found' : 'clean'}` + (dates ? ` · ${dates.lines[0].slice(url.length + 2)}` : ''));
  for (const [rule, m] of Object.entries(found)) console.log(`  rule ${rule}: ${m.slice(0, 10).join(' | ')}${m.length > 10 ? ` (+${m.length - 10})` : ''}`);
  const sk = skippedLine(read); if (sk) console.log(sk);     // a frame not read is said, not passed (S264 C10-001)
}
await b.close();
process.exit(bad && !report ? 1 : 0);
