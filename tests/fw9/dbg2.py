import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
make_test_rom(sys.argv[1])
b=Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/fw9/dbg'); b.fs=[]
b.warp((23,9),3,6); b.wait(200); b.goto(3,3); b.wait(60)
b.g.poke(0xCFC5,b.peek(0xCFC5)[0]&0x77); b.face('U')
def fol():
    for k in range(1,13):
        a=0xD4C9+k*0x28; s=b.peek(a,0x28)
        if s[0]==0xE2: return k,s[0x20],s[0x0d],s[0x10],s[0x11]
    return None
b.press('A',40)
for i in range(40):
    if b.textbox(): b.press('A',8)
    f=fol()
    if f and f[1]: break
    b.wait(4)
import os
b.g.cmd('watch d576 1')
for i in range(30):
    sh=b.peek(0xC400,160); oam=list(b.g.oam())
    print(i, fol(), 'sh', [bytes(sh[j:j+4]).hex() for j in range(0,160,4) if sh[j] and sh[j]<160], 'oam', [bytes(oam[j:j+4]).hex() for j in range(0,160,4) if oam[j] and oam[j]<160])
    b.wait(1)
