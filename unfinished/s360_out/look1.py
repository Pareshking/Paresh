import pandas as pd, sys
pd.set_option("display.width",250,"display.max_colwidth",140,"display.max_rows",400)
d=pd.read_parquet(sys.argv[1])
d["y"]=d["at"].dt.year
d["mid"]=d["at"].eq(d["at"].dt.normalize())
print(d.groupby("y").agg(n=("mid","size"),midnight=("mid","mean"),out=("out",lambda s:s.notna().mean()),outmid=("out",lambda s:(s==s.dt.normalize()).mean()),isin=("isin",lambda s:s.fillna("").ne("").mean()),text=("text",lambda s:s.fillna("").ne("").mean()),file=("file",lambda s:s.fillna("").ne("").mean())))
for y in (2006,2008,2010,2012,2014,2016,2017,2018,2019):
    k=d[d.y==y]
    r=k[(k["type"].fillna("")+" "+k["text"].fillna("")).str.contains(r"result|outcome|financial",case=False)]
    print("\n",y,len(k)); print(r["type"].value_counts().head(25))
