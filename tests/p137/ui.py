import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
rom=sys.argv[1]; out=sys.argv[2]
b=Bot(state='/home/claude/w/play/pt_s11a.st', rom=rom, out=out)
b.wait(30); b.press('S',40)
b.press('D',15); b.press('D',15); b.press('A',60); b.shot('pack')
b.press('s',30); b.shot('sel1')
b.press('D',20); b.press('D',20); b.shot('sel2')
b.press('s',30); b.shot('after')
