import subprocess, os, sys
root = sys.argv[1]
os.chdir(root)
files = subprocess.check_output(["git","ls-files","-z"]).decode().split("\0")
files = [f for f in files if f]
untracked = subprocess.check_output(["git","ls-files","--others","--exclude-standard","-z"]).decode().split("\0")
untracked = [f for f in untracked if f and not f.startswith("audit_workspace/")]
# last commit date per file (one git log pass)
last = {}
out = subprocess.check_output(["git","log","--name-only","--format=@@%cs","--no-renames"]).decode(errors="replace")
d=None
for line in out.splitlines():
    if line.startswith("@@"): d=line[2:]; continue
    if line and line not in last: last[line]=d
ncommits = {}
for line in out.splitlines():
    if line and not line.startswith("@@"): ncommits[line]=ncommits.get(line,0)+1
CODE_EXT={".py",".mjs",".js",".sh",".css",".html"}
CONF_EXT={".yml",".yaml",".toml",".ini",".in",".cfg"}
def classify(f):
    ext=os.path.splitext(f)[1].lower()
    base=os.path.basename(f)
    if f.startswith("tests/") and ext==".py": return "test-code"
    if ext in CODE_EXT: return "code"
    if base in ("Dockerfile",".dockerignore",".gitignore",".python-version","requirements.txt") or ext in CONF_EXT or f.startswith(".devcontainer") or f.startswith(".streamlit"): return "config"
    if f.startswith(".github/") and ext in (".tsv",".json",".md"): return "config"
    if ext==".md" or base in ("LICENSE",): return "doc"
    if f.startswith("nse_index_rebuild/announcements/"): return "evidence-data"
    if f.startswith("tests/") : return "test-fixture"
    if f.startswith("src/") and ext==".json": return "code-data"
    if ext in (".woff2",".jpg",".png",".svg"): return "asset"
    return "data"
rows=[]
for f in files+untracked:
    p=f
    try:
        size=os.path.getsize(p)
        with open(p,"rb") as fh: b=fh.read()
        binary = b"\0" in b[:8192]
        lines = b.count(b"\n") + (1 if b and not b.endswith(b"\n") else 0)
    except FileNotFoundError:
        size=-1; lines=-1; binary=False
    rows.append((f, classify(f), "binary" if binary else "text", lines if not binary else 0, size, last.get(f,"untracked"), ncommits.get(f,0), "untracked" if f in untracked else "tracked"))
rows.sort()
with open("audit_workspace/00_file_manifest.txt","w") as o:
    o.write("# path\tclass\tencoding\tlines\tbytes\tlast_commit\tn_commits\tgit\n")
    for r in rows: o.write("\t".join(map(str,r))+"\n")
from collections import Counter
c=Counter(); l=Counter()
for r in rows: c[r[1]]+=1; l[r[1]]+=r[3]
print(len(rows),"files")
for k in c: print(f"{k:15s} files={c[k]:5d} lines={l[k]}")
