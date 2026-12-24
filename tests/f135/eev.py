import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
rom=sys.argv[1]; out=sys.argv[2]
make_test_rom(rom); b=Bot(state=SC+"/play/ng_p134.st", out=out); b.ev(shots=False)
b.warp((26,137),4,4); b.wait(90); b.face('U'); b.wait(10)
for i in range(14):
    b.press('A',50); b.shot()
    if b.has('はい') and b.has('いいえ'): b.press('B',50); b.shot()
    if not b.textbox() and i>1: break
b.warp((26,137),3,1); b.wait(90); b.face('U'); b.wait(10)
for i in range(8):
    b.press('A',50); b.shot()
    if not b.textbox() and i>0: break
print(b.sheet('s',6))
