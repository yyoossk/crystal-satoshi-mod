import sys, os; sys.path.insert(0,'/home/claude/w/play'); sys.path.insert(0,'/home/claude/w/sameboy-harness/python')
import bot, hon
rom=sys.argv[1]; tag=sys.argv[2]
bot.TEST='/tmp/dx/test_'+tag+'.gbc'; rom=bot.make_test_rom(rom)
b=bot.Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/dx/'+tag, rom=rom); b.fs=[]
hon.warp_to(b,'FuchsiaCity',32,8); b.wait(60); b.face('U'); b.wait(20)
print('before', [hex(x) for x in b.g.peek(0xD1CA,1)+b.g.peek(0xD20A,15)], 'b6', bytes(b.g.wpeek(6,0xD600,16)).hex())
b.press('A',150)
for i in range(4): b.press('A',60)
b.press('B',60); b.wait(90)
print('after ', [hex(x) for x in b.g.peek(0xD1CA,1)+b.g.peek(0xD20A,15)], 'b6', bytes(b.g.wpeek(6,0xD600,16)).hex())
