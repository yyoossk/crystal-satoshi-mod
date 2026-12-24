import sys; sys.path.insert(0,'/home/claude/w/play')
import bot
rom=bot.make_test_rom(sys.argv[1])
b=bot.Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/sf/'+sys.argv[2], rom=rom)
b.warp((12,4),2,6); b.settle(); b.shot('in'); print(b.where())
