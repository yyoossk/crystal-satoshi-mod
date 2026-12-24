import sys; sys.path.insert(0,'/home/claude/w/play')
import bot as B
from bot import *
def mk(src, dst):
    r = bytearray(open(src,'rb').read()); o = 0x25*0x4000+0x6B4E-0x4000
    r[o:o+5] = bytes([0x3E, B.SB, 0x21, B.SA & 0xFF, B.SA >> 8]); r[B.SOFF] = 0x90
    open(dst,'wb').write(r); return dst
tag=sys.argv[1]; src=sys.argv[2]
rom=mk(src,'/tmp/h135/%s.gbc'%tag)
b=Bot(state=SC+'/play/pt_s11a.st', rom=rom, out='/tmp/h135/'+tag)
# spinner B2F: coord y=9 x=4 ; stand at x=4,y=8 and step down
b.warp((26,22), 4, 8); b.wait(60); print('at', b.where())
b.g.rec('/tmp/h135/%s_sp'%tag); b.step('D'); b.wait(150); b.g.stop(); print('after spin', b.where())
b.shot('spin')
# hidden item B1F (21,15): stand at (21,16) face up
b.warp((26,21), 21, 16); b.wait(60); b.face('U'); b.press('A',60); b.shot('b1f_item'); b.press('A',60); b.shot('b1f_item2')
for i in range(4): b.press('A',40)
b.warp((26,23), 27, 18); b.wait(60); b.face('U'); b.press('A',60); b.shot('b3f_item')
for i in range(4): b.press('A',40)
b.warp((26,24), 25, 2); b.wait(60); b.face('U'); b.press('A',60); b.shot('b4f_item')
for i in range(4): b.press('A',40)
b.g.save_state('/tmp/h135/%s_b4f.st'%tag)
