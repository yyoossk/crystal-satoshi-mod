import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
from PIL import Image
rom=sys.argv[1]; out=sys.argv[2]
b=Bot(state='/home/claude/w/play/pt_s11a.st', rom=rom, out=out)
b.wait(30); b.press('S',40); b.press('D',15); b.press('D',15); b.press('A',60)
p=b.peek(0xCF8A,2); ptr=p[0]|p[1]<<8; print('pocket', hex(ptr), b.peek(ptr,8))
items=[(0x12,1),(0x09,2),(0x11,3),(0x0E,4)]
b.g.poke(ptr,len(items))
for i,(it,q) in enumerate(items): b.g.poke(ptr+1+2*i,it); b.g.poke(ptr+2+2*i,q)
b.g.poke(ptr+1+2*len(items),0xff)
b.press('B',40); b.press('A',60)
def lst(): n=b.peek(ptr)[0]; return b.peek(ptr+1,2*n)
print('before',lst()); b.shot('before')
b.press('s',30); b.shot('sel')          # choose 1st
b.press('D',20); b.press('D',20); b.shot('cur')   # to 3rd
b.press('s',40); b.shot('swapped'); print('after 1<->3',lst())
b.press('D',20); b.press('s',30); b.press('U',20); b.press('U',20); b.press('U',20); b.press('s',40); b.shot('swap2'); print('after 4<->1',lst())
