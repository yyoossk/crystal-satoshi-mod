import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
import bot as _b; _b.TEST = SC + '/build/test_z147.gbc'
make_test_rom(SC+'/build/p147t.gbc')
b=Bot(rom=_b.TEST, state=SC+'/play/ng_p146.st', out='/tmp/prop/run2')
b.setev(0xCD)
b.warp((7,8),7,4); b.wait(60); b.face('R')
for i in range(12): b.press('A',45)
b.warp((7,8),7,4); b.wait(60); b.face('R'); b.press('A',60); b.shot('m_again'); b.press('A',45); b.shot('m_again2')
b.warp((26,123),5,1); b.wait(60); b.face('R')
for i in range(6): b.press('A',45)
b.warp((26,123),5,1); b.wait(60); b.face('R'); b.press('A',60); b.shot('d_again'); b.press('A',45); b.shot('d_again2')
print('done')
