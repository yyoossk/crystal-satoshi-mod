import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
make_test_rom(sys.argv[1])
b=Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/hl/q'); b.fs=[]
b.warp((23,9),3,6); b.wait(200); b.goto(3,3); b.wait(60)
b.shot('a'); b.g.poke(0xCFC5, b.peek(0xCFC5)[0]|0x80); b.wait(40); b.shot('b')
b.g.poke(0xCFC5, b.peek(0xCFC5)[0]&0x7f); b.wait(40); b.shot('c'); b.step('L'); b.wait(30); b.shot('d')
