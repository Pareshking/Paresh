import re
src=open('s6.py').read().split('# 1000')[1]
pre=open('s6.py').read().split('# nano')[0]
exec(pre); 
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec('# '+src.split('print((endw*100)')[0])
a=ser; b=pd.read_pickle('ser750.pkl')['2026-11-02':]; a=a/a.iloc[0]; b=b/b.iloc[0]
print('since 2 Nov: N1000 %.4f TM %.4f'%(a.iloc[-1]-1,b.iloc[-1]-1)); r=a.pct_change(); q=b.pct_change(); print('corr',r.corr(q)); 
for s,e in [('2026-11-02','2026-11-30'),('2026-11-30','2026-12-31')]: print(s,e,a[e]/a[s]-1,b[e]/b[s]-1)
g=(b-a)*100; print(g.iloc[::5].round(1).to_dict()); 
f=sc['ETERNAL'].dropna(); print('eternal',f.iloc[-1],[ (d,f.iloc[-1]/f[:d].iloc[-1]-1) for d in ['2026-10-01','2026-09-30','2026-07-01','2026-06-30']])
