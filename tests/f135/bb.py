import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
rom=sys.argv[1]; out=sys.argv[2]
make_test_rom(rom)
b=Bot(state=SC+'/play/ng_p134.st', out=out); b.ev(shots=False)
b.warp((26,137),3,1); b.wait(90); b.face('U'); b.wait(10)
def to_menu():
    for i in range(12):
        b.wait(30)
        if b.has('やめる'): return True
        b.press('A',40)
    return False
b.press('A',40)
for k in (2,3):
    assert to_menu(), k
    for j in range(k): b.press('D',20)
    b.shot('cur%d'%k); b.press('A',60); b.shot('sel%d'%k)
    if k==3: break
    b.press('A',60); b.shot()
b.wait(40); b.shot('after'); b.step('R'); print(b.where())
b.step('L'); b.face('U'); b.press('A',40); to_menu(); b.press('B',60); b.shot('bexit'); b.wait(30); b.step('R'); print(b.where())
print(b.sheet('s',6))
