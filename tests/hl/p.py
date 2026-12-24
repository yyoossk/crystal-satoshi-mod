import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
make_test_rom(sys.argv[1])
b=Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/hl/pos'); b.fs=[]
b.warp('GoldenrodPokecenter1F',3,4); b.wait(200); print(b.where()); b.shot('a')
b.step('D'); b.wait(40); b.shot('b'); print(b.where())
b.save('/tmp/hl/pc.st') if hasattr(b,'save') else b.g.save_state('/tmp/hl/pc.st')
