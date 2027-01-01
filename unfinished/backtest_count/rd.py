import zipfile,io,pandas as pd,glob
N='/tmp/claude-0/s/023438141657/scratchpad/bt_work/nse/'
def rd(f): z=zipfile.ZipFile(N+f); return pd.read_csv(io.BytesIO(z.read(z.namelist()[0])))
W=[('cm29FEB2000bhav.csv.zip','VIKASWSP'),('cm31MAR2000bhav.csv.zip','GTL|GLOBALTELE|GLOBTEL'),('cm31MAR2000bhav.csv.zip','SATYAMCOMP'),('cm31JUL2001bhav.csv.zip','ABAN'),('cm30JUN2003bhav.csv.zip','GODAVRFERT'),('cm31OCT2007bhav.csv.zip','STCINDIA'),('cm31MAR2009bhav.csv.zip','AKRUTI|HUBTOWN'),('cm30SEP2015bhav.csv.zip','CASTEX|AMTEKINDIA'),('cm28SEP2018bhav.csv.zip','IBVENTURES|DHANI'),('cm30JUN2020bhav.csv.zip','SUZLON'),('cm28FEB2023bhav.csv.zip','ATGL')]
for f,s in W:
    d=rd(f); d.columns=[c.strip() for c in d.columns]; x=d[d['SYMBOL'].astype(str).str.contains('^(?:'+s+')')]; x=x.assign(pct=(x.CLOSE/x.PREVCLOSE-1)*100); print(f[:11],x[['SYMBOL','SERIES','OPEN','HIGH','LOW','CLOSE','PREVCLOSE','TOTTRDQTY','pct']].round(2).to_string(header=False,index=False))
d=rd('BhavCopy_NSE_CM_0_0_0_20260930_F_0000.csv.zip'); x=d[d.TckrSymb=='STLTECH']; print('30SEP2026',x[['TckrSymb','SctySrs','OpnPric','HghPric','LwPric','ClsPric','PrvsClsgPric','TtlTradgVol']].to_string(header=False,index=False))
