import sys; sys.path.insert(0,'/home/claude/w/tools')
exec(open('/tmp/pg/reach.py').read().split("for nm in sys.argv[2:]")[0])
names={}
import lib
for nm in sys.argv[2:]:
    k=mapid(nm)
    src=[s for s,e in edges.items() if k in e]
    b78=fo(0x78,0x4000); raw=M[b78:b78+0x4000]
    hits=[hex(0x4000+i) for i in range(2,len(raw)-1) if raw[i]==k[0] and raw[i+1]==k[1] and raw[i-1]<20]
    print('%-24s %s reached=%s from=%s b78=%s'%(nm,k,k in seen,[(s,s in seen) for s in src],hits[:6]))
