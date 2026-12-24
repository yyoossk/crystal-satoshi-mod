import sys; sys.path.insert(0,'/home/claude/w/sameboy-harness/python')
from gr import GR
from PIL import Image
rom, tag, arrived, key = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
F=0xDA65+0x34C//8
g=GR(rom,state='/home/claude/w/play/pt_s11a.st'); g.wait(20)
v=g.peek(F)[0]; g.poke(F,(v|0x10) if arrived else (v&~0x10)); g.poke(0xD84B,0xFF if arrived else 0x0F); g.poke(0xD84A,0x07 if arrived else 0)
g.press('S',4,40)
for i in range(5): g.press('D',4,8)
g.press('A',4,90)
if arrived: g.press('A',4,90)     # page 2 first
g.cmd('press %s 4'%key)
fr=[]
for f in range(70):
    g.wait(1); o=g.oam(); n=sum(1 for i in range(40) if o[4*i] not in (0,0xa0) and o[4*i]<160)
    p='/tmp/jh/%s_g%02d.png'%(tag,f); g.shot(p); fr.append((p,n))
g.close()
print([n for p,n in fr])
# frames 20.. where page is drawn
pics=[Image.open(p).crop((0,56,160,144)).resize((320,176),0) for p,n in fr[24:36]]
w=Image.new('RGB',(320*6,176*2),'white')
for i,im in enumerate(pics): w.paste(im,(320*(i%6),176*(i//6)))
w.save('/tmp/jh/%s_first.png'%tag)
