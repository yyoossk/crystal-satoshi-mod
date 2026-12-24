import sys; sys.path.insert(0,'/home/claude/w/play')
import bot
rom=bot.make_test_rom(sys.argv[1])
b=bot.Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/sf/'+sys.argv[2], rom=rom)
b.warp((6,5),5,11); b.settle(); b.goto(5,10); b.g.press('U',10,10); b.wait(60); print('in', b.where()); b.shot('house')
b.goto(2,5); b.face('U') if hasattr(b,'face') else None; b.wait(10)
b.press('A',60); b.shot('dude1'); b.press('A',60); b.shot('dude2'); b.press('A',40)
# pikachu
for i in range(3):
    k,x,y=b.where()
    b.shot('p%d'%i)
b.goto(3,2); b.face('U'); b.press('A',60); b.shot('poster'); b.press('A',40)
# walk to near pikachu and talk
import time
for t in range(6):
    b.bank1()
    objs=b.objpos(); print('objs',objs)
    pk=[o for o in objs if o!=(2,4)]
    if pk:
        px,py=pk[0]
        if b.goto(px,py+1, tries=10):
            b.face('U'); b.press('A',60); b.shot('pika1'); b.press('A',60); b.shot('pika2'); b.press('A',40); break
    b.wait(30)
b.goto(2,7); b.g.press('D',10,10); b.wait(80); print('out', b.where()); b.shot('out')
