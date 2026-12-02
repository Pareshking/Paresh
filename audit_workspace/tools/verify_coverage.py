import os,sys,csv,re,glob
os.chdir(sys.argv[1]); B="audit_workspace/batches/"
idx=[r for r in csv.DictReader(open(B+"INDEX.tsv"),delimiter="\t")]
report=[]; ok_all=True
tot={"files":0,"files_ok":0,"syms":0,"syms_ok":0,"findings":0}
sev={"P0":0,"P1":0,"P2":0}
for r in idx:
    b=r["batch"]
    files=[x for x in csv.DictReader(open(B+b+".files.tsv"),delimiter="\t")]
    funcs=[x for x in csv.DictReader(open(B+b+".functions.tsv"),delimiter="\t")]
    st={"batch":b,"files":len(files),"syms":len(funcs)}
    cf=B+b+".coverage_files.tsv"; cfn=B+b+".coverage_functions.tsv"; fd=B+b+".findings.md"
    probs=[]
    if not os.path.exists(cf): probs.append("no coverage_files")
    else:
        got={}
        for x in csv.reader(open(cf),delimiter="\t"):
            if not x or x[0]=="file": continue
            got[x[0].strip()]=x
        for x in files:
            g=got.get(x["file"])
            if not g: probs.append(f"file missing: {x['file']}"); continue
            lr=g[1].strip() if len(g)>1 else ""
            m=re.fullmatch(r"1\s*[-.]+\s*(\d+)",lr)
            if not m or int(m.group(1))<int(x["lines"]): probs.append(f"partial: {x['file']} read {lr} of {x['lines']}")
            else: tot["files_ok"]+=1
    if b.startswith("K"):
        pass
    elif not os.path.exists(cfn): probs.append("no coverage_functions")
    else:
        rows=list(csv.reader(open(cfn),delimiter="\t"))
        keyed={}
        for x in rows[1:]:
            if len(x)>=6: keyed[(x[0],x[2],x[3])]=x[-1].strip()
        miss=[f for f in funcs if not keyed.get((f["file"],f["qualname"],f["start"]))]
        tot["syms_ok"]+=len(funcs)-len(miss)
        if miss: probs.append(f"{len(miss)} symbols without verdict, e.g. {miss[0]['file']}:{miss[0]['start']} {miss[0]['qualname']}")
    n=0
    if os.path.exists(fd):
        t=open(fd).read()
        hs=re.findall(r"^### ([A-Z]\d\d-\d+)\s*\|\s*(P[012])",t,re.M)
        n=len(hs)
        for _,s in hs: sev[s]+=1
    else: probs.append("no findings file")
    tot["files"]+=len(files); tot["syms"]+=len(funcs); tot["findings"]+=n
    fm=[p for p in probs if p.startswith("file missing")]
    other=[p for p in probs if not p.startswith("file missing")]
    if fm: other.insert(0,f"{len(fm)} files without a coverage row")
    report.append((b,len(files),len(funcs),n,"; ".join(other) if other else "COMPLETE"))
    if probs: ok_all=False
for x in report: print(*x,sep="\t")
print(tot, sev, "ALL COMPLETE" if ok_all else "INCOMPLETE")
