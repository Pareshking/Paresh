import pickle,collections,numpy as np
q=pickle.load(open('/tmp/claude-0/s/023438141657/scratchpad/bt_work/page_read.pkl','rb')); d=q['dates']
W=q['waits']
for w in W:
    if w[0]=='sale' and str(d[w[2]])[:7]=='2000-03': print(w[1],d[w[2]].date(),d[w[3]].date(),round(w[4]*100,1))
s=[w for w in W if w[0]=='sale']; x=max(s,key=lambda w:w[3]-w[2]); print('longest',x[1],d[x[2]].date(),d[x[3]].date(),x[3]-x[2]-1,round(x[4],3)); print([t for t in q['trades'] if t[0]=='CASTEXTECH'])
print(collections.Counter(w[0] for w in W), len(q['trades']))
mv=[w[4]*100 for w in W if w[0]=='sale']; mb=[w[4]*100 for w in W if w[0]=='purchase']; print('avg move while waiting: sales',np.mean(mv),np.median(mv),'purchases',np.mean(mb),np.median(mb))
