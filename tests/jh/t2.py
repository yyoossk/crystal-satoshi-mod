import sys; sys.path.insert(0,'/home/claude/w/sameboy-harness/python')
from gr import GR
from PIL import Image
rom, tag, arrived = sys.argv[1], sys.argv[2], int(sys.argv[3])
F=0xDA65+0x34C//8
g=GR(rom,state='/home/claude/w/play/pt_s11a.st'); g.wait(20)
v=g.peek(F)[0]; g.poke(F,(v|0x10) if arrived else (v&~0x10)); g.poke(0xD84B,0xFF if arrived else 0x0F); g.poke(0xD84A,0x07 if arrived else 0)
g.press('S',4,40)
for i in range(5): g.press('D',4,8)
g.press('A',4,90)
shots=[]
def sh(n): p='/tmp/jh/%s_%s.png'%(tag,n); g.shot(p); shots.append(p)
keys = ['A','R','L','L'] if arrived else ['A','L','A','R']
g.cmd('press %s 4'%keys[0])
for f in range(12): g.wait(1); sh('f%02d'%f)
g.wait(80); sh('p3')
for i,k in enumerate(keys[1:]):
    g.press(k,4,90); sh('k%d'%i)
g.close()
big=[Image.open(p).resize((320,288),0) for p in shots]
for part in range(0,len(big),6):
    w=Image.new('RGB',(320*6,288),'white')
    for i,im in enumerate(big[part:part+6]): w.paste(im,(320*i,0))
    w.save('/tmp/jh/%s_v%d.png'%(tag,part//6))
print(len(shots))
