"""What the S264 dead-code round (2 Dec 2026) changed rather than removed: the behaviours kept are pinned here."""
import pytest

from src.storage.manifest import build_manifest
from src.storage.r2 import R2Archive, R2Config

CFG = R2Config(account_id="a", access_key_id="k", secret_access_key="s", endpoint="https://example.invalid", bucket="b")


class _Body:
    def __init__(self, chunks, fail_after=None):
        self.chunks, self.fail_after = chunks, fail_after

    def iter_chunks(self, chunk_size):
        for i, c in enumerate(self.chunks):
            if self.fail_after is not None and i >= self.fail_after:
                raise ConnectionError("stream dropped")
            yield c


class _Client:
    def __init__(self, body):
        self.body = body

    def get_object(self, Bucket, Key):
        return {"Body": self.body}


def test_get_file_writes_the_whole_object(tmp_path):
    target = tmp_path / "store.parquet"
    R2Archive(CFG, client=_Client(_Body([b"new ", b"bytes"]))).get_file("prices/x", target)
    assert target.read_bytes() == b"new bytes"
    assert not (tmp_path / "store.parquet.part").exists()


def test_a_dropped_stream_leaves_the_old_file_not_half_a_new_one(tmp_path):
    """bse_daily.yml reads its store with get_file; a cut download must not truncate it (C01-031)."""
    target = tmp_path / "store.parquet"
    target.write_bytes(b"old file")
    with pytest.raises(ConnectionError):
        R2Archive(CFG, client=_Client(_Body([b"half", b"rest"], fail_after=1))).get_file("prices/x", target)
    assert target.read_bytes() == b"old file"
    assert not (tmp_path / "store.parquet.part").exists()


def test_a_manifest_extra_cannot_replace_the_integrity_fields(tmp_path):
    f = tmp_path / "a.parquet"
    f.write_bytes(b"x")
    kw = dict(dataset="d", as_of="2026-12-01", source="s", pipeline_version="1")
    assert build_manifest(f, **kw, extra={"note": "kept"})["note"] == "kept"
    with pytest.raises(ValueError, match="sha256"):
        build_manifest(f, **kw, extra={"sha256": "0" * 64})


def test_the_backtest_and_the_guide_read_one_volatility_window():
    """PortfolioOptimizer went (C05-031); its 63-session window is one constant both readers import."""
    import src.engine.backtester as bt
    import src.engine.portfolio as pf
    assert bt.INV_VOL_WINDOW is pf.INV_VOL_WINDOW == 63
    assert bt.inverse_volatility is pf.inverse_volatility
    assert not hasattr(pf, "PortfolioOptimizer")
