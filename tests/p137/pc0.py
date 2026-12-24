import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
rom=sys.argv[1]; out=sys.argv[2]
b=Bot(state='/home/claude/w/play/pt_s11a.st', rom=rom, out=out)
b.wait(30); b.warp((10,10),6,2); b.wait(60); b.shot('pc')
print(b.where())
