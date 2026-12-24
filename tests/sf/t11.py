import sys; sys.path.insert(0,'/home/claude/w/play')
import bot
rom=bot.make_test_rom(sys.argv[1])
b=bot.Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/sf/'+sys.argv[2], rom=rom)
ans=sys.argv[3]
if len(sys.argv)>4: b.bank1(); b.g.poke(0xDA5E,int(sys.argv[4],16))
b.warp((17,5),18,6); b.settle(); b.bank1()
money=lambda: b.peek(0xD573,3) if False else None
for i in range(3): b.step('U')
for i in range(8):
    if b.where()[2]<=2: break
    b.g.press('U',10,10); b.wait(30)
b.wait(60); b.shot('stop')
for i in range(30):
    b.bank1()
    txt=b.g.peek(0xC4A0+ 20*14, 40)  # not used
    b.press('A' if ans=='y' else ('A' if i<3 else 'B'),60); b.shot('t%02d'%i)
    if b.where()[0]!=(26,87): break
b.wait(120); b.shot('end'); print('end', b.where())
