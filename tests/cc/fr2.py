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
g.down(d)
last=None; acc=collections.Counter(); got=0
for i in range(200):
    until(0x467)
    yy,xx=g.peek(W_Y,2)
    if last is not None and (xx,yy)!=last:
        # the heavy frame: count PCs over its work
        g.cmd('prof 34000')
        while True:
            l=g.line()
            if l.startswith('END'): break
            _,bk,ad,n=l.split(); acc['%s:%s'%(bk,ad)]+=int(n)
        got+=1
        if got>=4: break
    last=(xx,yy)
    until(0x45A)
g.up(d)
agg=collections.Counter()
for kk,v in acc.items(): agg[kk[:6]]+=v
print(sum(acc.values()))
for kk,v in agg.most_common(30): print(kk,v)
