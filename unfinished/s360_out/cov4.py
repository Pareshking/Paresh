import sys
S="/tmp/claude-0/s/023438141657/scratchpad"; R=S+"/w360"; sys.path.insert(0,R)
import pandas as pd, numpy as np, logging, warnings; logging.disable(50); warnings.filterwarnings("ignore")
from src.loaders import results_told as rt
d=pd.read_parquet(S+"/s360/ann/nse_announcements.parquet",columns=["symbol","isin","at","type","text"])
d=d[d["at"]<"2019-07-01"].reset_index(drop=True)
t=rt.told(d).join(d[["type","text"]])
t["y"]=t["at"].dt.year
cl=t[~t.plain]
print(cl.groupby("y")["type"].agg(lambda s:s.str.replace(r"\d.*","",regex=True).value_counts().head(9).to_dict()).to_string())
# clear ones whose named period is not the last quarter
last=(cl["at"]-pd.Timedelta(days=1)).dt.to_period("Q").dt.start_time-pd.Timedelta(days=1)
print("names period",cl.groupby("y")["of"].apply(lambda s:s.notna().mean()).round(2).to_dict())
x=cl[cl["of"].notna()&(cl["of"]!=last)]; print("other than last quarter",(len(x)/len(cl))); print(x.groupby("y").size().to_dict())
for r in x.sample(25,random_state=1).itertuples(): print(r.symbol,r.at,r.of.date(),"|",r.type[:40],"|",r.text[:200])
