from lib import *
g=json.load(open('fig_guide.json')); D=g['D']
for k,v in D.items():
    if k not in('co',): print(k,':',json.dumps(v,ensure_ascii=False)[:700])
q=pd.read_pickle('scr.pkl')
print([ (h[0],h[1],h[2],q.passes[h[0]],q.fails[h[0]],q.d50[h[0]],q.d200[h[0]],q.below[h[0]],q['size'][h[0]],q.sec[h[0]]) for h in D['hold']])
