import sys; sys.path.insert(0,'/home/claude/w/tools')
from p137_icons import unpack
rom=open('/home/claude/w/build/p141.gbc','rb').read()
res=[]
for sp in range(1,252):
    idx=sp-1
    def cnt(f):
        o=(0x80+idx//42)*0x4000+(idx%42)*384+f*64
        px=unpack(rom[o:o+64]); c=[0,0,0,0]
        for row in px:
            for v in row: c[v]+=1
        return c
    fr=cnt(0); sd=[cnt(f) for f in (1,2,4,5)]
    s1=sum(c[1] for c in sd); s2=sum(c[2] for c in sd)
    fdom = 1 if fr[1]>fr[2] else 2
    sdom = 1 if s1>s2 else 2
    r1=fr[1]/(fr[1]+fr[2]+1e-9); r2=s1/(s1+s2+1e-9)
    if fdom!=sdom and abs(r1-r2)>0.3: res.append((sp,round(r1,2),round(r2,2)))
print(len(res)); print(res)
