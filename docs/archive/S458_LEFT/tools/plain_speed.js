/* One page's first and second visit, read five times: bytes, requests, seconds to the first words and until whole.
     NODE_PATH=$(npm root -g) node plain_speed.js OUT.jsonl TIMES name=address [name=address ...]
   The steps are the frame's own marks (static/newlook/frame.js): header = its first words stand, whole = the last picture is drawn. Slow: 1.6 Mbit/s, 150 ms, a processor four times slower. */
const {chromium} = require('playwright'), fs = require('fs');
const [out, times, ...of] = process.argv.slice(2), SIZES = {phone: {viewport: {width: 390, height: 844}, deviceScaleFactor: 3, isMobile: true, hasTouch: true}, computer: {viewport: {width: 1440, height: 900}}};
async function visit(context, address, slow) {
  const page = await context.newPage(), cdp = await context.newCDPSession(page), n = {files: 0, kb: 0, socket: 0, errors: []}, url = new Map();
  await cdp.send('Network.enable');
  cdp.on('Network.requestWillBeSent', e => {if (!/^(data|blob):/.test(e.request.url)) url.set(e.requestId, e.request.url)});
  cdp.on('Network.requestServedFromCache', e => url.delete(e.requestId));
  cdp.on('Network.responseReceived', e => {if (e.response.fromDiskCache || e.response.fromPrefetchCache) url.delete(e.requestId)});
  cdp.on('Network.loadingFinished', e => {if (url.has(e.requestId)) {n.files++; n.kb += e.encodedDataLength / 1024}});
  cdp.on('Network.loadingFailed', e => {if (url.has(e.requestId)) n.errors.push(url.get(e.requestId).slice(-60) + ' ' + e.errorText)});
  cdp.on('Network.webSocketFrameReceived', e => {n.socket += e.response.payloadData.length * (e.response.opcode === 2 ? .75 : 1) / 1024});
  page.on('pageerror', e => n.errors.push(String(e).slice(0, 120)));
  if (slow) {await cdp.send('Network.emulateNetworkConditions', {offline: false, latency: 150, downloadThroughput: 1.6e6 / 8, uploadThroughput: 1.6e6 / 8}); await cdp.send('Emulation.setCPUThrottlingRate', {rate: 4})}
  await page.goto(address, {waitUntil: 'commit', timeout: 120000});
  await page.waitForFunction(() => performance.getEntriesByName('newlook-whole').length, null, {timeout: 120000, polling: 100});
  const r = await page.evaluate(() => ({...Object.fromEntries(performance.getEntriesByType('mark').filter(m => m.name.startsWith('newlook-')).map(m => [m.name.slice(8), Math.round(m.startTime)])), fcp: Math.round(performance.getEntriesByName('first-contentful-paint')[0]?.startTime || 0)}));
  await page.waitForTimeout(slow ? 1500 : 500); await page.close();
  return {...r, files: n.files, kb: Math.round(n.kb), socket: Math.round(n.socket), errors: n.errors};
}
(async () => {
  for (let k = 1; k <= +times; k++) for (const slow of [false, true]) for (const size of Object.keys(SIZES)) for (const pair of of) {
    const i = pair.indexOf('='), name = pair.slice(0, i), address = pair.slice(i + 1);
    const browser = await chromium.launch(), context = await browser.newContext(SIZES[size]);      // a browser that was never there
    try {for (const nth of ['first', 'second']) fs.appendFileSync(out, JSON.stringify({k, name, size, slow, nth, ...await visit(context, address, slow)}) + '\n')}
    catch (e) {fs.appendFileSync(out, JSON.stringify({k, name, size, slow, failed: String(e).slice(0, 200)}) + '\n')}
    await browser.close();
  }
})();
