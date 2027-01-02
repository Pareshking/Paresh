"""Every `python scripts/X.py ...` call in a workflow must match X's argparse CLI.

Also `python -I scripts/X.py` (interpreter options before the script) and `python -m scripts.X`; flags are read
from X's syntax tree, so a single-quoted one or one given after its short form ("-n", "--name") counts (S264
T04-020: the pattern saw `python scripts/X.py` alone, which missed screener_earnings.yml's two `python -I` calls,
and read double-quoted first arguments only).

The R2 session continuity audit went red on 2026-09-24 because its workflow
still passed positional paths after build_trading_sessions.py had moved to
required --prices/--output flags. Unit tests of the script passed; only the
scheduled run noticed. This test catches that drift at PR time.
"""

import ast
import re
from pathlib import Path

import pytest
import yaml  # pinned in requirements.txt; a skip would hide its loss

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = sorted((ROOT / ".github" / "workflows").glob("*.yml"))
# python or python3, any single-letter interpreter options except -m and -c (-I, -u, -B), then the script as a path
# or as a module of the scripts package.
CALL = re.compile(r"python3?(?:\s+-[A-Za-ln-z]+)*\s+(?:(scripts/\w+\.py)|-m\s+scripts\.(\w+))([^\n;&|<]*)")   # a here-document (<<) is not an argument


def _cli(script: Path) -> tuple[set[str], bool] | None:
    source = script.read_text(encoding="utf-8")
    if "argparse" not in source:
        return None
    flags, takes_positional = set(), False
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "add_argument":
            names = [a.value for a in node.args if isinstance(a, ast.Constant) and isinstance(a.value, str)]
            flags |= {n for n in names if n.startswith("--")}
            takes_positional |= bool(names) and not names[0].startswith("-")
    return flags, takes_positional


def _calls():
    for workflow in WORKFLOWS:
        data = yaml.safe_load(workflow.read_text(encoding="utf-8"))
        for job in (data.get("jobs") or {}).values():
            for step in job.get("steps") or []:
                run = step.get("run") or ""
                run = re.sub(r"\\\n\s*", " ", run)
                run = re.sub(r"\$\{\{.*?\}\}", "EXPR", run)
                run = re.sub(r'"\$\(.*?\)"', "EXPR", run, flags=re.S)
                for match in CALL.finditer(run):
                    script = match.group(1) or f"scripts/{match.group(2)}.py"
                    yield workflow.name, script, match.group(3)


def test_the_workflow_calls_are_found():
    calls = list(_calls())
    assert len(calls) > 50, len(calls)
    assert ("screener_earnings.yml", "scripts/screener_earnings.py") in {c[:2] for c in calls}


@pytest.mark.parametrize("workflow,script,args", list(_calls()))
def test_workflow_script_arguments_match_argparse(workflow, script, args):
    path = ROOT / script
    assert path.is_file(), f"{workflow} calls missing {script}"
    cli = _cli(path)
    if cli is None:
        return
    flags, takes_positional = cli
    # words in quotes are one argument, as the shell reads them (--note "2026 worked out ...", S446)
    tokens = [t.strip("'\"") for t in re.sub(r'"[^"]*"', lambda m: m[0].replace(" ", "_"), args).split()]
    used = {t.split("=", 1)[0] for t in tokens if t.startswith("--")}
    unknown = used - flags - {"--help"}
    assert not unknown, f"{workflow}: {script} has no option(s) {sorted(unknown)}"
    if not takes_positional:
        # A bare token is only legal as the value of the flag before it.
        for prev, token in zip([""] + tokens, tokens):
            if not token.startswith("--"):
                assert prev.startswith("--") and "=" not in prev, (
                    f"{workflow}: {script} takes no positional argument, got {token!r}"
                )
