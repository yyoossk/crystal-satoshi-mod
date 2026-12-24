import sys; sys.path.insert(0,'play')
from bot import *
rom=sys.argv[1]; case=sys.argv[2]
make_test_rom(rom)
b=Bot(state=SC+'/play/pt_s11a.st', out='/tmp/ev/'+case)
b.wait(60)
C={'scy':(123,37,70,0,0),'scy_j':(123,37,70,0,0),'gol':(42,30,255,0,0),'eev':(133,20,255,0,0),'pika':(25,20,70,1,0x17),'char':(4,16,70,0,0),'gloom':(44,30,70,1,0xA9),'gloomleaf':(44,30,70,1,0x22),'gol_j':(42,30,255,0,0)}
sp,lv,hap,force,item=C[case]
if case.endswith('_j'): b.setev(0x34C)
b.givepoke(sp,lv)
b.bank1()
n=b.peek(0xDC9D)[0]; idx=n-1; mon=0xDCA5+48*idx
b.g.poke(mon+27,hap); b.g.poke(mon+31,lv)
b.g.poke(0xD0C9,idx); b.g.poke(0xD21A,force); b.g.poke(0xD0C6,item)
print('before', b.peek(mon,1), b.peek(0xDC9E+idx,1), 'lv', b.peek(mon+31,1), flush=True)
b.script([0x0E,0x10,0x46,0x63],60)
for i in range(60):
    b.press('A',40)
b.wait(200); b.bank1(); b.shot('end')
print(case,'after', b.peek(mon,1)[0], b.peek(0xDC9E+idx,1)[0])
