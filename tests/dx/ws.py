import sys, os; sys.path.insert(0,'/home/claude/w/play'); sys.path.insert(0,'/home/claude/w/sameboy-harness/python')
import bot, hon
rom=sys.argv[1]; tag=sys.argv[2]
bot.TEST='/tmp/dx/test_'+tag+'.gbc'; rom=bot.make_test_rom(rom)
b=bot.Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/dx/'+tag, rom=rom); b.fs=[]
hon.warp_to(b,'FuchsiaCity',32,8); b.wait(60); b.face('U'); b.wait(20)
print('scx', b.g.peek(0xFFCF,2))
b.g.cmd('watch FFCF 2')
b.press('A',150)
for i in range(4): b.press('A',60)
b.press('B',60); b.wait(90); b.g.cmd('wflush'); b.g.sync()
print('scx', b.g.peek(0xFFCF,2))
