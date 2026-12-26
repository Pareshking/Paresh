// S278: read every page of a rehearsal sandbox's app, on each system, at each width (the plan's "The pages" rule,
// docs/archive/S278_REHEARSAL_PLAN_2026-12-05.md; rehearsal 0's harness gaps 5 and 6).
//
//   node scripts/rehearse_pages.mjs BASE OUT [--pages ,actions,backtest] [--systems 750,nano] [--widths 412,1400]
//
// BASE is the sandbox app (http://127.0.0.1:8611). Each read saves OUT/<page>_<system>_<width>.txt (the main
// block's text) and .png (full page), and prints one line: seconds, characters, sideways scroll, page errors and
// the words a page must not show. It waits with the audits' own rule (_settle.mjs: Streamlit's run over, fonts in,
// frames still), whose 240 s ceiling covers the Backtest's run: rehearsal 0's reader watched a status widget this
// app never shows, and caught the Backtest between its spinner and its drawing (gap 6).
//
// Exit 1 when any read has a page error, scrolls sideways, shows "Traceback", "nan", "undefined" or a "Late:"
// notice (a file the sandbox did not carry forward), or did not finish drawing within the ceiling.
import { createRequire } from 'node:module';
import { mkdirSync, writeFileSync } from 'node:fs';
import { settle } from './_settle.mjs';

// Every page in the navigation, and a stock page (CI reads SANSERA's). '' is the Dashboard.
export const PAGES = ['', 'actions', 'screener', 'portfolio', 'market', 'indices', 'sectors', 'backtest', 'watchlist',
  'guide', 'configuration', 'data', 'stock?stock=SANSERA'];
export const SYSTEMS = ['750', 'nano', '1000', 'combined'];
export const WIDTHS = [412, 1400];
// What a page must not show. "nan" as a word only: "Nano" and "Ananth" are not it.
export const BAD = [['Traceback', /Traceback/], ['nan', /\bnan\b/i], ['undefined', /\bundefined\b/], ['Late:', /Late:/]];

export function readUrl(base, page, system) {
  const sep = page.includes('?') ? '&' : '?';
  return `${base.replace(/\/$/, '')}/${page}${system === '750' ? '' : `${sep}sys=${system}`}`;
}

export function findings(text) {
  return BAD.filter(([, re]) => re.test(text)).map(([name]) => name);
}

function option(args, name, fallback) {
  const i = args.indexOf(name);
  return i >= 0 ? args[i + 1].split(',') : fallback;
}

async function main() {
  const [base, out, ...rest] = process.argv.slice(2);
  if (!base || !out) {
    console.error('usage: node scripts/rehearse_pages.mjs BASE OUT [--pages a,b] [--systems s,t] [--widths 412,1400]');
    process.exit(2);
  }
  const pages = option(rest, '--pages', PAGES);
  const systems = option(rest, '--systems', SYSTEMS);
  const widths = option(rest, '--widths', WIDTHS).map(Number);
  mkdirSync(out, { recursive: true });
  // Loaded here, so the lists and rules above can be imported (and tested) where Playwright is not installed.
  const { chromium } = createRequire(import.meta.url)('playwright');
  const browser = await chromium.launch();
  let failed = 0;
  for (const width of widths) for (const system of systems) for (const page of pages) {
    const p = await browser.newPage({ viewport: { width, height: 900 } });
    const errors = [];
    p.on('pageerror', e => errors.push(String(e)));
    const t0 = Date.now();
    let text = '', scroll = null, settled = false;
    try {
      await p.goto(readUrl(base, page, system), { timeout: 180000 });
      await p.waitForSelector('[data-testid="stMainBlockContainer"]', { timeout: 300000 });
      settled = (await settle(p)).settled;
      text = await p.locator('[data-testid="stMainBlockContainer"]').innerText();
      scroll = await p.evaluate(() => {
        const m = document.querySelector('[data-testid="stMain"]');
        return m ? [m.scrollWidth, m.clientWidth] : null;
      });
    } catch (e) {
      errors.push(`read: ${String(e).slice(0, 200)}`);
    }
    const name = `${(page || 'dashboard').replace(/[?=&]/g, '_')}_${system}_${width}`;
    writeFileSync(`${out}/${name}.txt`, text);
    await p.screenshot({ path: `${out}/${name}.png`, fullPage: true }).catch(() => {});
    const bad = findings(text);
    const sideways = scroll && scroll[0] > scroll[1];
    const fail = errors.length || sideways || bad.length || !settled;
    failed += fail ? 1 : 0;
    console.log(`${fail ? 'FAIL' : 'ok  '} ${name}: ${((Date.now() - t0) / 1000).toFixed(0)} s, ${text.length} chars, `
      + `scroll ${scroll ? scroll.join('/') : '?'}, errors ${errors.length}${errors.length ? ` (${errors[0].slice(0, 120)})` : ''}`
      + `${bad.length ? `, shows ${bad.join(', ')}` : ''}${settled ? '' : ', did not settle'}`);
    await p.close();
  }
  await browser.close();
  console.log(`${failed} of ${widths.length * systems.length * pages.length} reads failed`);
  process.exit(failed ? 1 : 0);
}

if (import.meta.url === `file://${process.argv[1]}`) await main();
