import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
rom=sys.argv[1]; tag=sys.argv[2]; sp=int(sys.argv[3])
make_test_rom(rom)
b=Bot(state=SC+'/play/pt_s11a.st', out='/tmp/ic3/'+tag); b.fs=[]
b.wait(30)
b.g.poke(0xDC9E,sp); b.g.poke(0xDCA5,sp)
b.g.poke(0xDCA7,0x13); b.g.poke(0xD84A,255); b.g.poke(0xD84B,255); b.wait(5)
b.warp('ViridianCity',20,20)
b.wait(200); b.shot('w')
def pr(k,w=60):
    b.g.down(k); b.wait(8); b.g.up(k); b.wait(w); b.shot('k'+k)
pr('S'); pr('D'); pr('A',90); pr('A',90); pr('A',150)
b.shot('map'); pr('U',60); b.shot('map2')
pr('A',2)
for i in range(30):
    b.wait(6); b.shot('f%02d'%i)
b.wait(200); b.shot('end'); print(b.where())
pr('S',90); b.shot('menu')
