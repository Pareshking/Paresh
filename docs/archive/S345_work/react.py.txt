# latest reaction to results known at each row, per share: react.npz for mc6 and m750
import sys,glob,json,numpy as np,pandas as pd;S='/tmp/claude-0/s/193589310734/scratchpad/';sys.path.insert(0,'/home/user/Paresh')
from src.loaders.nse_identity import auto_renames
R=[];nob=0
for f in glob.glob(S+'res/idx/*.json'):
    new=f.split('/')[-1][0]=='I'
    for x in json.load(open(f)):
        if new:
            if 'Financial' not in (x.get('type') or ''):continue
            R.append((x['symbol'],x['qe_Date'],x.get('broadcast_Date') or x.get('creation_Date')))
        else:R.append((x['symbol'],x['toDate'],x.get('broadCastDate') or x.get('exchdisstime')))
d=pd.DataFrame(R,columns=['s','q','b']);d['q']=pd.to_datetime(d.q.str.title(),format='%d-%b-%Y',errors='coerce');d['b']=pd.to_datetime(d.b.str.title(),format='%d-%b-%Y %H:%M:%S',errors='coerce')
print('rows',len(d),'no time',d.b.isna().sum(),'no quarter',d.q.isna().sum());d=d.dropna().sort_values('b').drop_duplicates(['s','q']);lag=(d.b.dt.normalize()-d.q).dt.days
print('lag days',lag.describe().round().to_dict());d=d[(lag>0)&(lag<=120)];print('kept',len(d),d.b.min(),d.b.max());print(d.groupby(d.b.dt.year).size().to_dict())
now={o:v['new_symbol'] for o,v in auto_renames().items()}
for F in('mc6','m750'):
    b=np.load(S+F+'/base.npz');D=pd.DatetimeIndex(b['dates']);cols=list(b['cols']);at={c:i for i,c in enumerate(cols)};ff=b['ff'];q=np.load(S+F+'/day0.npz')
    mem=pd.DataFrame(q['mem'],index=D[q['at']]).reindex(D,method='ffill').fillna(False).astype(bool).to_numpy();r=np.log(ff[1:]/ff[:-1]);r=np.vstack([np.full(ff.shape[1],np.nan),r]);eq=np.nancumsum(np.nanmean(np.where(mem,r,np.nan),axis=1))
    def col(s):
        for _ in range(6):
            if s in at:return at[s]
            if s not in now:return -1
            s=now[s]
        return -1
    e=d.assign(j=d.s.map(col));miss=e[e.j<0];e=e[e.j>=0];row=D.searchsorted(e.b.dt.normalize());ok=(row>0)&(row+1<len(D));e,row=e[ok],row[ok];j=e.j.to_numpy()
    x=np.log(ff[row+1,j]/ff[row-1,j])-(eq[row+1]-eq[row-1]);out=np.full(ff.shape,np.nan,'float32')
    for a,k,v in zip(row,j,x):out[a+1:a+64,k]=v
    np.save(S+F+'/react.npy',out);c=np.where(mem,np.isfinite(out),False).sum(1)/np.maximum(mem.sum(1),1);print(F,'events',len(e),'not matched',miss.s.nunique(),'members covered by year',pd.Series(c,index=D).loc['2009':].groupby(lambda z:z.year).mean().round(2).to_dict())
