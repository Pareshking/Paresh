"""S198's measurement downloads each month-end's market caps from R2 once (C12-029).

With --pack, main() measures the lists twice (the second pass only re-applies the
renames the price build found), and each pass read every month-end again.
"""
from __future__ import annotations

from datetime import date

import pandas as pd

import src.storage.r2 as r2
import src.storage.reader as reader
from scripts import s198_measure as sm


class _Reader:
    def __init__(self, archive):
        self.resolved: list[str] = []
        self.downloads = 0

    def resolve_current(self, dataset, as_of=None):
        self.resolved.append(as_of)
        return {"dataset": dataset, "as_of": as_of}

    def read_parquet(self, manifest):
        self.downloads += 1
        return pd.DataFrame({"symbol": ["AAA"], "series": ["EQ"], "mcap": [1.0e10], "as_of": [manifest["as_of"]]})


def test_each_month_end_is_downloaded_once(monkeypatch):
    monkeypatch.setattr(r2.R2Config, "from_env", classmethod(lambda cls: None))
    monkeypatch.setattr(r2, "R2Archive", lambda config: object())
    monkeypatch.setattr(reader, "R2DatasetReader", _Reader)
    source = sm.R2Caps()
    days = [date(2026, 9, 30), date(2026, 10, 30)]

    first = [source.read(d) for d in days]
    first[0].loc[0, "mcap"] = 0.0          # a caller changing its copy
    second = [source.read(d) for d in days]

    assert source.reader.downloads == 2
    assert source.reader.resolved == ["2026-09-30", "2026-10-30"]
    assert second[0].loc[0, "mcap"] == 1.0e10
    assert list(second[1]["as_of"]) == ["2026-10-30"]
