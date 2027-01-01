import sys,os,logging,re,json
C=os.getcwd(); sys.path.insert(0,C); logging.disable(50)
from scripts import newlook_night as N
from src.newlook.lib import night, price_to_profit as P, profits
from src.newlook.figures import stock as M
from dataclasses import replace
import pandas as pd, numpy as np
night._archive=lambda:None
g=M._whole_ground(N._site()); syms=[s for s in g.px.columns if s in g.of]; X=g.inputs
T0=P.table(syms,X)
chart={}; odd={}
for s in syms:
    q,y,a=M.quarters_of(g,s); w=q[-4:]
    if a['lender'] or len(w)<4 or any(r['ex'] is None for r in w): continue
    chart[s]=sum(r['ex'] for r in w); odd[s]=any(r['asfiled']=='tax' for r in w)
Q=X.quarters; cnt=profits.counted(Q); Q1=Q.assign(rulecore=cnt['core'])
orig=P._One._business
def biz(z,everything):
    a=orig(z,everything); rows=[]
    for i,r in enumerate(z):
        v=r.rulecore if r.rulecore==r.rulecore else a[0][i]; rows.append((v,v,v,v))
    return tuple([float(v) for v in c] for c in zip(*rows))
P._One._business=staticmethod(biz)
T1=P.table(syms,replace(X,quarters=Q1))
Q2=Q1.assign(net_profit=Q1['f_net'].where(cnt['told'],Q1['net_profit']))
T2=P.table(syms,replace(X,quarters=Q2))
P._One._business=staticmethod(orig)
rows=[]
for s in chart:
    b0=T0.at[s,'business_a_share']; 
    if T0.at[s,'without'] is None or T0.at[s,'without']!=T0.at[s,'without']: continue
    rows.append([s,odd[s],b0,T1.at[s,'business_a_share'],T2.at[s,'business_a_share'],chart[s],T0.at[s,'profit_a_share'],T0.at[s,'without']])
d=pd.DataFrame(rows,columns='s odd b0 b1 b2 chart filed times'.split())
d['tot']=d.chart/d.b0-1; d['tax']=d.b1/d.b0-1; d['round']=d.b2/d.b1-1; d['own']=d.chart/d.b2-1
d.to_csv('/tmp/claude-0/s/023438141657/scratchpad/audit2/h4/dec.csv',index=False)
n=d[~d.odd]; m=n[n.tot.abs()>.01]; print(len(n),len(m),(n.tot.abs()>.03).sum())
m=m.assign(cause=m[['tax','round','own']].abs().idxmax(axis=1)); print(m.cause.value_counts()); print(m[m.tot.abs()>.03].cause.value_counts())
print(m.sort_values('tot',key=abs,ascending=False).round(4).to_string())
