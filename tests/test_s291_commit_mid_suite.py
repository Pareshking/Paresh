"""S291: a commit made while the suite runs must not read as a pull to app.py.

7 Dec 2026: a local commit at 04:00:53 landed inside a 03:59:44-04:01:35 run. The next test in one
worker that ran app.py saw a new HEAD, dropped every src module (app.py's pull handling, kept on
`sys` as `_umiya_served_revision`), and 12 later tests in that worker failed. tests/conftest.py
now sets that revision to the checked-out one before each test.
"""
import sys

from src.core import build_info
from src.core import memory
from tests import _served_revision as served


def test_the_attribute_conftest_resets_is_the_one_app_reads():
    assert served.ATTR == memory._REVISION_ATTR


def test_each_test_starts_on_the_checked_out_revision():
    seen = getattr(sys, memory._REVISION_ATTR, None)
    assert seen is None or seen == build_info.deployed_revision()


def test_a_revision_left_from_before_a_commit_is_brought_to_head(monkeypatch):
    monkeypatch.setattr(sys, memory._REVISION_ATTR, "0" * 40, raising=False)
    served.sync_served_revision()
    head = build_info.deployed_revision()
    assert getattr(sys, memory._REVISION_ATTR) == head
    assert memory.revision_changed(head) is False        # so app.py drops nothing


def test_a_process_that_never_ran_the_app_is_left_alone(monkeypatch):
    monkeypatch.delattr(sys, memory._REVISION_ATTR, raising=False)
    served.sync_served_revision()
    assert getattr(sys, memory._REVISION_ATTR, None) is None
