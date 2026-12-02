import os,sys,re,subprocess,csv,json,io
from collections import defaultdict
os.chdir(sys.argv[1]); W="audit_workspace/mech/"
man=[l.rstrip("\n").split("\t") for l in open("audit_workspace/00_file_manifest.txt") if not l.startswith("#")]
allf=[r[0] for r in man]
code=[r[0] for r in man if r[1] in("code","test-code","config")]
ctext={f:open(f,errors="replace").read() for f in code}
prodcode={f:t for f,t in ctext.items() if not f.startswith("tests/")}
data=[r for r in man if r[1] in("data","asset","code-data","test-fixture")]
rows=[]
for r in data:
    f=r[0]; base=os.path.basename(f); stem=os.path.splitext(base)[0]
    # references by full path, path without data/, or basename
    keys={f, f.replace("data/","",1), base}
    refs=[g for g,t in prodcode.items() if any(k in t for k in keys)]
    trefs=[g for g,t in ctext.items() if g.startswith("tests/") and any(k in t for k in keys)]
    wr=[g for g in refs if re.search(r'(to_csv|to_parquet|to_json|json\.dump|write_text|write_bytes|open\([^)]*["\']w)',ctext[g]) ]
    info=""
    if f.endswith(".csv") or f.endswith(".tsv"):
        try:
            txt=open(f,errors="replace").read().splitlines()
            hdr=txt[0][:100] if txt else "(empty)"
            dup=len(txt)-1-len(set(txt[1:]))
            info=f"rows={max(len(txt)-1,0)} dup_rows={dup} header={hdr}"
        except Exception as e: info=str(e)
    elif f.endswith(".json"):
        try:
            j=json.load(open(f)); info=f"json {type(j).__name__} len={len(j) if hasattr(j,'__len__') else ''}"
        except Exception as e: info=f"JSON-ERROR {e}"
    elif f.endswith(".jsonl"):
        bad=0;n=0
        for line in open(f):
            n+=1
            try: json.loads(line)
            except: bad+=1
        info=f"jsonl lines={n} bad={bad}"
    elif f.endswith(".parquet"):
        try:
            import pyarrow.parquet as pq
            m=pq.ParquetFile(f).metadata; info=f"parquet rows={m.num_rows} cols={m.num_columns}"
        except Exception as e: info=f"parquet ({e.__class__.__name__})"
    status="READ-BY-PROD" if refs else ("TEST-ONLY" if trefs else "NO-READER-FOUND")
    rows.append((status,f,r[3],r[4],len(refs),";".join(sorted(refs)[:4]),len(trefs),info))
rows.sort()
with open(W+"data_files.tsv","w") as o:
    o.write("status\tfile\tlines\tbytes\tn_prod_refs\tprod_refs(first4)\tn_test_refs\tsniff\n")
    for x in rows: o.write("\t".join(map(str,x))+"\n")
from collections import Counter
print(Counter(x[0] for x in rows))
for x in rows:
    if x[0]!="READ-BY-PROD": print(x[0],x[1],x[3],x[7][:80])
for x in rows:
    if "dup_rows=" in x[7] and not x[7].startswith("rows=0") and int(re.search(r"dup_rows=(-?\d+)",x[7]).group(1))>0: print("DUPROWS",x[1],x[7][:120])
    if "ERROR" in x[7] or "bad=" in x[7] and not x[7].endswith("bad=0"): print("BAD",x[1],x[7])
