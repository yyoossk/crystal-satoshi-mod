import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
rom=sys.argv[1]; out=sys.argv[2]
b=Bot(state='/tmp/p137/pcmenu.st', rom=rom, out=out)
b.press('A',60)
b.g.save_state('/tmp/p137/bill.st')
for k in 'DDD': b.press(k,15)
b.press('A',90); b.shot('m0')
b.press('L',40); b.shot('m1'); b.press('L',40); b.shot('m2')
print('party',b.peek(0xDCD7,8), 'fw',b.peek(0xD833))
