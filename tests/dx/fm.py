import sys, os; sys.path.insert(0,'/home/claude/w/play'); sys.path.insert(0,'/home/claude/w/sameboy-harness/python')
import bot, hon
rom=sys.argv[1]; tag=sys.argv[2]; keys=sys.argv[3]
bot.TEST='/tmp/dx/test_'+tag+'.gbc'; rom=bot.make_test_rom(rom)
b=bot.Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/dx/'+tag, rom=rom); b.fs=[]
hon.warp_to(b,'FuchsiaCity',32,8); b.wait(60); b.face('U'); b.wait(20)
for k in keys: b.press(k,60)
b.wait(60); b.shot('closed')
for n,k in enumerate(['D','D','D','L','L','L','L']):
    b.step(k); b.wait(20); b.g.shot('/tmp/dx/%s_%02d.png'%(tag,n))
