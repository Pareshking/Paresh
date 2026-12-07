"""One revision for the whole suite run, as app.py sees it (S291; tests/conftest.py).

app.py keeps on `sys` the revision it last ran on (src/core/memory._REVISION_ATTR) and, when
`build_info.deployed_revision()` reads another, drops every src module as on a Streamlit Cloud pull.
A commit made while the suite runs moved HEAD under the app tests, and the tests after them patched
modules the code no longer used (7 Dec 2026: 12 then 13 failures in one -n 4 worker). Tests read
the revision once per process; a path passed in is still read from disk.
"""
ATTR = "_umiya_served_revision"   # src/core/memory._REVISION_ATTR
MARK = "_s291_pinned"

_first: dict[str, str | None] = {}


def pinned(real):
    """deployed_revision() as it read at its first call in this process; real(base_dir) for a path."""
    if getattr(real, MARK, False):
        return real

    def deployed_revision(base_dir: str | None = None) -> str | None:
        if base_dir is not None:
            return real(base_dir)
        if "head" not in _first:
            _first["head"] = real()
        return _first["head"]

    setattr(deployed_revision, MARK, True)
    deployed_revision.__wrapped__ = real
    return deployed_revision


def pin(monkeypatch) -> None:
    from src.core import build_info

    monkeypatch.setattr(build_info, "deployed_revision", pinned(build_info.deployed_revision))
