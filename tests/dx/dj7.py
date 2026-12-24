import sys, os; sys.path.insert(0,'/home/claude/w/play'); sys.path.insert(0,'/home/claude/w/sameboy-harness/python')
import bot, hon
rom=sys.argv[1]; tag=sys.argv[2]
bot.TEST='/tmp/dx/test_'+tag+'.gbc'; rom=bot.make_test_rom(rom)
b=bot.Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/dx/'+tag, rom=rom); b.fs=[]
hon.warp_to(b,(25,3),4,2); b.wait(60)

b.face('U'); b.wait(20)
print('at', b.where(), 'scx/scy', b.g.peek(0xFFCF,2))
b.g.rec('/tmp/dx/%s_a'%tag); b.press('A',150)
for i in range(3): b.press('A',60)
b.press('B',60); b.wait(60); b.g.stop()
b.wait(60); b.g.down("R"); b.wait(20); b.g.up("R"); b.wait(30); b.face('U'); b.wait(20)
print('at', b.where(), 'scx/scy', b.g.peek(0xFFCF,2))
b.g.cmd("watch 9BE0 32"); b.g.rec("/tmp/dx/%s_b"%tag); b.g.press("A",4,100); b.g.cmd("wflush"); print("PAGE", b.g.vpeek(0,0x9BE0,32), b.g.vpeek(1,0x9BE0,32), b.g.peek(0xFF42,2), b.g.peek(0xFF4A,2)); o=b.g.oam(); print([(o[i],o[i+1],o[i+2],o[i+3]) for i in range(0,160,4) if 0<o[i]<40]); b.g.shot("/tmp/dx/pg6.ppm"); b.wait(50)
for i in range(3): b.press('A',60)
b.press('B',60); b.wait(60); b.g.stop(); b.shot('end')
