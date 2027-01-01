import sys,os,logging
C=os.getcwd(); sys.path.insert(0,C); logging.disable(50)
from scripts import newlook_night as N
from src.newlook.lib import night, price_to_profit as P, profits
from src.newlook.figures import stock as M
import pandas as pd, numpy as np
night._archive=lambda:None
g=M._whole_ground(N._site()); X=g.inputs
cap={}
ob,obo=P._One._business,P._borne
def biz(z,e):
    r=ob(z,e); cap['core']=r[0]; return r
def bo(z,e,gg):
    r=obo(z,e,gg); cap.setdefault('g',[]).append((len(z),gg,r[0])); return r
P._One._business=staticmethod(biz); P._borne=bo
pd.set_option('display.width',260)
for s in sys.argv[1:]:
    cap.clear(); t=P.table([s],X).loc[s]; tg=cap.get('g',[])[:]; core=cap['core']
    cap.pop('g',None); q,y,a=M.quarters_of(g,s); cg=[v for v in cap.get('g',[]) if v[0]>4]
    r=X.quarters[X.quarters.symbol==s].tail(13); r=P.with_parts(r.copy(),X).tail(4)
    v=pd.DataFrame({'end':r.quarter_end.dt.strftime('%y-%m'),'net':r.net_profit,'f_net':r.f_net,'owners':r.f_owners,'eps':r.eps,'pbt':r.w_before,'rate':r.w_rate,'once':r.w_once,'other':r.w_other,'usual':r.w_usual,'oi':r.other_income,'tax%':r.tax_pct,'core_times':core,'core_chart':r.core,'ex_chart':[k['ex'] for k in q[-4:]]})
    print(f"== {s} price {t['price']} times {t['without']:.1f} biz {t['business_a_share']:.3f} chart {sum(k['ex'] for k in q[-4:]):.3f}"); print(v.round(3).to_string(index=False)); print('   g times',[(round(b,3),[round(z,1) for z in c]) for n,b,c in tg][:1],' g chart',[(round(b,3),[round(z,1) for z in c[-4:]]) for n,b,c in cg][:1], 'counts', X.counts.get(s,[])[-5:])
