import sys, os; sys.path.insert(0,'/home/claude/w/play'); sys.path.insert(0,'/home/claude/w/sameboy-harness/python')
import bot, hon
rom=sys.argv[1]; tag=sys.argv[2]
bot.TEST='/tmp/dx/test_'+tag+'.gbc'; rom=bot.make_test_rom(rom)
b=bot.Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/dx/'+tag, rom=rom); b.fs=[]
hon.warp_to(b,'FuchsiaCity',32,8); b.wait(60); b.face('U'); b.wait(20)
def dump():
    d={}
    for a in range(0xC000,0xE000,0x100): d[a]=bytes(b.g.peek(a,0x100))
    for bk in range(1,8):
        for a in range(0xD000,0xE000,0x100): d[(bk,a)]=bytes(b.g.wpeek(bk,a,0x100))
    d['hram']=bytes(b.g.peek(0xFF80,0x7F))
    return d
x=dump()
b.press('A',150)
for i in range(4): b.press('A',60)
b.press('B',60); b.wait(90)
y=dump()
for k in x:
    if x[k]!=y[k]:
        n=[i for i in range(len(x[k])) if x[k][i]!=y[k][i]]; print(k if isinstance(k,str) or isinstance(k,tuple) else hex(k), len(n), [(hex(i),x[k][i],y[k][i]) for i in n[:8]] if len(n)<30 else "")
