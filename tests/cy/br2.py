import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
import hon as HN
src, tag = sys.argv[1], sys.argv[2]
rom = make_test_rom(src)
b = Bot(state=SC+'/play/pt_s11a.st', out='/tmp/cy/'+tag); b.fs=[]
b.bank1(); b.giveitem(0x07, 1)
HN.warp_to(b, 'Route16', 25, 10); b.wait(30)
for i in range(12): b.step('L')
print('west', b.where(), b.peek(0xD682 if False else 0xD95D,1), flush=True)
b.shot('west')
for i in range(40):
    b.step('D')
    if b.where()[0] != (21,2): break
b.wait(30); print('r17?', b.where(), flush=True); b.shot('r17')
def track(lab, hold):
    if hold: b.g.down('B')
    ys=[]
    for i in range(8): b.wait(15); ys.append(b.where()[2])
    if hold: b.g.up('B')
    b.shot(lab); print(lab, ys, flush=True)
track('free', False); track('holdB', True); track('free2', False); track('holdB2', True)
