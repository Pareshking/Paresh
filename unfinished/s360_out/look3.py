import pandas as pd, sys
d=pd.read_parquet(sys.argv[1]); d["y"]=d["at"].dt.year
for y,syms in ((2007,["INFY","INFOSYSTCH"]),(2008,["TATASTEEL"]),(2009,["TATASTEEL"]),(2010,["RELIANCE","PAGEIND"]),(2011,["SUPREMEIND","LT"]),(2012,["ITC"]),(2014,["PAGEIND"])):
    k=d[(d.y==y)&(d.symbol.isin(syms))]
    k=k[(k["type"]+" "+k["text"]).str.contains("result|outcome|financial|quarter|audited|limited review|profit",case=False)]
    print("\n##",y,syms,len(k))
    for r in k.head(26).itertuples(): print(r.symbol,r.at,"|",r.type[:60],"|",r.text[:170].replace("\n"," "))
