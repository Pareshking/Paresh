import pandas as pd, sys
sys.path.insert(0,sys.argv[2])
from src.loaders import results_told as rt
d=pd.read_parquet(sys.argv[1])
r=pd.read_csv(sys.argv[2]+"/data/results_told.csv",keep_default_na=False,dtype=str)
r["told"]=pd.to_datetime(r.told)
pub=d[d["type"].str.contains(r"publish.*result",case=False)]
print("publish by year",pub.groupby(pub["at"].dt.year).size().to_dict())
for y in (2009,2012,2016,2019,2021,2024):
    for t in pub[pub["at"].dt.year==y]["text"].head(4): print(y,t[:230])
d["told"]=d["at"].dt.floor("min")
m=r.merge(d[["symbol","told","type","text"]],on=["symbol","told"],how="left")
m["y"]=m.told.dt.year
print("rows",len(r),"matched",m.drop_duplicates(["symbol","quarter"])["type"].notna().mean())
k=m[m["type"].fillna("").str.contains(r"publish.*result",case=False)]
print("told by 'publish audited results':",len(k.drop_duplicates(["symbol","quarter"])),k.groupby("y").size().to_dict())
for t in k["text"].head(12): print("  ",t[:250])
print(m.groupby("y")["type"].agg(lambda s:s.fillna("none").value_counts().head(8).to_dict()).to_dict())
