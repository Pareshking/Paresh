"""Hard guard: R2 infrastructure must remain independent from the app and from research.

src/storage may import only itself, the standard library and third-party packages: never the
app's engine, UI, loaders or core, nor streamlit. The Stage-4B marker checks below keep a
research workload that no workflow runs any more from coming back into the R2 or V1 workflows.
"""

from __future__ import annotations

import ast
from fnmatch import fnmatch
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]


# Until 2 Dec 2026 this listed "agent" (no such package) and "loaders.ranking_store" /
# "loaders.price_loader" without the src. prefix, so `from src.loaders.price_loader import x`
# passed (S264 T03-010).
FORBIDDEN_IMPORT_PREFIXES = (
    "src.core",
    "src.engine",
    "src.loaders",
    "src.ui",
    "streamlit",
)


def _forbidden(module: str) -> bool:
    return any(module == prefix or module.startswith(prefix + ".") for prefix in FORBIDDEN_IMPORT_PREFIXES)


def _imports(path: Path) -> list[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    found: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            found.append(node.module)
    return found


def test_r2_storage_does_not_import_stock_research_runtime():
    storage = ROOT / "src" / "storage"
    violations = []
    for path in sorted(storage.glob("*.py")):
        for module in _imports(path):
            if module == "src.storage" or module.startswith("src.storage."):
                continue
            if _forbidden(module):
                violations.append(f"{path.relative_to(ROOT)} -> {module}")
    assert not violations, (
        "R2 storage must not depend on V1/Stage-4B/application runtime: "
        + ", ".join(violations)
    )


def test_the_guard_catches_the_app_modules_by_their_real_names():
    for module in ("src.loaders.price_loader", "src.loaders.ranking_store", "src.core.config",
                   "src.engine.momentum", "streamlit"):
        assert _forbidden(module), module
    for module in ("boto3", "pandas", "src.storage.r2", "srcx.loaders"):
        assert not _forbidden(module), module
    for prefix in FORBIDDEN_IMPORT_PREFIXES:
        if prefix.startswith("src."):
            assert (ROOT / prefix.replace(".", "/")).is_dir(), f"{prefix} names no package"


def test_r2_focused_workflows_do_not_execute_stage4b():
    workflow_dir = ROOT / ".github" / "workflows"
    violations = []
    for path in sorted(workflow_dir.glob("r2*.yml")):
        text = path.read_text(encoding="utf-8").lower()
        for marker in ("stage4b_", "stage-4b", "sansera", "anandrathi", "paytm", "yatharth", "lenskart"):
            if marker in text:
                violations.append(f"{path.relative_to(ROOT)} contains {marker!r}")
    assert not violations, (
        "R2 workflows must not execute or name Stage-4B research workloads: "
        + ", ".join(violations)
    )


def test_v1_workflows_explicitly_isolate_r2_only_paths():
    v1 = (ROOT / ".github" / "workflows" / "v1-full-validation.yml").read_text(
        encoding="utf-8"
    )
    required = ("paths-ignore:", "scripts/r2_*.py", "tests/test_r2_*.py")
    missing = [marker for marker in required if marker not in v1]
    assert not missing, f"V1 Full Validation R2 isolation is incomplete: {missing}"


def _app_files() -> set[str]:
    """The repository's modules app.py and src/ import, by path."""
    files = set()
    for path in [ROOT / "app.py", *(ROOT / "src").rglob("*.py")]:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            names = ([a.name for a in node.names] if isinstance(node, ast.Import) else
                     [node.module, *(f"{node.module}.{a.name}" for a in node.names)]
                     if isinstance(node, ast.ImportFrom) and node.module and not node.level else [])
            for name in names:
                for candidate in (f"{name.replace('.', '/')}.py", f"{name.replace('.', '/')}/__init__.py"):
                    if (ROOT / candidate).is_file():
                        files.add(candidate)
    return files


@pytest.mark.parametrize("workflow", ["v1-full-validation.yml", "v1-production-qa.yml"])
def test_no_file_the_app_imports_skips_validation_or_production_qa(workflow):
    """S311 (audit of 23 Dec 2026, U13): both lists named src/storage/** and r2/consumers/**, written when the app did not
    read R2. It reads every file through them now, and a merge touching only those got no check of the live site."""
    app = _app_files()
    assert {"src/storage/reader.py", "r2/consumers/r2_streamlit.py", "src/ui/system_param.py"} <= app
    triggers = yaml.safe_load((ROOT / ".github" / "workflows" / workflow).read_text(encoding="utf-8"))[True]
    for event, rule in triggers.items():
        for pattern in (rule or {}).get("paths-ignore", []) if isinstance(rule, dict) else []:
            skipped = sorted(f for f in app if fnmatch(f, pattern))       # fnmatch's * crosses "/", as ** does
            assert not skipped, f"{workflow} on {event}: {pattern} skips {skipped}, which the app imports"


def test_v1_workflow_does_not_execute_stage4b():
    """V1 must never run Stage-4B research steps."""
    v1_lines = (ROOT / ".github" / "workflows" / "v1-full-validation.yml").read_text(encoding="utf-8").splitlines()
    # Only check step `run:` lines and `name:` lines, not comments or branch filters
    step_lines = [
        line.lower() for line in v1_lines
        if line.strip() and not line.strip().startswith("#")
        and ("run:" in line.lower() or "name:" in line.lower() or "python" in line.lower())
    ]
    markers = ("sansera", "anandrathi", "paytm", "yatharth", "lenskart")
    violations = [m for line in step_lines for m in markers if m in line]
    assert not violations, (
        "V1 Full Validation must not execute Stage-4B research workloads: "
        + ", ".join(set(violations))
    )
