import sys; sys.path.insert(0,'play'); from bot import *
from lib import mapid
ROM=sys.argv[1]; OUT=sys.argv[2]
make_test_rom(ROM)
b=Bot(state=SC+'/play/pt_s11a.st', out=OUT)
b.ev(shots=False); b.bank1()
b.giveitem(0x36); b.givepoke(4, 30)
k=mapid('CeladonGameCornerPrizeRoom')
for t in range(4):
    b.warp(k, 2, 2, 120)
    if b.where()[0]==k: break
def coins(): b.bank1(); v=b.peek(0xD848,2); return v[0]*256+v[1]
def setcoins(n): b.bank1(); b.g.pokes(0xD848,[n>>8, n&255])
setcoins(9999); b.face('U')
def until(txt, key='A', n=30, w=50):
    for i in range(n):
        if b.has(txt): return True
        b.press(key, w)
    return False
def run(tag, item, party=None, cancel_party=False):
    b.press('A',40); until('やめる'); b.wait(20)
    for j in range(item): b.g.press('D',8,30)
    b.shot(tag+'_menu'); b.press('A',60); b.wait(30); b.shot(tag+'_after')
    if party is None and not cancel_party:
        # give / not enough / quit: read through
        for i in range(12):
            if b.has('はい') and b.has('いいえ'): b.shot(tag+'_yn'); b.press('A',50); continue
            if b.has('やめる') and b.has('3300'): break
            if not b.textbox(): break
            b.press('A',50); b.shot(tag+'_t')
    else:
        until('いいえ'); b.shot(tag+'_yn'); b.press('A',60)
        until('おぼえられ'); b.wait(20); b.shot(tag+'_party')
        if cancel_party: b.press('B',60)
        else:
            for j in range(party): b.g.press('D',8,30)
            b.press('A',60)
            for i in range(20):
                b.shot(tag+'_l')
                if b.has('わすれさせ') and b.has('いいえ'): b.g.press('U',8,30); b.press('A',60); continue
                if b.has('はい') and b.has('いいえ'): b.press('A',50); continue
                if b.has('やめる') and b.has('3300'): break
                if not b.textbox(): break
                b.press('A',50)
    b.wait(30); b.shot(tag+'_end'); print(tag, 'coins', coins(), flush=True)
    for i in range(6):
        if not b.textbox() and not b.has('やめる'): break
        b.press('B',50)
    b.wait(40); b.face('U')
run('a', 0, cancel_party=True)
run('b', 0, party=1)
run('c', 1)

setcoins(7000)
run('d', 2)
run('e', 3)
print(b.sheet('s',6)); b.g.close()
