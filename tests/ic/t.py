import sys; sys.path.insert(0,'/home/claude/w/sameboy-harness/python')
from gr import GR
from PIL import Image
rom, sp, tag = sys.argv[1], int(sys.argv[2],0), sys.argv[3]
g=GR(rom, state='/home/claude/w/play/pt_s11a.st'); g.wait(5)
g.poke(0xDC9E,sp); g.poke(0xDCA5,sp)
shots=[]
for k in ['L','L','R','R','U','U','D','D']:
    g.press(k,16,30); g.shot('/tmp/ic/_%s.png'%len(shots)); shots.append('/tmp/ic/_%s.png'%len(shots))
g.press('S',4,40); g.press('D',4,20); g.press('A',4,90); g.shot('/tmp/ic/_p.png'); shots.append('/tmp/ic/_p.png')
g.close()
ims=[Image.open(s) for s in shots]
o=Image.new('RGB',(160*len(ims),144))
for i,im in enumerate(ims): o.paste(im,(160*i,0))
o.resize((o.width*2,288),Image.NEAREST).save('/tmp/ic/%s.png'%tag)
