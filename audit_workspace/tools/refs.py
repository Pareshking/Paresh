import os,sys,re,subprocess,csv
from collections import defaultdict
os.chdir(sys.argv[1]); W="audit_workspace/mech/"
allf=[f for f in subprocess.check_output(["git","ls-files"]).decode().split("\n") if f]
codef=[f for f in allf if f.endswith((".py",".mjs",".js",".yml",".sh",".html")) or f=="Dockerfile"]
text={f:open(f,errors="replace").read() for f in codef}
tok=defaultdict(lambda: defaultdict(int))
for f,t in text.items():
    for m in re.finditer(r"[A-Za-z_][A-Za-z0-9_]*",t): tok[m.group(0)][f]+=1
rows=[r for r in csv.DictReader(open(W+"symbols.tsv"),delimiter="\t")]
out=[]
for r in rows:
    f=r["file"]
    if f.startswith("tests/") or r["kind"] not in("func","class","method"): continue
    name=r["qualname"].split(".")[-1]
    if name.startswith("__") or name in("main",): continue
    occ=tok.get(name,{})
    own=occ.get(f,0)
    other_prod=sum(v for g,v in occ.items() if g!=f and not g.startswith("tests/"))
    tests=sum(v for g,v in occ.items() if g.startswith("tests/"))
    if own<=1 and other_prod==0:
        status="NEVER-REFERENCED" if tests==0 else "TEST-ONLY"
        out.append((status,f,r["start"],r["end"],r["kind"],r["qualname"],tests))
out.sort()
with open(W+"unreferenced_symbols.tsv","w") as o:
    o.write("status\tfile\tstart\tend\tkind\tqualname\ttest_refs\n")
    for x in out: o.write("\t".join(map(str,x))+"\n")
from collections import Counter
print(Counter(x[0] for x in out))
print(Counter((x[0],x[1].split('/')[0]) for x in out))
