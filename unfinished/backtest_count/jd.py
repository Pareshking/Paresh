import json
a=json.load(open('old.json')); b=json.load(open('new.json'))
n={}
def w(x,y,p):
    if type(x)!=type(y) and not (isinstance(x,(int,float)) and isinstance(y,(int,float))): n.setdefault(p.split('/')[1],[]).append((p,str(x)[:60],str(y)[:60])); return
    if isinstance(x,dict):
        for k in sorted(set(x)|set(y)):
            if k not in x or k not in y: n.setdefault((p+'/'+k).split('/')[1],[]).append((p+'/'+k,'-' if k not in x else str(x[k])[:60],'-' if k not in y else str(y[k])[:60]))
            else: w(x[k],y[k],p+'/'+k)
    elif isinstance(x,list):
        if len(x)!=len(y): n.setdefault(p.split('/')[1],[]).append((p,f'len {len(x)}',f'len {len(y)}')); 
        for i,(u,v) in enumerate(zip(x,y)): w(u,v,f'{p}/{i}')
    elif x!=y: n.setdefault(p.split('/')[1],[]).append((p,str(x)[:60],str(y)[:60]))
w(a,b,'')
print('top keys',list(b))
for k,v in n.items():
    print('##',k,len(v))
    for t in v[:14]: print('   ',*t)
print('unchanged top keys',[k for k in b if k not in n])
