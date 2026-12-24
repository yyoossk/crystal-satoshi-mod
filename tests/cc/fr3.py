import sys, collections; sys.path.insert(0,'/home/claude/w/play')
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
    g.cmd('untilpc %x'%a)
    while True:
        l=g.line()
        if l.startswith('END'): return int(l.split()[1])
def prof(n):
    c=collections.Counter()
    g.cmd('prof %d'%n)
    while True:
        l=g.line()
        if l.startswith('END'): return c
        _,bk,ad,v=l.split(); c['%s:%s'%(bk,ad[:3])]+=int(v)
g.down(d)
last=None; H=collections.Counter(); N=collections.Counter(); nh=nn=0
for i in range(120):
    until(0x467)
    yy,xx=g.peek(W_Y,2)
    if last is not None and (xx,yy)!=last and nh<4:
        H+=prof(30000); nh+=1
        until(0x45A); until(0x467); until(0x45A); until(0x467); until(0x45A); until(0x467)
        N+=prof(30000); nn+=1
        yy,xx=g.peek(W_Y,2)
    last=(xx,yy)
    if nh>=4 and nn>=4: break
g.up(d)
diff={k:H[k]-N[k] for k in set(H)|set(N)}
for kk,v in sorted(diff.items(), key=lambda t:-t[1])[:30]: print(kk, v, H[kk], N[kk])
