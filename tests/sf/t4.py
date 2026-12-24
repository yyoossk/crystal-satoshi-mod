import sys; sys.path.insert(0,'/home/claude/w/play')
import bot
rom=bot.make_test_rom('/home/claude/w/build/p139.gbc')
b=bot.Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/sf/t4', rom=rom)
b.warp((17,5),20,33); b.settle(); print(b.where()); b.shot('f')
for i in range(4): b.step('D'); print(b.where())
b.shot('r19top')
b.warp((6,5),13,2); b.settle(); print(b.where()); b.shot('g')
b.step('U'); print(b.where()); b.shot('gu'); b.step('U'); print(b.where()); b.shot('gu2')
