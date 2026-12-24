import sys, collections; sys.path.insert(0,'/home/claude/w/play')
import bot
from bot import *
exec(open('/tmp/cc/mk.py').read())
rom=mk(sys.argv[1], '/tmp/sp/%s.gbc'%sys.argv[2])
b=Bot(state='/home/claude/w/play/pt_s11a.st', rom=rom, out='/tmp/sp/'+sys.argv[2])
b.wait(100); b.clear_text()
k=b.ids[sys.argv[3]]; x,y=int(sys.argv[4]),int(sys.argv[5])
b.warp(k,x,y); b.wait(80)
g=b.g
def until(a):
    g.cmd('untilpc %x'%a)
    while True:
        l=g.line()
        if l.startswith('END'): return int(l.split()[1])
g.down('U')
until(0x45A); prevy=None; acc=collections.Counter(); got=0; ns=[]
while got<3:
    g.cmd('peek dc7d 1'); yv=g.line().split()[1]
    until(0x467)
    if prevy is not None and yv!=prevy:
        n=until(0x45A); ns.append(n)
        # re-run? can't rewind; instead profile the next heavy one
    else:
        until(0x45A)
    prevy=yv
    if len(ns)>=1 and got<3:
        # profile next heavy iteration: wait for y change then prof
        while True:
            g.cmd('peek dc7d 1'); y2=g.line().split()[1]
            until(0x467)
            if y2!=prevy:
                g.cmd('prof %d'%int(sys.argv[6]))
                while True:
                    l=g.line()
                    if l.startswith('END'): break
                    _,bk,ad,v=l.split(); acc['%s:%s'%(bk,ad)]+=int(v)
                got+=1; until(0x45A); prevy=y2; break
            until(0x45A); prevy=y2
g.up('U')
print('first heavy instr', ns)
for kk,v in acc.most_common(400): print(kk,v)
