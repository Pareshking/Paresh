"""A stub S3 client for tests that drive the real R2Archive (S264 T03-006).

tests/test_r2_publish_call_budget.py and tests/test_r2_call_counter.py each typed one, with drift (one answered a
missing key with S3's 404 and a repeated create with 412, the other could delete and list). This one does all of it,
so the calls a test counts are the calls boto3 would have made.
"""
from __future__ import annotations

import io

import pytest
from botocore.exceptions import ClientError

from src.storage import r2 as r2_mod
from src.storage.r2 import R2Archive, R2Config


class Body(io.BytesIO):
    """An object's body, read in chunks as botocore's StreamingBody is."""

    def iter_chunks(self, chunk_size: int = 1 << 20):
        while chunk := self.read(chunk_size):
            yield chunk


def _error(code: str, operation: str) -> ClientError:
    return ClientError({"Error": {"Code": code}, "ResponseMetadata": {"HTTPStatusCode": int(code)}}, operation)


class Client:
    """Records every operation the adapter asks for; with `corrupt`, flips the last byte of a parquet upload."""

    def __init__(self, *, corrupt: bool = False) -> None:
        self.ops: list[tuple[str, str]] = []
        self.store: dict[str, bytes] = {}
        self.corrupt = corrupt

    def put_object(self, Bucket, Key, Body=None, **kw):  # noqa: N803
        self.ops.append(("put_object", Key))
        body = Body.read() if hasattr(Body, "read") else Body
        if self.corrupt and Key.endswith(".parquet"):
            body = body[:-1] + bytes([body[-1] ^ 0xFF])
        if kw.get("IfNoneMatch") == "*" and Key in self.store:
            raise _error("412", "PutObject")
        self.store[Key] = body
        return {}

    def head_object(self, Bucket, Key):  # noqa: N803
        self.ops.append(("head_object", Key))
        if Key not in self.store:
            raise _error("404", "HeadObject")
        return {"ContentLength": len(self.store[Key])}

    def get_object(self, Bucket, Key):  # noqa: N803
        self.ops.append(("get_object", Key))
        if Key not in self.store:
            raise _error("404", "GetObject")
        return {"Body": Body(self.store[Key])}

    def delete_object(self, Bucket, Key):  # noqa: N803
        self.ops.append(("delete_object", Key))
        self.store.pop(Key, None)

    def get_paginator(self, name):
        client = self

        class _Paginator:
            def paginate(self, **kw):
                prefix, delimiter = kw.get("Prefix", ""), kw.get("Delimiter")
                client.ops.append(("list_objects_v2", prefix))
                keys = sorted(k for k in client.store if k.startswith(prefix))
                # S3's delimiter listing: a key with the delimiter past the prefix is folded into its folder
                # (CommonPrefixes); only the others are listed as objects. r13's list_prefixes reads the folders.
                folded = {k for k in keys if delimiter and delimiter in k[len(prefix):]}
                page = {"Contents": [{"Key": k, "Size": len(client.store[k])} for k in keys if k not in folded]}
                if delimiter:
                    folders = sorted({prefix + k[len(prefix):].split(delimiter)[0] + delimiter for k in folded})
                    page["CommonPrefixes"] = [{"Prefix": f} for f in folders]
                return [page]

        return _Paginator()


def archive(client: Client) -> R2Archive:
    """The real adapter over `client`, with made-up credentials (nothing leaves the process)."""
    config = R2Config.from_values({
        "account_id": "acct",
        "access_key_id": "key",
        "secret_access_key": "secret",
        "endpoint": "https://acct.r2.cloudflarestorage.com",
        "bucket": "bucket",
    })
    return R2Archive(config, client=client)


@pytest.fixture(autouse=True)
def clean_counter():
    """The adapter's call counter starts and ends each test at zero (import it into a test module to use it)."""
    r2_mod.reset_call_counts()
    yield
    r2_mod.reset_call_counts()
