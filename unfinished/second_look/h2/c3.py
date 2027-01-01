from base import *
R=pd.read_parquet(F+'rankings.parquet').Symbol.tolist(); X=LONG[R]
hi=X.rolling(252,min_periods=1).max(); lo=X.rolling(252,min_periods=1).min()
print('highs20',(X>=hi*0.999).iloc[-20:].any().sum(),'lows20',(X<=lo*1.001).iloc[-20:].any().sum(), X.index[-20].date())
