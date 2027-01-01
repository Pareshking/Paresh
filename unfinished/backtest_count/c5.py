import sys; sys.path.insert(0,'/tmp/claude-0/s/023438141657/scratchpad/bt_work')
from mine import *
from tax import after
r=pickle.load(open(W+'h5dec.pkl','rb')); d=json.load(open(W+'live_1_keepavg_50_place_40.json')); v=r['V']
e=np.array(d['month_ends']); y=v.resample('ME').last(); y=y[y.index>='1999-06-30']; y=y/y.iloc[0]
s=pd.Series((np.diff(np.log(y.to_numpy()[:len(e)]))-np.diff(np.log(e)))*100,y.index[1:len(e)])
print(s.groupby(s.index.year).sum().round(1).to_dict()); print({str(a)[:7]:round(b,1) for a,b in s.items() if abs(b)>.5})
mb={(x[0],str(D[x[1]])[:10]) for x in r['trades']}|{(C[j],str(D[o[0]])[:10]) for j,o in r['open'].items()}
pb={(t[0],t[1]) for t in d['trades']}; print('mine only',sorted(mb-pb,key=lambda x:x[1])); print('page only',sorted(pb-mb,key=lambda x:x[1]))
for f in('h1.pkl','h5dec.pkl'):
    r=pickle.load(open(W+f,'rb')); z=after(r,ded='law'); print(f,stats(r)[0],'after tax',stats(z),'since 2010',stats(z,'2009-12-31')[0])
