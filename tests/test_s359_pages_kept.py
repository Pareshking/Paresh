"""The company pages of one read come back from R2's file as they were (S359)."""
import filecmp
import json

from scripts import screener_pages_keep as keep
from src.storage.publish import describe_parquet


def test_pages_come_back_as_they_were(tmp_path):
    cache, back = tmp_path / "pages", tmp_path / "back"
    cache.mkdir()
    (cache / "AAA__consolidated.html").write_bytes("<p>₹ 1,200\r\nline</p>\n".encode())
    (cache / "AAA__standalone.html").write_bytes(b"<p>alone</p>")
    (cache / "M&M__consolidated.html").write_bytes(b"<p>and</p>")
    said = {"AAA": {"status": 200, "read": "2027-01-01", "consolidated_url": "u"}, "GONE": {"status": 404, "read": "2027-01-01"},
            "M&M": {"status": 200, "read": "2027-01-01"}}
    (cache / "manifest.json").write_text(json.dumps(said))
    out = tmp_path / "pages.parquet"
    assert keep.main(["pack", "--cache", str(cache), "--out", str(out)]) == 0
    assert keep.main(["unpack", "--file", str(out), "--cache", str(back)]) == 0
    names = sorted(p.name for p in cache.glob("*.html"))
    assert sorted(p.name for p in back.glob("*.html")) == names and filecmp.cmpfiles(cache, back, names, shallow=False)[0] == names
    assert json.loads((back / "manifest.json").read_text()) == said
    told = describe_parquet(out)            # what scripts/r2_publish.py needs of a file: its date
    assert told["as_of"] == "2027-01-01" and told["symbol_count"] == 3


def test_nothing_read_is_nothing_kept(tmp_path):
    (tmp_path / "manifest.json").write_text("{}")
    assert keep.pack(str(tmp_path), str(tmp_path / "x.parquet")) == 1 and not (tmp_path / "x.parquet").exists()
