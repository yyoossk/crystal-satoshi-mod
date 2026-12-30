"""Phase 145 checks: Blaine's rematch in Cinnabar Gym, the Silver Wing old man in Pewter City.
   python3 play/z_p145.py ROMNAME TAG [pre]   (pre: before the Johto League)"""
import sys; sys.path.insert(0,'play')
from bot import *
import bot as _b; _b.TEST = SC + '/build/test_z145_%s.gbc' % sys.argv[2]
rom, tag = sys.argv[1:3]; pre = len(sys.argv) > 3 and sys.argv[3] == "pre"
make_test_rom(SC+'/build/%s.gbc'%rom)
b=Bot(rom=_b.TEST, state=SC+'/play/ng_%s.st'%(sys.argv[4] if len(sys.argv)>4 else 'a'), out=SC+'/run/z145_'+tag)
b.givepoke(0xF9, 100)                                 # ルギア Lv100（戦闘用）
b.setflag(*range(0x1B, 0x2B))                         # バッジ
b.setev(0x863)                                        # 赤の カツラに 勝った
if not pre: b.setev(0x44)                             # ジョウトの 殿堂入り
# --- Blaine
b.warp((26,61), 3, 5); b.wait(60); print('gym', b.where())
b.step('U'); b.face('U'); b.shot('blaine0')
b.press('A', 60); b.shot('blaine1')
fs=[]
for i in range(12):
    if b.has('はい'): fs.append(b.shot('yn')); b.press('A',60); break
    b.press('A',50); fs.append(b.shot('t'))
battled=False
for i in range(80):
    if b.in_battle(): battled=True; b.battle(); continue
    b.press('A',40)
    if i%5==0: b.shot('a')
print('blaine battled', battled)
# --- Pewter
b.warp((14,2), 14, 27); b.wait(60); print('pewter', b.where())
b.shot('pew0')
o=[ (x[1]-4,x[2]-4) for x in []]
s=bytes(b.g.wpeek(1,0xd4c9,13*0x28)); objs=[(i,s[i*0x28],s[i*0x28+0x10]-4,s[i*0x28+0x11]-4) for i in range(13) if s[i*0x28]]
print('objs', objs)
gr=[o for o in objs if o[1]==0x2F]
print('gramps', gr)
if gr:
    # 主人公を おじいさんの となりへ（同じ 行に ならぶ）
    _,_,gx,gy=gr[0]
    for k in range(20):
        (m),x,y=b.where()
        s=bytes(b.g.wpeek(1,0xd4c9,13*0x28)); gx,gy=[(s[i*0x28+0x10]-4,s[i*0x28+0x11]-4) for i in range(13) if s[i*0x28]==0x2F][0]
        if y!=gy: b.step('D' if gy>y else 'U'); continue
        if abs(gx-x)>1: b.step('R' if gx>x else 'L'); continue
        break
    (m),x,y=b.where(); b.face('R' if gx>x else 'L'); b.press('A',60); b.shot('g1')
    for i in range(10): b.press('A',50); b.shot('g')
    n=b.peek(0xD892)[0] if False else None
print('done')
b.sheet('all')
