import sys; sys.path.insert(0,'/home/claude/w/play'); sys.path.insert(0,'/home/claude/w/sameboy-harness/python')
import bot, hon
rom=sys.argv[1]; tag=sys.argv[2]
bot.TEST='/tmp/p142/test_'+tag+'.gbc'; rom=bot.make_test_rom(rom)
b=bot.Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/p142/'+tag, rom=rom); b.fs=[]
b.clrev(0x9C4); b.givepoke(113,30)
hon.warp_to(b,(21,4),22,17); b.wait(60); b.face('U'); b.wait(20)
b.press('A',60)
for i in range(14): b.shot('a%02d'%i); b.press('A',60)
b.shot('menu')
b.press('B',60)
for i in range(6): b.shot('b%d'%i); b.press('A',50)
b.bank1(); print('ev9C4 byte', b.peek(0xDA65+0x9C4//8)[0] >> (0x9C4%8) & 1)
# second talk
b.wait(60); b.face('U'); b.press('A',60)
for i in range(5): b.shot('c%d'%i); b.press('A',50)
b.g.close()
