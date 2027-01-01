"""rough.py DAY PAGE [n]: the words of a figure file, every text longer than n letters with its key"""
import json,sys,re
x=json.load(open(f'/tmp/claude-0/s/023438141657/scratchpad/past/out_{sys.argv[1]}/{sys.argv[2]}.json')); n=int(sys.argv[3]) if len(sys.argv)>3 else 25; seen={}
def w(v,k):
    if isinstance(v,dict):
        for a,b in v.items(): w(b,k+'.'+(a if not re.match(r'^[A-Z0-9&-]{2,}$|^20',a) else '*'))
    elif isinstance(v,list):
        for b in v: w(b,k+'[]')
    elif isinstance(v,str) and len(v)>=n and seen.get(k,0)<4: seen[k]=seen.get(k,0)+1; print(f'{k}: {v[:700]}')
w(x,'')
