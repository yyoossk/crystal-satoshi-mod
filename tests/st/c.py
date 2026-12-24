import os, sys
sys.path.insert(0,'/home/claude/w/play')
rom, tag = sys.argv[1], sys.argv[2]
import bot; bot.TEST='/tmp/st/test_%s.gbc'%tag
import hon
from pt import *
make_test_rom(rom)
b = bot.Bot(state=SC+'/play/pt_s11a.st', out='/tmp/st/o_%s'%tag)
b.wait(60)
item=int(os.environ.get('IT','0d'),16); st=int(os.environ.get('ST','40'),16)
b.giveitem(item, 3)
b.bank1(); b.g.poke(0xDCA5+0x20, st)
b.press('S',40); b.shot('menu')
b.press('D',10); b.press('D',10); b.press('A',60); b.shot('pack')
for k in range(int(os.environ.get('POS','1'))): b.press('D',15)
b.shot('sel'); b.press('A',30); b.shot('sub')
b.press('A',60); b.shot('party')
def row(y):
    m=b.g.vpeek(0,0x9800+y*32,20); a=b.g.vpeek(1,0x9800+y*32,20)
    return bytes(m).hex(' ')+' | '+bytes(a).hex(' ')
print('bank1 7f', bytes(b.g.vpeek(1,0x97f0,16)).hex(), 'bank0 7f', bytes(b.g.vpeek(0,0x97f0,16)).hex()); print('before0', row(0)); print('before1', row(1))
b.g.cmd('press A 2')
prev=None
for f in range(140):
    b.g.cmd('wait 1')
    r=row(0)+' # '+row(1)
    if r!=prev: print(f, r); prev=r
