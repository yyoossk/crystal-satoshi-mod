import sys; sys.path.insert(0,'/home/claude/w/play')
import bot
rom=bot.make_test_rom('/home/claude/w/build/p139.gbc')
b=bot.Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/sf/t2', rom=rom)
for (x,y) in [(31,26),(20,31),(8,31),(30,33)]:
    b.warp((17,5),x,y); b.settle(); print(b.where()); b.shot('p%d_%d'%(x,y))
