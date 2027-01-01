import json,sys
x=json.load(open(f'/tmp/claude-0/s/023438141657/scratchpad/past/out_{sys.argv[1]}/{sys.argv[2]}.json'))
for p in sys.argv[3].split('.') if len(sys.argv)>3 and sys.argv[3] else []: x=x[int(p)] if isinstance(x,list) else x[p]
M=int(sys.argv[4]) if len(sys.argv)>4 else 2
def sh(v,d=0):
    if d>=M: return
    for a,b in (list(v.items()) if isinstance(v,dict) else list(enumerate(v)))[:70]:
        print('  '*d+str(a), type(b).__name__, str(b)[:150]); sh(b,d+1) if isinstance(b,(dict,list)) and isinstance(b,dict) else None
sh(x)
