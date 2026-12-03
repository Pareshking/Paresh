"""S264 round 12, group 7: silent failures and edge cases in the static chart kit and the page-check scripts.

Each test runs the real file in node and fails on the code before the fix (C07-019, C07-023, C07-027, C10-003,
C10-040).
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
NODE = shutil.which("node")
needs_node = pytest.mark.skipif(NODE is None, reason="node is not installed")

# A page with no browser: every element answers every query with another element, and every SVG element the kit
# makes is kept so the test can read the coordinates it drew.
_DOM = r"""
globalThis.window = globalThis;
const made = [];
function El(tag){ const e = {tag, attrs: {}, style: {}, dataset: {}, children: [], on: {}, _q: {}, innerHTML: '', textContent: '',
  clientWidth: 600, offsetHeight: 10, classList: {toggle(){}, remove(){}, add(){}},
  setAttribute(k, v){ this.attrs[k] = String(v); }, getAttribute(k){ return this.attrs[k]; },
  appendChild(c){ this.children.push(c); return c; }, prepend(c){ this.children.unshift(c); }, remove(){},
  querySelector(s){ return this._q[s] || (this._q[s] = El(s)); },
  querySelectorAll(s){ return s === '.chart' ? [this.querySelector('.chart')] : []; },
  addEventListener(t, f){ (this.on[t] = this.on[t] || []).push(f); }, dispatchEvent(){},
  getBoundingClientRect(){ return {left: 0, width: 600}; }}; return e; }
const card = El('card');
globalThis.document = {documentElement: {}, getElementById: () => card,
  createElementNS: (ns, tag) => { const e = El(tag); made.push(e); return e; }};
globalThis.getComputedStyle = () => ({getPropertyValue: () => '#000'});
globalThis.ResizeObserver = class { observe(){} };
"""


def _render(kind: str, spec: dict, after: str = "") -> str:
    if NODE is None:
        pytest.skip("node is not installed")
    kit = (ROOT / "static" / "dash_charts.js").read_text(encoding="utf-8")
    go = f"\nwindow.DashCharts.render({json.dumps(kind)}, {json.dumps(spec)});\n{after}"
    done = subprocess.run([NODE, "-e", _DOM + kit + go], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr[-800:]
    return done.stdout


def _text(html: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html)).strip()


DATES = ["2026-11-24", "2026-11-25", "2026-11-26"]


@needs_node
def test_a_missing_sector_value_reads_a_dash_and_no_gap():
    """C07-019: the pairs readout printed fx(null) as "0.0" and the gap null - 101.0 as "−101.0"."""
    spec = {"pairs": [{"short": "Bank", "ours_name": "Our bank", "index": "Nifty Bank", "dates": DATES,
                       "ours": [100, 102, None], "nse": [100, 101, 101]}], "text": {}}
    head = _text(_render("pairs", spec, "console.log(card.querySelector('.ph').innerHTML);"))
    assert "Our bank – " in head and "gap –" in head, head
    assert "0.0" not in head and "−101.0" not in head


@needs_node
def test_a_missing_book_value_reads_a_dash_not_a_rupee_dash_or_a_percent_dash():
    """C07-019: '₹' + pxf(null) read "₹–" and sg(null) + '%' read "–%"."""
    spec = {"dates": DATES, "book": [100, 104, None], "mom": [100, 103, 105], "market": [100, 101, 102],
            "dd": [0, -1.5, None], "ddm": [0, -0.5, -0.2]}
    out = _render("growth", spec, "for (const k of ['book','dd','mom']) console.log(k + '=' + "
                                  "card.querySelector(`[data-v=\"${k}\"]`).textContent);")
    assert "book=–" in out and "dd=–" in out and "mom=₹105" in out, out
    assert "₹–" not in out and "–%" not in out


@needs_node
def test_a_style_with_no_drawdown_yet_reads_a_dash():
    """C07-019: R.rel's 'below its best' read "–%" on a session with no drawdown figure."""
    spec = {"styles": [{"style": "Value", "label": "Value vs Nifty 500", "dates": DATES, "rel": [100, 101, None],
                        "dd": [0, -0.4, None]}]}
    out = _text(_render("rel", spec, "console.log(card.querySelector('.readout').innerHTML);"))
    assert "–%" not in out and "0.0" not in out, out


