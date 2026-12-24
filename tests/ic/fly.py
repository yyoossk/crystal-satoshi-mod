import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
import hon as H
rom=sys.argv[1]; tag=sys.argv[2]; sp=int(sys.argv[3],0)
make_test_rom(rom)
b=Bot(state=SC+'/play/pt_s11a.st', out='/tmp/ic/'+tag); b.fs=[]
b.g.poke(0xDC9E,sp); b.g.poke(0xDCA5,sp)
H.warp_to(b,'CeladonCity',20,20); b.wait(60)
for k in 'LLRRUUDD':
    b.g.press(k,12,30); b.shot('w_'+k)
b.g.poke(0xDCA7,0x13); b.g.poke(0xD84A,255); b.g.poke(0xD84B,255); b.wait(5)
b.g.press('S',4,40); b.g.press('D',4,20); b.g.press('A',4,90); b.shot('party')
b.g.press('A',4,40); b.shot('menu'); b.g.press('A',4,60); b.shot('map')
b.g.press('A',4,2)
for i in range(0,24,4):
    b.wait(24); b.shot('f%02d'%i)
