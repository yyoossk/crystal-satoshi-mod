import sys, os; sys.path.insert(0,'/home/claude/w/play'); sys.path.insert(0,'/home/claude/w/sameboy-harness/python')
import bot, hon, numpy as np
from PIL import Image
rom=sys.argv[1]; tag=sys.argv[2]; read=sys.argv[3]=='1'
bot.TEST='/tmp/dx/test_'+tag+'.gbc'; rom=bot.make_test_rom(rom)
b=bot.Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/dx/'+tag, rom=rom); b.fs=[]
hon.warp_to(b,'FuchsiaCity',32,8); b.wait(60); b.face('U'); b.wait(20)
if read:
    b.press('A',150)
    for i in range(4): b.press('A',60)
    b.press('B',60); b.wait(90)
else: b.wait(150+240+150)
for n,k in enumerate(['D','D','D','L','L','L','L','R','R','R','R','R','R','R','R','U','U','U','U']):
    b.step(k); b.wait(20); b.g.shot('/tmp/dx/%s_%02d.png'%(tag,n)); print(n, b.where(), b.g.peek(0xFFCF,2))
print(b.where())
