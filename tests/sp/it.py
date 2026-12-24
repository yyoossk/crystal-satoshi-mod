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
until(0x45A); g.cmd('pc'); g.line()
out=[]
for i in range(int(sys.argv[6]) if len(sys.argv)>6 else 70):
    g.cmd('peek ff9b 1'); v0=int(g.line().split()[1],16)
    g.cmd('peek dc7d 1'); yx=g.line().split()[1:]
    g.cmd('step 1') if False else None
    n=until(0x467)   # work+wait until DelayFrame returns
    g.cmd('peek ff9b 1'); v1=int(g.line().split()[1],16)
    m=until(0x45A)   # main loop work
    out.append(((v1-v0)&255, m, ''.join(yx)))
g.up('U')
print(' '.join('%d/%d/%s'%o for o in out))
