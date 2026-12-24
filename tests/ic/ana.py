import sys
r=open('/home/claude/w/build/p136.gbc','rb').read()
def frame(d):
    px=[[0]*16 for _ in range(16)]
    for k,(ox,oy) in enumerate(((0,0),(8,0),(0,8),(8,8))):
        t=d[k*16:k*16+16]
        for y in range(8):
            for x in range(8): px[oy+y][ox+x]=((t[y*2]>>(7-x))&1)|(((t[y*2+1]>>(7-x))&1)<<1)
    return px
def holes(px):
    seen=set(); st=[(x,y) for x in range(16) for y in (0,15)]+[(x,y) for y in range(16) for x in (0,15)]
    st=[q for q in st if px[q[1]][q[0]]==0]
    while st:
        x,y=st.pop()
        if (x,y) in seen: continue
        seen.add((x,y))
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
            a,b=x+dx,y+dy
            if 0<=a<16 and 0<=b<16 and px[b][a]==0 and (a,b) not in seen: st.append((a,b))
    # components of enclosed 0
    comp=[]; done=set()
    for y in range(16):
        for x in range(16):
            if px[y][x]==0 and (x,y) not in seen and (x,y) not in done:
                c=[];s=[(x,y)]
                while s:
                    p=s.pop()
                    if p in done: continue
                    done.add(p); c.append(p)
                    for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                        a,b=p[0]+dx,p[1]+dy
                        if 0<=a<16 and 0<=b<16 and px[b][a]==0 and (a,b) not in seen and (a,b) not in done: s.append((a,b))
                comp.append(c)
    return comp
big={}; eyes={}
for idx in range(251):
    o=(0x80+idx//42)*0x4000+(idx%42)*384
    for f in (1,2,4,5):
        px=frame(r[o+f*64:o+f*64+64])
        for c in holes(px):
            if len(c)>=6: big.setdefault(idx+1,[]).append((f,len(c)))
        if f in (2,5):
            for y in range(1,15):
                for x in range(1,15):
                    if px[y][x]!=1: continue
                    nb=[px[y+dy][x+dx] for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))]
                    if 1 in nb: continue
                    if 3 in nb and 2 in nb and y<10: eyes.setdefault(idx+1,[]).append((f,x,y))
print('big holes',len(big)); print(big)
print('eye cand',len(eyes)); print(sorted(eyes))
