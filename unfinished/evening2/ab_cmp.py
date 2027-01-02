"""ab_cmp.py BEFORE AFTER: every difference between two nights' files, share by share and page by page; prints counts and the largest, writes all to ab_cmp.csv"""
import sys,zipfile,json,glob,csv
from pathlib import Path
S=Path('/tmp/claude-0/s/023438141657/scratchpad/n500')
def load(d,w):
    f=sorted(glob.glob(f'{d}/{w}-*.zip'))
    if not f: return {}
    z=zipfile.ZipFile(f[-1]); return {n:z.read(n) for n in z.namelist() if n!='night.json'}
def walk(a,b,path,out):
    if type(a)!=type(b) and not (isinstance(a,(int,float)) and isinstance(b,(int,float))): out.append((path,a,b)); return
    if isinstance(a,dict):
        for k in sorted({*a,*b},key=str): walk(a.get(k),b.get(k),f'{path}.{k}',out)
    elif isinstance(a,list):
        if len(a)!=len(b): out.append((path,f'{len(a)} rows',f'{len(b)} rows'))
        for i,(x,y) in enumerate(zip(a,b)): walk(x,y,f'{path}[{i}]',out)
    elif a!=b: out.append((path,a,b))
rows=[]
for w in ('pages','stock'):
    A,B=load(sys.argv[1],w),load(sys.argv[2],w)
    print(w,len(A),'parts before,',len(B),'after; only before:',sorted({*A}-{*B})[:5],'only after:',sorted({*B}-{*A})[:5])
    ch=0
    for n in sorted({*A}&{*B}):
        if A[n]==B[n]: continue
        ch+=1
        try: a,b=json.loads(A[n]),json.loads(B[n])
        except Exception: rows.append((n,'(bytes)',len(A[n]),len(B[n]))); continue
        out=[]; walk(a,b,'',out); rows+=[(n,p,str(x)[:300],str(y)[:300]) for p,x,y in out]
    print('  parts that differ:',ch)
csv.writer(open(S/'ab_cmp.csv','w')).writerows([('part','where','before','after'),*rows]); print(len(rows),'differences written')
