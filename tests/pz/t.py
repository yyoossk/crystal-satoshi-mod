import sys; sys.path.insert(0,'play'); from bot import *
from lib import mapid
ROM=sys.argv[1]; OUT=sys.argv[2]
make_test_rom(ROM)
b=Bot(state=SC+'/play/pt_s11a.st', out=OUT)
b.ev(shots=False); b.bank1()
b.giveitem(0x36)
b.givepoke(4, 30)   # Charmander
k=mapid('CeladonGameCornerPrizeRoom')
for t in range(4):
    b.warp(k, 2, 2, 120)
    if b.where()[0]==k: break
print('at', b.where())
def coins(): b.bank1(); v=b.peek(0xD848,2); return v[0]*256+v[1]
def setcoins(n): b.bank1(); b.g.pokes(0xD848,[n>>8, n&255])
setcoins(9999); b.face('U')
def talk_menu(tag):
    b.press('A',40)
    for i in range(30):
        if b.has('やめる'): break
        b.press('A',50)
    b.wait(30); b.shot(tag+'_menu')
def pick(n, tag):
    for j in range(n): b.g.press('D',8,30)
    b.press('A',60); b.shot(tag+'_q')
def finish(tag, party_slot=None, cancel_party=False):
    for i in range(60):
        if b.has('はい') and b.has('いいえ'):
            b.shot(tag+'_yn'); b.press('A',50); continue
        if b.has('どの　ポケモン') or b.has('ポケモンを　えらんで') or b.has('えらんで'):
            b.shot(tag+'_party')
            if cancel_party: b.press('B',60); continue
            for j in range(party_slot): b.g.press('D',8,30)
            b.press('A',60); continue
        if b.has('わすれ') and b.has('はい'): b.press('A',50); continue
        if b.has('やめる') and not b.textbox(): break
        if b.has('やめる') and b.has('まい'): b.shot(tag+'_back'); break
        b.press('A',50)
    b.shot(tag+'_end')
# 1 Dragon Rage, cancel at the party menu -> coins unchanged
talk_menu('a'); pick(0,'a'); finish('a', cancel_party=True); print('after cancel', coins())
b.press('B',60); b.press('B',60); b.wait(60)
# 2 Dragon Rage, learn with the Charmander (last slot)
b.bank1(); n=b.peek(0xDCD7)[0]; print('party', n)
talk_menu('b'); pick(0,'b'); finish('b', party_slot=n-1); print('after dragon rage', coins())
b.bank1(); print('charmander moves', b.peek(0xDCDF+48*(n-1)+2,4) if False else '')
b.press('B',60); b.press('B',60); b.wait(60)
# 3 Hyper Beam TM
talk_menu('c'); pick(1,'c'); finish('c'); print('after hyper beam', coins())
b.press('B',60); b.press('B',60); b.wait(60)
# 4 Substitute without enough coins
talk_menu('d'); pick(2,'d'); finish('d'); print('after substitute (not enough)', coins())
b.press('B',60); b.press('B',60); b.wait(60)
# 5 quit
talk_menu('e'); pick(3,'e'); finish('e'); print('after quit', coins())
print(b.sheet('s',6)); b.g.close()
