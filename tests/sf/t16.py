import sys; sys.path.insert(0,'/home/claude/w/play')
import bot
rom=bot.make_test_rom(sys.argv[1])
b=bot.Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/sf/'+sys.argv[2], rom=rom)
b.warp((6,5),13,2); b.settle(); print(b.where())
for i in range(4): b.g.press('U',10,10); b.wait(40); print(b.where())
b.shot('n')
