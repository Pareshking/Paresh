import pandas as pd,pickle,numpy as np,collections
W='/tmp/claude-0/s/023438141657/scratchpad/bt_work/'
w=pickle.load(open(W+'v2/w61.pkl','rb')); e=pd.read_pickle(W+'early_bars.pkl'); e=e[e.company.isin([x[1] for x in w])]; l=pd.read_pickle(W+'late_bars.pkl')
l=l[l['col'].isin([x[1] for x in w])]
key='col'
n=collections.Counter(); out=[]
for kind,c,due,done,lk,mv in w:
    g=(e[e.company==c] if due<pd.Timestamp('2008-01-02') else l[l[key]==c]).sort_values('date'); 
    if 'series' in g: g=g[~g.series.astype(str).isin(['N1','N2','P1','D1','BL'])]
    r=g[g.date==due]; pr=g[g.date<due].tail(1)
    if not len(r): n['no row']+=1; out.append((kind,c,str(due.date()),'no row')); continue
    r=r.sort_values('value',ascending=False).iloc[0]; one=abs(r.high-r.low)<1e-9; ch=(r.close/pr.close.iloc[0]-1)*100 if len(pr) else np.nan; end=(r.close==r.high if kind=='purchase' else r.close==r.low)
    n[('one price' if one else 'other prices too',abs(lk))]+=1; n['closed at the day\'s '+('high' if kind=='purchase' else 'low')+': '+str(end)]+=1; out.append((kind,c,str(due.date()),round(ch,2),float(r.low),float(r.high),float(r.close),lk,end))
print(dict(n)); 
for x in out:
    if x[3]=='no row' or not x[-1] or (x[7] in(1,-1))==(x[4]==x[5]) : print('CHECK',x)
print([x for x in out if abs(x[3])>21])
