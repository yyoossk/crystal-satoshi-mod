import sys; sys.path.insert(0,'/home/claude/w/play'); sys.path.insert(0,'/home/claude/w/sameboy-harness/python')
import bot, hon
rom=sys.argv[1]; tag=sys.argv[2]
bot.TEST='/tmp/p142/test_'+tag+'.gbc'; rom=bot.make_test_rom(rom)
b=bot.Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/p142/'+tag, rom=rom); b.fs=[]
b.wait(60)
b.script([0x47,0x4B,0x65,0x6F,0x6B,0x54,0x49],10)
for i in range(7):
    b.wait(50); b.shot('t%d'%i); b.press('A',10)
b.g.close()
