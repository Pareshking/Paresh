import json
j=json.load(open('fig_screener.json')); D=j['DATA']; print(j.keys() if 0 else '', D.keys())
print('f',list(enumerate(D['f']))); print('card',D['card']); print('steps',D['meta']['steps'])
for k in D:
    if k not in('meta','f','card','r','lists','edge'): print(k,str(D[k])[:600])
for s in ('DIVISLAB','ETERNAL','DHOOTTRANS'):
    for x in D['r']:
        if x[0]==s: print(dict(zip(D['f'],x)))
print(D['lists']['tm'][0],D['lists']['n1000'][0],D['lists']['small'][0]); print(D['edge'])
