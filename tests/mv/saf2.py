# python3 saf.py ROM TAG
import os, sys
sys.path.insert(0,'/home/claude/w/play')
rom, tag = sys.argv[1], sys.argv[2]
import bot; bot.TEST='/tmp/mv/test_s%s.gbc'%tag
import hon
from pt import *
make_test_rom(rom)
b = bot.Bot(state=SC+'/play/pt_s11a.st', out='/tmp/mv/s_%s'%tag); b.fs=[]
g=b.g
hon.warp_to(b, (26,87), 4, 4)
print('at', b.where())
b.step('U'); b.wait(20); b.step('U'); b.wait(20)
for k in range(40):
    g.cmd('press A 4'); g.wait(25)
    if b.where()[0]==(26,88): break
b.wait(120)
print('in', b.where(), 'steps', b.peek(0xDC40,2), 'balls', b.peek(0xDC3F,1))
# open the menu: frames
g.rec('/tmp/mv/m_%s'%tag); g.cmd('press S 4'); g.wait(30); g.stop()
g.cmd('press B 4'); g.wait(30)
# 2 steps left
g.poke(0xDC40,0); g.poke(0xDC41,2)
b.step('U'); b.wait(10)
g.cmd('press S 4'); g.wait(30); g.shot('/tmp/mv/%s_after1.png'%tag); g.cmd('press B 4'); g.wait(30)
print('after 1 step', b.peek(0xDC40,2))
b.step('U'); b.wait(10)
g.cmd('press S 4'); g.wait(30); g.shot('/tmp/mv/%s_after2.png'%tag); g.cmd('press B 4'); g.wait(30)
print('after 2 steps', b.peek(0xDC40,2), b.where())
g.rec('/tmp/mv/e_%s'%tag)
import os; os.environ['GBWATCHLOG']='/tmp/mv/w.log'
g.cmd('down U'); g.cmd('untilpc 6b79')
lines=[]
while True:
    l=g.line(); lines.append(l)
    if l.startswith('END'): break
g.cmd('up U')
open('/tmp/mv/tr.txt','w').write('\n'.join(lines)); print(lines[-1])
print('step3', b.peek(0xDC40,2), b.peek(0xD840,1), b.where())
b.wait(60); print('step3b', b.peek(0xDC40,2), b.where())
for k in range(30):
    g.cmd('press A 4'); g.wait(30)
    if b.where()[0]==(26,87): break
g.wait(200)
g.stop()
print('end', b.where(), 'steps', b.peek(0xDC40,2))
