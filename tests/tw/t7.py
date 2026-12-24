import sys; sys.path.insert(0,'/tmp/tw'); sys.path.insert(0,'/home/claude/w/play')
from mk import mk
from bot import *
import hon
src, tag, x0 = sys.argv[1], sys.argv[2], int(sys.argv[3])
rom=mk(src, '/tmp/tw/%s.gbc'%tag)
b=Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/tw/'+tag, rom=rom); b.fs=[]
# strong lead: set party mon 1 level-ish stats high
b.strong()
b.warp((26,20), x0, 15); b.wait(60); print(b.where()); b.shot('start')
b.g.rec('/tmp/tw/%s_r'%tag)
for i in range(4):
    b.step('U',1)
    if b.textbox() or b.in_battle(): break
print('after walk', b.where())
for i in range(12): b.wait(20); b.shot('w%d'%i)
for k in range(6): b.clear_text(80); b.wait(60)
b.g.stop()
print('done', b.where()); b.shot('after')

# walk to Fuji
b.step('U',8); b.step('L' if b.where()[1]==11 else 'U',1); b.step('U',1); print(b.where()); b.shot('nearfuji')
b.press('A',60); b.clear_text(30); b.wait(300); print('after fuji', b.where()); b.shot('house'); b.clear_text(30); b.wait(60); b.shot('house2')
b.step('U',2); b.shot('house_up')
b.warp((26,20), 10, 6); b.wait(60); b.shot('tower_after'); print(b.where())
