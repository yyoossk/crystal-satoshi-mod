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
g.down(sys.argv[7] if len(sys.argv)>7 else 'U')
until(0x45A)
prev=None; out=[]
for i in range(int(sys.argv[6])):
    g.cmd('peek ff9b 1'); v=int(g.line().split()[1],16)
    g.cmd('peek dc7d 2'); yx=g.line().split()[1:]
    if prev is not None: out.append('%d:%s'%((v-prev)&255, ''.join(yx)))
    prev=v
    until(0x467); until(0x45A)
g.up('U')
print(' '.join(out))
