"""The history collected by hand reaches R2 whole, and nothing there deletes it (S331, S335)."""
from pathlib import Path

import pandas as pd
import pytest
import yaml

from scripts import history_archive as ha
from scripts import r2_retention

ROOT = Path(__file__).resolve().parents[1]
CSV = (b"\xef\xbb\xbfDate,Open Price,High Price,Low Price,Close Price,WAP,No.of Shares,No. of Trades,Total Turnover (Rs.),"
       b"Deliverable Quantity,% Deli. Qty to Traded Qty,Spread High-Low,Spread Close-Open\n"
       b"2-January-1998,10,11,9,10.5,10,100,3,1000,,,2,0.5,\n1-January-1998,9,10,9,10,10,50,1,500,20,40,1,1,\n")


def test_every_code_is_in_one_part():
    codes = pd.read_csv(ha.CODES, dtype={"code": str})
    parts = pd.concat([ha.part(codes, n, 3) for n in (1, 2, 3)])
    assert sorted(parts.code) == sorted(codes.code) and codes.code.is_unique and codes.rows.sum() > 5_200_000


def test_bses_table_is_read_as_rows_in_date_order():
    t = ha.table(CSV, "500002", "ABB")
    assert list(t.date.dt.day) == [1, 2] and list(t.close) == [10, 10.5] and list(t.volume) == [50, 100]
    assert t.delivered.iloc[0] == 20 and pd.isna(t.delivered.iloc[1])


def test_a_short_part_is_not_written(monkeypatch, tmp_path):
    codes = tmp_path / "codes.csv"
    codes.write_text("code,company,rows\n500002,ABB,2\n500003,X,500\n", encoding="utf-8")
    monkeypatch.setattr(ha, "CODES", codes)
    monkeypatch.setattr(ha.bse_api, "fetch", lambda s, kind, **k: CSV if kind == "prices" else b'{"Table2": [{"purpose": "Dividend"}]}')
    with pytest.raises(SystemExit, match="fewer rows"):
        ha.bse(tmp_path, 1, 1)
    files = ha.bse(tmp_path, 1, 2)
    assert len(pd.read_parquet(files[0][0])) == 2 and len(pd.read_parquet(files[1][0])) == 1


def test_it_is_kept_where_nothing_is_deleted_and_by_day(tmp_path):
    for d in ("bse_history_1", "bse_actions_1", "share_count_documents", "share_readings"):
        assert r2_retention._protected(f"reference/{d}")
    assert ha.readings(tmp_path)[0][1] == "reference/share_readings"
    job = yaml.safe_load((ROOT / ".github" / "workflows" / "history_archive.yml").read_text(encoding="utf-8"))
    assert "schedule" not in job[True] and job[True]["push"]["branches"] == ["main"] and job["permissions"] == {"contents": "read"}
    assert job["jobs"]["archive"]["strategy"]["max-parallel"] == 1       # BSE is never asked by two machines at once
    assert "Asia/Kolkata" in job["jobs"]["archive"]["steps"][0]["run"]


def test_a_zip_too_large_for_r2_is_not_written(monkeypatch, tmp_path):
    class Answer:
        ok, status_code, content = True, 200, b"x" * 100
    docs = tmp_path / "d.csv"
    docs.write_text("company,document\nA,https://a.in/a.pdf\n", encoding="utf-8")
    monkeypatch.setattr(ha, "DOCUMENTS", docs)
    monkeypatch.setattr(ha.time, "sleep", lambda s: None)
    monkeypatch.setattr(ha.requests.Session, "get", lambda *a, **k: Answer())
    assert ha.documents(tmp_path)[0][1] == "reference/share_count_documents"
    monkeypatch.setattr(ha, "DOCUMENTS_MOST", 10)
    with pytest.raises(SystemExit, match="more than R2"):
        ha.documents(tmp_path)
