import sys; sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/bt_work')
from mine import *
d=json.load(open(R+'data/backtest_page.json')); w=pd.to_datetime(d['w'])
me=[x[0] if isinstance(x,list) else x for x in d['me']]; print('me',d['me'][:2])
mm=pd.DataFrame(d['months']).set_index(0)
for nm,f,col in (('jan','g_locks',1),('dec','g_dec_locks',2)):
    r=pickle.load(open(W+f+'.pkl','rb')); V=r['V']; e=V[[D[x] for x in ENDS]]; x=(e/e.shift()-1)*100; x.iloc[0]=np.nan; x=x.iloc[1:]
    pg=mm[col].values if nm=='jan' else None
    line=pd.Series(d['line'][0 if nm=='jan' else 1],w); v=V.reindex(w,method='ffill'); q=np.log(v/line); 
    yq=q.groupby(w.year).last().diff(); print(nm,'log gap by year, points',(yq*100).round(1).to_dict())
    if nm=='jan':
        df=pd.DataFrame({'mine':x.values,'page':pg},index=mm.index); df['gap']=df.mine-df.page; print('months',len(df),'within .05',(df.gap.abs()<.05).sum(),'within .5',(df.gap.abs()<.5).sum(),'corr',round(df.mine.corr(df.page),5)); print(df[df.gap.abs()>1.0].round(2).to_string())
