import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
rom=sys.argv[1]; out=sys.argv[2]; case=sys.argv[3]
b=Bot(state='/tmp/p137/move6b.st', rom=rom, out=out)
def fol():
    sp=b.peek(0xDC9D,8); fw=b.peek(0xD833)[0]; n=sp[0]
    return sp[1:1+n], fw, (sp[fw] if 1<=fw<=n else (sp[1] if fw==0 else None))
def keys(s):
    for k in s: b.press(k,25)
def pick(): b.press('A',40); b.press('A',40)
def place(): b.press('A',120); b.wait(300)
b.g.poke(0xD833,3)
b.press('L',40)             # party list
print('start',fol())
if case=='A':   # コラッタ idx4 -> idx0
    keys('DDDD'); pick(); keys('UUUU'); place()
elif case=='B': # イ idx0 -> idx5
    pick(); keys('DDDDD'); place()
elif case=='C': # ピカチュウ idx1 -> box1 top, then チコリータ (box1) -> party idx0
    keys('D'); pick(); b.press('R',60); place(); b.shot('c1'); print('after party->box',fol())
    b.press('A',40); b.press('A',40); b.press('L',60); place()

if case=='D':   # ヒトカゲ (the follower) idx2 -> idx5
    keys('DD'); pick(); keys('DDD'); place()
b.shot('end'); print('end',fol())
