"""Run a list of check commands a few at a time (S313): the browser checks of v1-full-validation.

    python scripts/run_checks.py --jobs 3 <<CHECKS
    node scripts/layout_audit.mjs http://localhost:8501/actions 412,1400
    ...
    CHECKS

One command per line; blank lines and lines starting with # are skipped. Commands start in the order written, so put
the slowest first. Each command's output is printed whole when it ends, with its seconds, so two checks never mix
their lines. Every command runs even after one has failed, and the exit code is 1 if any failed: one CI run shows
every fault. A command that needs another's output (the glossary audit reads the number audit's saved pages) belongs
after this call, not in it. An empty list is an error, so a broken here-document cannot pass.
"""

from __future__ import annotations

import argparse
import shlex
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

_PRINT = threading.Lock()


def parse(text: str) -> list[list[str]]:
    lines = (line.strip() for line in text.replace("\\\n", " ").splitlines())
    return [shlex.split(line) for line in lines if line and not line.startswith("#")]


def run_one(words: list[str]) -> tuple[list[str], int, float]:
    began = time.monotonic()
    try:
        done = subprocess.run(words, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              text=True, errors="replace")
        code, output = done.returncode, done.stdout
    except OSError as exc:
        code, output = 127, f"{exc}\n"
    seconds = time.monotonic() - began
    with _PRINT:
        print(f"=== {'ok' if code == 0 else f'FAILED (exit {code})'} in {seconds:.0f} s: {shlex.join(words)}")
        print(output.rstrip("\n"), flush=True)
    return words, code, seconds


def main(argv: list[str] | None = None, text: str | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--jobs", type=int, default=3)
    args = ap.parse_args(argv)
    commands = parse(sys.stdin.read() if text is None else text)
    if not commands:
        print("run_checks: no commands given")
        return 2
    began = time.monotonic()
    with ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
        results = list(pool.map(run_one, commands))
    failed = [words for words, code, _ in results if code]
    print(f"{len(results) - len(failed)} of {len(results)} checks passed in {time.monotonic() - began:.0f} s, "
          f"{args.jobs} at a time ({sum(s for *_, s in results):.0f} s of checks)")
    for words in failed:
        print(f"FAILED: {shlex.join(words)}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
