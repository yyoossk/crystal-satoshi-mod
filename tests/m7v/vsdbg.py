import os, sys, json
sys.path.insert(0,'/home/claude/w/play'); sys.path.insert(0,'/home/claude/w/sameboy-harness/python')
R=os.environ.get('R','p132_vslide'); os.environ['PTROM']='p131'
import bot; bot.TEST='/tmp/m7/test_vs_%s.gbc'%R
import hon as Hn
from pt import *
make_test_rom('/tmp/m7/%s.gbc'%R if os.path.exists('/tmp/m7/%s.gbc'%R) else SC+'/build/%s.gbc'%R)
import numpy as np
from PIL import Image
from gbtools import frames
PM=int(os.environ.get('PM','129')); PL=int(os.environ.get('PL','20'))
EM=int(os.environ.get('EM','7')); EL=int(os.environ.get('EL','12'))
PMOVES=json.loads(os.environ.get('PMOVES','[150,110,91,151]'))
TURNS=json.loads(os.environ.get('TURNS','[[0,110],[1,110],[2,110],[3,110]]'))   # (player move index, enemy move id)
TAG=os.environ.get('TAG','a')
b = bot.Bot(state=SC+'/play/ng_p131.st', out='/tmp/m7/vs_'+TAG); b.fs=[]
b.givepoke(PM,PL); b.bank1()

# moves of party mon 1
P1=0xDCA5
print('party', b.peek(0xDC9D,3), hex(b.peek(P1)[0]))
for i,m in enumerate(PMOVES): b.g.poke(P1+2+i, m); b.g.poke(P1+0x17+i, 20)
b.script([0x5C,EM,EL,0x5E],200)
for i in range(30):
    b.wait(30)
    if b.has('たたかう'): break
    b.press('A',30)
# find the enemy's moves in WRAM: search bank 1 D000-DFFF for the battle mon struct of the enemy: species then item then 4 moves
def find_enemy():
    m=b.peek(0xD000,0x1000)
    hits=[]
    for a in range(len(m)-6):
        if m[a]==EM and all(0<x<252 or x==0 for x in m[a+2:a+6]) and m[a+2]!=0 and a+0xD000!=P1: hits.append(a+0xD000)
    return hits
m=b.peek(0xD000,0x1000)
H=[a+0xD000 for a in range(len(m)-6) if m[a]==EM and m[a+2]!=0 and a+0xD000!=P1]
cands=[(hex(h),m[h-0xD000+2:h-0xD000+6]) for h in H]
print('enemy cand', cands[:12])
EADDR=int(os.environ['EADDR'],16) if os.environ.get('EADDR') else None
out=[]
for t,(pi,em) in enumerate(TURNS):
    if EADDR:
        for k in range(4): b.g.poke(EADDR+2+k, em)
    for i in range(40):
        if b.has('たたかう'): break
        b.press('A',20); b.wait(20)
    if t==1:
        b.press('A',30)
        for k in range(4): b.press('U',8)
        b.press('A',2)
        from PIL import Image
        n=0
        for fno in range(500):
            b.g.wait(1); p=b.g.shot('/tmp/m7v/dbg.ppm'); f=np.array(Image.open(p))
            if (f[48:56,16:64]==255).all() and (f[56,16:64]!=255).any():
                print('STRAY',fno,'LY',bytes(b.g.wpeek(5,0xD100,0x60)).hex())
                print(' bak',bytes(b.g.wpeek(5,0xD200,0x60)).hex())
                print(' r25',bytes(b.g.vpeek(0,0x9800+25*32,10)).hex(),' r24',bytes(b.g.vpeek(0,0x9800+24*32,10)).hex(),'r7',bytes(b.g.vpeek(0,0x9800+7*32,10)).hex())
                print(' st',b.g.wpeek(5,0xD290,16), b.peek(0xFFC6,3))
                n+=1
                if n>=3: break
        break
    rec='/tmp/m7/rec_%s_%s_%d'%(TAG,R,t)
    b.g.rec(rec)
    b.press('A',30)
    for k in range(4): b.press('U',8)
    for k in range(pi): b.press('D',8)
    b.press('A',10)
    for i in range(70):
        b.wait(20)
        if b.has('たたかう'): break
        if b.textbox(): b.press('A',6)
    b.g.stop()
    fr=frames(rec+'.rgb'); u=[]
    for f in fr:
        if not u or np.abs(f.astype(int)-u[-1].astype(int)).sum()>0: u.append(f)
    out.append((rec,len(fr),len(u)))
    W=10; u=u[:120]
    sh=Image.new('RGB',(160*W,144*((len(u)+W-1)//W)))
    for i,f in enumerate(u): sh.paste(Image.fromarray(f),((i%W)*160,(i//W)*144))
    sh.save(rec+'.png')
print(out, 'inbattle', b.in_battle(), b.pc())
