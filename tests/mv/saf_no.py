import os, sys
sys.path.insert(0,'/home/claude/w/play')
rom = sys.argv[1]
import bot; bot.TEST='/tmp/mv/test_sno.gbc'
import hon
from pt import *
make_test_rom(rom)
b = bot.Bot(state=SC+'/play/pt_s11a.st', out='/tmp/mv/sno'); b.fs=[]
g=b.g
hon.warp_to(b, (26,87), 4, 4)
b.step('D'); b.wait(20); b.step('U'); b.wait(20); b.step('U'); b.wait(20); b.step('U'); b.wait(20)
g.rec('/tmp/mv/no')
for k in range(30):
    if b.has('はい'): break
    g.cmd('press A 4'); g.wait(30)
g.cmd('press D 4'); g.wait(10); g.cmd('press A 4'); g.wait(40)   # いいえ
for k in range(4): g.cmd('press A 4'); g.wait(30)
g.wait(100); g.stop()
print('where', b.where(), 'CFC5', hex(b.peek(0xCFC5,1)[0]), 'money', b.peek(0xD84E,3))
