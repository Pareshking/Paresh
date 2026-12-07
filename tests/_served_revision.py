"""The revision app.py last ran on, kept current through a suite run (S291; tests/conftest.py)."""
import sys

ATTR = "_umiya_served_revision"   # src/core/memory._REVISION_ATTR


def sync_served_revision() -> None:
    """Set the revision app.py last ran on to the one checked out now, if app.py has run here."""
    if getattr(sys, ATTR, None) is not None:
        from src.core import build_info

        setattr(sys, ATTR, build_info.deployed_revision())
