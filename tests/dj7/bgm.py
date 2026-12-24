import sys, os; sys.path.insert(0,'/home/claude/w/play'); sys.path.insert(0,'/home/claude/w/sameboy-harness/python')
import bot, hon
rom=sys.argv[1]; tag=sys.argv[2]
bot.TEST='/tmp/dj7/test_'+tag+'.gbc'; rom=bot.make_test_rom(rom)
b=bot.Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/dj7/'+tag, rom=rom); b.fs=[]
for f in sys.argv[3:]: b.setev(int(f,16))
hon.warp_to(b,(25,3),4,2); b.wait(60); b.face('U'); b.wait(20)
b.g.press('A',4,2); b.wait(100)
for r in (0,16,17,18,31):
    print(r, bytes(b.g.vpeek(0,0x9800+r*32,20)).hex(), bytes(b.g.vpeek(1,0x9800+r*32,20)).hex())
