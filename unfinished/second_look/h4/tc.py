import sys,os,logging,re
C=os.getcwd(); sys.path.insert(0,C); logging.disable(50)
from scripts import newlook_night as N
from src.newlook.lib import night, price_to_profit as P, stock_words as W
from src.newlook.figures import stock as M
from types import SimpleNamespace as NS
night._archive=lambda:None
g=M._whole_ground(N._site()); syms=[s for s in g.px.columns if s in g.of]; T=P.table(syms,g.inputs); n=0
for s in syms:
    q,y,a=M.quarters_of(g,s)
    if a['lender'] or not q: continue
    t=T.at[s,'without']; t=None if t is None or t!=t else float(t)
    f=NS(d={'q':M.as_filed(q)},price={'close':float(g.px[s].dropna().iloc[-1])})
    x=W.two_counts(f,t)
    if x: n+=1; print(s,x)
print(n)
print('-- no times on top, the chart has a profit')
for s in syms:
    q,y,a=M.quarters_of(g,s)
    if a['lender'] or len(q)<4 or not any(r['asfiled']=='tax' for r in q[-4:]): continue
    t=T.at[s,'without']
    if t is None or t!=t:
        e=[r['ex'] for r in q[-4:]]; print(s,T.at[s,'why_without'],'|',T.at[s,'why_filed'],'|',None if None in e else round(sum(e),3))
