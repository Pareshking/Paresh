"""Cloudflare R2 archive adapter.

R2 is the durable archive, not an application cache. This module contains
only storage mechanics; it deliberately knows nothing about rankings,
universes, or source-specific data semantics.

The adapter supports:
- bucket-scoped S3 credentials from environment variables;
- immutable-by-default publication with PutObject If-None-Match;
- explicit overwrite for mutable convenience objects;
- head/get/list operations;
- upload verification by size and SHA-256;
- no credential logging.
"""

from __future__ import annotations

import hashlib
import os
import threading
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from collections.abc import Iterator

import boto3
import boto3.session
from botocore.config import Config as BotoConfig
from botocore.exceptions import ClientError

from .manifest import sha256_file as _sha256_file

# Counting R2 operations, for an audit (docs/archive/CALL_AND_STORAGE_AUDIT.md).
#
# Off unless R2_CALL_LOG is set in the environment, and it never changes a
# call: each adapter method adds one to a counter and then does exactly what
# it did before. Nothing in the repository sets the variable, so every
# scheduled job and the app run with the counter dark.
_CALL_LOG_ENV = "R2_CALL_LOG"
_CALLS: Counter[str] = Counter()


def megabytes(n: int) -> str:
    """A byte count in decimal megabytes, the unit Cloudflare bills R2 storage in (1 MB = 10**6 bytes, so
    1,000 MB = 1 GB of the 10 GB allowance): 1_500_000 -> "1.5 MB". One helper for every R2 report
    (S264 C12-011: the reports printed binary megabytes, n / 1024**2, beside decimal gigabytes)."""
    return f"{n / 10**6:,.1f} MB"


def _count(operation: str) -> None:
    if os.getenv(_CALL_LOG_ENV):
        _CALLS[operation] += 1


def call_counts() -> dict[str, int]:
    """How many of each operation have been counted since the last reset."""
    return dict(_CALLS)


def reset_call_counts() -> None:
    _CALLS.clear()


class R2ConfigurationError(RuntimeError):
    """Required R2 configuration is missing or invalid."""


class R2VerificationError(RuntimeError):
    """An uploaded object did not match the local source."""


class R2ImmutableObjectExists(RuntimeError):
    """An immutable archive key already exists."""


@dataclass(frozen=True)
class R2Config:
    account_id: str
    access_key_id: str
    secret_access_key: str
    endpoint: str
    bucket: str

    @classmethod
    def from_env(cls) -> R2Config:
        return cls.from_values({
            "account_id": os.getenv("R2_ACCOUNT_ID", ""),
            "access_key_id": os.getenv("R2_ACCESS_KEY_ID", ""),
            "secret_access_key": os.getenv("R2_SECRET_ACCESS_KEY", ""),
            "endpoint": os.getenv("R2_ENDPOINT", ""),
            "bucket": os.getenv("R2_BUCKET", ""),
        })

    @classmethod
    def from_values(cls, raw: dict[str, str]) -> R2Config:
        values = {k: str(raw.get(k) or "").strip() for k in
                  ("account_id", "access_key_id", "secret_access_key", "endpoint", "bucket")}
        values["endpoint"] = values["endpoint"].rstrip("/")
        missing = [name for name, value in values.items() if not value]
        if missing:
            raise R2ConfigurationError(
                "Missing R2 configuration: " + ", ".join(missing)
            )
        if not values["endpoint"].startswith("https://"):
            raise R2ConfigurationError("R2_ENDPOINT must use https://")
        if ".r2.cloudflarestorage.com" not in values["endpoint"]:
            raise R2ConfigurationError(
                "R2_ENDPOINT is not a Cloudflare R2 S3 endpoint"
            )
        return cls(**values)

    def redacted(self) -> dict[str, str]:
        """Safe diagnostic representation; never returns secret material."""
        return {
            "account_id": self.account_id,
            "access_key_id": self.access_key_id[:4] + "..." if self.access_key_id else "",
            "endpoint": self.endpoint,
            "bucket": self.bucket,
        }


# One boto3 session for the process, its clients made under a lock: boto3's sessions are not
# thread-safe, and every R2Archive used to build its client from boto3's DEFAULT session, so the
# app's script thread and its pool thread could build two at once on a cold start (S264 C01-028).
# The client says its own timeouts: 10 s to connect, not botocore's 60, with three attempts, so a
# page waiting on R2 waits at most about half a minute to connect before the fallback.
_SESSION_LOCK = threading.Lock()
_SESSION: list = []
CLIENT_CONFIG = BotoConfig(connect_timeout=10, read_timeout=60,
                           retries={"mode": "standard", "total_max_attempts": 3})


def _new_client(config: R2Config):
    with _SESSION_LOCK:
        if not _SESSION:
            _SESSION.append(boto3.session.Session())
        return _SESSION[0].client(
            "s3",
            endpoint_url=config.endpoint,
            aws_access_key_id=config.access_key_id,
            aws_secret_access_key=config.secret_access_key,
            region_name="auto",
            config=CLIENT_CONFIG,
        )


