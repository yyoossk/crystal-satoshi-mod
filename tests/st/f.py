import os, sys
sys.path.insert(0,'/home/claude/w/play')
rom, tag = sys.argv[1], sys.argv[2]
import bot; bot.TEST='/tmp/st/test_%s.gbc'%tag
import hon
from pt import *
make_test_rom(rom)
b = bot.Bot(state=SC+'/play/pt_s11a.st', out='/tmp/st/o_%s'%tag)
b.wait(60)
b.givepoke(0x19, 10)
b.bank1(); b.g.poke(0xDCA5+0x20, 0x40); b.g.poke(0xDCA5+48+0x20, 0x08)   # mon1 PAR, mon2 PSN
b.press('S',40); b.press('D',10); b.press('A',120); b.shot('party')
b.press('A',40); b.shot('sub')
def row(y):
    m=b.g.vpeek(0,0x9800+y*32+8,3); a=b.g.vpeek(1,0x9800+y*32+8,3)
    return bytes(m).hex(' ')+'/'+bytes(a).hex(' ')
n=int(os.environ.get('N','1'))
for k in range(n): b.press('D',15)
b.shot('sub2'); b.press('A',40); b.shot('pick'); b.press('D',15); b.shot('pick2')
b.g.cmd('press A 2')
prev=None
for f in range(150):
    b.g.cmd('wait 1')
    r=row(0)+'  '+row(2)
    if r!=prev: print(f, r); prev=r
b.shot('done')
