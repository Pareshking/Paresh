"""A job installs what the programs it runs import (S332). The weekly copy of the repository stopped on its first run, 1 January 2027: its workflow
installed boto3 and requests by name, and src.storage, which it imports, needs pandas. Read from the files alone; nothing is installed or run."""
import ast
import re
import sys
from functools import cache
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
NAMES = {"yaml": "pyyaml", "bs4": "beautifulsoup4", "PIL": "pillow", "sklearn": "scikit-learn", "dateutil": "pandas", "numpy": "pandas", "urllib3": "requests",
         "certifi": "requests", "botocore": "boto3"}      # the package that brings the module
OURS = ("src", "scripts")


def _file(module: str) -> Path | None:
    for path in (ROOT / (module.replace(".", "/") + ".py"), ROOT / module.replace(".", "/") / "__init__.py"):
        if path.is_file():
            return path
    return None


def _top(nodes):
    """The imports that run when the file is imported: not those inside a function, a `try` or `if TYPE_CHECKING`."""
    for n in nodes:
        if isinstance(n, ast.Import):
            yield from (a.name for a in n.names)
        elif isinstance(n, ast.ImportFrom):
            yield ("." * n.level) + (n.module or ""), [a.name for a in n.names]
        elif isinstance(n, ast.ClassDef):
            yield from _top(n.body)


@cache
def needs(path: Path) -> frozenset[str]:
    """The packages from outside that importing this file brings in, through our own modules too."""
    out, seen, todo = set(), set(), [path]
    while todo:
        p = todo.pop()
        if p in seen:
            continue
        seen.add(p)
        for found in _top(ast.parse(p.read_text(encoding="utf-8")).body):
            name, parts = found if isinstance(found, tuple) else (found, [])
            if name.startswith("."):
                here = p.relative_to(ROOT).with_suffix("").parts
                up = len(name) - len(name.lstrip("."))
                base = here[:-up] if p.name != "__init__.py" else here[:-1][: len(here) - up] if up > 1 else here[:-1]
                name = ".".join((*base, *filter(None, [name.lstrip(".")])))
            if name.split(".")[0] in OURS:
                steps = name.split(".")
                todo += [f for i in range(1, len(steps) + 1) if (f := _file(".".join(steps[:i])))]
                todo += [f for part in parts if (f := _file(f"{name}.{part}"))]
            elif (beside := p.parent / f"{name.split('.')[0]}.py").is_file():      # a script's neighbour, imported by its bare name
                todo.append(beside)
            elif name.split(".")[0] not in sys.stdlib_module_names:
                out.add(NAMES.get(name.split(".")[0], name.split(".")[0]).lower())
    return frozenset(out)


def jobs():
    for path in sorted((ROOT / ".github" / "workflows").glob("*.yml")):
        for name, job in (yaml.safe_load(path.read_text(encoding="utf-8")).get("jobs") or {}).items():
            runs = [s.get("run") or "" for s in job.get("steps") or []]
            text = "\n".join(line for r in runs for line in r.splitlines() if not line.lstrip().startswith("#"))
            scripts = sorted({m for m in re.findall(r"python3?\s+(?:-\S+\s+)*(scripts/[\w/]+\.py)", text)} | {m.replace(".", "/") + ".py" for m in re.findall(r"python3?\s+-m\s+(scripts\.[\w.]+)", text)})
            if scripts:
                yield pytest.param(text, scripts, id=f"{path.stem}:{name}")


@pytest.mark.parametrize("text, scripts", list(jobs()))
def test_a_job_installs_what_its_programs_import(text, scripts):
    if re.search(r"pip install[^\n]*-r requirements(-ci)?\.txt", text):
        return
    there = {re.split(r"[=<>\[]", w)[0].strip("\"'").lower() for line in re.findall(r"pip install([^\n#]*)", text) for w in line.split() if not w.startswith("-")}
    lacking = {s: sorted(needs(ROOT / s) - there) for s in scripts if (ROOT / s).is_file() and needs(ROOT / s) - there}
    assert not lacking, f"not installed: {lacking}"


def test_the_copy_of_the_repository_needs_pandas():
    assert {"pandas", "boto3", "requests"} <= needs(ROOT / "scripts" / "repository_backup.py")
