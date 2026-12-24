import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
b=Bot(state='/tmp/h135/h_b4f.st', rom='/tmp/h135/h.gbc', out='/tmp/h135/g')
b.clrev(0x5F4); b.warp((26,24), 25, 5); b.wait(60); b.shot('before')
b.g.rec('/tmp/h135/gio'); b.script([0x04,0xA0,0x9C,0x5D], 150); b.g.stop(); b.shot('after')
