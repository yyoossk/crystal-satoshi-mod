import sys; sys.path.insert(0,'/home/claude/w/tools')
src=open('/tmp/pg/reach.py').read().split("start=[(14,2)]")[0]
exec(src)
alt=0
for (g,n) in list(edges):
    a=attrs(M,hdr(g,n)); sb=a['scbank']; so=fo(sb,a['scripts'])
    try:
        ev=parse_events(M,sb,a['events']); nw=len(ev['warps'])
        ns=M[so]; cbo=so+1+4*ns; nc=M[cbo]
    except Exception: continue
    if nc>8: continue
    for k in range(nc):
        p=M[cbo+2+3*k]|M[cbo+3+3*k]<<8
        if not 0x4000<=p<0x8000: continue
        o=fo(sb,p)
        for j in range(o,o+40):
            if M[j]==0x0E and M[j+1]==0x78:
                f=fo(0x78,M[j+2]|M[j+3]<<8)
                for q in range(f,f+40):
                    if M[q]==0x21 and M[q+3]==0x7D and M[q+4]==0xEA:
                        t=fo(sb,M[q+1]|M[q+2]<<8)
                        for i in range(nw):
                            edges[(g,n)].add((M[t+5*i+3],M[t+5*i+4])); alt+=1
                        break
print('alt warp entries',alt)
start=[(14,2)]; seen=set(start); st=list(start)
while st:
    x=st.pop()
    for y in edges.get(x,()):
        if y not in seen and y[0]!=0xFF and y[0]>0: seen.add(y); st.append(y)
for nm in sys.argv[2:]:
    k=mapid(nm); print('%-26s %s %s'%(nm,k,'REACHED' if k in seen else '-- not reached'))