@needs_node
def test_a_series_with_no_value_yet_does_not_stop_the_chart():
    """C07-023: linePane read pts.at(-1)[0] on a series with no figure, and the frame threw."""
    spec = {"pairs": [{"short": "Bank", "ours_name": "Our bank", "index": "Nifty Bank", "dates": DATES,
                       "ours": [100, 102, 103], "nse": [None, None, None]}], "text": {}}
    out = _render("pairs", spec, "console.log(made.filter(e => e.tag === 'path').length);")
    assert int(out.strip().splitlines()[-1]) >= 1


@needs_node
def test_all_zero_bars_and_a_flat_line_draw_on_numbers_not_nan():
    """C07-023: with every bar 0 (lo = hi = 0) or every value equal, Y divided by zero and drew NaN coordinates."""
    after = "console.log(JSON.stringify(made.map(e => e.attrs)));"
    bars = {"values": [0, 0, 0], "labels": ["Sep", "Oct", "Nov"], "full": ["Sep", "Oct", "Nov"], "unit": "pts"}
    flat = {"dates": DATES, "series": [{"name": "Flat", "values": [5, 5, 5], "color": "ink"}], "yfmt": "num"}
    for kind, spec in (("bars", bars), ("lines", flat)):
        attrs = _render(kind, spec, after).strip().splitlines()[-1]
        assert "NaN" not in attrs and "Infinity" not in attrs, (kind, attrs[:300])


def _module(name: str, js: str) -> str:
    """Run `js` with the module scripts/<name> imported as `m`; its printed output."""
    if NODE is None:
        pytest.skip("node is not installed")
    mod = (ROOT / "scripts" / name).as_uri()
    done = subprocess.run([NODE, "--input-type=module", "-e", f"import * as m from '{mod}';\n{js}"],
                          capture_output=True, text=True)
    assert done.returncode == 0, done.stderr[-800:]
    return done.stdout.strip()


@needs_node
def test_dropping_one_of_two_like_parts_is_named():
    """C07-027: the parts were a Set, so dropping one of two charts with the same label, or one of two headings
    that differ only in their figures (both "Breadth #" once masked), exited 0."""
    before = ["chart: Monthly lead", "chart: Monthly lead", "heading: Breadth 2026", "heading: Breadth 2025"]
    after = ["chart: Monthly lead", "heading: Breadth 2026"]
    out = json.loads(_module("_parts_diff.mjs", f"const b = {json.dumps(before)}.map(m.mask), a = {json.dumps(after)}"
                                                ".map(m.mask); console.log(JSON.stringify([m.lacks(b, a), m.lacks(b, b), "
                                                "m.lacks(a, b)]));"))
    gone, same, added = out
    assert gone == ["chart: Monthly lead", "heading: Breadth #"] and same == [] and added == []


@needs_node
def test_section_diff_counts_whole_parts():
    """C07-027: the page's parts were cut at 120 characters and de-duplicated before the comparison."""
    src = (ROOT / "scripts" / "section_diff.mjs").read_text(encoding="utf-8")
    assert "slice(0, 120)" not in src and "new Set(" not in src
    assert "lacks(before, after)" in src and "from './_parts_diff.mjs'" in src


@needs_node
def test_a_hyphenated_day_range_is_an_end_the_date_check_sees():
    """C10-003 (b): only an en dash was read in a day range, so "2-19 Nov" was not an end the check saw."""
    page = "Prices · closes of 20 Nov\nBreadth, {r}\nData to 20 Nov 2026 · NSE"
    js = ("const f = t => m.pageDateFindings('/market', {raw: t}).findings.map(x => x.end); console.log(JSON.stringify("
          f"[f({json.dumps(page.format(r='2–19 Nov'))}), f({json.dumps(page.format(r='2-19 Nov'))})]));")
    en, hy = json.loads(_module("_page_dates.mjs", js))
    assert en == ["2026-11-19"] and hy == en


@needs_node
def test_a_pill_with_no_footer_takes_the_year_nearest_the_clock():
    """C10-003 (a): with no "Data to" footer the year was the runner's, so "closes of 31 Dec" read on 1 Jan was dated
    a year ahead, and "closes of 1 Jan" read on 2 Jan a year back."""
    js = ("const at = (t, now) => m.pageSession(t, new Date(now)).toISOString().slice(0, 10); console.log(JSON.stringify(["
          "at('Prices · closes of 31 Dec', '2027-01-01T10:00:00Z'), at('Prices · closes of 1 Jan', '2027-01-02T10:00:00Z'), "
          "at('Prices · closes of 20 Nov', '2026-11-21T10:00:00Z')]));")
    assert json.loads(_module("_page_dates.mjs", js)) == ["2026-12-31", "2027-01-01", "2026-11-20"]


