import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
import hon as HN
src, tag = sys.argv[1], sys.argv[2]
rom = make_test_rom(src)
b = Bot(state=SC+'/play/pt_s11a.st', out='/tmp/cy/'+tag); b.fs=[]
b.bank1()
def walk(d, n, lab):
    for i in range(n):
        b.step(d)
        if b.textbox():
            b.shot(lab+'_txt'); print(lab, 'TEXT at', b.where(), flush=True)
            for k in range(6):
                if b.textbox(): b.press('A', 40)
            b.wait(60); print(lab, 'after text', b.where(), flush=True); return
    print(lab, 'end', b.where(), flush=True)
# A: with the bike, east -> west
b.giveitem(0x07, 1)
HN.warp_to(b, 'Route16', 25, 10); b.wait(30); print('start', b.where(), flush=True)
walk('L', 12, 'A_withbike'); b.shot('A_end')
# C: inside the gate at the west part without the bike, walking east (coming back from the Cycling Road)
b.script([0x20, 0x07, 1], 30)          # takeitem BICYCLE
walk('R', 3, 'C_back_in')
walk('R', 12, 'C_nobike_east'); b.shot('C_end')
# B: no bike, from the east, walking west
walk('L', 12, 'B_nobike_west'); b.shot('B_end')
