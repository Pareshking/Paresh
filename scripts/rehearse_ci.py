"""S278: run CI's page checks against a rehearsal sandbox's app (rehearsal 0's harness gap 8).

``v1-full-validation`` also runs on a schedule (04:53 IST). On launch week that run lands on the check morning
(31 Dec) and on January's first sessions, so its requirement markers, number and glossary lists, layout and link
checks must pass on the sandbox's dates, not only on today's. Rehearsal 0 ran them by hand after the fact (S284)
and found 13 markers and one date-audit end that would have turned main red on 31 Dec, 1 Jan or 2 Jan.

The commands are read from the workflow itself, the step that drives the app on ``localhost:8501``, so a check
CI gains is rehearsed too and the two lists cannot drift. Each command runs against ``--base`` instead; the link
crawl reads all four systems, as the scheduled run does.

    python scripts/rehearse_ci.py --base http://127.0.0.1:8611 --out OUT [--skip link_crawl]
        [--smoke-clock "2026-12-30 18:00:00" --cache CACHE --url http://127.0.0.1:8765]

``--smoke-clock`` also runs ``headless_smoke.py`` (an in-process app, so it takes the sandbox's data through
``rehearse_january.night_env`` and the fake clock through faketime; the browser checks are not run under
faketime, the app they read already is). Run it from the sandbox's checkout, so the scripts and requirement docs
are the code under test. Writes one log per command to OUT and exits 1 if any command failed.
"""

from __future__ import annotations

import argparse
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "v1-full-validation.yml"
CI_BASE = "http://localhost:8501"
# The scheduled run crawls Combined as well (S264 C11-022); that is the run that lands on launch week.
SCHEDULED_SYSTEMS = "750,1000,nano,combined"


def page_step(workflow: Path = WORKFLOW) -> str:
    """The ``run`` block of the step that starts the app on localhost:8501."""
    doc = yaml.safe_load(workflow.read_text(encoding="utf-8"))
    for job in doc["jobs"].values():
        for step in job.get("steps", []):
            if "--server.port 8501" in step.get("run", ""):
                return step["run"]
    raise SystemExit(f"no step in {workflow} starts the app on port 8501")


def ci_commands(run: str, base: str, out: str) -> list[list[str]]:
    """The step's ``node scripts/...`` commands, pointed at ``base``.

    Continuation lines are joined, ``$WL`` takes the step's own assignment, ``$RUNNER_TEMP`` and ``artifacts/``
    become ``out`` and ``$CRAWL_SYSTEMS`` the scheduled run's four systems. Anything else (installs, the app's
    start, the R2 probe, the system choice) is CI's own set-up and is left out.
    """
    joined = re.sub(r"\\\n\s*", " ", run)
    values = {"RUNNER_TEMP": out, "CRAWL_SYSTEMS": SCHEDULED_SYSTEMS}
    commands = []
    for line in joined.splitlines():
        line = line.strip()
        if line.startswith("WL="):
            values["WL"] = shlex.split(line[3:])[0]
            continue
        if not line.startswith("node scripts/"):
            continue
        words = []
        for word in shlex.split(line):
            word = re.sub(r"\$\{?(\w+)\}?", lambda m: values.get(m.group(1), m.group(0)), word)
            if "$" in word:
                raise SystemExit(f"unknown variable in a CI command: {line}")
            if word.startswith("artifacts/"):
                word = f"{out}/{word.removeprefix('artifacts/')}"
            words.append(word.replace(CI_BASE, base.rstrip("/")))
        commands.append(words)
    return commands


def label(words: list[str], seen: dict[str, int]) -> str:
    name = Path(words[1]).stem
    page = next((w for w in words[2:] if w.startswith("http")), "")
    page = re.sub(r"^https?://[^/]+/?", "", page).split("?")[0] or "dashboard"
    key = name if name in ("number_format_audit", "glossary_audit") else f"{name}_{page}"
    seen[key] = seen.get(key, 0) + 1
    return key if seen[key] == 1 else f"{key}_{seen[key]}"


def node_env() -> dict[str, str]:
    env = dict(os.environ)
    if not env.get("NODE_PATH"):
        try:
            env["NODE_PATH"] = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True,
                                              check=True).stdout.strip()
        except (OSError, subprocess.CalledProcessError):
            pass
    return env


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--base", required=True, help="the sandbox app, e.g. http://127.0.0.1:8611")
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--skip", action="append", default=[], help="leave out commands whose script name has this")
    ap.add_argument("--smoke-clock", help="also run headless_smoke.py under faketime at this clock (UTC)")
    ap.add_argument("--cache", help="the sandbox's data folder (UMIYA_DATA_DIR), with --smoke-clock")
    ap.add_argument("--url", help="the sandbox's file server, with --smoke-clock")
    args = ap.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)

    commands = ci_commands(page_step(), args.base, str(args.out))
    commands = [c for c in commands if not any(s in c[1] for s in args.skip)]
    runs: list[tuple[str, list[str], dict[str, str]]] = []
    env = node_env()
    seen: dict[str, int] = {}
    runs += [(label(c, seen), c, env) for c in commands]
    if args.smoke_clock:
        if not (args.cache and args.url):
            ap.error("--smoke-clock needs --cache and --url")
        sys.path.insert(0, str(ROOT / "scripts"))
        from rehearse_january import night_env

        runs.append(("headless_smoke", ["faketime", args.smoke_clock, sys.executable, "scripts/headless_smoke.py"],
                     night_env(args.cache, args.url)))

    failed = []
    for name, words, run_env in runs:
        log = args.out / f"{name}.log"
        with log.open("w", encoding="utf-8") as fh:
            rc = subprocess.run(words, cwd=ROOT, env=run_env, stdout=fh, stderr=subprocess.STDOUT).returncode
        print(f"{'ok  ' if rc == 0 else 'FAIL'} {name} (rc {rc})", flush=True)
        if rc:
            failed.append(name)
    print(f"{len(failed)} of {len(runs)} CI checks failed{': ' + ', '.join(failed) if failed else ''}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
