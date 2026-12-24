import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
import hon as HN
src, tag = sys.argv[1], sys.argv[2]
rom = make_test_rom(src)
b = Bot(state=SC+'/play/pt_s11a.st', out='/tmp/cy/'+tag); b.fs=[]
b.bank1(); b.giveitem(0x07, 1)
HN.warp_to(b, "Route17", int(sys.argv[3]), int(sys.argv[4])); b.wait(60)
for i in range(10):
    if b.textbox(): b.press("B",30)
print("tb", b.textbox(), b.in_battle(), b.pc(), flush=True)
print('start', b.where(), 'bikeflags', b.peek(0xDBBB,1), flush=True)
for i in range(4): b.step('D')
print('after steps', b.where(), 'bikeflags', b.peek(0xDBBB,1), flush=True)
def track(lab, hold):
    if hold: b.g.down('B')
    ys=[]
    for i in range(8): b.wait(15); ys.append(b.where()[2])
    if hold: b.g.up('B')
    b.shot(lab); print(lab, ys, flush=True)
track('free', False); track('holdB', True); track('free2', False); track('holdB2', True)
