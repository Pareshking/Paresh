"""S273: Configuration's freshness verdicts on a phone (owner's screenshot, 4 Dec 2026: "Many items in the list ...
also shows sync is having issue"). At 412 px the Status column of both tables ended past the box, so a reader saw
dates and never Behind or Current; at 1400 px the files' Status ran 7-21 px past an 871 px box.

On a phone the verdict reads under the date and its own column hides (PAGE_DESIGN §3, owner 20 Nov: on a phone a
column whose content another shows is hidden); on a wider screen every column stays, the state wrapping like the
prose beside it. Measured on the running app at 360, 375, 390, 412 and 1400 px, and by layout_audit.mjs's
"status column out of view" probe (it finds both tables on main, none on this change)."""
from __future__ import annotations

import json
import shutil
import subprocess
import urllib.parse
from pathlib import Path

import pandas as pd
import pytest

from src.ui import theme

ROOT = Path(__file__).resolve().parents[1]

FILES = pd.DataFrame({
    "File": ["Domestic institutions, on NSE", "Foreign flows"],
    "Read by": ["Dashboard", "Dashboard"],
    "Latest": ["30 Nov 2026", "3 Dec 2026"],
    "Its rule": ["Up to 2 sessions late. NSE posts its category workbook about two sessions late.",
                 "Up to 1 session late."],
    "Status": ["3 sessions late, behind its rule", "On the session"],
})


def _render(df, **kw) -> tuple[str, int]:
    seen = []
    orig = theme.st.iframe
    theme.st.iframe = lambda src, height: seen.append((src, height))
    try:
        theme.render_saas_table(df, **kw)
    finally:
        theme.st.iframe = orig
    (src, height), = seen
    return urllib.parse.unquote(str(src)), height


def test_on_a_phone_the_verdict_reads_under_the_date():
    html, _ = _render(FILES, wrap=("Its rule",), note_under={"File": "Read by"}, narrow_under={"Latest": "Status"})
    body = html.split("<tbody")[1]
    assert ('<div class="cell-main">30 Nov 2026</div><div class="cell-narrow"><span class="badge-pill badge-yellow">'
            '3 sessions late, behind its rule</span></div>') in body
    assert '<div class="cell-narrow"><span class="badge-pill badge-neutral">On the session</span></div>' in body
    # The column stays, marked to hide on a phone only: a wider screen reads it where it always was.
    assert html.count('class="narrow-hide ') == 1 + len(FILES)
    assert '<th class="narrow-hide th-center">Status</th>' in html


def test_a_table_that_asks_for_nothing_renders_as_before():
    html, _ = _render(FILES, wrap=("Its rule",), note_under={"File": "Read by"})
    assert "narrow-hide " not in html.split("</style>")[1] and "cell-narrow" not in html.split("</style>")[1]


def test_the_phone_line_and_the_hidden_column_apply_under_640_px_only():
    css = theme._saas_css(400)
    base, phone = css.split("@media (max-width: 640px)", 1)
    assert ".saas-table td .cell-narrow { display: none; }" in base and "narrow-hide" not in base
    assert ".saas-table .narrow-hide { display: none; }" in phone
    assert ".saas-table td .cell-narrow { display: block;" in phone
    # The phone's note narrows so the label column and the date with its verdict keep to a 412 px screen.
    assert f".saas-table td .cell-note {{ max-width: {theme._NARROW_NOTE_EM}em; }}" in phone


def test_a_state_wraps_in_a_table_whose_prose_wraps():
    css = theme._saas_css(400)
    assert f".saas-table-wrapper.tall td .badge-pill {{ white-space: normal; max-width: {theme._STATE_EM}em;" in css


def test_behind_is_the_caution_colour_and_nothing_else_is():
    for status, tone in [("Behind", "badge-yellow"), ("Behind its rule", "badge-yellow"),
                         ("4 days old, behind its rule", "badge-yellow"), ("Current", "badge-neutral"),
                         ("Within its rule", "badge-neutral"), ("On the session", "badge-neutral"),
                         ("Not checked", "badge-neutral"), ("Held", "badge-green"), ("Sold", "badge-red")]:
        cell = theme._body_cell("Status", status, {}, {}, (), set())
        assert f'class="badge-pill {tone}"' in cell, status


