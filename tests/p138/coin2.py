import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
import numpy as np
rom=sys.argv[1]; tag=sys.argv[2]
make_test_rom(rom)
b=Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/p138/'+tag); b.fs=[]
COINS=[(0,8),(1,16),(3,11),(3,14),(4,12),(9,12),(9,15),(16,14),(10,16),(11,7),(15,8),(12,15)]
GC=(21,19)
b.warp(GC,15,9); b.wait(60); print('at',b.where())
b.script([0x1F,0x36,1, 0x7E,0,0],60)   # coin case, music off
def energy(name):
    d=np.fromfile(name+'.pcm',dtype=np.int16).astype(float)
    d=d.reshape(-1,2)[:,0]
    return sum(1 for i in range(len(d)//800) if np.abs(d[i*800:(i+1)*800]).mean()>200)
res=[]
for (cx,cy) in COINS:
    ok=False
    for dx,dy,k in [(0,1,'U'),(0,-1,'D'),(1,0,'L'),(-1,0,'R')]:
        b.warp(GC,cx+dx,cy+dy,wait=120); b.script([0x7E,0,0],40)
        m,x,y=b.where()
        if (x,y)!=(cx+dx,cy+dy): continue
        b.face(k); b.wait(30)
        out=[]
        for t in range(2):
            nm='/tmp/p138/%s_%d_%d_%d'%(tag,cx,cy,t)
            b.g.rec(nm); b.g.press('A',4,60); b.shot('c%d_%d_%d'%(cx,cy,t)); b.g.stop()
            for z in range(3): b.g.press('B',4,30)
            out.append(round(energy(nm),1))
        res.append(((cx,cy),k,out)); ok=True; print((cx,cy),k,out,flush=True); break
    if not ok: print((cx,cy),'no stand',flush=True)
b.g.close()
