import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
import hon as H
rom=sys.argv[1]; tag=sys.argv[2]
make_test_rom(rom)
b=Bot(state=SC+'/play/pt_s11a.st', out='/tmp/c135/'+tag); b.fs=[]
H.warp_to(b,'CeladonCity',20,20); b.wait(60)
def dump(t):
    o=b.g.oam(); print(t, [(i//4,o[i],o[i+1],hex(o[i+2]),o[i+3]&7) for i in range(0,160,4) if 0<o[i]<160])
    print(' OB', b.g.pals().split('OB:')[1])
dump('field')
b.g.poke(0xDCA7,0x13); b.g.poke(0xD84A,255); b.g.poke(0xD84B,255); b.wait(5)
for k in 'SDAAA': b.g.press(k,4,40)
b.shot('map'); dump('map')
b.g.press('A',4,2)
for i in range(30):
    b.wait(6); b.shot('f%02d'%i)
    if i%5==0: dump('fly%d'%i)
b.wait(200); b.shot('end'); dump('end'); print(b.where())
