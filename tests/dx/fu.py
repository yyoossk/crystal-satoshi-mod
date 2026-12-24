import sys, os; sys.path.insert(0,'/home/claude/w/play'); sys.path.insert(0,'/home/claude/w/sameboy-harness/python')
import bot, hon
rom=sys.argv[1]; tag=sys.argv[2]; x,y=int(sys.argv[3]),int(sys.argv[4]); d=sys.argv[5]
bot.TEST='/tmp/dx/test_'+tag+'.gbc'; rom=bot.make_test_rom(rom)
b=bot.Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/dx/'+tag, rom=rom); b.fs=[]
hon.warp_to(b,'FuchsiaCity',x,y); b.wait(60)
if len(sys.argv)>6: b.step(sys.argv[6]); b.wait(20)
b.face(d); b.wait(20)
print('at', b.where(), 'scx/scy', b.g.peek(0xFFCF,2))
b.shot('before')
b.g.rec('/tmp/dx/'+tag); b.press('A',150)
for i in range(4): b.press('A',60)
b.press('B',60); b.wait(90); b.g.stop(); b.shot('end')
for k in 'LR': b.step(k); b.wait(30)
b.shot('walk')
b.g.rec('/tmp/dx/%s_w'%tag)
for k in ['D','D','D','L','L','L','L','R','R','R','R','R','R','U','U']: b.step(k)
b.wait(30); b.g.stop()
