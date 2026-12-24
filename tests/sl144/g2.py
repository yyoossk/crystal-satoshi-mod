import sys; sys.path.insert(0,'/home/claude/w/play'); sys.path.insert(0,'/home/claude/w/tools')
import os; os.chdir('/home/claude/w')
from bot import *
side=sys.argv[1]
make_test_rom(sys.argv[2])
b=Bot(state=SC+'/play/pt_s11a.st', out='/tmp/sl144/h'+side)
b.wait(60); b.clear_text()
b.clrev(0x606)
if side=='r': b.warp((26,35),7,13)
else: b.warp((26,35),6,14)
b.wait(80); b.shot('start'); b.step('U')
for i in range(40):
    b.wait(12); b.shot('t')
    if b.textbox(): b.press('A',8)
    if b.in_battle(): break
print('inb', b.in_battle(), flush=True)
# win at once: enemy HP 0 then let it play
for i in range(300):
    if not b.in_battle(): break
    b.press('A',30)
print('after battle', b.in_battle(), b.where(), flush=True)
for i in range(30):
    b.wait(10); b.shot('p')
    if b.textbox(): b.press('A',8)
print('end', b.where(), flush=True)
