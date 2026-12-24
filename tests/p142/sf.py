import sys; sys.path.insert(0,'/home/claude/w/play'); sys.path.insert(0,'/home/claude/w/sameboy-harness/python')
import bot, hon
from t57 import set_tod, W_TOD
rom=sys.argv[1]; tag=sys.argv[2]
bot.TEST='/tmp/p142/test_'+tag+'.gbc'; rom=bot.make_test_rom(rom)
b=bot.Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/p142/'+tag, rom=rom); b.fs=[]
for tod,name in ((2,'night'),(1,'day')):
    print('hour', set_tod(b,tod))
    hon.warp_to(b,(26,88),15,20); b.wait(120)
    b.bank1(); print(name,'tod',b.peek(W_TOD)[0],'pal',b.peek(0xD834)[0]); b.shot('safari_'+name)
    hon.warp_to(b,(11,1),20,10); b.wait(120); b.shot('r15_'+name)
b.g.close()
