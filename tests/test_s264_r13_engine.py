"""S264 round 13, the engine and storage findings fixed after the freeze: the 10-month reading ranked among
readings of its own kind (C05-019), size leadership read on the same dates on both sides (C05-028), and the
current pointer found without listing every key of a dataset (C01-029)."""

from __future__ import annotations

import json

import numpy as np
import pandas as pd
import pytest

from src.engine import market_questions as mq
from src.engine import peer_index as pi
from src.storage.manifest import sha256_bytes
from src.storage.r2 import R2Archive, R2Config
from src.storage.reader import R2DatasetReader


def _walk(start="2014-01-01", end="2017-06-15", seed=7) -> pd.Series:
    idx = pd.bdate_range(start, end)
    r = np.random.default_rng(seed).normal(0.0004, 0.011, len(idx))
    return pd.Series(1000 * np.exp(np.cumsum(r)), index=idx)


# ── C05-019 ──────────────────────────────────────────────────────────────────

def test_the_ten_month_reading_is_ranked_among_daily_readings_of_the_same_rule():
    """Today's reading counts the month in progress at today's close (`ten_month_today`), so the history it
    is ranked in is that reading at every session, not the month-end readings alone."""
    close = _walk()
    a = mq.trend_answer(close, None, None)
    m = next(x for x in a.measures if "10-month" in x.name)
    hist = m.series
    assert len(hist) > 200                              # sessions, not ~33 month-ends
    for t in list(hist.index[::97]) + [hist.index[-1]]:
        assert hist.loc[t] == pytest.approx(mq.ten_month_today(close, t), abs=1e-9)
    # Strictly below, ties for neither side (S264 C09-028, owner 4 Dec 2026: "One rule: strictly higher").
    assert m.history[4] == pytest.approx(float((hist < m.now).mean() * 100))
    # A month's last session reads that month-end's reading.
    me = mq._ten_month_series(close)
    last_sessions = close.groupby(close.index.to_period("M")).apply(lambda s: s.index[-1])
    for p, t in list(last_sessions.items())[10:14]:
        assert hist.loc[t] == pytest.approx(me.loc[p.to_timestamp(how="end").normalize()], abs=1e-9)


# ── C05-028 ──────────────────────────────────────────────────────────────────

def test_size_gap_reads_both_sides_on_the_index_s_own_dates():
    """An index file a week behind the prices: the gap is read over the index's window, both sides, as
    `_rel` reads its rows, not the market to today against the index to its last close."""
    idx = pd.bdate_range("2026-01-01", "2026-07-31")
    market = pd.Series(np.linspace(1.0, 1.5, len(idx)), index=idx)
    index_close = pd.Series(np.linspace(100.0, 120.0, len(idx)), index=idx).loc[:"2026-07-24"]
    start, end = pd.Timestamp("2026-04-30"), pd.Timestamp("2026-07-31")
    t1 = index_close.index[-1]                                         # 24 Jul
    want = (market.loc[t1] / market.loc[start] - 1 - (index_close.loc[t1] / index_close.loc[start] - 1)) * 100
    assert pi.size_gap(market, index_close, start, end) == pytest.approx(want)
    # The market's reading must sit within four days of the index's: none that close, no figure.
    assert pi.size_gap(market.loc[:"2026-07-17"], index_close, start, end) is None
    # Every session on both sides: the same figure as before.
    full = pd.Series(np.linspace(100.0, 120.0, len(idx)), index=idx)
    same = (pi.window_return(market, start, end) - pi.window_return(full, start, end)) * 100
    assert pi.size_gap(market, full, start, end) == pytest.approx(same)


# ── C01-029 ──────────────────────────────────────────────────────────────────

_CFG = R2Config.from_values({"account_id": "acct", "access_key_id": "key", "secret_access_key": "secret",
                             "endpoint": "https://acct.r2.cloudflarestorage.com", "bucket": "bucket"})


