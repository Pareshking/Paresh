import json,sys,glob,os
a,b=sys.argv[1:3]; only=set(sys.argv[3:])
def walk(x,p=''):
    if isinstance(x,dict):
        for k,v in x.items(): yield from walk(v,p+'.'+str(k))
    elif isinstance(x,list):
        for i,v in enumerate(x): yield from walk(v,p+f'[{i}]')
    else: yield p,x
for f in sorted(glob.glob(b+'/*.json')):
    t=os.path.basename(f)[:-5]
    if t=='middle' or only and t not in only: continue
    o=dict(walk(json.load(open(a+'/'+t+'.json')))); n=dict(walk(json.load(open(f))))
    d=[k for k in {**o,**n} if o.get(k)!=n.get(k)]
    if d: print('##',t)
    for k in d[:14]: print('  ',k,'|',str(o.get(k))[:330],'\n      ->',str(n.get(k))[:420])
