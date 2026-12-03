"""S264 T03-006: one stub S3 client for the tests that drive the real R2Archive (tests/_r2_stub.py).

The call-budget and call-counter files each typed their own, with drift. A copy coming back, or the stub losing the
answers the budget tests depend on (404 for a missing key, 412 for a repeated create), fails here.
"""
from __future__ import annotations

import ast
import io
from pathlib import Path

import pytest
from botocore.exceptions import ClientError

from tests import _r2_stub as stub

TESTS = Path(__file__).resolve().parent


def test_no_test_file_types_its_own_s3_client():
    homes = []
    for path in sorted(TESTS.glob("test_*.py")):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.ClassDef) and {"put_object", "get_object"} <= {
                    f.name for f in node.body if isinstance(f, ast.FunctionDef)}:
                homes.append(f"{path.name}:{node.name}")
    assert not homes, homes
    for name in ("test_r2_publish_call_budget.py", "test_r2_call_counter.py"):
        text = (TESTS / name).read_text(encoding="utf-8")
        assert "from tests import _r2_stub as stub" in text and "clean_counter" in text, name


def test_the_stub_answers_as_s3_does():
    client = stub.Client()
    client.put_object(Bucket="b", Key="a.txt", Body=io.BytesIO(b"one"))
    assert client.head_object(Bucket="b", Key="a.txt") == {"ContentLength": 3}
    assert b"".join(client.get_object(Bucket="b", Key="a.txt")["Body"].iter_chunks(2)) == b"one"
    for call in (client.head_object, client.get_object):
        with pytest.raises(ClientError) as missing:
            call(Bucket="b", Key="none")
        assert missing.value.response["ResponseMetadata"]["HTTPStatusCode"] == 404
    with pytest.raises(ClientError) as taken:
        client.put_object(Bucket="b", Key="a.txt", Body=b"two", IfNoneMatch="*")
    assert taken.value.response["ResponseMetadata"]["HTTPStatusCode"] == 412
    pages = client.get_paginator("list_objects_v2").paginate(Bucket="b", Prefix="a")
    assert pages == [{"Contents": [{"Key": "a.txt", "Size": 3}]}]
    client.delete_object(Bucket="b", Key="a.txt")
    assert client.store == {} and [op for op, _ in client.ops] == [
        "put_object", "head_object", "get_object", "head_object", "get_object", "put_object", "list_objects_v2",
        "delete_object"]


def test_a_corrupting_stub_flips_only_a_parquet_upload():
    client = stub.Client(corrupt=True)
    client.put_object(Bucket="b", Key="x.parquet", Body=b"\x00\x01")
    client.put_object(Bucket="b", Key="x.json", Body=b"\x00\x01")
    assert client.store == {"x.parquet": b"\x00\xfe", "x.json": b"\x00\x01"}
