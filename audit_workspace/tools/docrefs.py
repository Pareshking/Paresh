import os,sys,re,subprocess,csv
from collections import defaultdict
os.chdir(sys.argv[1]); W="audit_workspace/mech/"
allf=set(f for f in subprocess.check_output(["git","ls-files"]).decode().split("\n") if f)
dirs=set()
for f in allf:
    d=os.path.dirname(f)
    while d: dirs.add(d); d=os.path.dirname(d)
names=set()
for s in csv.DictReader(open(W+"symbols.tsv"),delimiter="\t"): names.add(s["qualname"].split(".")[-1])
# also mjs/js function names
for f in allf:
    if f.endswith((".mjs",".js")) and "lightweight" not in f:
        for m in re.finditer(r"function\s+(\w+)|const\s+(\w+)\s*=\s*(?:async\s*)?\(",open(f).read()): names.add(m.group(1) or m.group(2))
ign=[l.strip() for l in open(".gitignore") if l.strip() and not l.startswith("#")]
top=("src/","scripts/","tests/","data/","docs/","static/",".github/","r2/","research/","nse_index_rebuild/","reports/","app.py")
md=[f for f in allf if f.endswith(".md")]
broken_paths=defaultdict(list); broken_funcs=defaultdict(list)
for f in md:
    for i,line in enumerate(open(f,errors="replace"),1):
        for tok in re.findall(r"`([^`\n]{2,160})`",line):
            t=tok.strip()
            # path refs
            p=re.split(r"[\s:(#]",t)[0].rstrip(".,;")
            if p.startswith(top) and ("/" in p or p=="app.py"):
                p2=p.rstrip("/")
                if "*" in p2 or "<" in p2 or "{" in p2: continue
                mod,_,sym=p2.rpartition(".")
                if p2 in allf or p2 in dirs: pass
                elif mod+".py" in allf and re.search(r"(?m)^\s*(def|class)\s+"+re.escape(sym)+r"\b|^"+re.escape(sym)+r"\s*[:=]",open(mod+".py").read()): pass
                elif any(p2.startswith(g.strip("/")) or p2.endswith(g.lstrip("*")) for g in ign if g not in("*.log",)): pass
                else: broken_paths[f].append((i,p2))
            # function refs like foo() or module.foo()
            m=re.fullmatch(r"(?:[\w.]+\.)?([a-z_][a-z0-9_]{3,})\(\)?",t)
            if m and "(" in t:
                n=m.group(1)
                if n not in names and n not in ("print","open","len","range","main","pct_change","rolling","shift","cummax","fillna","to_parquet","to_csv","read_csv","read_parquet","resample","groupby","apply","merge","concat","isoformat","strftime","date","today","now","sqrt","log","mean","std","sum","max","min","round","sorted","zip","set","dict","list","tuple","int","float","str","bool","rerun","cache_data","cache_resource","st","html","markdown","dataframe","exists","glob","get","replace","dropna","ffill","bfill","reindex","iloc","loc","astype","clip","diff","cumprod","pow","exp","ewm","rank","quantile","median","head","tail","copy","describe","info","value_counts","unique","nunique","sort_values","sort_index","set_index","reset_index","pivot","melt","stack","unstack","transpose","items","keys","values","append","extend","update","pop","remove","insert","index","count","join","split","strip","lower","upper","startswith","endswith","format","encode","decode","read","write","close","mkdir","unlink","rename","stat","is_file","is_dir","iterdir","rglob","dumps","loads","dump","load","sleep","time","perf_counter","monotonic","randint","random","choice","shuffle","seed","normal","uniform","array","zeros","ones","arange","linspace","where","isnan","isfinite","nan","inf","abs","all","any","enumerate","filter","map","reduce","isinstance","hasattr","getattr","setattr","type","super","property","staticmethod","classmethod","iter","next","hash","id","vars","dir","help","input","eval","exec","compile","globals","locals","callable","issubclass","object","sorted","reversed","slice","frozenset","bytes","bytearray","memoryview","complex","divmod","chr","ord","hex","oct","bin","ascii","repr","breakpoint","fetch","then","catch","querySelector","addEventListener","setTimeout","goto","evaluate","waitForSelector","click","fill","press","screenshot","launch","newPage","expanding","agg","transform","nlargest","nsmallest","between","isin","notna","isna","to_datetime","to_numeric","date_range","bdate_range","Timestamp","Timedelta","tz_localize","tz_convert","normalize","floor","ceil","asfreq","interpolate","corr","cov","var","skew","kurt","cumsum","cummin","idxmax","idxmin","argmax","argmin","nanmean","nanstd","percentile","polyfit","log1p","expm1","st_autorefresh","experimental_rerun","columns","metric","tabs","expander","container","empty","sidebar","selectbox","radio","checkbox","slider","button","download_button","text_input","number_input","date_input","multiselect","plotly_chart","altair_chart","line_chart","bar_chart","area_chart","image","write","caption","code","latex","divider","toast","spinner","progress","status","fragment","dialog","switch_page","navigation","Page","query_params","session_state","secrets","set_page_config","columns"):
                    broken_funcs[f].append((i,t))
with open(W+"doc_broken_refs.md","w") as o:
    tot_p=sum(len(v) for v in broken_paths.values()); tot_f=sum(len(v) for v in broken_funcs.values())
    o.write(f"# Doc references to repo paths and functions that do not exist at HEAD\n\nPaths: {tot_p} in {len(broken_paths)} docs. Functions: {tot_f} in {len(broken_funcs)} docs.\n`CHANGELOG.md` and `docs/archive/` are history: listed separately, a stale reference there is expected.\n\n")
    for title,cond in (("Living docs",lambda f: not f.startswith("docs/archive") and f!="CHANGELOG.md"),("History (CHANGELOG, docs/archive)",lambda f: f.startswith("docs/archive") or f=="CHANGELOG.md")):
        o.write(f"## {title}\n\n")
        for f in sorted(set(broken_paths)|set(broken_funcs)):
            if not cond(f): continue
            o.write(f"### {f}\n")
            for i,p in broken_paths.get(f,[]): o.write(f"- path `{p}` at line {i}\n")
            for i,p in broken_funcs.get(f,[]): o.write(f"- function `{p}` at line {i}\n")
            o.write("\n")
live_p=sum(len(v) for f,v in broken_paths.items() if not f.startswith("docs/archive") and f!="CHANGELOG.md")
live_f=sum(len(v) for f,v in broken_funcs.items() if not f.startswith("docs/archive") and f!="CHANGELOG.md")
print("total broken paths",tot_p,"funcs",tot_f,"| living docs: paths",live_p,"funcs",live_f)
