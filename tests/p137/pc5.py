import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
rom=sys.argv[1]; out=sys.argv[2]
b=Bot(state='/home/claude/w/play/pt_s11a.st', rom=rom, out=out)
b.wait(30)
for sp in (25,4,16,19,41,1,152): b.givepoke(sp,10)
print('party',b.peek(0xDC9D,8))
b.warp((10,10),9,2); b.wait(60)
b.press('U',20); b.press('A',90)
for i in range(4): b.press('A',60)
b.press('A',60)       # bill's menu
b.g.save_state('/tmp/p137/bill6.st')
for k in 'DDD': b.press(k,15)
b.press('A',90)
for i in range(5): b.press('A',60)
b.shot('ui0')
b.g.save_state('/tmp/p137/move6.st')
print('party',b.peek(0xDC9D,8),'fw',b.peek(0xD833))
