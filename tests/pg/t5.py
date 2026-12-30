import sys; sys.path.insert(0,'/tmp/tw'); sys.path.insert(0,'/home/claude/w/play')
from mk import mk
from bot import *
import hon
rom=mk('/tmp/pg/t145.gbc', '/tmp/pg/dbg.gbc')
b=Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/pg/dbg', rom=rom); b.fs=[]
b.g.poke(0xDA49,0)
b.warp((14,2),27,17,wait=1)
b.g.cmd('untilpc 4872')
lines=[]
while True:
    l=b.g.line(); lines.append(l)
    if l.startswith('END'): break
print(lines[-3:])
