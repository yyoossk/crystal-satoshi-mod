import sys; sys.path.insert(0,'/home/claude/w/sameboy-harness/python')
from gr import GR
from PIL import Image
rom, tag = sys.argv[1], sys.argv[2]
shots=[]
for bits in [1,2,4,8,0x10,0x20,0x40,0x80,0xFF]:
    g=GR(rom,state='/home/claude/w/play/pt_s11a.st'); g.wait(20)
    F=0xDA65+0x34C//8; v=g.peek(F)[0]; g.poke(F, v&~0x10)
    g.poke(0xD84B, bits)
    g.press('S',4,40)
    for i in range(5): g.press('D',4,8)
    g.press('A',4,90); g.press('A',4,120)
    p='/tmp/p144/%s_%02x.png'%(tag,bits); g.shot(p); shots.append(p); g.close()
w=Image.new('RGB',(160*len(shots),144))
for i,p in enumerate(shots): w.paste(Image.open(p),(160*i,0))
w.resize((w.width*2,288),Image.NEAREST).save('/tmp/p144/%s.png'%tag)
