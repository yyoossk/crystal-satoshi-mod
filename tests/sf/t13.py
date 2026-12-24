import sys; sys.path.insert(0,'/home/claude/w/play')
import bot
rom=bot.make_test_rom(sys.argv[1])
b=bot.Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/sf/'+sys.argv[2], rom=rom)
b.warp((17,5),20,32); b.settle(); b.shot('fu')
# walk down into Route 19 and to the house door from below
for d,n in (('D',4),):
    for i in range(n): b.step(d)
print('r19', b.where()); b.shot('r19')
path=b.goto(5,10) if hasattr(b,'goto') else None
print('at', b.where()); b.shot('below')
b.g.press('U',10,10); b.wait(60); print('in', b.where()); b.shot('house')
# talk to the dude and pikachu
for i in range(6): b.press('A',50); b.shot('a%d'%i)
print(b.where())
