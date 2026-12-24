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
g.down('U'); g.wait(10)
c=collections.Counter()
g.cmd('prof 600000')
while True:
    l=g.line()
    if l.startswith('END'): break
    _,bk,ad,v=l.split(); c[(bk,ad)]+=int(v)
g.up('U')
tot=sum(c.values()); print('total',tot)
agg=collections.Counter()
for (bk,ad),v in c.items(): agg['%s:%s'%(bk,ad[:3])]+=v
for kk,v in agg.most_common(25): print(kk,v)
