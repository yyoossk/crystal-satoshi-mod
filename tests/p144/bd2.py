import sys; sys.path.insert(0,'/home/claude/w/sameboy-harness/python')
from gr import GR
from PIL import Image
rom, tag = sys.argv[1], sys.argv[2]
rows=[]
for bits in [0x10, 0x20, 0xFF]:
    g=GR(rom,state='/home/claude/w/play/pt_s11a.st'); g.wait(20)
    F=0xDA65+0x34C//8; v=g.peek(F)[0]; g.poke(F, v&~0x10)
    g.poke(0xD84B, bits)
    g.press('S',4,40)
    for i in range(5): g.press('D',4,8)
    g.press('A',4,90); g.press('A',4,60)
    fr=[]
    for k in range(10):
        p='/tmp/p144/t.png'; g.shot(p); fr.append(Image.open(p).crop((0,72,160,144)).copy()); g.wait(6)
    g.close(); rows.append(fr)
w=Image.new('RGB',(160*10,72*3))
for r,fr in enumerate(rows):
    for i,f in enumerate(fr): w.paste(f,(160*i,72*r))
w.resize((w.width*2,w.height*2),Image.NEAREST).save('/tmp/p144/%s.png'%tag)
