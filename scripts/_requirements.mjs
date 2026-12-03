// The rows of a docs/<PAGE>_REQUIREMENTS.md list and the marker match, for scripts/check_dashboard_requirements.mjs.
// A marker is one or more parts joined by ' + ' (all must appear); each part, after an optional [click ...],
// [phone] or [css ...] prefix, lists alternatives separated by '|' (one must appear).

const PREFIX = /^\s*(?:\[click [^\]]+\]|\[phone\]|\[css [^\]]+\])\s*/;

// The empty alternatives in a marker: an empty cell, a trailing '|', '||', or a prefix with nothing after it.
// ''.includes('') is true, so such an alternative passed on any page (S264 C10-040).
export function emptyAlternatives(marker) {
  return marker.split(' + ').filter(part => part.replace(PREFIX, '').split('|').some(m => !m.trim()));
}

// [{n, req, marker}] for every numbered row; throws on a row whose marker has an empty alternative.
export function parseRows(docText) {
  const rows = docText.split('\n').filter(l => /^\| \d+ \|/.test(l)).map(l => {
    const c = l.split(' | ');
    return { n: c[0].replace('| ', ''), req: c[1], marker: (c[4] || '').replace(/ \|$/, '').replace(/\\\|/g, '|').trim() };
  });
  const bad = rows.filter(r => !r.marker || emptyAlternatives(r.marker).length);
  if (bad.length) throw new Error(`rows with an empty marker or an empty alternative, which any page would pass: ${bad.map(r => r.n).join(', ')}`);
  return rows;
}

const DATE = String.raw`\d{1,2} (?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec) \d{4}`;
const esc = s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

// Whether one alternative is on the text read; an empty one never is. {date} stands for any date as the pages
// write it ("30 Nov 2026"), alone or inside words ("since {date}"), so a row does not pin a date the data moves:
// Sectors row 4 named "since 15 Jun 2026" and failed on 3 Dec, when both indices launched that day had no
// 3 Dec close and read "–" (S264).
export const seen = (m, where) => {
  const want = m.trim();
  if (!want) return false;
  if (!want.includes('{date}')) return where.toLowerCase().includes(want.toLowerCase());
  const re = (want.startsWith('{date}') ? '\\b' : '') + want.split('{date}').map(esc).join(DATE)
    + (want.endsWith('{date}') ? '\\b' : '');
  return new RegExp(re, 'i').test(where);
};
