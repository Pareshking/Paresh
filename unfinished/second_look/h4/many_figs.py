"""many_figs.py <site copy> <out folder> <list file or 'ALL'> [pp]: the stock page's figures of many shares, one ground"""
import sys,os,logging,json,time
C,OUT,L=sys.argv[1:4]; os.makedirs(OUT,exist_ok=True); OUT=os.path.abspath(OUT); L=os.path.abspath(L) if L!='ALL' else L
os.chdir(C); sys.path.insert(0,C); logging.disable(logging.CRITICAL)
from scripts import newlook_night as N
from src.newlook.lib import night, price_to_profit as P, profits, names
from src.newlook import frame
from src.newlook.figures import stock as M
import pandas as pd
night._archive=lambda:None
t=time.time(); g=M._whole_ground(N._site()); print('ground',round(time.time()-t,1),flush=True)
if 'pp' in sys.argv:
    syms=[s for s in g.px.columns if s in g.of]
    T=P.table(syms,g.inputs); rows=[]
    for s in syms:
        q,y,about=M.quarters_of(g,s)
        w=q[-4:]; ex=sum(r['ex'] for r in w) if len(w)==4 and all(r['ex'] is not None for r in w) else None
        rows.append([s,T.at[s,'without'],T.at[s,'business_a_share'],T.at[s,'why_without'],T.at[s,'filed'],ex,about['lender'],sum(bool(r['asfiled']) for r in w),sum(bool(r.get('odd')) for r in w)])
    pd.DataFrame(rows,columns=['s','without','biz','why','filed','ex4','lender','asfiled4','odd4']).to_csv(OUT+'/pp.csv',index=False)
    json.dump({k:v for k,v in g.middle.items()},open(OUT+'/middle.json','w')); print('pp',len(rows),round(time.time()-t,1),flush=True)
if L!='ALL' and L!=os.path.abspath('NONE'):
    for s in open(L).read().split():
        try: open(f'{OUT}/{s}.json','wb').write(frame.text(M.page(g,s)))
        except Exception as e: print('FAIL',s,type(e).__name__,str(e)[:200])
print('done',round(time.time()-t,1))
