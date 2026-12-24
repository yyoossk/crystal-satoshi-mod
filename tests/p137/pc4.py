import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
rom=sys.argv[1]; out=sys.argv[2]
b=Bot(state='/tmp/p137/bill.st', rom=rom, out=out)
for k in 'DDD': b.press(k,15)
b.press('A',90)
for i in range(5): b.press('A',60); b.shot('n%d'%i)
print('party',b.peek(0xDC9D,8), 'fw',b.peek(0xD833))
b.g.save_state('/tmp/p137/move0.st')
