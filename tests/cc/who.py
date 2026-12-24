import sys; sys.path.insert(0,'/home/claude/w/play')
import bot
from bot import *
exec(open('/tmp/cc/mk.py').read())
rom=mk(sys.argv[1], '/tmp/cc/%s.gbc'%sys.argv[2])
b=Bot(state='/home/claude/w/play/pt_s11a.st', rom=rom, out='/tmp/cc/'+sys.argv[2])
b.wait(100); b.clear_text()
k=b.ids['FightingDojo']; b.warp(k,1,10); b.wait(80)
g=b.g; g.down('U')
g.cmd('untilpc 61b9'); tr=[]
while True:
    l=g.line()
    if l.startswith('END'): break
    tr.append(l)
g.up('U')
# print distinct bank/pc transitions near the end
prev=None; out=[]
for l in tr:
    _,pc,bk,sp=l.split()
    if bk!=prev: out.append((pc,bk,sp)); prev=bk
print(out[-25:]); print(tr[-60:-1:3])
