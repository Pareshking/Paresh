import ast, os, sys, re, subprocess
from collections import defaultdict
os.chdir(sys.argv[1]); W="audit_workspace/mech/"
allf=[f for f in subprocess.check_output(["git","ls-files"]).decode().split("\n") if f]
py=[f for f in allf if f.endswith(".py")]
mod2file={}
for f in py:
    m=f[:-3].replace("/",".")
    if m.endswith(".__init__"): m=m[:-9]
    mod2file[m]=f
def resolve(modname):
    # longest prefix that is a module
    parts=modname.split(".")
    for i in range(len(parts),0,-1):
        m=".".join(parts[:i])
        if m in mod2file: return [mod2file[m]]
    return []
edges=defaultdict(set); lazy=defaultdict(set)
for f in py:
    tree=ast.parse(open(f).read())
    pkg=f[:-3].replace("/",".").rsplit(".",1)[0] if "/" in f else ""
    if f.endswith("__init__.py"): pkg=f[:-12].replace("/",".")
    # top-level vs function-level imports
    toplevel_nodes=set()
    for n in tree.body:
        for x in ast.walk(n):
            if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)): break
            toplevel_nodes.add(id(x))
    for n in ast.walk(tree):
        tgts=[]
        if isinstance(n,ast.Import):
            tgts=[a.name for a in n.names]
        elif isinstance(n,ast.ImportFrom):
            base=n.module or ""
            if n.level:
                b=pkg.split(".")
                b=b[:len(b)-(n.level-1)] if n.level>1 else b
                base=".".join([p for p in b if p]+([base] if base else []))
            tgts=[base]+[base+"."+a.name for a in n.names]
        for t in tgts:
            rs=resolve(t)
            if not rs and t:
                sib=os.path.join(os.path.dirname(f),t.split(".")[0]+".py")
                if sib in mod2file.values(): rs=[sib]
                else:
                    same=[g for g in mod2file.values() if g.startswith("scripts/") and os.path.basename(g)==t.split(".")[0]+".py"]
                    if len(same)==1 and "sys.path" in open(f).read(): rs=same
                for sub in ("research",):
                    cand=os.path.join(os.path.dirname(f),sub,t.split(".")[-1]+".py")
                    if t.startswith(sub+".") and cand in mod2file.values(): rs=[cand]
            for r in rs:
                if r!=f: edges[f].add(r)
    # importlib / string references
    src=open(f).read()
    for m in re.finditer(r'import_module\(\s*["\']([\w.]+)["\']',src):
        for r in resolve(m.group(1)): edges[f].add(r)
    for m in re.finditer(r'["\']((?:scripts|src|nse_index_rebuild|r2|research|static)/[\w/.-]+\.(?:py|mjs|sh|js|css))["\']',src):
        if m.group(1) in allf and m.group(1)!=f: lazy[f].add(m.group(1))
    for m in re.finditer(r'["\'](?:-m["\'],\s*["\'])?((?:scripts|src)\.[\w.]+)["\']',src):
        for r in resolve(m.group(1)):
            if r!=f: lazy[f].add(r)
# js/mjs imports and static refs from python by basename
for f in allf:
    if f.endswith(('.mjs','.js')):
        t=open(f).read()
        for m in re.finditer(r'from\s+["\'](\.{1,2}/[\w./-]+)["\']|import\(\s*["\'](\.{1,2}/[\w./-]+)["\']',t):
            rel=m.group(1) or m.group(2)
            tgt=os.path.normpath(os.path.join(os.path.dirname(f),rel))
            if tgt in allf: edges[f].add(tgt)
for f in py:
    t=open(f).read()
    for g in allf:
        if g.startswith('static/') and (g.endswith('.js') or g.endswith('.css')) and os.path.basename(g) in t: lazy[f].add(g)
# package __init__ reachable when any submodule is
for f in py:
    d=os.path.dirname(f)
    while d:
        init=d+'/__init__.py'
        if init in allf and init!=f: edges[f].add(init)
        d=os.path.dirname(d)
