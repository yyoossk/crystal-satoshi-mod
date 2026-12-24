import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
rom=sys.argv[1]; out=sys.argv[2]
b=Bot(state='/tmp/p137/move6.st', rom=rom, out=out)
b.wait(120); b.shot('u0'); b.press('A',60); b.shot('u1')
b.g.save_state('/tmp/p137/move6b.st')
b.press('L',40); b.shot('u2'); b.press('R',40); b.press('R',40); b.shot('u3')
