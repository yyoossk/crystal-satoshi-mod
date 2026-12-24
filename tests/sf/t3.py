import sys; sys.path.insert(0,'/home/claude/w/play')
import bot
rom=bot.make_test_rom('/home/claude/w/build/p139.gbc')
b=bot.Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/sf/t3', rom=rom)
b.warp((17,5),31,28); b.settle(); print(b.where()); b.shot('s')
b.step('U'); print(b.where()); b.shot('u1'); b.step('U'); print(b.where()); b.shot('u2')
b.warp((17,5),31,22); b.settle(); print(b.where()); b.shot('n')
b.step('D'); print(b.where()); b.shot('d1'); b.step('D'); print(b.where()); b.shot('d2')
