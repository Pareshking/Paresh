import ast, os, sys, hashlib, subprocess, re, json
from collections import defaultdict, Counter
os.chdir(sys.argv[1])
W="audit_workspace/mech/"
files=[f for f in subprocess.check_output(["git","ls-files","*.py"]).decode().split("\n") if f]
def norm_hash(node):
    # hash of body with docstring removed, names kept
    n=ast.parse(ast.unparse(node))
    fn=n.body[0]
    body=fn.body
    if body and isinstance(body[0],ast.Expr) and isinstance(getattr(body[0],'value',None),ast.Constant) and isinstance(body[0].value.value,str):
        body=body[1:]
    s="\n".join(ast.dump(b,annotate_fields=False) for b in body)
    return hashlib.md5(s.encode()).hexdigest()[:10], len(body)
def body_hash_noname(node):
    # args + body structure
    try:
        h,_=norm_hash(node); return h
    except Exception: return "ERR"
sym=[]; parse_err=[]
consts=defaultdict(list)  # value -> [(file,line)]
toplevel_assign=[]
for f in files:
    try:
        src=open(f,encoding="utf-8").read(); tree=ast.parse(src)
    except Exception as e:
        parse_err.append((f,str(e))); continue
    test = f.startswith("tests/")
    def walk(node, prefix, cls=False):
        for ch in ast.iter_child_nodes(node):
            if isinstance(ch,(ast.FunctionDef,ast.AsyncFunctionDef)):
                kind="method" if cls else ("func" if prefix=="" else "nested")
                q=prefix+ch.name
                sym.append(dict(file=f,kind=kind,name=ch.name,qual=q,start=ch.lineno,end=ch.end_lineno,hash=body_hash_noname(ch),test=test))
                walk(ch,q+".",False)
            elif isinstance(ch,ast.ClassDef):
                q=prefix+ch.name
                sym.append(dict(file=f,kind="class",name=ch.name,qual=q,start=ch.lineno,end=ch.end_lineno,hash="",test=test))
                walk(ch,q+".",True)
            else:
                walk(ch,prefix,cls)
    walk(tree,"")
    for node in tree.body:
        if isinstance(node,(ast.Assign,ast.AnnAssign)):
            tgts = node.targets if isinstance(node,ast.Assign) else [node.target]
            for t in tgts:
                if isinstance(t,ast.Name) and t.id.isupper():
                    try: v=ast.unparse(node.value)
                    except Exception: v="?"
                    toplevel_assign.append((f,node.lineno,t.id,v[:120],test))
    if not test:
        for node in ast.walk(tree):
            if isinstance(node,ast.Constant) and isinstance(node.value,(int,float)) and not isinstance(node.value,bool):
                consts[node.value].append((f,node.lineno))
with open(W+"symbols.tsv","w") as o:
    o.write("file\tkind\tqualname\tstart\tend\tbody_hash\n")
    for s in sym: o.write(f"{s['file']}\t{s['kind']}\t{s['qual']}\t{s['start']}\t{s['end']}\t{s['hash']}\n")
print("parse errors:",parse_err)
print("symbols:",Counter(s['kind'] for s in sym), "non-test:",sum(1 for s in sym if not s['test']))
# duplicate top-level function names in non-test code
by=defaultdict(list)
for s in sym:
    if not s['test'] and s['kind']=="func": by[s['name']].append(s)
dups={k:v for k,v in by.items() if len(v)>1 and not k.startswith("__")}
with open(W+"duplicate_function_names.md","w") as o:
    o.write(f"# Top-level function names defined in more than one non-test file ({len(dups)} names)\n\n")
    o.write("`same-body` = identical AST body (docstring stripped). `DRIFT` = same name, different bodies.\n\n")
    for k in sorted(dups,key=lambda k:-len(dups[k])):
        v=dups[k]; hs=set(x['hash'] for x in v)
        tag="same-body" if len(hs)==1 else ("DRIFT" if len(hs)==len(v) else "partial-copy")
        o.write(f"## `{k}` x{len(v)} [{tag}]\n")
        for x in v: o.write(f"- {x['file']}:{x['start']}-{x['end']} hash={x['hash']} ({x['end']-x['start']+1} lines)\n")
        o.write("\n")
print("dup names:",len(dups))
# identical bodies with >=4 lines across files (any name)
bh=defaultdict(list)
for s in sym:
    if not s['test'] and s['kind'] in("func","method","nested") and s['end']-s['start']>=4: bh[s['hash']].append(s)
cp={h:v for h,v in bh.items() if len(v)>1 and len(set(x['file'] for x in v))>1}
with open(W+"duplicate_bodies.md","w") as o:
    o.write(f"# Identical function bodies (>=5 lines) in more than one non-test file ({len(cp)} groups)\n\n")
    for h,v in sorted(cp.items(),key=lambda kv:-(kv[1][0]['end']-kv[1][0]['start'])):
        o.write(f"## body {h} ({v[0]['end']-v[0]['start']+1} lines) x{len(v)}\n")
        for x in v: o.write(f"- {x['file']}:{x['start']}-{x['end']} `{x['qual']}`\n")
        o.write("\n")
print("copy bodies groups:",len(cp))
# constants census (non-test)
skip={0,1,2,-1,3,0.5,10,100,1.0,0.0}
with open(W+"numeric_literals.tsv","w") as o:
    o.write("value\tn_occurrences\tn_files\tfiles(first 12, with lines)\n")
    for v,occ in sorted(consts.items(),key=lambda kv:-len(set(f for f,_ in kv[1]))):
        nf=len(set(f for f,_ in occ))
        fl=defaultdict(list)
        for f,l in occ: fl[f].append(l)
        s="; ".join(f"{f}:{','.join(map(str,ls[:6]))}" for f,ls in list(fl.items())[:12])
        o.write(f"{v!r}\t{len(occ)}\t{nf}\t{s}\n")
with open(W+"uppercase_constants.tsv","w") as o:
    o.write("file\tline\tname\tvalue\n")
    for f,l,n,v,t in toplevel_assign:
        if not t: o.write(f"{f}\t{l}\t{n}\t{v}\n")
# same UPPERCASE const name defined in multiple files
cn=defaultdict(list)
for f,l,n,v,t in toplevel_assign:
    if not t: cn[n].append((f,l,v))
with open(W+"duplicate_constants.md","w") as o:
    d={k:v for k,v in cn.items() if len(set(x[0] for x in v))>1}
    o.write(f"# UPPERCASE module constants defined in more than one non-test file ({len(d)} names)\n\n")
    for k in sorted(d,key=lambda k:-len(d[k])):
        vals=set(x[2] for x in d[k])
        tag="CONFLICT" if len(vals)>1 else "same-value"
        o.write(f"## `{k}` x{len(d[k])} [{tag}]\n")
        for f,l,v in d[k]: o.write(f"- {f}:{l} = `{v}`\n")
        o.write("\n")
print("dup consts:",len(d), "conflicting:",sum(1 for k in d if len(set(x[2] for x in d[k]))>1))
