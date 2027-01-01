// For scripts/newlook_check.mjs: the exchange gives an index's close with two decimals, and that is the whole figure, not one cut short. The Nifty 50
// ended 1 January 2027 at 25,275.50: "25,276" on the page is right, though the check, which moves each figure a hair up and down, also reads
// "25,275". From the file of closes (date, index, close, ...): what such a close reads rounded up, with what it reads rounded down. Only closes of
// 1,000 and more: a smaller one ("12.4") could be taken for a per cent that really was cut twice.
export function exactHalves(csv) {
  const out = new Map(), head = csv.slice(0, csv.indexOf('\n')).trim().split(','), at = head.indexOf('close');
  if (at < 0) throw new Error('no column "close" in the file of closes');
  for (const line of csv.split('\n').slice(1)) {
    const hundredths = Math.round(Number(line.split(',')[at]) * 100);
    if (!(hundredths >= 100000)) continue;
    for (const [digits, step] of [[0, 100], [1, 10]]) {
      if (hundredths % step !== step / 2) continue;
      const say = v => (v / 100).toLocaleString('en-IN', { minimumFractionDigits: digits, maximumFractionDigits: digits });
      out.set(say(hundredths + step / 2), say(hundredths - step / 2));
    }
  }
  return out;
}
