import os,sys,csv
from collections import defaultdict
os.chdir(sys.argv[1]); B="audit_workspace/batches/"
man=[l.rstrip("\n").split("\t") for l in open("audit_workspace/00_file_manifest.txt") if not l.startswith("#")]
sym=list(csv.DictReader(open("audit_workspace/mech/symbols.tsv"),delimiter="\t"))
code=[(r[0],int(r[3])) for r in man if r[1] in("code","code-data")]
tests=[(r[0],int(r[3])) for r in man if r[1] in("test-code","test-fixture")]
conf=[(r[0],int(r[3])) for r in man if r[1]=="config" or (r[0].startswith(".claude/") and r[1]=="data")]
def group(f):
    p=f.split("/")
    if f=="app.py": return "app"
    if p[0]=="src": return "/".join(p[:3]) if p[1]=="ui" and len(p)>3 else "/".join(p[:2])
    if p[0]=="scripts": return "scripts/research" if p[1]=="research" else "scripts"
    return p[0]
# deterministic packing within groups, target lines
def pack(items,target):
    batches=[];cur=[];n=0
    for f,l in items:
        if cur and n+l>target: batches.append(cur);cur=[];n=0
        cur.append((f,l));n+=l
    if cur: batches.append(cur)
    return batches
order=["app","src/core","src/storage","src/loaders","src/engine","src/ui","src/ui/views","r2","scripts","scripts/research","research","nse_index_rebuild","static"]
g=defaultdict(list)
for f,l in sorted(code): g[group(f)].append((f,l))
for k in g:
    if k not in order: order.append(k)
plan=[]
# custom packing: keep related groups together
plan += pack(g["app"]+g["src/core"]+g["src/storage"],8000)
plan += pack(g["src/loaders"],7500)
plan += pack(g["src/engine"],7200)
plan += pack(g["src/ui"]+g["static"],7500)
plan += pack(g["src/ui/views"],6800)
plan += pack(g["scripts"],7600)
plan += pack(g["scripts/research"]+g["research"]+g["nse_index_rebuild"]+g["r2"],7800)
leftover=[k for k in g if k not in("app","src/core","src/storage","src/loaders","src/engine","src/ui","static","src/ui/views","scripts","scripts/research","research","nse_index_rebuild","r2")]
for k in leftover: plan += pack(g[k],7500)
tplan=pack(sorted(tests),12500)
cplan=[sorted(conf)]
allb=[("C",b) for b in plan]+[("T",b) for b in tplan]+[("K",b) for b in cplan]
cnt=defaultdict(int); idx=[]
for kind,b in allb:
    cnt[kind]+=1; bid=f"{kind}{cnt[kind]:02d}"
    files=set(f for f,_ in b)
    with open(B+bid+".files.tsv","w") as o:
        o.write("file\tlines\n")
        for f,l in b: o.write(f"{f}\t{l}\n")
    with open(B+bid+".functions.tsv","w") as o:
        o.write("file\tkind\tqualname\tstart\tend\n")
        for s in sym:
            if s["file"] in files: o.write(f"{s['file']}\t{s['kind']}\t{s['qualname']}\t{s['start']}\t{s['end']}\n")
    nf=sum(1 for s in sym if s["file"] in files)
    idx.append((bid,len(b),sum(l for _,l in b),nf,b[0][0],b[-1][0]))
with open(B+"INDEX.tsv","w") as o:
    o.write("batch\tfiles\tlines\tsymbols\tfirst\tlast\n")
    for r in idx: o.write("\t".join(map(str,r))+"\n")
for r in idx: print(*r,sep="\t")
covered=sum(r[1] for r in idx); print("files in batches:",covered)
