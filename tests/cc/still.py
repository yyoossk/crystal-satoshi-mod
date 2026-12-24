import sys, collections; sys.path.insert(0,'/home/claude/w/play')
import bot
from bot import *
exec(open('/tmp/cc/mk.py').read())
rom=mk(sys.argv[1], '/tmp/cc/%s.gbc'%sys.argv[2])
b=Bot(state='/home/claude/w/play/pt_s11a.st', rom=rom, out='/tmp/cc/'+sys.argv[2])
b.wait(100); b.clear_text()
k=b.ids[sys.argv[3]]; b.warp(k,int(sys.argv[4]),int(sys.argv[5])); b.wait(120)
g=b.g
c=collections.Counter(); g.cmd('prof 300000')
while True:
    l=g.line()
    if l.startswith('END'): break
    _,bk,ad,v=l.split(); c['%s:%s'%(bk,ad[:3])]+=int(v)
idle=sum(v for kk,v in c.items() if kk in ('00:045','00:046'))
print(sys.argv[3], 'idle', idle, 'work', sum(c.values())-idle)
for kk,v in c.most_common(22): print(' ',kk,v)
