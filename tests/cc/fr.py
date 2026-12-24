import sys; sys.path.insert(0,'/home/claude/w/play')
import bot
from bot import *
exec(open('/tmp/cc/mk.py').read())
rom=mk(sys.argv[1], '/tmp/cc/%s.gbc'%sys.argv[2])
b=Bot(state='/home/claude/w/play/pt_s11a.st', rom=rom, out='/tmp/cc/'+sys.argv[2])
b.wait(100); b.clear_text()
k=b.ids[sys.argv[3]]; x,y=int(sys.argv[4]),int(sys.argv[5]); d=sys.argv[6]
b.warp(k,x,y); b.wait(80)
g=b.g
def until(a):
    g.cmd('untilpc %x'%a); tr=[]
    while True:
        l=g.line()
        if l.startswith('END'): return int(l.split()[1]), tr
        tr.append(l)
g.down(d)
res=[]
for i in range(int(sys.argv[7]) if len(sys.argv)>7 else 70):
    until(0x467); n,tr=until(0x45A)
    yy,xx=g.peek(W_Y,2); res.append((n,(xx,yy)))
    if len(sys.argv)>8 and n>int(sys.argv[8]):
        open('/tmp/cc/heavy_%s_%d.txt'%(sys.argv[2],i),'w').write('\n'.join(tr))
g.up(d)
print([r[0] for r in res]); print([r[1] for r in res])
