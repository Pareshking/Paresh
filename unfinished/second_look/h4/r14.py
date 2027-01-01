import sys,os,logging
C=os.getcwd(); sys.path.insert(0,C); logging.disable(50)
from scripts import newlook_night as N
from src.newlook.lib import night
from src.newlook.figures import stock as M
night._archive=lambda:None
g=M._whole_ground(N._site()); out=[]
for s in [s for s in g.px.columns if s in g.of]:
    try: q,y,a=M.quarters_of(g,s)
    except Exception as e: print(s,e); continue
    if a['lender'] or not q: continue
    b=q[-1]; w=next((r for r in q if r['e']==f"{int(b['e'][:4])-1}{b['e'][4:]}"),None)
    if w and b.get('told') and not w.get('told') and b['ex'] and b['alt']['ex']: out.append((s,b['ex'],b['alt']['ex'],w['ex'],b['ex']/b['alt']['ex']-1,b['asfiled'],w['asfiled'],b.get('odd'),w.get('odd')))
print(len(out)); out=[o for o in out if abs(o[4])>.0005 and not any(o[5:])]; print(len(out)); print('over 2%',sum(abs(o[4])>=.02 for o in out))
for o in sorted(out,key=lambda o:-abs(o[4]))[:40]: print(o)
