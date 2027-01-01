#!/usr/bin/env node
// The chart must not move on hover (STOCK_REQUIREMENTS row 48; owner, 22 Nov 2026: "Mock up chart is jumping so
// when you modify existing chart, ensure that mistake don't get repeated"; #589 for the other charts).
// Opens the page at each width, finds every Lightweight Charts frame, moves the pointer across the top plot at
// several x positions (and once off the chart) and fails when, between any two positions, a plot's canvas top
// moves or a readout's height changes. Also fails when no chart frame is found.
// A page of the new look (S388) has no chart frames: its pictures stand in the page, and those read point by point have
// a slider (input.scrub) over the plot and a reading line (.rd) above it. The same rule: neither the plot's top nor the
// reading line's height may move. A page without such a picture is said so and passes.
//   node scripts/chart_hover_audit.mjs <url> [widths=412,1400]     exit 1 on any movement.
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
import { settle } from './_settle.mjs';
import { isNewLook, unfold } from './_newlook.mjs';

const url = process.argv[2] || 'http://localhost:8501/stock?stock=SANSERA';
const widths = (process.argv.find(a => /^\d+(,\d+)*$/.test(a)) || '412,1400').split(',').map(Number);
const STOPS = [0.03, 0.15, 0.3, 0.45, 0.6, 0.75, 0.9, 0.99];

// In the chart frame: each pane's readout height and its plot canvas's top, relative to the frame.
const measure = () => [...document.querySelectorAll('.pane')].map(p => {
  const lg = p.querySelector('.lg'), cv = p.querySelector('.plot canvas');
  return { lg: lg ? Math.round(lg.getBoundingClientRect().height * 10) / 10 : null,
           top: cv ? Math.round(cv.getBoundingClientRect().top * 10) / 10 : null,
           text: lg ? lg.innerText.replace(/\s+/g, ' ').trim() : '' };
});

// A picture of the new look: the plot's top against its own figure, the reading line's height and its words.
const reading = box => { const host = box.parentElement, rd = host.querySelector(':scope > .rd');
  return { lg: rd ? Math.round(rd.getBoundingClientRect().height * 10) / 10 : null,
    top: Math.round((box.getBoundingClientRect().top - host.getBoundingClientRect().top) * 10) / 10,
    text: rd ? rd.innerText.replace(/\s+/g, ' ').trim() : '' }; };
async function newLook(page, w) {
  await unfold(page.mainFrame());
  let n = 0;
  for (const scrub of await page.$$('#nl .plot > input.scrub')) {
    if (!(await scrub.isVisible())) continue;
    const plot = await scrub.evaluateHandle(e => e.parentElement);
    await plot.evaluate(e => e.scrollIntoView({ block: 'center', behavior: 'instant' }));
    await page.waitForTimeout(400);
    const box = await plot.boundingBox(), base = await plot.evaluate(reading), moved = [], words = new Set([base.text]);
    for (const s of [...STOPS, 'off']) {
      if (s === 'off') await page.mouse.move(2, 2);
      else await page.mouse.move(box.x + box.width * s, box.y + box.height * 0.5);
      await page.waitForTimeout(150);
      const m = await plot.evaluate(reading); checked++; words.add(m.text);
      if (m.top !== base.top) moved.push(`plot top ${base.top} -> ${m.top} at ${s} ("${m.text}")`);
      if (m.lg !== base.lg) moved.push(`reading line height ${base.lg} -> ${m.lg} at ${s} ("${m.text}")`);
    }
    // Rows under one another are read by the pointer's height, not its place along the line: then down the middle too.
    if (words.size < 2) for (const s of STOPS) {
      await page.mouse.move(box.x + box.width * 0.5, box.y + box.height * s);
      await page.waitForTimeout(150);
      const m = await plot.evaluate(reading); checked++; words.add(m.text);
      if (m.top !== base.top) moved.push(`plot top ${base.top} -> ${m.top} at height ${s} ("${m.text}")`);
      if (m.lg !== base.lg) moved.push(`reading line height ${base.lg} -> ${m.lg} at height ${s} ("${m.text}")`);
    }
    const name = await scrub.evaluate(e => (e.getAttribute('aria-label') || '').slice(0, 60));
    n++;
    if (words.size < 2) moved.push('the reading did not change under the pointer (hover not reached)');
    if (moved.length) { failures++; console.log(`FAIL ${w}px chart ${n} "${name}":\n  ` + moved.join('\n  ')); }
    else console.log(`ok ${w}px chart ${n} "${name}": steady over ${STOPS.length + 1} pointer positions (${words.size} readings)`);
  }
  if (!n) console.log(`${w}px: no picture read point by point on this page`);
}

const b = await chromium.launch();
let failures = 0, checked = 0;
for (const w of widths) {
  const page = await b.newPage({ viewport: { width: w, height: 900 } });
  await page.goto(url);
  await page.waitForSelector('[data-testid="stMainBlockContainer"] h1, #nl', { timeout: 240000 }).catch(() => {});
  await settle(page);
  if (await isNewLook(page.mainFrame())) { await newLook(page, w); await page.close(); continue; }
  // A modal over the page ("Page not found" when /stock?stock= is redirected to the Screener) takes the pointer.
  for (let k = 0; k < 3 && await page.$('[role="dialog"]'); k++) { await page.keyboard.press('Escape'); await page.waitForTimeout(500); }
  const frames = [];
  for (const el of await page.$$('iframe')) {
    const f = await el.contentFrame();
    if (f && await f.$('#root .pane canvas').catch(() => null)) frames.push({ el, f });
  }
  if (!frames.length) { console.log(`FAIL ${w}px: no chart frame found`); failures++; await page.close(); continue; }
  for (const [i, { el, f }] of frames.entries()) {
    await el.scrollIntoViewIfNeeded();
    await page.waitForTimeout(500);
    const box = await el.boundingBox();
    const plot = await f.evaluate(() => { const r = document.querySelector('.pane .plot').getBoundingClientRect(); return { x: r.left, y: r.top, w: r.width, h: r.height }; });
    const base = await f.evaluate(measure);
    const readings = [];
    for (const s of STOPS) {
      await page.mouse.move(box.x + plot.x + plot.w * s * 0.92, box.y + plot.y + plot.h * 0.5);
      await page.waitForTimeout(150);
      readings.push({ at: s, m: await f.evaluate(measure) });
    }
    await page.mouse.move(2, 2);           // off the chart: the latest values again
    await page.waitForTimeout(150);
    readings.push({ at: 'off', m: await f.evaluate(measure) });
    const moved = [];
    for (const r of readings) r.m.forEach((pane, k) => {
      checked++;
      if (pane.top !== base[k].top) moved.push(`pane ${k + 1} plot top ${base[k].top} -> ${pane.top} at ${r.at} ("${pane.text}")`);
      if (pane.lg !== base[k].lg) moved.push(`pane ${k + 1} readout height ${base[k].lg} -> ${pane.lg} at ${r.at} ("${pane.text}")`);
    });
    const changed = new Set(readings.map(r => r.m[0].text)).size;
    if (changed < 2) moved.push('the readout did not change under the pointer (hover not reached)');
    if (moved.length) { failures++; console.log(`FAIL ${w}px chart ${i + 1}:\n  ` + moved.join('\n  ')); }
    else console.log(`ok ${w}px chart ${i + 1}: ${base.length} panes steady over ${readings.length} pointer positions (${changed} readings)`);
  }
  await page.close();
}
await b.close();
console.log(`${checked} pane readings checked; ${failures ? failures + ' failing' : 'no movement'}`);
process.exit(failures ? 1 : 0);
