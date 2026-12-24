import sys, os; sys.path.insert(0,'/home/claude/w/play'); sys.path.insert(0,'/home/claude/w/sameboy-harness/python')
import bot, hon, numpy as np
from PIL import Image
rom=sys.argv[1]; tag=sys.argv[2]; what=sys.argv[3]
bot.TEST='/tmp/dx/test_'+tag+'.gbc'; rom=bot.make_test_rom(rom)
b=bot.Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/dx/'+tag, rom=rom); b.fs=[]
hon.warp_to(b,'FuchsiaCity',32,8); b.wait(60); b.face('U'); b.wait(20)
v1=b.g.vpeek(1,0x9000,0x600); v0=b.g.vpeek(0,0x8800,0x800)
b.press('A',150)
for i in range(4): b.press('A',60)
b.press('B',60); b.wait(90)
# restore via VRAM writes during vblank: use poke with rVBK
if what in ('v1','both'):
    b.g.poke(0xFF4F,1)
    for i,v in enumerate(v1): b.g.poke(0x9000+i,v)
    b.g.poke(0xFF4F,0)
if what in ('v0','both'):
    for i,v in enumerate(v0): b.g.poke(0x8800+i,v)
bad=0
for n,k in enumerate(['D','D','D','L','L','L','L']):
    b.step(k); b.wait(20); b.g.shot('/tmp/dx/%s_%02d.png'%(tag,n))
    a=np.array(Image.open('/tmp/dx/A0_%02d.png'%n)).astype(int); c=np.array(Image.open('/tmp/dx/%s_%02d.png'%(tag,n))).astype(int)
    bad+=(np.abs(a-c).sum(2)>0).sum()
print(what,bad)