def _objects(dataset: str, days: list[str], pointer_on: set[str]) -> dict[str, bytes]:
    out: dict[str, bytes] = {}
    for day in days:
        body = f"body {day}".encode()
        sha = sha256_bytes(body)
        obj = f"archive/data/{dataset}/{day}/revisions/{sha}/x.parquet"
        man = f"archive/manifests/{dataset}/{day}/revisions/{sha}.json"
        out[obj] = body
        out[man] = json.dumps({"dataset": dataset, "as_of": day, "schema_version": 1, "sha256": sha,
                               "revision_sha256": sha, "size_bytes": len(body), "object_key": obj,
                               "created_at": f"{day}T00:00:00Z" if len(day) == 10 else f"{day}-01T00:00:00Z"}).encode()
        if day in pointer_on:
            out[f"archive/manifests/{dataset}/{day}/current.json"] = json.dumps(
                {"dataset": dataset, "as_of": day, "revision_sha256": sha, "object_key": obj,
                 "manifest_key": man}).encode()
    return out


class _Client:
    """An S3 client over a dict that answers Delimiter listings as S3 does, and records each listing."""

    def __init__(self, store: dict[str, bytes]) -> None:
        self.store, self.listings = store, []

    def head_object(self, Bucket, Key):  # noqa: N803
        if Key not in self.store:
            from botocore.exceptions import ClientError
            raise ClientError({"Error": {"Code": "404"}, "ResponseMetadata": {"HTTPStatusCode": 404}}, "HeadObject")
        return {"ContentLength": len(self.store[Key])}

    def get_object(self, Bucket, Key):  # noqa: N803
        import io
        return {"Body": io.BytesIO(self.store[Key])}

    def get_paginator(self, _name):
        client = self

        class _Pages:
            def paginate(self, Bucket, Prefix="", Delimiter=None):  # noqa: N803
                client.listings.append((Prefix, Delimiter))
                keys = sorted(k for k in client.store if k.startswith(Prefix))
                if Delimiter is None:
                    return [{"Contents": [{"Key": k, "Size": len(client.store[k])} for k in keys]}]
                folders = sorted({Prefix + k[len(Prefix):].split(Delimiter)[0] + Delimiter
                                  for k in keys if Delimiter in k[len(Prefix):]})
                return [{"CommonPrefixes": [{"Prefix": f} for f in folders],
                         "Contents": [{"Key": k} for k in keys if Delimiter not in k[len(Prefix):]]}]

        return _Pages()


def test_the_current_pointer_is_found_from_the_date_folders_not_every_key():
    ds = "trading_sessions/observed"
    store = _objects(ds, ["2026-11-27", "2026-11-30", "2026-12-01"], pointer_on={"2026-11-27", "2026-11-30"})
    store.update(_objects(f"{ds}/raw", ["2026-12-02"], pointer_on={"2026-12-02"}))   # a sub-dataset
    client = _Client(store)
    ref = R2DatasetReader(R2Archive(_CFG, client=client)).resolve_current(ds)
    # 1 Dec has revisions but no pointer yet: the newest pointer is 30 Nov's, as the full listing found.
    assert ref.as_of == "2026-11-30" and ref.dataset == ds
    # One listing, of the folders directly under the dataset; no listing of the keys beneath them.
    assert client.listings == [(f"archive/manifests/{ds}/", "/")]


def test_a_month_folder_orders_as_its_pointer_key_did():
    """The full listing sorted pointer keys: "2026-11/current.json" after "2026-11-30/current.json". The
    folder listing keeps that order, so which pointer is current does not move."""
    ds = "record/freezes/v1"
    client = _Client(_objects(ds, ["2026-10", "2026-11", "2026-11-30"], pointer_on={"2026-10", "2026-11", "2026-11-30"}))
    assert R2DatasetReader(R2Archive(_CFG, client=client)).resolve_current(ds).as_of == "2026-11"
