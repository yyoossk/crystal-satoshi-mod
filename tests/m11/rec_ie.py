# python3 rec.py ROM TAG ESP ELV MSP MLV MYMOVES(hex,) NTURNS [EMOVES(hex,)]
import os, sys, json
os.environ['GBREC']='/tmp/m11/gbrec_lt'
sys.path.insert(0,'/home/claude/w/play')
rom, tag = sys.argv[1], sys.argv[2]
esp, elv, msp, mlv = [int(x,0) for x in sys.argv[3:7]]
moves = [int(x,16) for x in sys.argv[7].split(',')]
nturns = int(sys.argv[8])
emoves = [int(x,16) for x in sys.argv[9].split(',')] if len(sys.argv)>9 else None
import bot; bot.TEST='/tmp/m11/test_%s.gbc'%tag
import hon
from pt import *
make_test_rom(rom)
b = bot.Bot(state=SC+'/play/ng_p132.st', out='/tmp/m11/o_%s'%tag); b.fs=[]
b.givepoke(msp, mlv); b.bank1()
n=b.peek(0xDC9D)[0]
if n>1: b.swap01() if hasattr(b,'swap01') else None
b.bank1(); n=b.peek(0xDC9D)[0]
base=0xDCA5
for i in range(4):
    b.g.poke(base+2+i, moves[i] if i < len(moves) else 0)
    b.g.poke(base+0x17+i, 30 if i < len(moves) else 0)
b.g.poke(base+0x1F, mlv)
b.script([0x5C,esp,elv,0x5E,0x5F],200)
g=b.g
print('party',n,'battle',b.in_battle(), b.peek(0xDC9E,6))
if emoves:
    # find enemy moves: wild species esp; search WRAM bank1 for the battle mon struct
    pass
g.cmd('sclog /tmp/m11/sl_%s.txt'%tag)
g.rec('/tmp/m11/r_%s'%tag)
tabs=[]; nf=0
def step(n):
    global nf
    for _ in range(n):
        g.cmd('wait 1'); g.cmd('peek ffff 1'); ie=g.line(); g.cmd('peek ffc6 1'); lp=g.line(); g.cmd('wpeek 5d29d 1'); fl=g.line(); tabs.append((ie.split(':')[1].strip(), lp.split(':')[1].strip(), fl.split(':')[1].strip())); nf+=1
turn=0; off=0
while turn < nturns and nf < 30000:
    step(10)
    g.cmd('wpeek 1d25e 1'); ib=int(g.line().split(':')[1],16)
    if not ib:
        off+=1
        if off>30: break
    else: off=0
    if emoves:
        pass
    if b.has('たたかう'):
        g.cmd('press A 4'); step(12)
        for _ in range(turn % len(moves)): g.cmd('press D 4'); step(4)
        g.cmd('press A 4'); step(10)
        turn += 1
    elif b.has('わすれさせますか'): g.cmd('press B 4'); step(4)
    else: g.cmd('press A 4'); step(2)
step(200)
g.stop(); g.cmd('scflush'); b.shot('end')
json.dump(tabs, open('/tmp/m11/t_%s.json'%tag,'w'))
print('frames', nf, 'turns', turn, 'battle', b.in_battle(), b.pc())
