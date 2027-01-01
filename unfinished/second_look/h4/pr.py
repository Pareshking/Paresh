import glob,re
n=0;bad=[]
for f in sorted(glob.glob('t/*.txt')+glob.glob('t2/*.txt')+glob.glob('t3/*.txt')):
    s=open(f).read()
    a=re.search(r'For each share, [^\n]*\n(.*?)how|For each share, [^\n]*\n((?:[^\n]*\n){1,8})',s,re.S)
    m=re.search(r'For each share, ([^\n]*)\n+₹?([−\d.,₹]+)\n*\s*without other income',s)
    q=re.search(r'([−₹\d.,]+)\n*\s*from the business',s)
    if m and q:
        n+=1
        x=m.group(2).replace('₹','');y=q.group(1).replace('₹','')
        if x!=y: bad.append((f,m.group(1),x,y))
print(n,len(bad));[print(b) for b in bad]
