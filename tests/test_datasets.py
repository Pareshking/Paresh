"""The registry of files the pages read is complete and true to the workflows (S248)."""
from pathlib import Path

import pandas as pd
import yaml

from src.core import datasets as ds
from src.loaders.app_pack import FILES

ROOT = Path(__file__).resolve().parents[1]
WF = ROOT / ".github" / "workflows"


def _on(path: Path) -> dict:
    wf = yaml.safe_load(path.read_text(encoding="utf-8"))
    return wf.get(True) or wf.get("on") or {}


def test_every_file_the_pages_read_is_registered():
    missing = [f for f in FILES if f not in ds.BY_FILE]
    assert not missing, f"add these to src/core/datasets.py (their date, rule and writer): {missing}"
    assert len(ds.BY_FILE) == len(ds.DATASETS), "a file is registered twice"


def test_each_writer_exists_and_names_the_file_or_its_script():
    for d in ds.DATASETS:
        for writer in (d.writer, *d.extra):
            path = WF / writer
            assert path.is_file(), f"{d.file}: no workflow {writer}"
            text = path.read_text(encoding="utf-8")
            names = Path(d.file).name in text or (d.script and Path(d.script).name in text)
            assert names, f"{d.file}: {writer} names neither the file nor {d.script or 'a script'}"
        if d.script:
            assert (ROOT / d.script).is_file(), f"{d.file}: no script {d.script}"
        assert d.kind in (ds.DAILY, ds.MONTHLY, ds.WEEKLY, ds.REFERENCE)
        assert (d.kind == ds.REFERENCE) == (d.how == ""), f"{d.file}: only reference lists are undated"
        assert d.writer in ds.WRITERS, f"{d.file}: {d.writer} needs a line in WRITERS (may the catch-up start it?)"


def test_dispatchable_writers_can_be_dispatched_and_the_chain_is_real():
    for name, w in ds.WRITERS.items():
        on = _on(WF / name)
        if w.dispatch:
            assert "workflow_dispatch" in on, f"{name} is marked dispatchable but has no workflow_dispatch"
        else:
            assert w.why, f"{name}: say why the catch-up may not start it"
        for nxt in w.then:
            wr = _on(WF / nxt).get("workflow_run") or {}
            upstream = yaml.safe_load((WF / name).read_text(encoding="utf-8"))["name"]
            assert upstream in (wr.get("workflows") or []), f"{nxt} does not run after {name}"


def test_never_started_by_the_catch_up():
    # Agreed with the other session, 1 Dec 2026: the record, the book, and the long file's manual build.
    for name in ("monthly_track_record.yml", "screener_sync.yml"):
        assert not ds.WRITERS[name].dispatch
    # The long file only as a nightly build (#741): it publishes nothing while held and never lifts the hold.
    assert ds.WRITERS["nse_long_prices.yml"].inputs == (("nightly", "yes"),)
    on = _on(WF / "nse_long_prices.yml")
    assert "nightly" in on["workflow_dispatch"]["inputs"]
    assert "inputs.nightly == 'yes'" in (WF / "nse_long_prices.yml").read_text(encoding="utf-8")
    for name in ds.WRITERS:
        assert not name.startswith("r2"), name
        assert name not in ("weekly_full_sync.yml", "nse-index-membership-rebuild.yml"), name


def test_dated_files_read_in_git():
    # Every dated file in the checkout gives a date: a reader that silently returns None would hide a stale file.
    for d in ds.DATASETS:
        if d.kind == ds.REFERENCE or not d.in_git:
            continue
        last = ds.read_date(str(ROOT / d.file), d.how)
        assert last is not None and last >= pd.Timestamp("2026-08-01"), f"{d.file} ({d.how}): {last}"


def test_read_date_forms(tmp_path):
    (tmp_path / "a.json").write_text('{"days": ["2026-11-27", "2026-11-30"], "m": {"2026-10-30": 1, "2026-11-30": 2}, '
                                     '"through": "2026-10", "empty": []}')
    assert ds.read_date(str(tmp_path / "a.json"), "days") == pd.Timestamp("2026-11-30")
    assert ds.read_date(str(tmp_path / "a.json"), "m") == pd.Timestamp("2026-11-30")
    assert ds.read_date(str(tmp_path / "a.json"), "through") == pd.Timestamp("2026-10-01")
    assert ds.read_date(str(tmp_path / "a.json"), "empty") is None
    assert ds.read_date(str(tmp_path / "a.json"), "absent") is None
    pd.DataFrame({"Symbol": ["A", "B"], "AsOf": ["2026-11-27", "2026-11-30"]}).to_csv(tmp_path / "c.csv", index=False)
    assert ds.read_date(str(tmp_path / "c.csv"), "AsOf") == pd.Timestamp("2026-11-30")
    assert ds.read_date(str(tmp_path / "missing.csv"), "date") is None


def test_the_page_rows_are_the_registry_rows():
    from src.ui.views.config_view import FILE_RULES
    page = [d for d in ds.DATASETS if d.page]
    assert [r[0] for r in FILE_RULES] == [d.name for d in page]
    # The S164 table's 11, and the 15 dated files the owner added on 1 Dec 2026 ("Yes, add the ... files to the
    # Configuration table"): a row added or dropped is the owner's decision.
    assert len(FILE_RULES) == 26
    assert [d.name for d in page[:11]][:2] == ["Nifty 500 and Nifty 50", "NSE indices"]
    assert all(d.readers and d.why for d in page), [d.file for d in page if not (d.readers and d.why)]
