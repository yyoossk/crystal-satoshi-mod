import sys; sys.path.insert(0,'/home/claude/w/sameboy-harness/python')
from gr import GR
rom, sp = sys.argv[1], int(sys.argv[2],0)
g=GR(rom, state='/home/claude/w/play/pt_s11a.st'); g.wait(5)
g.poke(0xDC9E,sp); g.poke(0xDCA5,sp)
g.press('L',16,30); g.press('R',16,30)
p=g.pals(); print(p)
o=g.oam()
for i in range(40):
    y,x,t,a=o[i*4:i*4+4]
    if y: print(i,y,x,hex(t),hex(a))
g.close()
