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
        if sp[0] and (not seen or seen[-1][0]!=sp[0]): seen.append((sp[0],sp[13],sp[2:6])); print('enemy',seen[-1],flush=True)
        hp=g.peek(EM+16,2)
        if hp[0] or hp[1]>1: g.pokes(EM+16,[0,1])
        g.pokes(0xC622+16,[0,23]); g.pokes(0xC622+8,[30,30,30,30])
        if s.has('あきらめますか'): g.press('U',4,10); g.press('A',4,30); continue
        if s.has('わすれさせますか'): g.press('B',4,30); continue
        g.press('A',4,30)
        if i%2==0: s.shot('b')
    return 0
Bot.battle=mybattle
b=Bot(state='/tmp/h135/h_b4f.st', rom='/home/claude/w/build/p136.gbc', out='/tmp/pe/c136')
b.clrev(0x5F4); b.warp((26,24), 25, 5); b.wait(60)
b.g.rec('/tmp/pe/fight')
b.goto(25,4); b.wait(20)
if b.objpos() and (25,3) in b.objpos(): b.talk_to(25,3,n=0)
for i in range(20): b.ev(shots=True)
b.wait(200); b.g.stop(); b.shot('after'); print('after', b.where(), b.objpos(), seen, flush=True)
print(b.sheet('s',10))
