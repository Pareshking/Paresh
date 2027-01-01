import sys
S="/tmp/claude-0/s/023438141657/scratchpad"; R=S+"/w360"; sys.path.insert(0,R)
import pandas as pd, logging; logging.disable(50)
from src.loaders.nse_identity import isin_history, current_isins, symbol_changes, auto_renames
d=pd.read_parquet(S+"/s360/out/ann_col.parquet"); d["iss"]=d["isin"].str[:7]
ih=isin_history(); cur=current_isins(); ch=symbol_changes(); print(ch.columns.tolist())
miss=['3IINFOTECH','8KMILES','ABBOTINDIA','AGCNET','ALOKTEXT','ANDPAPER','ATFL','BAGMANE','BIRET','CASTROL','CHEMPLAST','CLNINDIA','DHFL','EMBASSY','GAMMNINFRA','GUJFLUORO','HEXAWARE','HOTELEELA','ICICIPRULI','INEOSSTYRO','KENNAMET','KPIT','MAHSCOOTER','MID-DAY','ORCHIDPHAR','RNAVAL','RUCHISOYA','SEINV','SONASTEER','SPICEJET','SUJANATOW','SUNCLAYLTD','SUPPETRO','TAJGVK','TCIEXP','TIDEWATER','TUBEINVEST','YAARII','ZEENEWS','ZUARIAGRO']
px=set(pd.read_parquet(S+"/rel/nse_long_close.parquet").columns)
for s in miss:
    iss=set(ih[ih.symbol==s]["isin"].str[:7])|({cur[s][:7]} if s in cur else set())
    k=d[d.iss.isin(iss)] if iss else d.iloc[:0]
    c=ch[(ch.iloc[:,1]==s)|(ch.iloc[:,2]==s)] if True else None
    print(s,iss,k.symbol.value_counts().to_dict(),"cols",[x in px for x in k.symbol.unique()],"| changes",[tuple(map(str,r)) for r in ch[(ch==s).any(axis=1)].values.tolist()][:3])
