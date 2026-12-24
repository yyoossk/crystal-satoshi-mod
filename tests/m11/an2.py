import sys, collections
f=sys.argv[1]
cur={0xff42:None,0xff43:None}; L={}
ev=[]
for ln in open(f):
    p=ln.split()
    if p[0]=='L': L[(int(p[1]),int(p[2]))]=(int(p[3],16),int(p[4],16)); last=(int(p[1]),int(p[2]))
    else: ev.append((int(p[1]),int(p[2]),int(p[3]),int(p[4],16),int(p[5],16),int(p[6])))
# per frame/line: state at line start; mode3 write that changes value -> glitch on that line
c=collections.Counter(); ex=collections.defaultdict(list)
for fr,ly,m,a,v,cy in ev:
    if m!=3: continue
    st=L.get((fr,ly))
    if not st: continue
    # value before this write = last write before in same line or line-start
    prevv=st[0] if a==0xff42 else st[1]
    for fr2,ly2,m2,a2,v2,cy2 in ev:
        pass
    c[(ly,hex(a))]+=1
print(sorted(c.items()))
