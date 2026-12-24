"""The price sites that asked not to be named are not named in this public repository.

Owner, 2 Oct 2026: one source is "SS" everywhere; 24 Dec 2026: another is "source B" everywhere, its address only in a
GitHub secret. Their names are held here as fingerprints (SHA-256 of the lower-case word), so this file does not name them
either. A failure prints where the word stands, not the word.
"""
import hashlib
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UNNAMED = {
    "ca486b4e87856731b55b96d74d581e4cf60a626bd0dc82185e95edbe5c9ecdb5",
    "047f07087471aaa5345ac2ec6fc1255987538dff0f8d302e1c4715670d32224f",
    "6fb774b74c8d7078f6a7d7560bb34cd54bdf2bcfd4f601a3af7fdb8562d136c1",
}
WORD = re.compile(rb"[a-z]{6,13}")


def named_in(body: bytes) -> bool:
    return any(hashlib.sha256(w).hexdigest() in UNNAMED for w in set(WORD.findall(body.lower())))


def test_no_tracked_file_names_them():
    """Every text file git tracks and every file name (a NUL byte in the first 8 KB is a binary file, left out; S264 T04-010)."""
    tracked = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, check=True).stdout
    names = [n for n in tracked.decode("utf-8").split("\0") if n]
    assert len(names) > 1000, len(names)
    hits = [n for n in names if named_in(n.encode())]
    for name in names:
        path = ROOT / name
        if not path.is_file():
            continue                                # deleted in the working tree, not yet committed
        body = path.read_bytes()
        if b"\0" not in body[:8192] and named_in(body):
            hits.append(name)
    assert hits == []


def test_the_check_finds_a_word_inside_an_address_or_a_file_name():
    word = b"examplesite"
    UNNAMED.add(hashlib.sha256(word).hexdigest())
    try:
        assert named_in(b"https://www.ExampleSite.com/x") and named_in(b"ref_examplesite_close.parquet")
        assert not named_in(b"another site")
    finally:
        UNNAMED.discard(hashlib.sha256(word).hexdigest())
