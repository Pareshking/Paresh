import json,sys
a,b=(json.load(open(f)) for f in sys.argv[1:3]); out=[]
def w(x,y,p):
    if isinstance(x,dict) and isinstance(y,dict):
        for k in sorted(set(x)|set(y),key=str): w(x.get(k,'—'),y.get(k,'—'),p+'.'+str(k))
    elif isinstance(x,list) and isinstance(y,list) and len(x)==len(y):
        for i,(m,n) in enumerate(zip(x,y)): w(m,n,f'{p}[{i}]')
    elif x!=y: out.append(f'{p}: {str(x)[:90]} -> {str(y)[:90]}')
w(a,b,''); print(len(out)); print('\n'.join(out[:int(sys.argv[3]) if len(sys.argv)>3 else 40]))
