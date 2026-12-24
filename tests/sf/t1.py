import sys; sys.path.insert(0,'/home/claude/w/play')
import bot
rom=bot.make_test_rom('/home/claude/w/build/p139.gbc')
b=bot.Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/sf/t1', rom=rom)
b.warp((17,5),18,5); b.settle(); print(b.where()); b.shot('start')
for i in range(4):
    b.step('U'); print(b.where())
b.shot('gate')
for i in range(6):
    b.press('A',40); b.shot('a%d'%i)
print(b.where())
for i in range(3): b.step('U'); print(b.where())
b.shot('end')
