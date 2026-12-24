import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
import hon as HN
src, tag = sys.argv[1], sys.argv[2]
rom = make_test_rom(src)
b = Bot(state=SC+'/play/pt_s11a.st', out='/tmp/cy/'+tag); b.fs=[]
b.bank1(); b.giveitem(0x07, 1); b.strong(150,100)
HN.warp_to(b, 'Route16', 25, 10); b.wait(30)
for i in range(12): b.step('L')
b.goto(8,13)
print('at', b.where(), flush=True)
for i in range(80):
    if b.in_battle(): b.battle()
    for k in range(8):
        if b.textbox(): b.press('A', 30)
    k0=b.where()
    if k0[0]==(21,3) and k0[2]>=12: break
    b.step('D')
print('r17', b.where(), flush=True); b.shot('r17')
def track(lab, hold):
    if hold: b.g.down('B')
    ys=[]
    for i in range(10): b.wait(12); ys.append(b.where()[2])
    b.shot(lab)
    if hold: b.g.up('B')
    print(lab, ys, flush=True)
track('free', False); track('holdB', True); track('free2', False); track('holdB2', True); track('free3', False)
