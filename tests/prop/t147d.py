import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
import bot as _b; _b.TEST = SC + '/build/test_z147.gbc'
make_test_rom(SC+'/build/p147t.gbc')
b=Bot(rom=_b.TEST, state=SC+'/play/ng_p147t.st', out='/tmp/prop/run4')
b.givepoke(0xF9,100); b.setev(0x44)
b.warp((23,9),7,4); b.wait(60); b.face('R'); b.press('A',60); b.shot('r0')
for i in range(40):
    if b.in_battle(): b.shot('bt'); b.battle(); b.wait(120); b.shot('after'); continue
    if b.has('はい'): b.shot('yn'); b.press('A',60); continue
    b.press('A',45); b.shot('r')
b.face('R'); b.press('A',60); b.shot('again'); b.press('A',45); b.shot('again2')
print('done')
