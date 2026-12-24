"""S141: has this push to main already passed V1 Full Validation, file for file, on its pull request?

The week of 20-26 Nov 2026 merged 94 pull requests; each merge reran the ~11-minute suite on main
(1,381 of Full Validation's 4,067 minutes), most of them on files the PR had just passed. A push
is "already validated" only when all of these hold, read from GitHub's API:

1. the push is a squash merge of a pull request (GitHub lists the PR for the commit, merged, with
   this commit as its merge commit);
2. main's tree after the push equals the tree of the PR's last head commit (the branch held all of
   main when merged, so the PR's run tested these exact files);
3. V1 Full Validation succeeded on a pull_request run for that head commit.

S310 P4 (audit U08-02): the nightly jobs commit data/ to main several times a day, so a branch was almost always
behind main by them when merged, and 21 of 22 full reruns on main (3-18 Dec 2026) differed from the passed PR only
under data/. Rule 2 also holds when main differs from the PR's last commit by the nightly data alone:

2b. every file that differs between the two trees is under data/ (both trees listed in full, none cut short), and
    every commit main has that the PR's last commit lacks, other than the merge itself, is a one-parent commit
    authored and committed by the account the data jobs commit as (BOT, as GitHub maps it and by name) and carrying
    their skip marker (SKIP), as every data commit does (scripts/commit_and_push.sh).

Given up: a re-test of the PR's code against the data committed since its PR run; the nightly scheduled run tests
main in full, and Production QA runs on the merge, as for any data commit. Any other difference (a file outside
data/, a commit by anyone else, a merge commit, a list cut short) runs the full suite, as before.

Anything else, an API error included, answers "no" and the full suite runs. The nightly scheduled
run still tests main in full (data commits carry [skip ci]), and Production QA still runs on every
push. Prints `already=true|false` for $GITHUB_OUTPUT and the reason on stderr.

    python scripts/ci_already_validated.py <sha> <tree-sha>
"""

from __future__ import annotations

import json
import os
import re
import sys
import urllib.request

API = "https://api.github.com"
WORKFLOW = "v1-full-validation.yml"


BOT = "github-actions[bot]"
SKIP = re.compile(r"\[skip ci\]")      # the data jobs' marker (scripts/commit_and_push.sh)


def _files(listing: dict) -> dict[str, tuple] | None:
    """path -> (type, mode, sha) of every non-folder entry of a recursive tree listing; None when it was cut short."""
    if not isinstance(listing, dict) or listing.get("truncated") or not isinstance(listing.get("tree"), list):
        return None
    return {e["path"]: (e.get("type"), e.get("mode"), e.get("sha")) for e in listing["tree"] if e.get("type") != "tree"}


def _by_bot(commit: dict) -> bool:
    """A data job's commit: one parent, authored and committed by BOT (GitHub's account and the git name), SKIP."""
    inner = commit.get("commit") or {}
    return (len(commit.get("parents") or []) == 1
            and (commit.get("author") or {}).get("login") == BOT
            and (commit.get("committer") or {}).get("login") == BOT
            and (inner.get("author") or {}).get("name") == BOT
            and (inner.get("committer") or {}).get("name") == BOT
            and SKIP.search(inner.get("message") or "") is not None)


def data_only_drift(sha: str, head_listing: dict, main_listing: dict, compare: dict) -> tuple[bool, str]:
    """Rule 2b: (True, why) when main's tree differs from the PR's last commit only by the data jobs' commits.

    `head_listing` and `main_listing` are the two trees, listed recursively; `compare` is
    GET /compare/{PR's last commit}...{sha}, whose `commits` are those main has that the PR's last commit lacks."""
    head, main = _files(head_listing), _files(main_listing)
    if head is None or main is None:
        return False, "a tree listing was cut short or unreadable"
    differ = sorted(p for p in set(head) | set(main) if head.get(p) != main.get(p))
    if not differ:
        return False, "the trees differ but no file listed does"
    outside = [p for p in differ if not p.startswith("data/")]
    if outside:
        return False, f"{len(outside)} file(s) outside data/ differ ({', '.join(outside[:3])})"
    commits = compare.get("commits") if isinstance(compare, dict) else None
    if not isinstance(commits, list) or compare.get("total_commits") != len(commits):
        return False, "the commits between them could not be listed in full"
    if not commits or commits[-1].get("sha") != sha:
        return False, "the merge is not the last commit main has beyond the PR's"
    between = commits[:-1]
    if not between:
        return False, "no commit lies between them, yet the files differ"
    other = [c for c in between if not _by_bot(c)]
    if other:
        return False, (f"{len(other)} of the {len(between)} commit(s) between them are not the data jobs' "
                       f"({', '.join(str(c.get('sha', ''))[:12] for c in other[:3])})")
    return True, f"{len(differ)} data file(s) from {len(between)} data commit(s) since"


def decide(sha: str, tree: str, pulls: list[dict], head_tree: str | None, passed_runs: int,
           drift: tuple[bool, str] | None = None) -> tuple[bool, str]:
    """The rule above, on what the API returned. `drift`: data_only_drift's answer, read when the trees differ."""
    pr = next((p for p in pulls if p.get("merged_at") and p.get("merge_commit_sha") == sha), None)
    if pr is None:
        return False, "not a pull request's merge commit"
    if not head_tree:
        return False, f"#{pr.get('number')}: the PR's last commit could not be read"
    behind = head_tree != tree
    if behind and not (drift is not None and drift[0] is True):
        return False, (f"#{pr.get('number')}: main's files differ from the PR's last commit (branch was behind main)"
                       + (f": {drift[1]}" if drift else ""))
    if passed_runs < 1:
        return False, f"#{pr.get('number')}: no passed pull_request run on its last commit"
    if behind:
        return True, (f"#{pr.get('number')}: passed on the PR ({pr['head']['sha'][:12]}); main differs from it only by "
                      f"the nightly data: {drift[1]}")
    return True, f"#{pr.get('number')}: same files passed on the PR ({pr['head']['sha'][:12]})"


def _get(path: str, token: str) -> dict | list:
    req = urllib.request.Request(f"{API}{path}", headers={
        "Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def main(argv: list[str]) -> int:
    sha, tree = argv[0], argv[1]
    repo, token = os.environ["GITHUB_REPOSITORY"], os.environ["GITHUB_TOKEN"]
    try:
        pulls = _get(f"/repos/{repo}/commits/{sha}/pulls", token)
        pr = next((p for p in pulls if p.get("merged_at") and p.get("merge_commit_sha") == sha), None)
        head_tree, passed, drift = None, 0, None
        if pr is not None:
            head = pr["head"]["sha"]
            head_tree = _get(f"/repos/{repo}/git/commits/{head}", token)["tree"]["sha"]
            runs = _get(f"/repos/{repo}/actions/workflows/{WORKFLOW}/runs"
                        f"?head_sha={head}&event=pull_request&status=success&per_page=1", token)
            passed = int(runs.get("total_count", 0))
            if head_tree and head_tree != tree:
                drift = data_only_drift(sha, _get(f"/repos/{repo}/git/trees/{head_tree}?recursive=1", token),
                                        _get(f"/repos/{repo}/git/trees/{tree}?recursive=1", token),
                                        _get(f"/repos/{repo}/compare/{head}...{sha}", token))
        already, why = decide(sha, tree, pulls, head_tree, passed, drift)
    except Exception as exc:  # any doubt runs the full suite
        already, why = False, f"API error, full run: {exc}"
    print(f"already={'true' if already else 'false'}")
    print(why, file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
