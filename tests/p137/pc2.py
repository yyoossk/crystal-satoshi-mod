import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
rom=sys.argv[1]; out=sys.argv[2]
b=Bot(state='/tmp/p137/pcmenu.st', rom=rom, out=out)
for i in range(3): b.press('A',60); b.shot('b%d'%i)
