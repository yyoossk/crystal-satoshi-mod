import sys,os; sys.path.insert(0,'/home/claude/w/play')
from bot import *
rom=sys.argv[1]
make_test_rom(rom)
os.environ['GBWATCHLOG']='/tmp/p138/watch.log'
b=Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/p138/w'); b.fs=[]
b.warp((21,19),15,9); b.wait(60)
b.script([0x1F,0x36,1,0x33,0xDA,0x0A, 0x7E,0,0],60)
b.face('U'); b.wait(120)
b.g.cmd('watch c100 448'); b.g.cmd('wmark go'); b.g.press('A',4,60); b.g.cmd('wflush'); b.wait(5); b.g.sync()
b.g.close()
