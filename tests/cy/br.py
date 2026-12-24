import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
import hon as HN
src, tag = sys.argv[1], sys.argv[2]
rom = make_test_rom(src)
b = Bot(state=SC+'/play/pt_s11a.st', out='/tmp/cy/'+tag); b.fs=[]
b.bank1(); b.giveitem(0x07, 1)
HN.warp_to(b, 'Route17', int(sys.argv[3]), int(sys.argv[4])); b.wait(60)
print('start', b.where(), flush=True)
b.g.down('B')
ys=[]
for i in range(8): b.wait(15); ys.append(b.where()[2])
b.shot('holdB'); b.g.up('B')
print('hold B', ys, flush=True)
ys=[]
for i in range(8): b.wait(15); ys.append(b.where()[2])
b.shot('free'); print('free', ys, flush=True)
b.g.down('B'); ys=[]
for i in range(8): b.wait(15); ys.append(b.where()[2])
b.g.up('B'); print('hold B again', ys, flush=True)
