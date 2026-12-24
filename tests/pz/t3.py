import sys; sys.path.insert(0,'play'); from bot import *
from lib import mapid
ROM=sys.argv[1]; OUT=sys.argv[2]; item=int(sys.argv[3]); c0=int(sys.argv[4])
make_test_rom(ROM)
b=Bot(state=SC+'/play/pt_s11a.st', out=OUT)
b.ev(shots=False); b.bank1(); b.giveitem(0x36)
k=mapid('CeladonGameCornerPrizeRoom')
for t in range(4):
    b.warp(k, 2, 2, 120)
    if b.where()[0]==k: break
def coins(): b.bank1(); v=b.peek(0xD848,2); return v[0]*256+v[1]
b.bank1(); b.g.pokes(0xD848,[c0>>8, c0&255]); b.face('U')
b.press('A',40)
for i in range(20):
    if b.has('やめる'): break
    b.press('A',50)
b.wait(30)
for j in range(item): b.g.press('D',8,30)
b.shot('menu')
for i in range(14):
    b.press('A',60); b.shot('s')
print('coins', coins())
print(b.sheet('s',5)); b.g.close()
