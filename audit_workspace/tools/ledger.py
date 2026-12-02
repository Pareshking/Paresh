import os,sys,re,csv,subprocess,datetime
os.chdir(sys.argv[1]); B="audit_workspace/batches/"
out=subprocess.run([sys.executable,"audit_workspace/tools/verify_coverage.py","."],capture_output=True,text=True).stdout.strip().splitlines()
rows=[l.split("\t") for l in out[:-1]]
scope={}
for r in csv.DictReader(open(B+"INDEX.tsv"),delimiter="\t"):
    fl=[x["file"] for x in csv.DictReader(open(B+r["batch"]+".files.tsv"),delimiter="\t")]
    scope[r["batch"]]=f"{fl[0]} … {fl[-1]}"
def sev(b):
    p=B+b+".findings.md"
    if not os.path.exists(p): return (0,0,0)
    t=open(p).read()
    return tuple(len(re.findall(rf"^### {b}-\d+\s*\|\s*{s}",t,re.M)) for s in ("P0","P1","P2"))
ver={}
if os.path.exists(B+"D00.verdicts.tsv"):
    for x in csv.DictReader(open(B+"D00.verdicts.tsv"),delimiter="\t"): ver[x["finding"]]=x["verdict"]
head=open("audit_workspace/LIVE_FINDINGS_LEDGER.md").read().split("## Batch progress")[0]
L=[head.rstrip()+"\n","## Batch progress","",f"Updated {datetime.datetime.utcnow():%Y-%m-%d %H:%M} UTC. Status `COMPLETE` means the mechanical verifier found every file read 1..N and every symbol with a verdict.","","| batch | scope | files | symbols | status | P0 | P1 | P2 |","|---|---|---|---|---|---|---|---|"]
T=[0,0,0]
for r in rows:
    b=r[0]; s=sev(b); T=[a+c for a,c in zip(T,s)]
    L.append(f"| {b} | {scope.get(b,'')} | {r[1]} | {r[2]} | {r[4]} | {s[0]} | {s[1]} | {s[2]} |")
x=sev("X00"); T=[a+c for a,c in zip(T,x)]
L.append(f"| X00 | cross-cutting (mechanical) | – | – | COMPLETE | {x[0]} | {x[1]} | {x[2]} |")
L.append(f"| **total** | | 767 | 7,132 | {out[-1].split('}')[-1].strip()} | **{T[0]}** | **{T[1]}** | **{T[2]}** |")
L.append("")
L.append(f"Coverage so far: {out[-1].split(' {')[0]}")
L.append("")
L.append("## Lead-auditor verifications (D00)\n")
for k,v in ver.items(): L.append(f"- {k}: {v}")
L.append("")
L.append(open("audit_workspace/LIVE_FINDINGS_LEDGER.md").read().split("## Baseline facts")[1].join(["## Baseline facts",""]) if "## Baseline facts" in open("audit_workspace/LIVE_FINDINGS_LEDGER.md").read() else "")
open("audit_workspace/LIVE_FINDINGS_LEDGER.md","w").write("\n".join(L))
print("\n".join(L[-40:]))
