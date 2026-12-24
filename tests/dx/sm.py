import sys, os; sys.path.insert(0,'/home/claude/w/play'); sys.path.insert(0,'/home/claude/w/sameboy-harness/python')
import bot, hon, numpy as np
from PIL import Image
rom=sys.argv[1]; tag=sys.argv[2]
bot.TEST='/tmp/dx/test_'+tag+'.gbc'; rom=bot.make_test_rom(rom)
b=bot.Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/dx/'+tag, rom=rom); b.fs=[]
hon.warp_to(b,'FuchsiaCity',32,8); b.wait(60); b.face('U'); b.wait(20)
b.g.press('S',4,40); b.g.shot('/tmp/dx/sm0.ppm')
for i in range(8): b.g.press('U',4,15)
b.g.shot('/tmp/dx/sm1.ppm'); b.g.press('A',4,120); b.g.shot('/tmp/dx/sm2.ppm')
b.g.press('A',4,120); b.g.shot('/tmp/dx/sm3.ppm')
for i in range(3): b.g.press('B',4,90)
b.g.shot('/tmp/dx/sm4.ppm'); print('scx',b.g.peek(0xFFCF,2), b.g.peek(0xD183,2))
bad=0
for n,k in enumerate(['D','D','D','L','L','L','L']):
    b.step(k); b.wait(20); b.g.shot('/tmp/dx/%s_%02d.png'%(tag,n))
    a=np.array(Image.open('/tmp/dx/A0_%02d.png'%n)).astype(int); c=np.array(Image.open('/tmp/dx/%s_%02d.png'%(tag,n))).astype(int)
    bad+=(np.abs(a-c).sum(2)>0).sum()
print('bad',bad)
