import sys; sys.path.insert(0,'/home/claude/w/play')
import bot
rom=bot.make_test_rom(sys.argv[1])
b=bot.Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/sf/'+sys.argv[2], rom=rom)
b.warp((17,5),18,5); b.settle()
for i in range(2): b.step('U')
for i in range(4):
    b.g.press('U',10,10); b.wait(30); b.bank1(); print(b.where(), 'DA5E', hex(b.peek(0xDA5E)[0]))
b.shot('x')
for i in range(12):
    b.wait(40); b.shot('w%02d'%i); print(b.where())