@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_a_date_still_sorts_as_a_date_with_the_line_under_it():
    """A cell's text with the phone's verdict under it ("1 Dec 2026\nOn the session") is no longer a date to the sort;
    it reads the cell's main line. Read as a whole it would sort by the leading day number: 1 Dec, 5 Nov, 28 Oct."""
    dates = ["5 Nov 2026", "28 Oct 2026", "1 Dec 2026"]
    cells = [{"t": d, "main": d, "all": f"{d}\n3 sessions late, behind its rule"} for d in dates]
    stub = ("let ready; const out = [];\n"
            f"const rows = {json.dumps(cells)}.map(c => ({{t: c.t, children: [{{innerText: c.all,"
            " querySelector: s => s === '.cell-main' ? {innerText: c.main} : null}]}));\n"
            "const th = {addEventListener: (e, f) => { th.click = f; }, querySelector: () => null, setAttribute() {},"
            " removeAttribute() {}, appendChild() {}};\n"
            "const tbody = {querySelectorAll: () => rows, appendChild: r => out.push(r.t)};\n"
            "const table = {querySelectorAll: () => [th], querySelector: () => tbody};\n"
            "globalThis.document = {addEventListener: (e, f) => { ready = f; }, querySelector: () => table,"
            " createElement: () => ({})};\n")
    body = theme._SORT_SCRIPT.split("<script>", 1)[1].split("</script>", 1)[0]
    script = stub + body + "\nready(); th.click(); console.log(JSON.stringify(out));"
    got = subprocess.run([shutil.which("node"), "-e", script], capture_output=True, text=True, check=True).stdout
    assert json.loads(got) == ["28 Oct 2026", "5 Nov 2026", "1 Dec 2026"]


def test_the_frame_counts_the_phone_line():
    short = pd.DataFrame({"File": ["A"], "Read by": ["B"], "Latest": ["1 Dec 2026"], "Its rule": ["Daily."],
                          "Status": ["3 sessions late, behind its rule"]})
    plain = theme._tall_rows_height(short, ("Its rule",), {"File": "Read by"})
    with_line = theme._tall_rows_height(short, ("Its rule",), {"File": "Read by"}, {"Latest": "Status"})
    assert with_line > plain, "a short row with a two-line verdict under its date would hide the last rows"


def test_the_verdict_column_stays_on_a_phone():
    """The two tables moved to the Data page (S325): on a phone the reason and the age go, the verdict stays."""
    from src.ui.views import data_view as dv

    out = dv.section_sources([{"label": "Prices", "as_of": "23 Dec", "stale": True, "date": None}])
    assert '<th scope="col" class="dt-st">Status</th>' in out and "!</b> Late" in out
    css = (ROOT / "src/ui/page.css").read_text(encoding="utf-8")
    assert ".dt .wide { display: none; }" in css and ".dt .dt-st { display: none" not in css


def test_the_layout_audit_reads_a_status_column_in_table_frames():
    src = (ROOT / "scripts/layout_audit.mjs").read_text(encoding="utf-8")
    assert "function tableProbe()" in src and "'status column out of view'" in src
    assert """(/class="saas-table"/.test(html) ? 'table' : null)""" in src


def test_a_configuration_section_break_stays_under_the_white_space_rule():
    """PAGE_DESIGN (owner, 20 Nov 2026: "Check for any extra white space"): no empty band of 40 px or more between
    blocks. A break is the section's bottom padding, Streamlit's 16 px block gap and the next section's top padding:
    56 px on a desktop screen and 50 on a phone until S273, measured on the running app (now 38 and 36)."""
    import re

    css = (ROOT / "src/ui/page.css").read_text(encoding="utf-8")
    sel = r'\[class\*="st-key-cfgsec_"\] > \[data-testid="stLayoutWrapper"\] > \[data-testid="stHorizontalBlock"\] > \[data-testid="stColumn"\]'
    # padding: top right bottom [left], each "0" or "<n>px"
    pads = [[int(x.removesuffix("px")) for x in re.search(r"padding: ([^;]+);", m.group(1)).group(1).split()]
            for m in re.finditer(sel + r":(?:first|last)-child \{\s*([^}]*)\}", css)]
    assert len(pads) == 4, pads   # first and last column, desktop and phone
    desk_first, desk_last, ph_first, ph_last = pads
    def bottom(p):
        return p[2] if len(p) >= 3 else p[0]
    assert max(bottom(desk_first), bottom(desk_last)) + 16 + desk_first[0] < 40
    assert max(bottom(ph_first), bottom(ph_last)) + 16 + ph_first[0] < 40


def test_the_two_risk_sliders_stack_with_the_medium_gap():
    src = (ROOT / "src/ui/views/config_view.py").read_text(encoding="utf-8")
    assert 'lc, rc = st.columns(2, gap="medium", vertical_alignment="top")\n    new_sc = lc.slider(' in src


def test_every_page_in_the_menu_is_laid_out_in_ci():
    """S273: Configuration's verdicts ran past the box on a phone for weeks because CI's layout audit never opened the
    page (nor the Guide). Every page in the app's menu gets a layout_audit.mjs line in the full validation."""
    import re

    app = (ROOT / "app.py").read_text(encoding="utf-8")
    pages = set(re.findall(r'st\.Page\(_page_\w+, title="[^"]+", url_path="([^"]+)"\)', app)) | {""}  # "" = Dashboard
    assert {"configuration", "guide", "actions"} <= pages
    wf = (ROOT / ".github/workflows/v1-full-validation.yml").read_text(encoding="utf-8")
    audited = set(re.findall(r"node scripts/layout_audit\.mjs \"?http://localhost:8501/(\w*)", wf))
    assert pages <= audited, f"pages with no layout audit in CI: {sorted(pages - audited)}"
