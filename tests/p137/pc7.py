import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
rom=sys.argv[1]; out=sys.argv[2]
b=Bot(state='/tmp/p137/move6b.st', rom=rom, out=out)
b.g.poke(0xD833,3)
b.press('L',40); b.press('D',20); b.press('D',20); b.shot('v0')
b.press('A',40); b.shot('v1'); b.press('A',40); b.shot('v2')
b.press('U',20); b.press('U',20); b.shot('v3'); b.press('A',120); b.shot('v4')
for i in range(6): b.wait(60)
b.shot('v5')
sp=b.peek(0xDC9D,8); fw=b.peek(0xD833)[0]; print('party',sp,'fw',fw,'-> follows species',sp[fw] if 0<fw<7 else sp[1])
