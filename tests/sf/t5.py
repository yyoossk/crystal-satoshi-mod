import sys; sys.path.insert(0,'/home/claude/w/play')
import bot
rom=bot.make_test_rom('/home/claude/w/build/p139.gbc')
b=bot.Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/sf/t5', rom=rom)
for (x,y) in [(5,34),(1,30),(35,30),(16,34)]:
    b.warp((17,5),x,y); b.settle(); print(b.where()); b.shot('p%d_%d'%(x,y))
