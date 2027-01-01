import difflib,re,sys
a=[x.strip() for x in open(sys.argv[1]) if x.strip()]; b=[x.strip() for x in open(sys.argv[2]) if x.strip()]
for l in difflib.unified_diff(a,b,lineterm='',n=0):
    if l.startswith('+') : print(l[1:],end=' ~ ')
