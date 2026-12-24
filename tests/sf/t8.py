import sys; sys.path.insert(0,'/home/claude/w/play')
import bot
rom=bot.make_test_rom(sys.argv[1])
b=bot.Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/sf/'+sys.argv[2], rom=rom)
b.warp((17,5),18,5); b.settle()
for i in range(2): b.step('U')
b.bank1(); print(b.where(), 'DA5E', hex(b.peek(0xDA5E)[0]))
for i in range(3):
    b.g.press('U',8,10); b.wait(20); b.bank1(); print(b.where(), 'DA5E', hex(b.peek(0xDA5E)[0])); b.shot('u%d'%i)
for i in range(10):
    b.wait(30); b.shot('w%d'%i)
