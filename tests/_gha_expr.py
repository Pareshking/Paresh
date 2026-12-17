"""Evaluate a GitHub Actions `if:` expression against named values, for tests (S264).

A test that only looks for a substring in a condition passes when a term is moved
inside the wrong parentheses: `steps.steps_check.outcome == 'success'` was in the long
file's publish gate all along, but only for `schedule` (K01-003). This evaluates the
condition, so a test can state what it does for each kind of run.

Covers the subset the workflows use: `${{ }}`, `&&`, `||`, `!`, `==`, `!=`, brackets,
'quoted strings', true/false/null, dotted names, and status functions given as values
(`cancelled()` -> funcs["cancelled"]). A name not given is null, as on GitHub, so
`null != 'yes'` is true. Strings compare exactly (GitHub ignores case; no condition here
depends on it). `!` binds as Python's `not`: below `==`, so `!a == b` would read
`!(a == b)`; no workflow writes that.
"""
from __future__ import annotations

import re

_TOKEN = re.compile(r"""\s*(?:
    (?P<str>'(?:[^']|'')*')
  | (?P<op>&&|\|\||==|!=|!|\(|\))
  | (?P<name>[A-Za-z_][\w-]*(?:\.[A-Za-z_][\w\-\[\]]*)*)(?P<call>\(\))?
)""", re.VERBOSE)
_OPS = {"&&": " and ", "||": " or ", "!": " not ", "==": " == ", "!=": " != ", "(": "(", ")": ")"}
_LITERALS = {"true": "True", "false": "False", "null": "None"}


def evaluate(expr: str, values: dict, funcs: dict | None = None) -> bool:
    return bool(value(expr, values, funcs))


def value(expr: str, values: dict, funcs: dict | None = None):
    """What the expression gives, not only whether it is true: `a && 'x' || b` gives 'x' or b, as on GitHub
    (a `run-name:`, F4)."""
    text = expr.strip()
    if text.startswith("${{") and text.endswith("}}"):
        text = text[3:-2]
    funcs = {"cancelled": False, "always": True, "success": True, "failure": False, **(funcs or {})}
    out, pos, names = [], 0, []
    while pos < len(text):
        if text[pos:].strip() == "":
            break
        m = _TOKEN.match(text, pos)
        if not m or m.end() == pos:
            raise ValueError(f"cannot read {text[pos:pos + 30]!r} in {expr!r}")
        pos = m.end()
        if m.group("str"):
            out.append(repr(m.group("str")[1:-1].replace("''", "'")))
        elif m.group("op"):
            out.append(_OPS[m.group("op")])
        elif m.group("call"):
            out.append(repr(bool(funcs[m.group("name")])))
        elif m.group("name") in _LITERALS:
            out.append(_LITERALS[m.group("name")])
        else:
            names.append(m.group("name"))
            out.append(f"_v[{len(names) - 1}]")
    resolved = [values.get(n) for n in names]
    # Only the workflow's own text, rebuilt from the tokens above, is evaluated.
    return eval("".join(out), {"__builtins__": {}}, {"_v": resolved})
