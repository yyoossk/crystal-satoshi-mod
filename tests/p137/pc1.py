import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
rom=sys.argv[1]; out=sys.argv[2]
b=Bot(state='/home/claude/w/play/pt_s11a.st', rom=rom, out=out)
b.wait(30); b.warp((10,10),9,2); b.wait(60)
b.press('U',20); b.press('A',90); b.shot('a1')
for i in range(4): b.press('A',60); b.shot('a%d'%(i+2))
b.g.save_state('/tmp/p137/pcmenu.st')
