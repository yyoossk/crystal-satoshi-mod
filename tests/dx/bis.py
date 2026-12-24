import sys, os; sys.path.insert(0,'/home/claude/w/play'); sys.path.insert(0,'/home/claude/w/sameboy-harness/python')
import bot, hon, numpy as np
from PIL import Image
rom=sys.argv[1]; tag=sys.argv[2]; which=sys.argv[3]
bot.TEST='/tmp/dx/test_'+tag+'.gbc'; rom=bot.make_test_rom(rom)
b=bot.Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/dx/'+tag, rom=rom); b.fs=[]
hon.warp_to(b,'FuchsiaCity',32,8); b.wait(60); b.face('U'); b.wait(20)
R={'c4':(0xC400,0x100),'cd':(0xCD00,0x300),'d0':(0xD000,0x100),'d1':(0xD100,0x100),'d2':(0xD200,0x100),'d4':(0xD400,0x200)}
sv={k:b.g.peek(a,n) for k,(a,n) in R.items()}
sv5=b.g.wpeek(5,0xD000,0x100)
b.press('A',150)
for i in range(4): b.press('A',60)
b.press('B',60); b.wait(90)
for k in which.split(','):
    if k=='b5':
        for i,v in enumerate(sv5): b.g.poke(0xD000+i,v)  # assumes svbk? skip
        continue
    if k in R:
        a,n=R[k]
        for i,v in enumerate(sv[k]): b.g.poke(a+i,v)
b.wait(5)
bad=0
for n,k in enumerate(['D','D','D','L','L','L','L']):
    b.step(k); b.wait(20); b.g.shot('/tmp/dx/%s_%02d.png'%(tag,n))
    a=np.array(Image.open('/tmp/dx/A0_%02d.png'%n)).astype(int); c=np.array(Image.open('/tmp/dx/%s_%02d.png'%(tag,n))).astype(int)
    bad+=(np.abs(a-c).sum(2)>0).sum()
print(which, bad)
