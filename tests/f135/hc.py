import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
make_test_rom(sys.argv[1])
b=Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/f135/hc')
for i in range(6):
    b.g.wait(1); print(b.g.peek(0xFF98,8))
