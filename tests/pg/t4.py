import sys; sys.path.insert(0,'/tmp/tw'); sys.path.insert(0,'/home/claude/w/play')
from mk import mk
from bot import *
import hon
src, tag, mode = sys.argv[1], sys.argv[2], sys.argv[3]
rom=mk(src, '/tmp/pg/%s.gbc'%tag)
b=Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/pg/'+tag, rom=rom); b.fs=[]
if mode=='pewter_pre':
    b.clrev(0x34C); hon.warp_to(b,(14,2),27,17); b.wait(90); b.shot('pre'); print('pre', b.where())
elif mode=='pewter':
    b.setev(0x34A,0x34C,0x44)
    hon.warp_to(b,(14,2),27,17); b.wait(90); b.shot('post'); print(b.where())
    # find gramps: walk right until next to him
    for i in range(3):
        b.face('R'); b.press('A',60)
        if b.textbox(): break
        b.step('R',1)
    for i in range(10): b.shot('g%d'%i); b.press('A',50)
    b.bank1(); print('silver wing flag', b.peek(0xD7B7 if False else 0xD7B7)[0])
    b.face('R'); b.press('A',60)
    for i in range(4): b.shot('h%d'%i); b.press('A',50)
elif mode in ('blaine','blaine_pre'):
    b.setev(0x34A,0x34C,0x863); b.setflag(0x29)
    if mode=='blaine': b.setev(0x44)
    hon.warp_to(b,(26,61),3,5); b.wait(60)
    b.step('U',1); b.face('U'); b.press('A',60)
    for i in range(14):
        b.shot('t%d'%i)
        if b.in_battle(): break
        b.press('A',50)
    print('battle', b.in_battle())
    if b.in_battle():
        b.wait(200); b.shot('bt'); b.bank1(); print('enemy', b.peek(0xD206,2))
if mode=='pewter_pre':
    b.bank1(); print('DA49', hex(b.peek(0xDA49)[0]))
    b.face('R'); b.press('A',60)
    for i in range(4): b.shot('q%d'%i); b.press('A',50)