# roots
ci_texts={}
for f in allf:
    if f.startswith(".github/") or f in("Dockerfile",) or f.endswith(".sh") or f.startswith(".devcontainer"):
        try: ci_texts[f]=open(f).read()
        except: pass
roots_prod=set(["app.py"]); root_src=defaultdict(set)
pat_path=re.compile(r'((?:scripts|src|nse_index_rebuild|r2|research|tests)/[\w/.-]+\.(?:py|mjs|js|sh))')
pat_mod=re.compile(r'-m\s+((?:scripts|src|nse_index_rebuild|r2|research)\.[\w.]+)')
pat_imp=re.compile(r'(?:from|import)\s+((?:scripts|src|nse_index_rebuild|r2|research)(?:\.[\w]+)*)')
for f,t in ci_texts.items():
    for wd in set(re.findall(r'working-directory:\s*([\w./-]+)',t)):
        for m in re.finditer(r'python3?\s+([\w.-]+\.py)',t):
            c=os.path.normpath(os.path.join(wd,m.group(1)))
            if c in allf: roots_prod.add(c); root_src[c].add(f)
    for m in pat_path.finditer(t):
        if m.group(1) in allf: roots_prod.add(m.group(1)); root_src[m.group(1)].add(f)
    for m in list(pat_mod.finditer(t))+list(pat_imp.finditer(t)):
        for r in resolve(m.group(1)): roots_prod.add(r); root_src[r].add(f)
# mjs/js referenced
def closure(roots):
    seen=set(); st=list(roots)
    while st:
        x=st.pop()
        if x in seen: continue
        seen.add(x)
        st.extend(edges.get(x,())); st.extend(lazy.get(x,()))
    return seen
prod=closure(roots_prod)
tests=[f for f in py if f.startswith("tests/")]
testreach=closure(tests)
# scripts referenced only from docs
docs_text="\n".join(open(f).read() for f in allf if f.endswith(".md"))
out=[]
nontest=[f for f in allf if not f.startswith("audit_workspace/") and (f.endswith(".py") or f.endswith(".mjs") or f.endswith(".js") or f.endswith(".sh")) and not f.startswith("tests/")]
cat=defaultdict(list)
for f in nontest:
    if f in prod: c="prod-reachable"
    elif f in testreach: c="TEST-ONLY"
    else:
        c="UNREACHABLE"
    indocs = f in docs_text or os.path.basename(f) in docs_text
    cat[c].append((f,indocs))
with open(W+"reachability.md","w") as o:
    o.write("# Reachability of non-test code\n\nRoots: `app.py` + every script/module named in `.github/**`, `Dockerfile`, `*.sh`, `.devcontainer`. Edges: static imports (top level and inside functions), `importlib.import_module`, and string paths/module names in code (subprocess calls).\n\n")
    o.write(f"- prod-reachable: {len(cat['prod-reachable'])}\n- TEST-ONLY (reached only from tests): {len(cat['TEST-ONLY'])}\n- UNREACHABLE (neither): {len(cat['UNREACHABLE'])}\n\n")
    for c in ("UNREACHABLE","TEST-ONLY"):
        o.write(f"## {c}\n\n| file | named in a doc? | lines |\n|---|---|---|\n")
        for f,d in sorted(cat[c]):
            n=sum(1 for _ in open(f))
            o.write(f"| {f} | {'yes' if d else 'no'} | {n} |\n")
        o.write("\n")
    o.write("## prod roots and where they are named\n\n")
    for r in sorted(roots_prod):
        o.write(f"- {r} <- {', '.join(sorted(root_src.get(r,{'(app entrypoint)'})))}\n")
for c in cat: print(c,len(cat[c]))
import json
json.dump({"prod":sorted(prod),"test":sorted(testreach),"edges":{k:sorted(v) for k,v in edges.items()},"lazy":{k:sorted(v) for k,v in lazy.items()}},open(W+"import_graph.json","w"))
