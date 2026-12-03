// The comparison scripts/section_diff.mjs makes: which parts of the before page the after page lacks.
// Parts are counted, not de-duplicated, and kept whole (S264 C07-027): with a Set of 120-character strings,
// dropping one of two charts with the same label, one of two tables with the same column heads, or a heading that
// differs from a kept one only in its figures (masked to "#") or after its 120th character, was not seen.

// Figures change every day, so digits are masked; the words around them are kept.
export const mask = s => s.replace(/[−+-]?\d[\d,.]*/g, '#');

// Each part of `before` that `after` holds fewer times, once per missing copy, in page order.
export function lacks(before, after) {
  const left = new Map();
  for (const x of after) left.set(x, (left.get(x) || 0) + 1);
  const out = [];
  for (const x of before) {
    const n = left.get(x) || 0;
    if (n) left.set(x, n - 1); else out.push(x);
  }
  return out;
}
