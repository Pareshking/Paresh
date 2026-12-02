"""Merge every batch finding with the phase-D verdicts into audit_workspace/ALL_FINDINGS.tsv (final severity)."""
import csv, glob, os, re, sys
from collections import Counter
os.chdir(sys.argv[1]); B = "audit_workspace/batches/"
GROUP = {
    "formula": "1 Repeated & conflicting formulas", "lookahead": "1 Repeated & conflicting formulas",
    "constant": "2 Magic constants",
    "unit-format": "3 Unit, scale & formatting",
    "duplicate-symbol": "4 Duplicates & missing centralisation", "centralization": "4 Duplicates & missing centralisation",
    "unreachable": "5 Not connected to an entrypoint", "dead-code": "5 Not connected to an entrypoint",
    "stale-remnant": "6 Obsolete files & remnants", "docs-mismatch": "6 Obsolete files & remnants", "perf": "6 Obsolete files & remnants",
    "bug": "7 Bugs, silent failures & edge cases", "numeric-edge": "7 Bugs, silent failures & edge cases",
    "error-handling": "7 Bugs, silent failures & edge cases", "wiring": "7 Bugs, silent failures & edge cases",
    "security": "7 Bugs, silent failures & edge cases", "config": "7 Bugs, silent failures & edge cases",
    "test-quality": "8 Tests that do not guard what they claim",
}
def field(block, name):
    m = re.search(rf"^- {name}:\s*(.*?)(?=\n- [a-z ]+:|\Z)", block, re.M | re.S)
    return re.sub(r"\s+", " ", m.group(1)).strip() if m else ""
rows = {}
for f in sorted(glob.glob(B + "*.findings.md")):
    text = open(f).read()
    for m in re.finditer(r"^### ([A-Z]\d{1,2}-\d+)\s*\|\s*(P[012])\s*\|\s*([\w-]+)\s*\|?\s*(.*?)\n(.*?)(?=^### |\Z)", text, re.M | re.S):
        fid, sev, cat, lens, body = m.groups()
        rows[fid] = dict(id=fid, filed=sev, final=sev, category=cat, group=GROUP.get(cat, "7 Bugs, silent failures & edge cases"),
                         where=field(body, "where"), what=field(body, "what"), fix=field(body, "fix"),
                         verified=field(body, "verified"), status="open", verdict="", note="")
verd = []
for vf in ("D00.verdicts.tsv", "D1a.verdicts.tsv", "D1b.verdicts.tsv"):
    p = B + vf
    if os.path.exists(p):
        for r in csv.DictReader(open(p), delimiter="\t"):
            verd.append((vf[:3], r["finding"], r["verdict"], r.get("note") or r.get("reason", "")))
for src, fid, v, note in verd:
    r = rows.get(fid)
    if not r: continue
    r["verdict"] = f"{src}:{v}"; r["note"] = note[:200]
    V = v.upper()
    if "REFUTED-AS-P1" in V or "DOWNGRADED" in V: r["final"] = "P2"
    elif "REFUTED" in V: r["final"] = "--"; r["status"] = "refuted"
    if "UPGRADED" in V or "CONFIRMED-P0" in V or "CONFIRMED P0" in V: r["final"] = "P0"
    if "FIXED-ON-MAIN" in V: r["status"] = "fixed on main"
# decisions recorded in this session
fixes = {"C05-046": ("P0", "fixed on main (#756, S259 item 8)"), "K01-001": ("P0", "fixed on main (#757)"),
         "C02-005": ("P0", "fixed on main (#757)"), "C04-021": ("P0", "open (confirmed P0 by D2-001 on the default run)"),
         "D2-001": ("--", "duplicate of C04-021"),
         "C02-011": ("P1", "fixed on main (#756, S259 item 7)"), "C05-001": ("P1", "fixed on main (#756, S259 item 6)")}
for fid, (sev, st) in fixes.items():
    if fid in rows: rows[fid]["final"] = sev; rows[fid]["status"] = st
# duplicates named by the verifiers
for dup, of in (("C05-033", "C01-009"), ("C07-037", "C02-007")):
    if dup in rows: rows[dup]["status"] = f"same cause as {of}"
out = sorted(rows.values(), key=lambda r: ({"P0": 0, "P1": 1, "P2": 2, "--": 3}[r["final"]], r["group"], r["id"]))
cols = ["id", "final", "filed", "status", "group", "category", "where", "what", "fix", "verified", "verdict", "note"]
with open("audit_workspace/ALL_FINDINGS.tsv", "w") as o:
    w = csv.DictWriter(o, cols, delimiter="\t", extrasaction="ignore"); w.writeheader(); w.writerows(out)
print(len(out), "findings;", Counter(r["final"] for r in out))
print(Counter((r["group"], r["final"]) for r in out if r["final"] != "--"))
print("verdicts applied:", sum(1 for r in out if r["verdict"]), "| P0/P1 without a phase-D verdict:",
      [r["id"] for r in out if r["filed"] in ("P0", "P1") and not r["verdict"] and r["id"] not in fixes][:20])
