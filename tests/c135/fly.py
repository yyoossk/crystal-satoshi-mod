import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
import hon as H
rom=sys.argv[1]; tag=sys.argv[2]
make_test_rom(rom)
b=Bot(state=SC+'/play/pt_s11a.st', out='/tmp/c135/'+tag); b.fs=[]
H.warp_to(b,'CeladonCity',20,20); b.wait(60)
b.bank1(); print('party', b.peek(0xDCA5,12), b.peek(0xDC9D,8))
b.g.poke(0xDCA7,0x13); b.g.poke(0xD84A,255); b.g.poke(0xD84B,255); b.wait(5)
b.g.press('S',4,40); b.shot('m1')
for k in sys.argv[3]:
    b.g.press(k,4,40); b.shot('k')
b.wait(60); b.shot('end')
o=b.g.oam()
for i in range(0,160,4):
    if o[i] and o[i]<160: print(i//4, o[i],o[i+1],hex(o[i+2]),hex(o[i+3]))
print(b.g.pals())
