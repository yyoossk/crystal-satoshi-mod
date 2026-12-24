# python3 mvt.py ROM TAG ESP MOVES(hex,4)
import os, sys
os.environ['GBREC']='/tmp/m11/gbrec_lt'
sys.path.insert(0,'/home/claude/w/play')
rom, tag, esp = sys.argv[1], sys.argv[2], int(sys.argv[3],0)
moves=[int(x,16) for x in sys.argv[4].split(',')]
import bot; bot.TEST='/tmp/mv/test_%s.gbc'%tag
from pt import *
make_test_rom(rom)
b = bot.Bot(state=SC+'/play/ng_p132.st', out='/tmp/mv/o_%s'%tag); b.fs=[]
b.givepoke(0x15, 30); b.bank1()   # Spearow
base=0xDCA5
for i in range(4):
    b.g.poke(base+2+i, moves[i]); b.g.poke(base+0x17+i, 30)
b.g.poke(base+0x1F, 30)
b.g.poke(base+0x15, 0xA5); b.g.poke(base+0x16, 0x5A)   # DVs
b.script([0x5C,esp,20,0x5E,0x5F],200)
g=b.g
for k in range(80):
    if b.has('たたかう'): break
    g.cmd('press A 4'); g.wait(30)
g.cmd('press A 4'); g.wait(40)
from PIL import Image
ims=[]
for i in range(4):
    p='/tmp/mv/%s_%d.png'%(tag,i); g.shot(p); ims.append(Image.open(p))
    g.cmd('press D 4'); g.wait(20)
o=Image.new('RGB',(640,144))
for i,im in enumerate(ims): o.paste(im,(160*i,0))
o.resize((1280,288),Image.NEAREST).save('/tmp/mv/%s.png'%tag)
print(tag, 'dv', b.peek(0xC628,2), 'party mon', b.peek(0xDC9E,2))
