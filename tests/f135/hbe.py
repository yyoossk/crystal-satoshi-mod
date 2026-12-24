import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
import hon
make_test_rom(sys.argv[1])
b=Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/f135/hbe'); b.fs=[]
hon.warp_to(b,(26,125),1,4); b.wait(40)
print('D1CA', hex(b.peek(0xD1CA)[0]), 'D1C0..', b.peek(0xD1C0,16))
b.g.cmd('wpeek %x 64'%(5*0x10000+0xD000)); print(b.g.line())
