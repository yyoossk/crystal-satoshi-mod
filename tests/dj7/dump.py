import sys, os; sys.path.insert(0,'/home/claude/w/play')
import bot, hon
rom=sys.argv[1]; tag=sys.argv[2]
bot.TEST='/tmp/dj7/test_'+tag+'.gbc'; rom=bot.make_test_rom(rom)
b=bot.Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/dj7/'+tag, rom=rom); b.fs=[]
b.setev(0x9d2); hon.warp_to(b,(25,3),4,2); b.wait(60); b.face('U'); b.wait(20)
b.g.press('A',4,100); b.g.wait(int(sys.argv[3]) if len(sys.argv)>3 else 40)
b.g.shot('/tmp/dj7/dex.png')
scx=b.g.peek(0xFF42,2); print('scy scx',scx, 'lcdc %02x'%b.g.peek(0xFF40)[0])
for bank in (0,1):
  print('bank',bank)
  for r in range(18):
    print(' '.join('%02x'%v for v in b.g.vpeek(bank,0x9800+32*r,20)))
print('97F0',b.g.vpeek(0,0x97F0,16)); print('8FF0',b.g.vpeek(0,0x8FF0,16)); print(b.g.pals()[:40])
b.g.save_state('/tmp/dj7/dex.st')
