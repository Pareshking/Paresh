import json,sys
def d(v,l):
    if isinstance(v,dict): return {k:d(x,l-1) for k,x in list(v.items())[:60]} if l else '{%d}'%len(v)
    if isinstance(v,list): return ['#%d'%len(v)]+[d(x,l-1) for x in v[:3]] if l else '[%d]'%len(v)
    return v[:120] if isinstance(v,str) else v
for p in ['screener','watchlist','guide','data']:
    j=json.load(open(f'/tmp/claude-0/s/023438141657/scratchpad/audit2/h3/fig_{p}.json')); print('=====',p); 
    for k,v in j.items(): print(k,':',str(d(v,4))[:2600])
