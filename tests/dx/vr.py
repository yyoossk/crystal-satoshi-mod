import sys, os; sys.path.insert(0,'/home/claude/w/play'); sys.path.insert(0,'/home/claude/w/sameboy-harness/python')
import bot, hon
rom=sys.argv[1]; tag=sys.argv[2]
bot.TEST='/tmp/dx/test_'+tag+'.gbc'; rom=bot.make_test_rom(rom)
b=bot.Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/dx/'+tag, rom=rom); b.fs=[]
hon.warp_to(b,'FuchsiaCity',32,8); b.wait(60); b.face('U'); b.wait(20)
def vr(): return [bytes(b.g.vpeek(bk,a,0x100)) for bk in (0,1) for a in range(0x8000,0xA000,0x100)]
x=vr()
b.press('A',150)
for i in range(4): b.press('A',60)
b.press('B',60); b.wait(90)
y=vr()
for i,(p,q) in enumerate(zip(x,y)):
    if p!=q: print('bank%d %04X'%(i//32, 0x8000+(i%32)*0x100), sum(1 for j in range(256) if p[j]!=q[j]))
