"""S332: the weekly copy of the repository on R2 restores, and no good copy is lost to a bad one."""
import json
import re
import shutil
import subprocess
from datetime import date, timedelta
from pathlib import Path

import pytest
import yaml

from scripts import repository_backup as rb
from scripts.r2_retention import _protected
from src.storage.manifest import sha256_file

ROOT = Path(__file__).resolve().parents[1]


class Store:
    """R2 as a folder, with the calls the script makes."""

    def __init__(self, root: Path):
        self.root, self.deleted = root, []

    def list_keys(self, prefix=""):
        return iter(sorted(k for p in self.root.rglob("*") if p.is_file()
                           and (k := p.relative_to(self.root).as_posix()).startswith(prefix)))

    def put_file(self, key, path, **_):
        (self.root / key).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(path, self.root / key)

    def put_bytes(self, key, body, **_):
        (self.root / key).parent.mkdir(parents=True, exist_ok=True)
        (self.root / key).write_bytes(body)

    def get_file(self, key, path):
        path.parent.mkdir(parents=True, exist_ok=True)
        return Path(shutil.copy(self.root / key, path))

    def get_bytes(self, key):
        return (self.root / key).read_bytes()

    def delete(self, key):
        self.deleted.append(key)
        (self.root / key).unlink()


class GitHub:
    """GitHub's lists, a page at a time, and one release file."""

    def __init__(self, issues: int, file: Path):
        self.issues, self.file = issues, file

    def get(self, url, params=None, **_):
        class Reply:
            status_code = 200
            raise_for_status = staticmethod(lambda: None)
            __enter__ = lambda self: self  # noqa: E731
            __exit__ = lambda self, *a: None  # noqa: E731
        reply = Reply()
        if params is None:
            reply.iter_content = lambda n: iter([self.file.read_bytes()])
            return reply
        rows = []
        if "/issues?" in url:
            rows = [{"number": n} for n in range(self.issues)]
        elif url.endswith("/releases"):
            rows = [{"assets": [{"name": self.file.name, "size": self.file.stat().st_size, "url": "file",
                                 "digest": f"sha256:{sha256_file(self.file)}"}]}]
        page = params["page"]
        reply.json = lambda: rows[(page - 1) * 100: page * 100]
        return reply


def git(cwd, *args):
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args], cwd=cwd, check=True, capture_output=True)


@pytest.fixture
def world(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init", "-q", "-b", "main")
    for n in range(10):
        (repo / f"f{n}").write_text(str(n))
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "one")
    git(repo, "tag", "-a", "v1", "-m", "v1")
    git(repo, "update-ref", "refs/pull/1/head", "HEAD")
    git(repo, "branch", "side")
    (tmp_path / "asset.parquet").write_bytes(b"prices")
    store = Store(tmp_path / "r2")
    n = iter(range(1000))

    def week(day, issues=150, **kw):
        work = tmp_path / f"w{next(n)}"
        work.mkdir()
        return rb.run("o/r", str(repo), day, store, GitHub(issues, tmp_path / "asset.parquet"), work, True, **kw)
    return repo, store, week


def test_a_copy_restores_every_ref_and_says_what_it_holds(world, tmp_path):
    repo, store, week = world
    m = week("2027-01-10")
    assert m["refs"] == {"heads": 2, "pull": 1, "tags": 1} and m["main_files"] == 10
    assert m["text"]["issues"] == 150 and m["release"]["copied"] == ["asset.parquet"]
    folder = store.root / rb.PREFIX / "2027-01-10"
    assert {p.name for p in folder.iterdir()} == {rb.BUNDLE, rb.TEXT, rb.DATA, rb.MANIFEST}
    git(tmp_path, "clone", "-q", str(folder / rb.BUNDLE), "again")      # the restore page's first command
    assert len(list((tmp_path / "again").glob("f*"))) == 10


def test_a_copy_damaged_on_the_way_is_never_called_finished(world, monkeypatch):
    _, store, week = world
    week("2027-01-10")
    put = store.put_file
    monkeypatch.setattr(store, "put_file", lambda k, p, **kw: put(k, p) or (store.root / k).write_bytes(b"short"))
    with pytest.raises(SystemExit, match="does not read back"):
        week("2027-01-17")
    assert rb.copies(store) == (["2027-01-10"], ["2027-01-17"]) and not store.deleted
    monkeypatch.undo()
    week("2027-01-24")                                                  # the next good run clears the unfinished one
    assert rb.copies(store) == (["2027-01-10", "2027-01-24"], [])


