import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
make_test_rom(sys.argv[1])
b=Bot(state='/tmp/y136/bugdone.st' if len(sys.argv)>2 else SC+'/play/pt_s11a.st', out='/tmp/y136/bt2')
b.strong(); b.warp((26,84),14,16); b.wait(120); b.ev(shots=False)
b.setev(0xAEE)
b.warp((26,84),14,17); b.wait(120); b.ev(shots=False)
print(b.where()); b.face('L'); b.press('A',60); b.shot('a1'); b.press('A',60); b.shot('a2'); b.press('A',60); b.shot('a3')
print(b.where(), b.sheet('s',6))
