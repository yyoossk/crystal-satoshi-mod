import sys; sys.path.insert(0,'/home/claude/w/play'); sys.path.insert(0,'/home/claude/w/tools')
import os; os.chdir('/home/claude/w')
from bot import *
make_test_rom('/tmp/s144.gbc')
b=Bot(state=SC+'/play/pt_s11a.st', out='/tmp/sl144/k')
b.wait(60); b.clear_text(); b.clrev(0x606)
b.warp((26,35),7,13); b.wait(80); b.shot('before')
b.g.rec('/tmp/sl144/k'); b.script([0x04,0xE8,0x2F,0x49],10)
for i in range(30):
    b.wait(8); b.shot('p')
    if b.textbox(): b.press('A',8)
b.g.stop()
b.bank1(); print('606', (b.peek(0xD901+(0x606>>3))[0]>>(0x606&7))&1, b.where())
