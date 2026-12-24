import sys, collections
f=sys.argv[1]
L={}; W=collections.defaultdict(list)
for ln in open(f):
    p=ln.split()
    if p[0]=='L': L[(int(p[1]),int(p[2]))]=(int(p[3],16),int(p[4],16),p[5],p[6],p[7])
    elif p[0]=='W': W[(int(p[1]),int(p[2]))].append((int(p[3]),int(p[4],16),int(p[5],16)))
frames=sorted(set(k[0] for k in L))
bad=[]; late=collections.Counter()
for fr in frames:
    for l in range(41,64):
        if (fr,l) not in L: continue
        scy,scx,pc,bk,ime=L[(fr,l)]
        prev=W.get((fr,l-1),[]); cur=W.get((fr,l),[])
        # late = writes during line l in mode 3 or 0 that change the value
        val={0xff42:scy,0xff43:scx}
        for m,a,v in cur:
            if m==2: val[a]=v
            elif v!=val[a]:
                # was this write meant for line l? (no write at l-1 mode0 to same reg)
                if not any(a2==a and m2==0 for m2,a2,v2 in prev):
                    bad.append((fr,l,m,hex(a),val[a],v,pc,bk,ime)); late[l]+=1
                break
print('frames',len(frames),'late',len(bad),dict(late))
for x in bad[:40]: print(x)
