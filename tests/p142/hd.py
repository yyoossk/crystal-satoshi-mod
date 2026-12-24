import sys; sys.path.insert(0,'/home/claude/w/play'); sys.path.insert(0,'/home/claude/w/sameboy-harness/python')
import bot, hon
rom=sys.argv[1]
bot.TEST='/tmp/p142/test_hd.gbc'; rom=bot.make_test_rom(rom)
b=bot.Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/p142/hd', rom=rom); b.fs=[]
for k,x,y in (((26,88),15,20),((26,84),2,41),((11,1),20,10)):
    hon.warp_to(b,k,x,y); b.wait(60); b.bank1(); print(k, ' '.join('%02x'%v for v in b.peek(0xD1C9,9)))
b.g.close()
