import os, sys
sys.path.insert(0,'/home/claude/w/play')
rom, tag = sys.argv[1], sys.argv[2]
import bot; bot.TEST='/tmp/st/test_%s.gbc'%tag
import hon
from pt import *
make_test_rom(rom)
b = bot.Bot(state=SC+'/play/pt_s11a.st', out='/tmp/st/o_%s'%tag)
b.wait(60)
b.giveitem(0x05, 20)
b.g.poke(0xDCA5+0x20, 0x40)
b.script([0x5C,0x13,30,0x5E,0x5F],200)
for i in range(40):
    b.wait(20)
    if b.has('たたかう'): break
    b.press('A',30)
b.bank1(); b.g.poke(0xD237+14, int(os.environ.get('ES','0'),16))
def dump(t):
    m=b.g.vpeek(0,0x9800,32*18); a=b.g.vpeek(1,0x9800,32*18)
    print(t)
    for y in range(0,12):
        print('%2d'%y,' '.join('%02x'%m[y*32+x] for x in range(20)),'|',' '.join('%02x'%a[y*32+x] for x in range(20)))
    return m,a
b.shot('m0'); m0,a0=dump('menu'); print('wAttr row8', bytes(b.peek(0xCDCD+8*20,20)).hex(' ')); print('wAttr row1', bytes(b.peek(0xCDCD+1*20,20)).hex(' '))
b.save_state('/tmp/st/menu_%s.st'%tag) if hasattr(b,'save_state') else b.g.save_state('/tmp/st/menu_%s.st'%tag)
b.press('R',10); b.press('A',60); b.press('B',90)
for i in range(20):
    b.wait(20)
    if b.has('たたかう'): break
b.shot('m1'); m1,a1=dump('after pack')
b.g.load_state('/tmp/st/menu_%s.st'%tag); b.wait(2)
t0=b.g.vpeek(1,0x97c0,48)
b.press('R',10); b.press('A',60); b.press('R',30); b.press('A',30); b.press('A',4)
for i in range(30):
    b.wait(3)
    if b.has('サトシ'): break
t1=b.g.vpeek(1,0x97c0,48)
print('before',bytes(t0).hex()); print('after ',bytes(t1).hex())
b.shot('thrown')
for v in range(0x8000,0xa000,0x10):
    pass
m=b.g.vpeek(0,0x9800+8*32,20); a=b.g.vpeek(1,0x9800+8*32,20)
print('wAttr row8 now', bytes(b.peek(0xCDCD+8*20,20)).hex(' ')); print('row8 map',bytes(m).hex(' ')); print('row8 att',bytes(a).hex(' '))
b.bank1()
