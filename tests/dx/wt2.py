import sys, os; sys.path.insert(0,'/home/claude/w/play'); sys.path.insert(0,'/home/claude/w/sameboy-harness/python')
import bot, hon
rom=sys.argv[1]; tag=sys.argv[2]
bot.TEST='/tmp/dx/test_'+tag+'.gbc'; rom=bot.make_test_rom(rom)
b=bot.Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/dx/'+tag, rom=rom); b.fs=[]
print('state', b.where(), bytes(b.g.wpeek(6,0xD600,16)).hex())
hon.warp_to(b,'FuchsiaPokecenter1F',4,5); b.wait(60)
print('pc', b.where(), bytes(b.g.wpeek(6,0xD600,16)).hex())
b.g.poke(0xD600,0x77)  # mark (only if svbk=6? skip)
hon.warp_to(b,'FuchsiaCity',32,8); b.wait(60)
print('fu', b.where(), bytes(b.g.wpeek(6,0xD600,16)).hex(), bytes(b.g.vpeek(1,0x9000,16)).hex())
b.shot('fu')
