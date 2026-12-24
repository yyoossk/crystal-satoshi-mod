import sys, collections
f=sys.argv[1]
st={}; wr=collections.defaultdict(list)
for ln in open(f):
    p=ln.split()
    if p[0]=='L':
        st[(int(p[1]),int(p[2]))]=(int(p[3],16),int(p[4],16),int(p[8],16),int(p[9],16),p[5],p[6])
    elif p[0]=='W':
        wr[(int(p[1]),int(p[2]))].append((int(p[3]),int(p[4],16),int(p[5],16),int(p[6]),p[7] if len(p)>7 else ''))
full=collections.Counter(); part=collections.Counter(); exs=[]; nfr=set(); nl=0
for (fr,L),(scy,scx,ptr,exp,pc,bk) in st.items():
    if ptr not in (0x42,0x43): continue
    nfr.add(fr); nl+=1
    reg=0xff00|ptr
    v=scy if ptr==0x42 else scx
    ws=[w for w in wr.get((fr,L),[]) if w[1]==reg]
    eff=v; p3=False
    for m,a,val,off,wpc in ws:
        if m==2 or (m==0 and off<40): eff=val
        elif m==3:
            if val!=eff: p3=True
            break
        else: break
    if p3: part[L]+=1; exs.append(('P',fr,L,hex(ptr),eff,exp,ws))
    elif eff!=exp: full[L]+=1; exs.append(('F',fr,L,hex(ptr),eff,exp,ws))
print('effect frames',len(nfr),'lines',nl)
print('full',sum(full.values()),sorted(full.items()))
print('part',sum(part.values()),sorted(part.items()))
for e in exs[:int(sys.argv[2]) if len(sys.argv)>2 else 10]: print(e)
