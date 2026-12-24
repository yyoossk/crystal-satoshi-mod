import sys, os; sys.path.insert(0,'/home/claude/w/play'); sys.path.insert(0,'/home/claude/w/sameboy-harness/python')
import bot, hon
rom=sys.argv[1]; tag=sys.argv[2]
bot.TEST='/tmp/dj7/test_'+tag+'.gbc'; rom=bot.make_test_rom(rom)
b=bot.Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/dj7/'+tag, rom=rom); b.fs=[]
for f in sys.argv[3:]: b.setev(int(f,16))
hon.warp_to(b,(25,3),4,2); b.wait(60); b.face('U'); b.wait(20)
print('field', b.g.peek(0xFF40,12), 'hSCX/Y', b.g.peek(0xFFCF,4))
b.g.press('A',4,2)
for i in range(16):
    b.wait(8); print(i, 'LCDC..', b.g.peek(0xFF40,12), 'h', b.g.peek(0xFFCF,4), b.g.peek(0xFFD2,4))
b.g.shot('/tmp/dj7/%s_p.png'%tag)
