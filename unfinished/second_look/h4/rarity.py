import re,glob,os,collections,sys
d=sys.argv[1]; F=sorted(glob.glob(d+'/*.txt')); 
def norm(l): 
    l=re.sub(r'\d[\d,]*\.?\d*','#',l); return l
cnt=collections.defaultdict(list)
for f in F:
    t=os.path.basename(f)[:-4]; n=open(f).read().split('\n')
    name=None
    for l in n:
        m=re.match(r'(.+?) (closed at|last traded|has)',l)
        if m and not name: name=m.group(1)
    sect=None
    for l in dict.fromkeys(n):
        if not l.strip(): continue
        x=l
        if name: x=x.replace(name,'NAME')
        cnt[norm(x)].append((t,l))
import pickle; pickle.dump(dict(cnt),open(d+'.pkl','wb'))
print(len(F),len(cnt))
lim=int(sys.argv[2]); 
for k,v in sorted(cnt.items(),key=lambda a:(-len(a[1]),a[0])):
    if len(v)>=lim and len(k)>25: print(len(v),v[0][0],'|',v[0][1][:400])
