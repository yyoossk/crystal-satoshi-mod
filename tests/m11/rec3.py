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
pm=None
if emoves:
    b.wait(100)
    for i,m in enumerate(emoves): g.cmd('poke %x %d'%(0xD239+i,m)); g.cmd('poke %x %d'%(0xD23F+i,30))

    print('player battle mon', hex(pm) if pm else None)
g.cmd('sclog /tmp/m11/sl_%s.txt'%tag); g.cmd('hit 3341ec')
g.rec('/tmp/m11/r_%s'%tag)
tabs=[]; nf=0
def step(n):
    global nf
    for _ in range(n):
        g.cmd('wait 1'); g.cmd('wpeek 5d100 2'); l=g.line(); g.cmd('peek ffd0 1'); l2=g.line(); g.cmd('wpeek 5d200 2'); l3=g.line(); g.cmd('peek ffc6 3'); l4=g.line(); tabs.append(l.split(':')[1].strip()+'|'+l2.split(':')[1].strip()+'|'+l3.split(':')[1].strip()+'|'+l4.split(':')[1].strip()); nf+=1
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
    if emoves and pm is None and b.has('たたかう'):
        mem=bytes(g.peek(0xC000,0x1000)); k=mem.find(bytes((moves+[0,0,0])[:4]))
        pm=0xC622; print('player battle mon', hex(pm) if pm else None)
    if emoves and b.has('たたかう'):
        for a in (0xD237, pm):
            if a is None: continue
            if a<0xD000: v=bytes(g.peek(a,20))
            else: g.cmd('wpeek 1%x 20'%a); v=bytes.fromhex(g.line().split(':')[1].replace(' ',''))
            g.cmd('poke %x %d'%(a+16,v[18])); g.cmd('poke %x %d'%(a+17,v[19])); g.cmd('poke %x 0'%(a+14))
            for i,m in enumerate(emoves if a==0xD237 else moves): g.cmd("poke %x 30"%(a+8+i)); g.cmd("poke %x %d"%(a+2+i,m))
    if b.has('たたかう'):
        g.cmd('press A 4'); step(12)
        for _ in range(turn % len(moves)): g.cmd('press D 4'); step(4)
        g.cmd('press A 4'); step(10)
        turn += 1
    elif b.has('わすれさせますか'): g.cmd('press B 4'); step(4)
    else: g.cmd('press A 4'); step(2)
step(200)
# leave the battle: にげる (repeat until out), then walk a little
esc=0
for k in range(60):
    g.cmd('wpeek 1d25e 1'); ib=int(g.line().split(':')[1],16)
    if not ib: break
    if pm:
        v=bytes(g.peek(pm,20)); g.cmd('poke %x %d'%(pm+16,v[18])); g.cmd('poke %x %d'%(pm+17,v[19])); g.cmd('poke %x 0'%(pm+14))
    if b.has('たたかう'):
        g.cmd('press D 4'); step(4); g.cmd('press R 4'); step(4); g.cmd('press A 4'); step(60); esc+=1
    else:
        g.cmd('press A 4'); step(20)
step(120)
g.stop()
b.bank1(); w0=b.where(); b.press('D',30); b.press('D',30); b.press('U',30); w1=b.where()
print('escaped', esc, 'after battle', w0, w1, b.pc()); g.cmd('scflush'); b.shot('end')
json.dump(tabs, open('/tmp/m11/t_%s.json'%tag,'w'))
print('frames', nf, 'turns', turn, 'battle', b.in_battle(), b.pc())
