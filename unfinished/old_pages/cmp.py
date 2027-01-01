import sys,glob,re,difflib,os
from PIL import Image, ImageChops
D='/tmp/claude-0/s/023438141657/scratchpad/oldp/'
for a in sorted(glob.glob(D+'txt/*.A.txt')):
    n=os.path.basename(a)[:-6]; b=a[:-6]+'.B.txt'
    if sys.argv[1:] and not any(k in n for k in sys.argv[1:]): continue
    if not os.path.exists(b): print(n,'no B'); continue
    x,y=open(a).read().split('\n'),open(b).read().split('\n')
    d=[l for l in difflib.unified_diff(x,y,lineterm='',n=0) if not l.startswith(('---','+++','@@'))]
    pa,pb=D+f'shots/{n}.A.png',D+f'shots/{n}.B.png'; s=''
    try:
        i,j=Image.open(pa).convert('RGB'),Image.open(pb).convert('RGB'); s=f'{i.size}->{j.size}' if i.size!=j.size else f'{i.size}'
        w,h=min(i.size[0],j.size[0]),min(i.size[1],j.size[1]); c=ImageChops.difference(i.crop((0,0,w,h)),j.crop((0,0,w,h))); bb=c.getbbox(); s+=f' pixels differ in {bb}' if bb else ' pixels equal'
    except Exception as e: s=str(e)[:80]
    print(f'## {n}: {len(x)} lines, {len(d)} differ; {s}')
    for l in d[:int(os.environ.get("N","14"))]: print('   ',l[:200])
