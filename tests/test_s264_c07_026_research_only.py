"""S264 C07-026: the weekly earnings builder (scripts/screener_earnings.py) imported the research script
(scripts/screener_earnings_measure.py) as `research` and read pages with its fetch, basis rule, quarter labels and
Tata symbols, so a change made "for research" moved the published files. The shared code now lives in
src/loaders/screener_quarters.py, src/engine/earnings_review.py and the builder; the research script imports it from
there and nothing imports the research script."""
from __future__ import annotations

import ast
import importlib.util
from pathlib import Path

from src.engine import earnings_review as er
from src.loaders import screener_quarters as sq

ROOT = Path(__file__).resolve().parents[1]
BUILDER = ROOT / "scripts" / "screener_earnings.py"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _imported(path: Path) -> set[str]:
    out = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.ImportFrom):
            out.add(node.module or "")
            out.update(f"{node.module}.{a.name}" for a in node.names)
        elif isinstance(node, ast.Import):
            out.update(a.name for a in node.names)
    return out


def test_nothing_imports_the_research_script():
    for path in [*(ROOT / "scripts").glob("*.py"), *(ROOT / "src").rglob("*.py"), ROOT / "app.py"]:
        if path.name == "screener_earnings_measure.py":
            continue
        hits = [m for m in _imported(path) if "screener_earnings_measure" in m]
        assert not hits, f"{path.relative_to(ROOT)} imports the research script: {hits}"
    assert not hasattr(_load("se_c07_026", BUILDER), "research")


def test_both_scripts_read_pages_with_the_same_code():
    builder = _load("se_c07_026b", BUILDER)
    research = _load("sem_c07_026", ROOT / "scripts" / "screener_earnings_measure.py")
    for name in ("company_data", "stale", "quarter_label", "year_before", "read_manifest"):
        assert getattr(builder, name) is getattr(sq, name), name
    for name in ("company_data", "quarter_label", "year_before", "read_manifest"):
        assert getattr(research, name) is getattr(sq, name), name
    import scripts.screener_earnings as published               # the module the research script imports
    assert research.fetch is published.fetch and research.nse_figures is published.nse_figures
    assert research.TATA is er.TATA
    assert set(er.TATA) == {"TATAMOTORS", "TMPV", "TMCV"}


def test_the_builder_adds_up_the_indices_the_indices_page_shows():
    builder = _load("se_c07_026c", BUILDER)
    assert tuple(builder.INDICES.values()) == er.OUR_INDICES


def _page(dates: list[str], kind: str) -> str:
    head = "".join(f'<th data-date-key="{d}">{d}</th>' for d in dates)
    cells = "".join("<td>10</td>" for _ in dates)
    sub = "Consolidated Figures / <a>View Standalone</a>" if kind == "consolidated" else "Standalone Figures"
    return (f'<section id="quarters"><p class="sub">{sub}</p><table><thead><tr><th></th>{head}</tr></thead><tbody>'
            f"<tr><td>Sales +</td>{cells}</tr><tr><td>Net Profit +</td>{cells}</tr></tbody></table></section>")


def test_the_builder_judges_a_stopped_table_against_the_newest_quarter_it_is_given(tmp_path):
    # A company whose consolidated table stops at Mar 2025 and whose standalone one runs to Sep 2026. Against
    # Sep 2026 (the builder's filed_quarter(today) on 5 Dec 2026) the consolidated table had stopped: standalone.
    # Against Mar 2025, the last it holds, it had not: consolidated (F94; until then it had to end a year before).
    # The research script's QUARTER_ENDS has no say.
    builder = _load("se_c07_026d", BUILDER)
    (tmp_path / "manifest.json").write_text('{"X": {"status": 200}}', encoding="utf-8")
    (tmp_path / "X__consolidated.html").write_text(_page(["2024-03-31", "2025-03-31"], "consolidated"), encoding="utf-8")
    (tmp_path / "X__standalone.html").write_text(_page(["2025-09-30", "2026-09-30"], "standalone"), encoding="utf-8")
    rows = builder.page_rows(str(tmp_path), "2026-12-05", "2024-01-01", "2026-09-30")
    assert {(r["quarter_end"], r["basis"]) for r in rows} == {("2025-09-30", "standalone"), ("2026-09-30", "standalone")}
    rows = builder.page_rows(str(tmp_path), "2026-12-05", "2024-01-01", "2025-03-31")
    assert {(r["quarter_end"], r["basis"]) for r in rows} == {("2024-03-31", "consolidated"),
                                                               ("2025-03-31", "consolidated")}
