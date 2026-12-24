import sys
SC='/tmp/claude-0/-home-claude/e85f874c-51bd-5d2c-9b1a-1d2b8ebf1451/scratchpad'
sys.path.insert(0,SC+'/sameboy-harness/python')
from gr import GR
mp=int(sys.argv[1],16); wi=int(sys.argv[2]); out=sys.argv[3]; path=sys.argv[4] if len(sys.argv)>4 else ''
g=GR(SC+'/akafc/akafc.gbc', state=SC+'/play/rf_room.st'); g.wait(30)
for i in range(6): g.press('B',6,20)
g.pokes(0xD32E,[1,7,wi,mp])
def step(k):
    g.down(k); g.wait(20); g.up(k); g.wait(6)
for i in range(40):
    y,x=g.peek(0xD2E0,2)
    if g.peek(0xD2DD,1)[0]!=0x26: break
    for k in (['U'] if y>1 else [])+(['R'] if x<7 else ['L'] if x>7 else ['U']):
        step(k)
        if g.peek(0xD2E0,2)!=[y,x]: break
g.wait(200); g.shot('%s_0.png'%out)
for i,k in enumerate(path):
    step(k); g.wait(10); g.shot('%s_%d.png'%(out,i+1))
print(hex(g.peek(0xD2DD,1)[0]), g.peek(0xD2E0,2))
