import json,collections,sys
G=collections.defaultdict(lambda: collections.OrderedDict()); n=F=0; B=collections.Counter(); W=collections.OrderedDict(); W1={}
for l in open(sys.argv[1]):
    d=json.loads(l); n+=1
    if d['faults']: F+=1; print('FAULT',d['c'],d['faults'][:1])
    for x in d['bad']: B[x.split(':')[0]]+=1; G[('BAD',x[:60])].setdefault(d['c'],'')
    if d.get('w0'): W[d['c']]=d['w0']
    if d.get('w1') and not d.get('w0'): W1[d['c']]=d['w1'][0]
    for g in d['g']:
        a,b,c=g.split('|',2); first=a.startswith('c-'); G[(b,a if first else 'press '+a.split()[0])].setdefault(d['c'],c)
print(n,'pages, faults',F,'wide',len(W),'wide after a press',len(W1))
C=collections.defaultdict(list)
for c,w in W.items():
    for x in w['who']: k=x.split(' '); C[k[0]+' '+k[1]].append((c,w['w'],x))
for k,v in sorted(C.items(),key=lambda z:-len(z[1])): print('  WIDE',len(v),k,v[:3])
print('  W1',list(W1.items())[:6])
for k,v in sorted(G.items(),key=lambda x:(x[0][0],-len(x[1]))): print(k,len(v),list(v.items())[:int(sys.argv[2]) if len(sys.argv)>2 else 5])
