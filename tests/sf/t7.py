import sys; sys.path.insert(0,'/home/claude/w/play')
import bot
rom=bot.make_test_rom(sys.argv[1])
b=bot.Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/sf/'+sys.argv[2], rom=rom)
b.bank1(); print('DA5C/5E', [hex(v) for v in b.peek(0xDA5C,3)], 'money', b.peek(0xD84E,3) if False else '')
b.warp((17,5),18,5); b.settle()
for i in range(3): b.step('U')
print(b.where()); b.shot('in')
for i in range(25):
    b.press('A',50); b.shot('a%02d'%i)
    if b.where()[0]!=(26,87): break
print(b.where())
