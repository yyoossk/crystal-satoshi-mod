import sys; sys.path.insert(0,'/home/claude/w/play')
from bot import *
import bot as _b; _b.TEST = SC + '/build/test_z147.gbc'
make_test_rom(SC+'/build/p147t.gbc')
b=Bot(rom=_b.TEST, state=SC+'/play/ng_p146.st', out='/tmp/prop/run')
def ev(n): return (b.peek(0xD901+n//8)[0]>>(n%8))&1
def talk(tag, n=14):
    b.press('A',60); b.shot(tag+'0')
    for i in range(n):
        if b.in_battle(): print(tag,'battle'); b.battle(); b.wait(120); b.shot(tag+'_after_battle'); continue
        if b.has('はい'): b.shot(tag+'_yn'); b.press('A',60); continue
        b.press('A',45); b.shot(tag)
b.givepoke(0xF9,100); b.setflag(*range(0x1B,0x2B))
# 1. manager: before power
b.warp((7,8),7,4); b.wait(60); b.face('R'); b.shot('m_before')
b.setev(0xCD); b.warp((7,8),7,4); b.wait(60); b.face('R'); b.shot('m_on')
talk('m'); print('TM07 event', ev(0xDF))
talk('m2', 4); print('after', ev(0xDF))
# 2. receptionist
b.warp((23,9),7,4); b.wait(60); b.face('R'); b.shot('r_before')
b.setev(0x44); b.warp((23,9),7,4); b.wait(60); b.face('R'); b.shot('r_on')
talk('r', 40); b.face('R'); talk('r2', 4)
# 3. diner
b.warp((26,123),5,1); b.wait(60); b.face('R'); talk('d',3); print('leftovers', ev(0xF9)); talk('d2',2)
# 4. Kevin
b.setev(0x34C); b.warp((7,16),36,8); b.wait(60); b.face('R'); b.shot('k_on')
talk('k', 40); print('nugget', ev(0xD8), 'beat', ev(0x558)); b.face('R'); talk('k2',4)
print('done', b.where())
