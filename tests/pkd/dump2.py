import sys, pickle
sys.path.insert(0,'/home/claude/w/sameboy-harness/python')
from gr import GR
mp=int(sys.argv[1],16); wi=int(sys.argv[2]); out=sys.argv[3]
g=GR('/home/claude/w/pkfc/pkfc.gbc', state='/tmp/pkd/room.st'); g.wait(30)
for i in range(4): g.press('B',6,20)
g.pokes(0xD32E,[1,7,wi,mp])
def step(k):
    g.down(k); g.wait(20); g.up(k); g.wait(6)
for i in range(40):
    y,x=g.peek(0xD2E0,2)
    if g.peek(0xD2DD,1)[0]!=0x26: break
    for k in (['U'] if y>1 else [])+(['R'] if x<7 else ['L'] if x>7 else ['U']):
        step(k)
        if g.peek(0xD2E0,2)!=[y,x]: break
g.wait(200)
import os
tgt=os.environ.get('TILE')
if tgt:
    tgt=bytes.fromhex(tgt)
    for i in range(600):
        if bytes(g.vpeek(0,0x9000+0x14*16,16))==tgt: print('match after',i); break
        g.wait(1)
    else: print('NO MATCH')
t0=bytes(g.vpeek(0,0x8000,0x1800)); t1=bytes(g.vpeek(1,0x8000,0x1800))
tm=bytes(g.vpeek(0,0x9800,0x400)); at=bytes(g.vpeek(1,0x9800,0x400))
lc=g.peek(0xFF40,1)[0]; sy,sx=g.peek(0xFF42,2)
pickle.dump({'tm':tm,'at':at,'t0':t0,'t1':t1,'pals':g.pals(),'scx':sx,'scy':sy,'base':0x9800,'lcdc':lc},open(out,'wb'))
g.shot(out+'.png')
print(out, hex(g.peek(0xD2DD,1)[0]), g.peek(0xD2E0,2), 'tileset', g.peek(0xD366-0x81,1))
