"""argparse expands a help string with `%` against the action's fields, and Python 3.14 (.python-version) does it
when the argument is added. A bare `%` then breaks the script before it parses anything: on 4 Dec 2026 the help
"moves more than {MEMBERSHIP_CHANGE_LIMIT:.0%} of members" read as a `%o` format, and build_membership_history.main
raised on CI's 3.14 while the 3.13 used locally passed. A literal percent is written `%%`.

The check reads the source, so it fails on any Python version, not only on the one CI runs."""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BARE = re.compile(r"%(?!%|\()")


def _bare_percent(node: ast.AST) -> bool:
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return bool(BARE.search(node.value.replace("%%", "")))
    if isinstance(node, ast.JoinedStr):
        literal = "".join(v.value for v in node.values if isinstance(v, ast.Constant))
        if BARE.search(literal.replace("%%", "")):
            return True
        for v in node.values:
            if isinstance(v, ast.FormattedValue) and v.format_spec is not None:
                spec = "".join(x.value for x in v.format_spec.values if isinstance(x, ast.Constant))
                if spec.endswith("%"):       # {x:.0%} prints a bare %
                    return True
        return False
    if isinstance(node, ast.BinOp):
        return _bare_percent(node.left) or _bare_percent(node.right)
    return False


def _help_strings():
    for path in sorted([*ROOT.glob("scripts/**/*.py"), *ROOT.glob("src/**/*.py"), *ROOT.glob("*.py")]):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for n in ast.walk(tree):
            if isinstance(n, ast.Call) and getattr(n.func, "attr", None) == "add_argument":
                for kw in n.keywords:
                    if kw.arg == "help":
                        yield f"{path.relative_to(ROOT)}:{n.lineno}", kw.value


def test_no_help_string_holds_a_bare_percent():
    bad = [where for where, node in _help_strings() if _bare_percent(node)]
    assert not bad, f"write a literal percent as %% in these help strings: {bad}"


def test_the_check_finds_the_4_dec_help_and_passes_its_fix():
    found = ast.parse('f"moves more than {LIMIT:.0%} of members"', mode="eval").body
    fixed = ast.parse('f"moves more than {LIMIT * 100:.0f}%% of members"', mode="eval").body
    assert _bare_percent(found) and not _bare_percent(fixed)
    assert _bare_percent(ast.parse('"30% shorter"', mode="eval").body)
    assert not _bare_percent(ast.parse('"default: %(default)s"', mode="eval").body)


def test_both_scripts_build_their_parser_and_print_the_percent():
    import argparse
    import contextlib
    import io

    from scripts import build_extra_universe, build_membership_history
    for mod, words in [(build_membership_history, "% of members"), (build_extra_universe, "% shorter")]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.suppress(SystemExit):
            mod.main(["--help"])
        assert words in out.getvalue() and "%%" not in out.getvalue(), mod.__name__
    assert argparse  # the parser is argparse's own
