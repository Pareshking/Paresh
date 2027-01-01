import os,glob
L={}
for l in open('/proc/net/tcp').read().splitlines()[1:]:
    f=l.split(); port=int(f[1].split(':')[1],16)
    if f[3]=='0A' and 8600<=port<=8900: L[f[9]]=port
for d in glob.glob('/proc/[0-9]*/fd/*'):
    try: t=os.readlink(d)
    except OSError: continue
    if t.startswith('socket:[') and t[8:-1] in L:
        p=d.split('/')[2]; print(L[t[8:-1]],p,open(f'/proc/{p}/cmdline').read().replace('\0',' ')[:220],'cwd',os.readlink(f'/proc/{p}/cwd'))
