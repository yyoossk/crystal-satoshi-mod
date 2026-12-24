import sys; sys.path.insert(0,'/home/claude/w/sameboy-harness/python')
from gr import GR
rom, tag, arrived = sys.argv[1], sys.argv[2], int(sys.argv[3])
F=0xDA65+0x34C//8
g=GR(rom,state='/home/claude/w/play/pt_s11a.st'); g.wait(20)
v=g.peek(F)[0]; g.poke(F, (v|0x10) if arrived else (v&~0x10))
g.poke(0xD84B, 0xFF if arrived else 0x0F); g.poke(0xD84A, 0x07 if arrived else 0)
shots=[]
def sh(n): p='/tmp/jh/%s_%s.png'%(tag,n); g.shot(p); shots.append(p)
g.press('S',4,40)
for i in range(5): g.press('D',4,8)
g.press('A',4,90); sh('c1')
g.press('A',4,90); sh('c2')
for k,n in [('R','c3'),('L','c4'),('L','c5'),('R','c6')]:
    g.press(k,4,90); sh(n)
g.press('B',4,60); g.press('B',4,60)
g.press('S',4,40)
for i in range(2): g.press('U',4,8)
g.press('A',4,90); sh('gear')
g.close()
from PIL import Image
w=Image.new('RGB',(160*len(shots),144))
for i,p in enumerate(shots): w.paste(Image.open(p),(160*i,0))
w.resize((w.width*2,288)).save('/tmp/jh/%s_all.png'%tag)
