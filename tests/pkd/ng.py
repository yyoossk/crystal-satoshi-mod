import sys
sys.path.insert(0,'/home/claude/w/sameboy-harness/python')
from gr import GR
g=GR('/home/claude/w/pkfc/pkfc.gbc')
g.wait(600)
for i in range(400):
    g.press('S' if i%7==0 else 'A',4,20)
    if i%20==0:
        c=g.peek(0xD2DC,6); print(i, [hex(x) for x in c], flush=True)
        if c[0]==0x26: break
g.wait(120)
for i in range(10): g.press('B',4,20)
print('map', hex(g.peek(0xD2DC)[0]), g.peek(0xD2DF,2), 'warps', g.peek(0xD32C,6))
g.shot('/tmp/pkd/room.png'); g.save_state('/tmp/pkd/room.st')