@needs_node
def test_a_frame_that_cannot_be_read_is_named_not_dropped():
    """C10-001: a frame whose evaluate threw was dropped by an empty catch, its text never audited, and nothing said so.
    It is now tried twice; one that still fails is listed in `skipped`, and the callers print it."""
    js = """
const ok = {url: () => 'main', isDetached: () => false, evaluate: async () => ['Main text', 'Main text', 0, null]};
let tries = 0;
const late = {url: () => 'chart-late', isDetached: () => false,
  evaluate: async () => { if (++tries < 2) throw new Error('Execution context was destroyed'); return ['Chart', 'Chart', 1, '2026-11-20']; }};
const broken = {url: () => 'chart-broken', isDetached: () => false, evaluate: async () => { throw new Error('boom\\nstack'); }};
const left = {url: () => 'gone', isDetached: () => true, evaluate: async () => { throw new Error('Frame was detached'); }};
const r = await m.readFrames([ok, late, broken, left], async () => {});
console.log(JSON.stringify({frames: r.frames.length, em: r.emCells, skipped: r.skipped, line: m.skippedLine(r), none: m.skippedLine({skipped: []})}));
"""
    out = json.loads(_module("_page_text.mjs", js))
    assert out["frames"] == 2 and out["em"] == 1                       # the late frame is read on its second try
    assert out["skipped"] == ["chart-broken: boom"]                    # a detached frame has left the page
    assert "1 frame(s) not read" in out["line"] and out["none"] is None
    for name in ("number_format_audit.mjs", "glossary_audit.mjs", "page_dates_audit.mjs"):
        assert "skippedLine(read)" in (ROOT / "scripts" / name).read_text(encoding="utf-8"), name


@needs_node
def test_an_empty_alternative_is_refused_not_passed():
    """C10-040 (b): ''.includes('') is true, so a marker cell that was empty or ended in '|' passed on any page."""
    doc = "| 1 | Shows the book | x | y | Model book \\| |\n| 2 | Shows a date | x | y | {date} |\n"
    js = (f"let err = ''; try {{ m.parseRows({json.dumps(doc)}); }} catch (e) {{ err = e.message; }}\n"
          f"const good = m.parseRows({json.dumps(doc.splitlines()[1] + chr(10))});\n"
          "console.log(JSON.stringify({err, good: good.map(r => r.marker), empty: m.seen('', 'any page'), "
          "date: m.seen('{date}', 'Data to 30 Nov 2026'), word: m.seen(' Book ', 'the model book'), "
          "inside: [m.seen('since {date}', 'nifty telecom since 15 jun 2026 –'), m.seen('since {date}', 'since jun 2026'), "
          "m.seen('since {date}', 'since 2 dec'), m.seen('{date}', 'no date here'), m.seen('{date}', 'row 130 nov 20261')]}));")
    out = json.loads(_module("_requirements.mjs", js))
    assert "empty alternative" in out["err"] and ": 1" in out["err"]
    assert out["good"] == ["{date}"] and out["empty"] is False and out["date"] is True and out["word"] is True
    # {date} inside words (Sectors row 4, "since {date}"): any date the pages write, and only a whole one.
    assert out["inside"] == [True, False, False, False, False]


@needs_node
def test_every_requirements_list_parses_with_no_empty_alternative():
    js = ("import { readFileSync, readdirSync } from 'node:fs';\n"
          f"const dir = {json.dumps(str(ROOT / 'docs'))};\n"
          "console.log(JSON.stringify(readdirSync(dir).filter(f => f.endsWith('_REQUIREMENTS.md'))"
          ".map(f => [f, m.parseRows(readFileSync(dir + '/' + f, 'utf8')).length])));")
    lists = dict(json.loads(_module("_requirements.mjs", js)))
    assert len(lists) >= 10 and all(n > 0 for n in lists.values()), lists


def test_the_requirements_check_reads_the_pages_errors_before_closing_the_browser():
    """C10-040 (a): "Page shows: ..." read p.frames() after b.close(), so every evaluate threw into the empty catch."""
    src = (ROOT / "scripts" / "check_dashboard_requirements.mjs").read_text(encoding="utf-8")
    assert src.index("stException") < src.index("await b.close()")
