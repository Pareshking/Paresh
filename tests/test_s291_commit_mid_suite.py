"""S291: a commit made while the suite runs must not read as a pull to app.py.

7 Dec 2026: a local commit landed inside a `-n 4` run. app.py saw a new HEAD in the middle of an
app test, dropped every src module (its pull handling, `_umiya_served_revision` on `sys`), and the
later tests in that worker failed. tests/conftest.py now reads the revision once per process.
"""
from src.core import build_info
from src.core import memory
from tests import _served_revision as served


def test_the_attribute_named_is_the_one_app_reads():
    assert served.ATTR == memory._REVISION_ATTR


def test_every_test_reads_the_pinned_revision():
    assert getattr(build_info.deployed_revision, served.MARK, False)


def test_the_revision_does_not_move_when_head_does():
    heads = iter(["a" * 40, "b" * 40])
    pin = served.pinned(lambda base_dir=None: next(heads))
    served._first.clear()
    try:
        assert pin() == "a" * 40
        assert pin() == "a" * 40          # a commit since: still the first one
        assert memory.revision_changed(pin(), holder=type("Box", (), {})()) is False
    finally:
        served._first.clear()


def test_a_path_passed_in_is_still_read_from_disk():
    pin = served.pinned(lambda base_dir=None: f"read {base_dir}")
    assert pin("/some/checkout") == "read /some/checkout"


def test_pinning_twice_wraps_once():
    pin = served.pinned(lambda base_dir=None: "x")
    assert served.pinned(pin) is pin