class R2Archive:
    """Small S3-compatible adapter for the canonical R2 archive."""

    def __init__(self, config: R2Config, client=None):
        self.config = config
        self.client = client or _new_client(config)

    def head(self, key: str) -> dict:
        _count("head_object")
        return self.client.head_object(Bucket=self.config.bucket, Key=_key(key))

    def exists(self, key: str) -> bool:
        try:
            self.head(key)
            return True
        except ClientError as exc:
            if _status(exc) == 404:
                return False
            raise

    def put_bytes(
        self,
        key: str,
        body: bytes,
        *,
        content_type: str | None = None,
        immutable: bool = True,
    ) -> dict:
        """Publish bytes; immutable publication cannot replace an existing key."""
        _count("put_object")
        params = {
            "Bucket": self.config.bucket,
            "Key": _key(key),
            "Body": body,
        }
        if content_type:
            params["ContentType"] = content_type
        if immutable:
            params["IfNoneMatch"] = "*"
        try:
            return self.client.put_object(**params)
        except ClientError as exc:
            if immutable and _status(exc) == 412:
                raise R2ImmutableObjectExists(
                    f"Immutable R2 object already exists: {key}"
                ) from exc
            raise

    def put_file(
        self,
        key: str,
        path: str | os.PathLike[str],
        *,
        content_type: str | None = None,
        immutable: bool = True,
        verify: bool = True,
    ) -> dict:
        _count("put_object")
        source = Path(path)
        if not source.is_file():
            raise FileNotFoundError(source)
        with source.open("rb") as fh:
            params = {
                "Bucket": self.config.bucket,
                "Key": _key(key),
                "Body": fh,
            }
            if content_type:
                params["ContentType"] = content_type
            if immutable:
                params["IfNoneMatch"] = "*"
            try:
                response = self.client.put_object(**params)
            except ClientError as exc:
                if immutable and _status(exc) == 412:
                    raise R2ImmutableObjectExists(
                        f"Immutable R2 object already exists: {key}"
                    ) from exc
                raise
        if verify:
            self.verify_file(key, source)
        return response

    def get_bytes(self, key: str) -> bytes:
        _count("get_object")
        response = self.client.get_object(Bucket=self.config.bucket, Key=_key(key))
        return response["Body"].read()

    def get_file(self, key: str, path: str | os.PathLike[str]) -> Path:
        _count("get_object")
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        response = self.client.get_object(Bucket=self.config.bucket, Key=_key(key))
        # Written beside the target and renamed, so a dropped stream leaves the old file, not half of a new one
        # (bse_daily.yml reads the store this way; S264 C01-031).
        part = target.with_name(target.name + ".part")
        try:
            with part.open("wb") as fh:
                for chunk in response["Body"].iter_chunks(chunk_size=1 << 20):
                    fh.write(chunk)
            os.replace(part, target)
        finally:
            part.unlink(missing_ok=True)
        return target

    def list_keys(self, prefix: str = "") -> Iterator[str]:
        _count("list_objects_v2")
        paginator = self.client.get_paginator("list_objects_v2")
        for page in paginator.paginate(
            Bucket=self.config.bucket, Prefix=_key(prefix) if prefix else ""
        ):
            for obj in page.get("Contents", []):
                yield str(obj["Key"])

    def list_prefixes(self, prefix: str = "") -> Iterator[str]:
        """The "folders" directly under ``prefix``, each ending in "/": one Delimiter="/" listing, a page per
        1,000 folders rather than one per 1,000 objects beneath them (S264 C01-029)."""
        _count("list_objects_v2")
        paginator = self.client.get_paginator("list_objects_v2")
        for page in paginator.paginate(
            Bucket=self.config.bucket, Prefix=_key(prefix) if prefix else "", Delimiter="/"
        ):
            for common in page.get("CommonPrefixes", []):
                yield str(common["Prefix"])

    def list_objects(self, prefix: str = "") -> Iterator[tuple[str, int]]:
        """(key, size in bytes) for every object under ``prefix``."""
        _count("list_objects_v2")
        paginator = self.client.get_paginator("list_objects_v2")
        for page in paginator.paginate(
            Bucket=self.config.bucket, Prefix=_key(prefix) if prefix else ""
        ):
            for obj in page.get("Contents", []):
                yield str(obj["Key"]), int(obj.get("Size", 0))

    def delete(self, key: str) -> None:
        _count("delete_object")
        self.client.delete_object(Bucket=self.config.bucket, Key=_key(key))

    def verify_file(self, key: str, source: str | os.PathLike[str]) -> None:
        path = Path(source)
        local_size = path.stat().st_size
        remote = self.head(key)
        remote_size = int(remote.get("ContentLength", -1))
        if remote_size != local_size:
            raise R2VerificationError(
                f"R2 size mismatch for {key}: local={local_size}, remote={remote_size}"
            )

        local_sha = _sha256_file(path)
        # Streamed: the ten-year price archive is verified on every daily
        # publish, and reading it whole doubled the runner's peak memory.
        _count("get_object")
        response = self.client.get_object(Bucket=self.config.bucket, Key=_key(key))
        digest = hashlib.sha256()
        for chunk in response["Body"].iter_chunks(chunk_size=1 << 20):
            digest.update(chunk)
        remote_sha = digest.hexdigest()
        if local_sha != remote_sha:
            raise R2VerificationError(
                f"R2 SHA-256 mismatch for {key}: local={local_sha}, remote={remote_sha}"
            )


def _key(value: str) -> str:
    key = str(value).strip().lstrip("/")
    if not key or "\x00" in key:
        raise ValueError("R2 object key must be non-empty and contain no NUL")
    return key


def _status(exc: ClientError) -> int | None:
    try:
        return int(exc.response.get("ResponseMetadata", {}).get("HTTPStatusCode"))
    except (TypeError, ValueError):
        return None


