import sys, os; sys.path.insert(0,'/home/claude/w/play'); sys.path.insert(0,'/home/claude/w/sameboy-harness/python')
import bot, hon
rom=sys.argv[1]; tag=sys.argv[2]
bot.TEST='/tmp/dj7/test_'+tag+'.gbc'; rom=bot.make_test_rom(rom)
b=bot.Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/dj7/'+tag, rom=rom); b.fs=[]
for f in sys.argv[3:]: b.setev(int(f,16))
hon.warp_to(b,(25,3),4,2); b.wait(60); b.face('U'); b.wait(20)
def cnt(): return sum(bin(x).count('1') for x in b.g.peek(0xDE2D,32)), sum(bin(x).count('1') for x in b.g.peek(0xDE4D,32))
print('before', cnt(), 'scy', b.g.peek(0xFFD0,1))
for i in range(int(os.environ.get('NA','10'))): b.press(os.environ.get('K','A'),90)
b.shot('end'); print('after', cnt(), 'scy', b.g.peek(0xFFD0,1), 'party', b.g.peek(0xDCD7,1))
b.press('L',30); b.shot('walk'); print(b.where())
