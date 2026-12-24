import sys; sys.path.insert(0,'/home/claude/w/play')
import bot
from bot import *
EM=0xD237
seen=[]
def mybattle(s, maxp=300):
    g=s.g
    for i in range(400):
        if g.peek(W_BATTLE)[0]==0: break
        sp=g.peek(EM,14)
        if sp[0] and (not seen or seen[-1][0]!=sp[0]): seen.append((sp[0],sp[13])); print('enemy',seen[-1],flush=True)
        hp=g.peek(EM+16,2)
        if hp[0] or hp[1]>1: g.pokes(EM+16,[0,1])
        g.pokes(0xC622+16,[0,23]); g.pokes(0xC622+8,[30,30,30,30])
        if s.has('あきらめますか'): g.press('U',4,10); g.press('A',4,30); continue
        if s.has('わすれさせますか'): g.press('B',4,30); continue
        g.press('A',4,30)
        if i%3==0: s.shot('b')
    return 0
Bot.battle=mybattle
rom, out, sx, sy, d, pre = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5], sys.argv[6]
b=Bot(state='/home/claude/w/play/pt_s11a.st', rom=rom, out=out); b.fs=[]
b.clrev(0x5CC); b.warp((26,15), sx, sy); b.wait(60)
print('at', b.where(), b.objpos(), 'music', b.peek(0xC2C0)[0], flush=True)
[b.step(c) for c in pre if c!='-']; b.wait(30); print('pre', b.where(), b.objpos(), flush=True); b.shot('start')
b.g.rec(out+'/r')
b.step(d); b.wait(4)
for i in range(6): b.wait(10); b.shot('trig')
for i in range(25): b.ev(shots=True)
for i in range(12): b.wait(20); b.shot('walk')
b.g.stop(); b.shot('after'); print('after', b.where(), b.objpos(), seen, 'music', b.peek(0xC2C0)[0], hex(b.peek(0xC100)[0]), flush=True)
print('ball', b.g.wpeek(2,0xDFBB,2), [ (k,b.peek(0xD4C9+k*0x28,0x28)[0], b.peek(0xD4C9+k*0x28+0x20)[0], b.peek(0xD4C9+k*0x28+0x10,2)) for k in range(1,6)], b.pc())
