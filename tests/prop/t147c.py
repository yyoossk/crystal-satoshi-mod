import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
import bot as _b; _b.TEST = SC + '/build/test_z147.gbc'
make_test_rom(SC+'/build/p147t.gbc')
b=Bot(rom=_b.TEST, state=SC+'/play/ng_p146.st', out='/tmp/prop/run3')
for m in [(23,9),(7,8)]:
    b.warp(m,3,3); b.wait(60); b.face('U'); b.press('A',60); b.shot('n0')
    for i in range(10): b.press('A',60); b.shot('n')
    b.step('D',3); b.shot('exit'); b.wait(120); print(m, b.where())
