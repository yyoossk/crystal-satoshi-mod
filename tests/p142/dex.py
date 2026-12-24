import sys; sys.path.insert(0,'/home/claude/w/play'); sys.path.insert(0,'/home/claude/w/sameboy-harness/python')
import bot
rom=sys.argv[1]; tag=sys.argv[2]; sp=int(sys.argv[3]); johto=int(sys.argv[4])
bot.TEST='/tmp/p142/test_'+tag+'.gbc'; rom=bot.make_test_rom(rom)
b=bot.Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/p142/'+tag, rom=rom); b.fs=[]
if johto: b.setev(0x34C)
b.bank1()
for k in range(64): b.g.poke(0xDE2D+k,0)
for s in (sp,):
    n=s-1; b.g.poke(0xDE2D+n//8,1<<(n%8)); b.g.poke(0xDE4D+n//8,1<<(n%8))
b.wait(20); b.press('S',60); b.press('A',150)
for i in range(sp-1): b.press('D',12)
b.wait(30); b.shot('list')
b.press('A',150); b.shot('entry')
b.press('s',60); b.shot('p2'); b.press('s',60); b.shot('p3'); b.press('s',60); b.shot('p4')
b.g.close()
