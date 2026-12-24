import sys; sys.path.insert(0,'/home/claude/w/play'); sys.path.insert(0,'/home/claude/w/tools')
import os; os.chdir('/home/claude/w')
from bot import *
side=sys.argv[1]
make_test_rom('/tmp/s144.gbc')
b=Bot(state=SC+'/play/pt_s11a.st', out='/tmp/sl144/g'+side)
b.wait(60); b.clear_text()
b.givepoke(150,100)
b.clrev(0x606)
if side=='r':
    b.warp((26,35),7,13); b.wait(80); b.g.rec('/tmp/sl144/g'+side); b.step('U')
else:
    b.warp((26,35),6,14); b.wait(80); b.g.rec('/tmp/sl144/g'+side); b.step('U')
for i in range(8): b.press('A',50); b.shot('a')
r=b.battle(); print('battle',r, flush=True)
for i in range(12): b.press('A',40); b.shot('b')
b.wait(120); b.shot('end'); b.g.stop()
print('end', b.where(), flush=True)