def test_a_bundle_that_lacks_a_branch_is_refused(world, tmp_path):
    repo, _, _ = world
    git(repo, "bundle", "create", "-q", str(tmp_path / "b.bundle"), "main")
    with pytest.raises(SystemExit, match="does not restore"):
        rb.prove_bundle(tmp_path / "b.bundle", rb.refs(repo), tmp_path)


def test_two_weekly_copies_and_one_monthly_stay():
    """User, 28 Dec 2026: a weekly upload, two copies, and one monthly copy. The first copy is December's."""
    held, day = ["2026-12-28"], date(2027, 1, 10)
    for _ in range(60):
        held = sorted(rb.kept([*held, day.isoformat()]))
        assert held[-1] == day.isoformat() and len(held) == min(3, len(held))
        if len(held) == 3:
            assert 14 <= (day - date.fromisoformat(held[0])).days <= 49      # one copy older than two unnoticed weeks
        if day <= date(2027, 2, 7):
            assert "2026-12-28" in held
        day += timedelta(days=7)
    assert len(held) == 3


def test_an_emptied_repository_never_pushes_the_good_copies_out(world):
    repo, store, week = world
    week("2027-01-10")
    week("2027-01-17")
    git(repo, "checkout", "-q", "--orphan", "new")
    git(repo, "rm", "-rqf", ".")
    git(repo, "commit", "-q", "--allow-empty", "-m", "wiped")
    git(repo, "branch", "-M", "main")
    for day in ("2027-01-24", "2027-01-31", "2027-02-07"):               # every week, not only the first
        with pytest.raises(SystemExit, match="none was deleted"):
            week(day, issues=3)
    assert not store.deleted and {"2027-01-10", "2027-01-17"} <= set(rb.copies(store)[0])
    week("2027-02-07", issues=3, accept=True)                           # a person looked: asked once, not again
    week("2027-02-14", issues=3)
    assert len(store.deleted) and rb.copies(store)[0][-1] == "2027-02-14"


def test_one_run_removes_two_copies_at_most_and_the_manifest_first(world):
    _, store, _ = world
    for n in range(1, 7):
        for name in (rb.BUNDLE, rb.MANIFEST):
            store.put_bytes(f"{rb.PREFIX}2027-01-0{n}/{name}", json.dumps({"date": f"2027-01-0{n}"}).encode())
    assert rb.thin(store, "2027-01-06") == ["2027-01-01", "2027-01-02"]
    assert store.deleted[0].endswith("2027-01-01/manifest.json")
    with pytest.raises(SystemExit, match="nothing deleted"):
        rb.thin(store, "2027-01-03")


def test_release_files_r2_holds_are_named_and_not_copied_twice():
    sha = "a" * 64
    assets = [{"name": "held.parquet", "digest": f"sha256:{sha}"}, {"name": "alone.parquet", "digest": "sha256:" + "b" * 64},
              {"name": "bse_daily.parquet", "digest": "sha256:" + "c" * 64}, {"name": "nse_raw_pack.parquet", "digest": None}]
    keys = [f"archive/x/revisions/{sha}/held.parquet", "archive/bse/daily/2026-12-05/revisions/" + "d" * 64 + "/bse.parquet",
            f"archive/manifests/x/revisions/{'b' * 64}.json"]            # a manifest is not the file itself
    copy, on_r2, left = rb.sort_assets(assets, keys)
    assert [a["name"] for a in copy] == ["alone.parquet", "nse_raw_pack.parquet"]     # no daily files on R2: the pack is copied
    assert list(on_r2) == ["held.parquet"] and list(left) == ["bse_daily.parquet"]


def test_the_job_runs_weekly_and_retention_cannot_reach_the_copies():
    wf = yaml.safe_load((ROOT / ".github/workflows/repository_backup.yml").read_text(encoding="utf-8"))
    on = wf.get(True) or wf["on"]
    assert [c["cron"].split()[-1] for c in on["schedule"]] == ["0"] and "accept_poorer" in on["workflow_dispatch"]["inputs"]
    assert wf["permissions"] == {"contents": "read", "issues": "read", "pull-requests": "read"}
    assert _protected(rb.PREFIX)


def test_the_restore_page_names_every_key_the_jobs_and_the_site_use():
    page = (ROOT / "docs/RESTORE_WITHOUT_GITHUB.md").read_text(encoding="utf-8")
    text = "".join(p.read_text(encoding="utf-8") for p in (ROOT / ".github/workflows").glob("*.yml"))
    names = set(re.findall(r"\b(?:secrets|vars)\.([A-Z0-9_]+)", text)) - {"GITHUB_TOKEN"}
    assert not {n for n in names | {"OWNER_KEY", "GITHUB_DISPATCH_TOKEN"} if f"`{n}`" not in page}
