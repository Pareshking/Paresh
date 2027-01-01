import pickle,sys
c=pickle.load(open(sys.argv[1],'rb')); lo,hi=int(sys.argv[2]),int(sys.argv[3]); L=int(sys.argv[4])
for k,v in sorted(c.items(),key=lambda a:(a[1][0][0],-len(a[1]))):
    if lo<=len(v)<=hi and len(k)>=L: print(len(v),','.join(x[0] for x in v[:2]),'|',v[0][1][:420])
